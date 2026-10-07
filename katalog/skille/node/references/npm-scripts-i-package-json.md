# npm scripts, package.json i różnice npm/pnpm — pogłębienie

## Struktura `package.json`, która ma znaczenie w praktyce

- `"type"`: `"module"` włącza ESM dla plików `.js` w tym pakiecie (wtedy `import`/`export` działają
  bez zmiany rozszerzenia); brak pola albo `"commonjs"` oznacza `require`/`module.exports`. Pliki
  `.mjs` i `.cjs` zawsze wymuszają swój tryb niezależnie od `"type"`.
- `"main"` / `"exports"` — punkt wejścia przy `require("pakiet")`/`import "pakiet"`. Nowoczesne
  pakiety używają `"exports"` (mapa podścieżek), co bywa źródłem błędu `ERR_PACKAGE_PATH_NOT_EXPORTED`,
  gdy ktoś importuje plik spoza zadeklarowanej mapy — rozwiązanie to import z oficjalnie
  eksportowanej ścieżki, nie z wewnętrznej struktury pakietu.
- `"engines"`: `{"node": ">=20"}` — deklaracja wymaganej wersji Node. `npm install` domyślnie tylko
  ostrzega przy niezgodności (nie blokuje); jeśli projekt klienta ma w `engines` wersję inną niż
  zainstalowana na serwerze (v26.8.2), odnotuj to jako ryzyko niezgodności zachowania.
- `"scripts"` — mapa nazwa→polecenie powłoki. Każdy skrypt dostaje w PATH katalog
  `node_modules/.bin` swojego pakietu, więc można pisać `"lint": "eslint ."` bez `npx` i bez pełnej
  ścieżki — npm sam podmienia PATH na czas wykonania skryptu.

## Wzorce `scripts`, które warto rozpoznawać i stosować

**Łączenie poleceń sekwencyjnie** (drugie uruchamia się tylko, gdy pierwsze zwróci `0`):
```json
"build": "tsc --noEmit && vite build"
```

**Uruchamianie równoległe** (oba na raz, np. serwer dev + obserwator testów) — npm nie ma tego
wbudowanego, standardowe rozwiązanie to `&` w powłoce dla zadań jednorazowych albo dedykowany pakiet
(`concurrently`) dla pracy interaktywnej; na serwerze w trybie nieinteraktywnym zwykle lepiej
uruchamiać kroki po kolei i sprawdzać kod wyjścia każdego z osobna, niż maskować błąd w tle procesu
równoległego.

**Hooki `pre`/`post`** — npm automatycznie uruchamia `preXXX` przed i `postXXX` po skrypcie `XXX`:
```json
"pretest": "eslint .",
"test": "node --test",
"posttest": "echo gotowe"
```
`npm run test` uruchomi wszystkie trzy w kolejności. Przydatne do wymuszenia lintu przed testami bez
pamiętania o tym ręcznie — ale nie nadużywaj: długi łańcuch ukrytych hooków utrudnia diagnozowanie,
co faktycznie się wykonało. Dla jasności w logach zadania czasem lepiej wypisać kroki jawnie w
poleceniu zamiast polegać na niejawnych hookach.

**Przekazywanie argumentów przez `npm run`:**
```bash
npm run build -- --mode production
```
Wszystko po `--` trafia do właściwego polecenia (nie do npm) — częsty błąd to pominięcie `--`, przez
co argument trafia do npm i jest ignorowany albo powoduje błąd nieznanej opcji.

**Zmienne środowiskowe w skryptach:**
```json
"start:prod": "NODE_ENV=production node serwer.js"
```
Działa w bash na Linuksie (ten serwer); dla przenośności między systemami operacyjnymi (nieistotne
tu, bo serwer jest jeden, ale istotne jeśli kod trafia do repo klienta używanego też na Windows)
używa się pakietu `cross-env`.

## npm vs pnpm — kiedy które

| | npm | pnpm |
|---|---|---|
| Plik blokady | `package-lock.json` | `pnpm-lock.yaml` |
| Magazyn pakietów | kopia w `node_modules` każdego projektu | jeden globalny magazyn, twarde dowiązania |
| Miejsce na dysku przy wielu projektach | rośnie liniowo z liczbą projektów | współdzielone — dużo mniej |
| Domyślne polecenie na serwerze Nexusa | używaj, gdy projekt ma `package-lock.json` | używaj, gdy projekt ma `pnpm-lock.yaml` (preferowane dla nowych projektów Danaco — mniej zajmuje miejsca na współdzielonym dysku) |
| Jednorazowe narzędzie bez instalacji | `npx <pakiet>` | `pnpx <pakiet>` |

Rozpoznanie po plikach w katalogu projektu: obecność `pnpm-lock.yaml` → pnpm; obecność
`package-lock.json` bez `pnpm-lock.yaml` → npm; obecność obu jednocześnie → sygnał niespójności,
ustal z właścicielem projektu (albo z historią commitów — `git log -- package-lock.json
pnpm-lock.yaml`), który lockfile jest źródłem prawdy, i usuń drugi.

## Corepack (informacyjnie)

Node dystrybuuje `corepack` jako mechanizm wyboru wersji menedżera pakietów zadeklarowanej w polu
`"packageManager"` projektu (np. `"packageManager": "pnpm@9.1.0"`). Na tym serwerze menedżery
pakietów (npm, pnpm) są already zainstalowane w konkretnych wersjach systemowych — jeśli projekt
klienta wymaga innej wersji przez `packageManager`, odnotuj rozbieżność zamiast próbować instalować
dodatkowe wersje globalnie (ryzyko zaśmiecenia współdzielonego środowiska serwera).

## Typowe pola `package.json`, które mylą przy pierwszym kontakcie z projektem

- `"private": true` — zabezpieczenie przed przypadkowym `npm publish`; nie ma wpływu na `install`/
  `run`. Jeśli go brakuje w projekcie, który nie jest publikowanym pakietem, warto to dodać.
- `"workspaces"` — monorepo: tablica katalogów pakietów zarządzanych jednym `node_modules` w
  katalogu głównym. `npm install` w katalogu głównym instaluje zależności wszystkich pakietów naraz
  i tworzy dowiązania symboliczne między nimi — nie instaluj osobno w podkatalogach, bo to złamie
  wspólne dowiązania.
- `"browserslist"` — konfiguracja dla narzędzi budujących (np. Vite/PostCSS), które CSS/JS
  transformacje zastosować dla jakich przeglądarek docelowych; nie ma bezpośredniego związku z
  `npm`/`node`, ale często siedzi w `package.json` i bywa mylona z ustawieniem samego Node.
