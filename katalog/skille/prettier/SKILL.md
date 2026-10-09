---
name: prettier
description: "Prettier 3.9.6 — formater kodu „z opinią” dla JS, TS, JSX/TSX, CSS, SCSS, LESS, HTML, Vue, Markdown, JSON/JSON5/JSONC, YAML, GraphQL, Handlebars, MJML i Angular (23 języki wbudowane, bez wtyczek). Deterministyczne, jednolite formatowanie: `prettier --write` poprawia pliki, `prettier --check` sprawdza bez zmian (kod wyjścia 1, gdy trzeba sformatować) — to tryb do bramki jakości i CI. Czyta `.prettierrc`, `.prettierignore`, a domyślnie także `.gitignore` i `.editorconfig`. Na tym serwerze formatuje styl (spacje, cudzysłowy, łamanie linii, przecinki końcowe); logiki i typów NIE sprawdza — to zadanie `oxlint` i `tsc` w bramce, obok których prettier jest komplementarny (formatuje PRZED lintem). Użyj, gdy pada: „sformatuj przed commitem”, „`--check` nie przechodzi w CI”, „ogromny diff po pierwszym formatowaniu”, „jaki parser dla tego pliku”, „ujednolić styl w repo / systemie 200+ podstron”, „ustaw/zdiagnozuj `.prettierrc`/`.prettierignore`”, „czym prettier różni się od lintera”. Prettier jest w rejestrze `w_bramce: true` i `obowiazkowy_dla: [kod, web]` — obowiązkowy w procesie jakości przy każdej zmianie plików JS/TS/CSS/HTML/MD/JSON/YAML. Do błędów logicznych → `oxlint`/ `eslint`; do typów → `tsc`; do jakości CSS → `stylelint`; do optymalizacji SVG → `svgo`."
license: Prettier — MIT (Copyright © James Long and contributors). Wolny do użytku komercyjnego, bez opłat.
---

# Prettier na serwerze Danaco — jednolite formatowanie kodu

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Prettier to **formater z opinią** (opinionated formatter): parsuje kod do drzewa składniowego i
**wypisuje je od nowa** własnym algorytmem łamania linii, zamiast poprawiać istniejący tekst regułami.
Skutek: ten sam plik wejściowy zawsze daje identyczny wynik, niezależnie od tego, kto i kiedy uruchamia
narzędzie — koniec dyskusji o stylu w zespole. Na tym serwerze obsługuje 23 języki wbudowane, bez
wtyczek (pełna lista w `--support-info`: JS, TS, JSX/TSX, CSS/SCSS/LESS/PostCSS, HTML, Vue,
Markdown/MDX, JSON/JSON5/JSONC, YAML, GraphQL, Handlebars, Angular, MJML). Sięgaj po niego przed
commitem (`--write`), w bramce/CI (`--check`), przy porządkowaniu repo lub systemu 200+ podstron oraz
do diagnozy „dlaczego plik się nie formatuje” (`--find-config-path`, `--file-info`).

Kiedy NIE — i czym to zrobić na tym serwerze:

| Sytuacja | Zamiast prettiera | Dlaczego |
|---|---|---|
| błędy logiczne (nieużywane zmienne, `==` zamiast `===`, złe wywołania) | `oxlint` 1.86.0 / `eslint` | prettier nie analizuje semantyki — parsuje tylko składnię do wypisania |
| sprawdzanie typów TypeScript | `tsc` 7.0.2 (`--noEmit`) | prettier ignoruje typy poza formatowaniem zapisu |
| reguły jakości CSS (jednostka przy `0`, kolejność właściwości, martwe selektory) | `stylelint` | prettier tylko formatuje CSS, nie ocenia go; oba działają razem |
| optymalizacja/„odchudzenie” SVG (usuwanie węzłów, atrybutów) | `svgo` | to inna operacja niż formatowanie tekstu |
| `.astro`, `.svelte`, sortowanie klas Tailwind, PHP | narzędzie natywne danego ekosystemu | na tym serwerze **brak wtyczek** `prettier-plugin-*` — te formaty nie są obsługiwane |
| projekt klienta z własnym, świadomie utrzymanym stylem | uszanuj ustalenia projektu | sprawdź, czy `.prettierrc`/pole `"prettier"` w `package.json` istnieją, zanim narzucisz styl |

## 2. Ścieżki na serwerze

| Element | Wartość (sprawdzone 29.09.2026) |
|---|---|
| Polecenie | `prettier` → `/danaco-nexus/danaco-programs/kod/node/bin/prettier` (`command -v prettier`; część ekosystemu node) |
| Wersja | `prettier --version` → **3.9.6** |
| Nakładka w `/danaco-nexus/danaco-programs/bin/` | **BRAK** — `file …/bin/prettier` → „No such file or directory”; nie jest potrzebna, bo prettier nie pisze do `~/.<cos>` i uruchamia się czysto w `$TMPDIR` |
| Konfiguracja globalna | **BRAK** — nie ma `~/.prettierrc*` ani `/etc/prettierrc*`; `--find-config-path` w czystym katalogu → `[error] Can not find configure file` (kod 1); nic nie dziedziczy się „z góry” |
| Wtyczki | **BRAK** `prettier-plugin-*` — w `/danaco-nexus/danaco-programs/kod/node/lib/node_modules/` jest tylko pakiet `prettier`; dostępne wyłącznie 23 języki wbudowane |
| Instalacja | `/danaco-nexus/danaco-programs/kod/node/lib/node_modules/prettier/` (własność `root`, licencja MIT w `LICENSE`) |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`: `"polecenie": "prettier"`, `dzial: "kod"`, `w_bramce: true`, `obowiazkowy_dla: ["kod", "web"]`, `status: "dziala"` |
| Wywołanie z rejestru | `prettier --check 'src/**/*.{ts,tsx,css,md}'` |
| `proba` z rejestru | `echo 'const a={b:1}' \| prettier --stdin-filepath a.ts >/dev/null 2>&1` → kod `0` (sprawdzone) |
| Materiały dodatkowe | `/danaco-nexus/danaco-programs/katalog/skille/prettier/references/opcje-per-jezyk.md` (opcje per język) |

Praca bez okna, tylko CPU, lokalnie na plikach z katalogu zadania, **bez ruchu sieciowego** (prettier
nie łączy się z siecią przy formatowaniu wbudowanych języków).

## 3. Pliki tymczasowe i cache

- Przy zwykłym formatowaniu prettier **nie tworzy** żadnej pamięci podręcznej ani plików tymczasowych —
  działa w miejscu na wskazanych plikach (`--write`) albo pisze na stdout (podgląd).
- `--cache`: domyślna lokalizacja to `node_modules/.cache/prettier/`. W projekcie prób bez
  `node_modules` uruchomienie `--cache` **nie utworzyło** żadnego pliku ani w katalogu prób, ani w
  `$TMPDIR` (`find` nic nie znalazł). Dlatego zawsze podawaj jawnie
  `--cache-location "$TMPDIR/prettier-cache-<projekt>"` — sprawdzone: powstaje plik ok. 216 B, nie w
  projekcie (Przepis 18).
- Próby i dane testowe trzymaj w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp` (katalog prób tego skilla:
  `$TMPDIR/skille-proby/prettier`). Nigdy w katalogu projektu ani w `~`.
- `~` jest zamknięty do zapisu od 29.09.2026 — nie zakładaj tam configu ani cache. Prettier niczego w
  `~` nie potrzebuje, więc żadna zmienna środowiskowa ani nakładka nie jest wymagana.

## 4. Przegląd opcji i podkomend

Prettier nie ma podkomend — jest jedno polecenie `prettier [opcje] [plik/katalog/glob …]`. Domyślnie
pisze na stdout; czyta stdin, gdy jest podany potokiem i nie podano plików.

| Flaga | Działanie |
|---|---|
| `-c`, `--check` | Sprawdza sformatowanie; wypisuje listę niezgodnych plików i podsumowanie, **nie modyfikuje** plików. Kod `1`, gdy któryś wymaga formatowania — tryb do bramki/CI |
| `-l`, `--list-different` | Sama lista niezgodnych plików (jedna ścieżka na linię), do skryptów; kod `1` przy niezgodności |
| `-w`, `--write` | Formatuje i **zapisuje** plik w miejscu; wypisuje `plik NNms` lub `plik NNms (unchanged)` |
| `--parser <nazwa>` | Wymusza parser (`babel`, `typescript`, `css`, `scss`, `json`, `yaml`, `html`, `markdown`, `vue`…) zamiast wykrywania po rozszerzeniu |
| `--stdin-filepath <ścieżka>` | Udaje, że stdin pochodzi z tej ścieżki → parser po rozszerzeniu |
| `--print-width <int>` | Docelowa szerokość linii (domyślnie 80); miękki cel łamania, nie twardy limit |
| `--tab-width <int>` | Spacje na poziom wcięcia (domyślnie 2) |
| `--single-quote` / `--no-semi` | Pojedyncze cudzysłowy / bez średników (domyślnie podwójne i ze średnikami) |
| `--trailing-comma <all\|es5\|none>` | Przecinek końcowy w konstrukcjach wieloliniowych (domyślnie `all`) |
| `--prose-wrap <always\|never\|preserve>` | Zawijanie prozy w Markdown (domyślnie `preserve`) |
| `--html-whitespace-sensitivity <css\|strict\|ignore>` | Traktowanie białych znaków w HTML (domyślnie `css`) |
| `--config <ścieżka>` / `--no-config` | Wymuś config / nie szukaj żadnego |
| `--find-config-path <plik>` | Wypisz ścieżkę configu, który zostałby użyty dla pliku |
| `--ignore-path <plik>` | Plik ze wzorcami; **domyślnie `[.gitignore, .prettierignore]`** (można powtarzać) |
| `--no-editorconfig` | Nie uwzględniaj `.editorconfig` (domyślnie jest uwzględniany!) |
| `--file-info <plik>` | JSON: `{ "ignored": bool, "inferredParser": string\|null }` — diagnostyka bez formatowania |
| `-u`, `--ignore-unknown` | Pomiń pliki bez rozpoznanego parsera zamiast błędu |
| `--no-error-on-unmatched-pattern` | Nie zgłaszaj błędu, gdy glob nic nie dopasował |
| `--cache` + `--cache-location <ścieżka>` | Pomijaj niezmienione pliki; lokalizację podawaj jawnie w `$TMPDIR` |

**Kody wyjścia** (sprawdzone; pokrywają się z konwencją `bramka` 0/1/2):

| Kod | Znaczenie |
|---|---|
| `0` | Wszystkie dopasowane pliki sformatowane (lub pominięte/zignorowane) |
| `1` | Co najmniej jeden plik wymaga formatowania (`--check`/`--list-different`) |
| `2` | Błąd: błąd składni pliku, brak parsera, glob nic nie dopasował, błędne użycie |

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Katalog prób: `P="$TMPDIR/skille-proby/prettier"; mkdir -p "$P"; cd "$P"`. Pliki testowe tworzono z
celowo złym formatowaniem; podane czasy pochodzą z realnych uruchomień na tym serwerze.

### Przepis 1. Samotest z rejestru

```bash
echo 'const a={b:1}' | prettier --stdin-filepath a.ts >/dev/null 2>&1; echo $?
```

To dokładnie `proba` z rejestru — najszybszy sposób potwierdzić, że prettier działa; wynik: kod `0`.
`--stdin-filepath a.ts` mówi prettierowi, aby potraktował strumień jak plik `.ts` i dobrał parser
`typescript`. Bez tej flagi (albo bez `--parser`) prettier nie wie, jak parsować stdin, i kończy się
błędem `2` (Przepis 15). Używaj tego wywołania jako pierwszego kroku diagnostyki.

### Przepis 2. Podgląd formatowania bez zapisu

```bash
printf 'const   x = {a:1,b:2,   c:  3}\nfunction f(a,b) {\n    return a+b\n}\n' > zly.js
prettier zly.js        # wypisuje na stdout, pliku NIE zmienia
```

Prettier wypisuje sformatowaną wersję (`const x = { a: 1, b: 2, c: 3 };` itd.), a plik na dysku zostaje
**niezmieniony** (pierwsza linia nadal `const   x = {a:1,...`). To bezpieczne pierwsze spojrzenie na
nieznany projekt klienta — widzisz skalę zmian, zanim cokolwiek nadpiszesz. Do porównania z oryginałem:
`prettier zly.js | diff zly.js -`.

### Przepis 3. Zapis formatowania (`--write`) i pomiar czasu

```bash
prettier --write zly.js     # zly.js 25ms
prettier --write zly.js     # zly.js 39ms (unchanged)
```

Pierwsze uruchomienie nadpisuje plik i wypisuje czas (`25ms`); powtórne na już sformatowanym pliku
dopisuje `(unchanged)`. Po `--write` na istniejącym projekcie zawsze rób `git diff` przed commitem —
pierwsze formatowanie starego kodu potrafi zmienić cały plik i zaszumić code review. Najlepsza
praktyka: osobny commit „formatowanie prettierem”, a merytoryczna zmiana w kolejnym.

### Przepis 4. Brama jakości `--check` (bez modyfikacji plików)

```bash
prettier --check zly.ts; echo "kod: $?"   # niesformatowany
prettier --check zly.js; echo "kod: $?"   # po --write
```

Dla niesformatowanego pliku `--check` wypisuje `[warn] zly.ts`, `[warn] Code style issues found in the
above file. Run Prettier with --write to fix.` i kończy się kodem `1`. Dla sformatowanego wypisuje
`All matched files use Prettier code style!` i kod `0`. To tryb do automatycznej bramki i CI — sprawdza,
niczego nie psuje. `--write` uruchamiaj tylko na wyraźne żądanie zmiany plików, nigdy „w tle” w bramce.

### Przepis 5. Skryptowa lista niezgodnych plików (`--list-different`)

```bash
prettier --list-different .; echo "kod: $?"
```

Wypisuje samą listę ścieżek niesformatowanych plików (po jednej na linię, bez opisu) i kod `1`, gdy coś
jest niezgodne — w katalogu prób: `zly.css`, `zly.html`, `zly.json`, `zly.md`, `zly.ts`, `zly.yaml`.
Używaj tej flagi w skrypcie, który dalej przetwarza listę; `--check` daje czytelny raport dla
człowieka, `--list-different` — surową listę dla maszyny.

### Przepis 6. TypeScript (parser po rozszerzeniu)

```bash
printf 'interface P{name:string;age:number}\nconst obj:P={name:"jan",age:  30}\n' > zly.ts
prettier --write zly.ts     # zly.ts 37ms
prettier --file-info x.tsx  # { "ignored": false, "inferredParser": "typescript" }
```

Prettier wykrywa parser `typescript` po rozszerzeniu i rozbija `interface` na osobne linie z wcięciem 2
spacje, dodaje spacje wokół `:` i średnik: `interface P {`, `  name: string;`, `  age: number;`, `}`
oraz `const obj: P = { name: "jan", age: 30 };`. TS/TSX obsługiwane są bez wtyczki (sprawdzone:
`.tsx` → `typescript`, `.jsx` → `babel`, `.scss` → `scss`, `.vue` → `vue`) — to jedne z 23 języków
wbudowanych.

### Przepis 7. CSS

```bash
printf '.a{color:red;background : blue;}\n.b {\n  margin:0 ;padding:1px 2px 3px 4px\n}\n' > zly.css
prettier --write zly.css    # zly.css 17ms
```

Prettier ujednolica CSS: jedna deklaracja na linię, spacja po `:`, brak spacji przed `:`, średnik na
końcu każdej deklaracji, wcięcie 2 spacje (`.a {`, `  color: red;`, `  background: blue;`, `}`).
Formatuje wyłącznie wygląd — nie ocenia jakości. Do reguł jakości dołóż `stylelint`: najpierw
`stylelint` (jakość), potem `prettier --write` (wygląd), bo odwrotna kolejność każe stylelintowi
zgłaszać usterki formatowania, które prettier zaraz i tak zmieni.

### Przepis 8. JSON i YAML

```bash
echo '{"a":1,   "b":[1,2,3],"c":{"d":  4}}' > zly.json
prettier --write zly.json   # zly.json 10ms  ->  { "a": 1, "b": [1, 2, 3], "c": { "d": 4 } }
printf 'klucz:    wartosc\nlista:\n    - a\n    - b\n' > zly.yaml
prettier --write zly.yaml   # zly.yaml 13ms
```

Dla krótkiej struktury JSON prettier zostawia obiekt w jednej linii, jeśli mieści się w `printWidth`;
dłuższe rozwija wieloliniowo. YAML normalizuje do 2 spacji wcięcia. **Uwaga przy YAML:** jest wrażliwy
na wcięcia semantycznie — przejrzyj `git diff`, bo zmiana wcięć bywa istotna w plikach CI,
`docker-compose` czy Ansible. Parsery `json` (i `json5`, `jsonc`) oraz `yaml` są wbudowane.

### Przepis 9. Markdown (dokumentacja, treści portalu)

```bash
printf '# Tytul\nto   jest   tekst   z    nadmiarowymi spacjami\n* punkt 1\n* punkt 2\n' > zly.md
prettier --write zly.md     # zly.md 22ms
```

Prettier scala nadmiarowe spacje między słowami do pojedynczych, wstawia pustą linię po nagłówku i
ujednolica znaczniki list z `*` na `-`. Domyślnie `--prose-wrap preserve` — nie zawija akapitów
(ustaw `always` do twardego zawijania na `printWidth`, `never` do sklejenia akapitu w jedną linię).
Dobre przed publikacją treści portalu: spójny Markdown niezależnie od źródła.

### Przepis 10. HTML (element blokowy kontra inline)

```bash
printf '<!doctype html><html><head><title>T</title></head><body><div class="a"><p>tekst</p></div></body></html>\n' > zly.html
prettier --write zly.html   # zly.html 18ms
```

Prettier rozbija znaczniki blokowe (`html`, `head`, `body`) na osobne linie z wcięciem, ale
`<div class="a"><p>tekst</p></div>` **zostawia w jednej linii** — to celowe: formater rozróżnia
elementy blokowe od inline (domyślnie `--html-whitespace-sensitivity css`, czyli zgodnie z domyślnym
`display`). To nie błąd. Do rozbicia użyj `--html-whitespace-sensitivity ignore` lub
`--single-attribute-per-line`.

### Przepis 11. Flagi stylu: cudzysłowy, średniki, wcięcia, szerokość

```bash
printf 'const s = "tekst"; const n = 1\n' | prettier --stdin-filepath o.js --single-quote --no-semi
printf 'function f(){\nif(true){return 1}\n}\n' | prettier --stdin-filepath o.js --tab-width 4
printf 'const obj = {aaa: 1, bbb: 2, ccc: 3, ddd: 4, eee: 5};\n' | prettier --stdin-filepath o.js --print-width 40
```

`--single-quote --no-semi` daje `const s = 'tekst'` i `const n = 1` (bez średników). `--tab-width 4`
wcina po 4 spacje zamiast domyślnych 2. Przy `--print-width 40` obiekt nie mieści się w 40 znakach, więc
prettier rozbija go na osobne linie. `--print-width` to **miękki cel**, nie twardy limit (nie łamie np.
długich literałów tekstowych). W praktyce nie powtarzaj flag w każdym wywołaniu — zapisz je w
`.prettierrc.json` (Przepis 13); standard na tym serwerze to zwykle 80 lub 100.

### Przepis 12. Przecinek końcowy (`--trailing-comma none` kontra `all`)

```bash
printf 'const a = [11111, 22222, 33333];\n' | prettier --stdin-filepath o.js --print-width 20 --trailing-comma none
printf 'const a = [11111, 22222, 33333];\n' | prettier --stdin-filepath o.js --print-width 20 --trailing-comma all
```

Różnica widoczna tylko w konstrukcji wieloliniowej (dlatego wymuszono łamanie `--print-width 20`): przy
`none` ostatni element to `33333` bez przecinka, przy `all` (domyślne od Prettier 3) — `33333,`.
`all` daje czytelniejsze diffy: dodanie kolejnego elementu zmienia jedną linię, nie dwie. W jednej
linii przecinka końcowego nie ma nigdy, niezależnie od ustawienia.

### Przepis 13. Konfiguracja projektu (`.prettierrc.json`, `--find-config-path`, `--no-config`)

```bash
echo '{ "singleQuote": true, "semi": false, "printWidth": 100, "tabWidth": 4 }' > .prettierrc.json
printf 'const s = "x"; const n = 1;\n' | prettier --stdin-filepath opcje.js         # 'x', bez ;
prettier --find-config-path opcje.js                                                 # .prettierrc.json
printf 'const s = "x"; const n = 1;\n' | prettier --stdin-filepath opcje.js --no-config   # "x", z ;
```

Config w projekcie zwalnia z powtarzania flag: prettier zastosował `singleQuote`/`semi:false` bez flag
CLI (`const s = 'x'` / `const n = 1`). `--find-config-path` potwierdza, który plik zostanie użyty;
`--no-config` ignoruje config i wraca do domyślnych ustawień (`const s = "x";`). Config może też
nazywać się `.prettierrc`, `.prettierrc.yaml`, `prettier.config.js` albo być polem `"prettier"` w
`package.json`; prettier szuka go w górę drzewa. Na tym serwerze **nie ma configu globalnego** — trzymaj
`.prettierrc.json` w katalogu projektu.

### Przepis 14. `.prettierignore`, pułapka „przechodzi za łatwo” i `--file-info`

```bash
mkdir -p dist && echo 'var   x=1' > dist/bundle.js
echo "dist/" > .prettierignore
prettier --check "dist/**"; echo "kod: $?"        # All matched files... / kod: 0
prettier --file-info dist/bundle.js               # { "ignored": true,  "inferredParser": null }
prettier --file-info zly.js                       # { "ignored": false, "inferredParser": "babel" }
```

`--check "dist/**"` daje `All matched files use Prettier code style!` i kod `0` **nie dlatego**, że
`dist/bundle.js` jest sformatowany, tylko dlatego, że został zignorowany (ignorowanie wygrywa przed
sprawdzeniem) — w logach wygląda to identycznie jak prawdziwy sukces. `--file-info` zwraca JSON bez
formatowania: `ignored` mówi, czy plik jest wykluczony, a `inferredParser` — jaki parser prettier
dobrałby (`babel`, `null` dla zignorowanego/nieznanego). Jeśli bramka „przechodzi” podejrzanie łatwo,
sprawdź `--file-info` i `.prettierignore` (oraz `.gitignore`, Przepis 16). Do `.prettierignore` wpisuj
`dist/`, `build/`, `*.min.js`, lockfile od razu przy zakładaniu projektu.

### Przepis 15. Formatowanie ze stdin (`--stdin-filepath`, `--parser`)

```bash
echo 'const a={b:1}' | prettier 2>&1; echo "kod: $?"              # [error] No parser... / kod: 2
echo 'const a={b:1}' | prettier --parser babel                    # const a = { b: 1 };
echo 'const a={b:1}' | prettier --stdin-filepath a.js             # const a = { b: 1 };
```

Sam potok bez wskazania języka kończy się błędem `No parser and no file path given, couldn't infer a
parser.` i kodem `2` — prettier nie zgaduje języka z treści. Podaj albo `--parser <nazwa>`, albo
`--stdin-filepath <ścieżka>` (parser z rozszerzenia). Wzorzec stdin przydaje się w hakach edytora i w
potokach, gdzie nie chcesz pliku pośredniego.

### Przepis 16. Domyślne ignorowanie `.gitignore` oraz globy nieoczywiste

```bash
echo 'node_modules/' > .gitignore; mkdir -p node_modules; echo 'var y=2' > node_modules/x.js
prettier --file-info node_modules/x.js                            # { "ignored": true, ... }
echo obraz > plik.png
prettier --check "*.png"; echo "kod: $?"                          # [error] No parser... / kod: 2
prettier --check -u "*.png"; echo "kod: $?"                       # All matched... / kod: 0
prettier --check --no-error-on-unmatched-pattern "*.brak"; echo "kod: $?"   # kod: 0
```

Kluczowa niespodzianka: `--ignore-path` domyślnie to `[.gitignore, .prettierignore]`, więc prettier
**pomija pliki z `.gitignore`** nawet bez `.prettierignore` (`node_modules/x.js` → `ignored: true`);
`--check` po cichu zawęża zakres do plików spoza `.gitignore`. `--ignore-unknown` (`-u`) pomija pliki
bez rozpoznanego parsera (np. `.png`) zamiast kończyć błędem `2`. `--no-error-on-unmatched-pattern`
zamienia „glob nic nie dopasował” (kod `2`) na spokojny kod `0` — przydatne dla opcjonalnych wzorców.

### Przepis 17. Tylko pliki zmienione względem gita i pułapka `xargs`

```bash
git diff --name-only HEAD~1 HEAD -- '*.js' '*.ts' '*.css' | xargs -r prettier --check; echo "kod: $?"
```

Sprawdza tylko pliki zmienione w gałęzi/commicie — dużo szybsze niż `--check .` na całym repo przy
systemach 200+ podstron. Sprawdzone: dla jednego zmienionego, niesformatowanego pliku prettier wypisał
`[warn] zepsuty.js`, ale kod wyjścia całego potoku wyniósł **`123`**, nie `1` — bo `xargs` zwraca `123`,
gdy uruchomione polecenie skończy się kodem 1–125. W skrypcie CI testuj więc `-ne 0` (albo `-eq 123`),
nie `-eq 1`, inaczej przeoczysz niesformatowane pliki. Do porównania z gałęzią główną:
`git diff --name-only origin/main...HEAD`.

### Przepis 18. Pamięć podręczna w `$TMPDIR` (`--cache`, `--cache-location`)

```bash
prettier --write --cache --cache-location "$TMPDIR/prettier-cache-mojprojekt" zly.css zly.js
```

`--cache` przy powtórnych uruchomieniach pomija pliki niezmienione od ostatniego formatowania — realna
dźwignia w dużych repo. Domyślna lokalizacja (`node_modules/.cache/prettier/`) w projekcie bez
`node_modules` nie utworzyła żadnego pliku, więc **zawsze** podawaj `--cache-location` w `$TMPDIR`
(sprawdzone: powstaje plik ok. 216 B). Nie kładź pamięci podręcznej w katalogu projektu — regulamin
serwera na to nie pozwala, a i tak trafiłaby do `git status`. `--cache` nie działa z `--stdin-filepath`.

### Przepis 19. `.editorconfig` wpływa na wynik (domyślnie!)

```bash
printf '[*]\nindent_size = 8\n' > .editorconfig
printf 'function f(){\nreturn 1\n}\n' | prettier --stdin-filepath ec.js               # wcięcie 8 spacji
printf 'function f(){\nreturn 1\n}\n' | prettier --stdin-filepath ec.js --no-editorconfig   # wcięcie 2 spacje
```

Prettier **domyślnie czyta `.editorconfig`** i mapuje jego opcje na własne: `indent_size = 8` dało
wcięcie 8 spacji zamiast domyślnych 2. To częsta przyczyna „dlaczego prettier formatuje inaczej, niż
myślałem” — stary `.editorconfig` w repo cicho nadpisuje domyślne wcięcia i szerokość. Sprawdź go,
zanim dodasz `.prettierrc`; użyj `--no-editorconfig`, aby go pominąć, albo świadomie uzgodnij oba pliki.

## 6. Integracja z innymi programami serwera

| Program | Połączenie z prettierem |
|---|---|
| `bramka` | Brama jakości v2: testy dotknięte zmianą + **lint** zmienionych plików (js, ts, python, go, rust). Dla JS/TS lintuje `oxlint` i sprawdza typy `tsc`, ale **NIE formatuje** — prettier jest wobec niej **komplementarny**: kolejność `prettier --write` (lub `--check` w CI) **przed** bramką. `w_bramce: true` i `obowiazkowy_dla: [kod, web]` znaczą, że prettier jest **obowiązkowy w procesie jakości**, a nie że polecenie `bramka` go wywołuje (jego pomoc mówi „lint zmienionych plików”). Kody wyjścia obu: `0/1/2` |
| `oxlint` 1.86.0 | Szybki linter JS/TS (błędy logiczne). Prettier formatuje wygląd, oxlint wykrywa usterki — uruchom prettiera pierwszego, by lint pracował na spójnym kodzie |
| `tsc` 7.0.2 | Sprawdzanie typów (`tsc --noEmit`) — ortogonalne do prettiera (typy kontra wygląd) |
| `eslint` | Alternatywny/uzupełniający linter; przy regułach stylistycznych dodaj `eslint-config-prettier` jako ostatni wpis configu, by ESLint nie walczył z formatowaniem |
| `stylelint` | Jakość CSS/SCSS. Kolejność: `stylelint` (jakość) → `prettier --write` (wygląd) |
| `git` | Prettier domyślnie respektuje `.gitignore` (Przepis 16); wzorzec CI: `git diff --name-only … \| xargs -r prettier --check` (pułapka `xargs` → kod 123, Przepis 17) |
| `svgo` | Optymalizacja SVG — inna operacja, nie zastępuje formatowania |

Weryfikacja wyniku: kod wyjścia `--check` (`0` = sformatowane); po `--write` zawsze `git diff --stat`,
by ocenić skalę zmiany przed commitem.

## 7. Wydajność

Pomiary na tym serwerze (29.09.2026), pliki z celowo złym formatowaniem:

| Operacja | Rozmiar / plik | Czas | Pamięć |
|---|---|---|---|
| `--write` mały plik JS | 86 B | 25 ms | — |
| `--write` mały TS / CSS / JSON / MD / YAML / HTML | < 200 B | 37 / 17 / 10 / 22 / 13 / 18 ms | — |
| `--write` już sformatowany plik | 96 B | 39 ms `(unchanged)` | — |
| `--write` duży plik JS | 371 KB (8000 linii) | 969 ms (wall 1,14 s) | 223 MB RSS |
| `--check` tego samego dużego pliku | 371 KB | 1037 ms | — |

- Koszt per plik jest niski, ale **stały narzut startu** (wczytanie node + prettiera) dominuje przy
  wielu małych plikach — jedno wywołanie na wiele plików (glob) jest szybsze niż pętla z osobnym
  `prettier` na każdy plik.
- Realne obciążenie przy systemie 200+ podstron to liczba plików, nie ich rozmiar. Ogranicz zakres do
  plików zmienionych (Przepis 17) i włącz `--cache` z `--cache-location` w `$TMPDIR` (Przepis 18).
- Pamięć rośnie z rozmiarem pojedynczego pliku (223 MB dla 371 KB) — bardzo duże pliki wygenerowane
  (zrzuty danych, zbite bundle) trzymaj poza formatowaniem przez `.prettierignore`.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `--check` kończy się kodem `1` bez czytelnego komunikatu w skrypcie | `set -e` przerywa skrypt na kodzie `1` | obsłuż kod jawnie: `prettier --check … \|\| { echo "wymaga formatowania"; exit 1; }` |
| Potok `… \| xargs prettier --check` daje kod `123`, nie `1` | `xargs` mapuje kod 1–125 polecenia na własne `123` | testuj `-ne 0` (lub `-eq 123`), nie `-eq 1` (Przepis 17) |
| `--check` „przechodzi” dla katalogu, który powinien mieć błędy (kod `0`) | pliki wykluczone przez `.prettierignore` **lub** `.gitignore` | sprawdź `--file-info <plik>` → `ignored`; ignorowanie wygrywa przed sprawdzeniem (Przepisy 14, 16) |
| `[error] No parser and no file path given` (kod `2`) | stdin bez `--parser`/`--stdin-filepath` | dodaj `--stdin-filepath plik.js` albo `--parser babel` (Przepis 15) |
| `[error] No parser could be inferred for file "…png"` (kod `2`) | glob objął plik bez rozpoznanego parsera | zawęź glob albo dodaj `-u`/`--ignore-unknown` (Przepis 16) |
| `[error] No files matching the pattern were found` (kod `2`) | glob nic nie dopasował | popraw wzorzec albo dodaj `--no-error-on-unmatched-pattern` |
| `SyntaxError: Unexpected token` (kod `2`) | plik ma błąd składni — prettier nie sparsuje | to nie problem formatowania; napraw składnię (`oxlint`/`tsc`), potem formatuj |
| Prettier formatuje inaczej, niż się spodziewasz | w repo jest `.editorconfig` (czytany domyślnie) albo `.prettierrc` w górę drzewa | `--find-config-path`, przejrzyj `.editorconfig`; `--no-editorconfig`/`--no-config` do izolacji (Przepisy 13, 19) |
| Ogromny, nieczytelny diff po pierwszym `--write` | pierwsze formatowanie starego kodu przeformatowuje cały plik | osobny commit „formatowanie”, oddzielny od zmiany merytorycznej (Przepis 3) |
| Plik `.astro`/`.svelte`/Tailwind nie formatuje się jak w dokumentacji | **brak wtyczek** na tym serwerze | te formaty nie są obsługiwane; użyj narzędzia natywnego ekosystemu |
| ESLint i prettier wzajemnie cofają zmiany | nakładające się reguły stylistyczne | `eslint-config-prettier` jako ostatni wpis configu ESLint |

## 9. Checklista

- [ ] `prettier --version` = 3.9.6 i `proba` z rejestru (`… \| prettier --stdin-filepath a.ts`) → kod `0`.
- [ ] Na nieznanym projekcie najpierw podgląd (`prettier plik`), potem `--write` — nigdy odwrotnie.
- [ ] `--write` i zmiana merytoryczna w **osobnych** commitach; po `--write` zawsze `git diff --stat`.
- [ ] W bramce/CI używaj `--check` (kod `0/1`), nigdy `--write` „w tle”.
- [ ] `.prettierignore`: `dist/`, `build/`, `*.min.js`, lockfile — od razu przy zakładaniu projektu.
- [ ] Sprawdź `.editorconfig` i config w górę drzewa (`--find-config-path`), zanim zdziwisz się wynikiem.
- [ ] Potok z `xargs`: testuj kod `-ne 0`, nie `-eq 1` (pułapka `123`).
- [ ] `--cache` tylko z `--cache-location "$TMPDIR/…"`, nigdy w katalogu projektu.
- [ ] Prettier PRZED `bramka`/`oxlint`/`tsc`; do jakości CSS dołóż `stylelint`.
- [ ] Próby w `$TMPDIR/skille-proby/prettier`, nie w projekcie ani w `~`.

## 10. Ścieżka nauki

1. **Podstawy (10 min).** Przepisy 1–5: samotest, podgląd kontra `--write`, `--check` i kody wyjścia
   `0/1/2`, `--list-different`. To rdzeń pracy w bramce.
2. **Języki (15 min).** Przepisy 6–10: TS, CSS, JSON/YAML, Markdown, HTML — parser po rozszerzeniu,
   różnice per język (proza w MD, blok/inline w HTML, wrażliwość wcięć w YAML).
3. **Styl i konfiguracja.** Przepisy 11–13: flagi stylu, `--trailing-comma`, `.prettierrc.json`,
   `--find-config-path`, `--no-config`. Pogłębienie: `references/opcje-per-jezyk.md` w katalogu skilla.
4. **Ignorowanie i diagnostyka.** Przepisy 14–16: `.prettierignore`, pułapka „przechodzi za łatwo”,
   `--file-info`, stdin, domyślne `.gitignore`, `-u`, `--no-error-on-unmatched-pattern`.
5. **Skala i integracja.** Przepisy 17–19 i sekcja 6: tylko zmienione pliki (pułapka `xargs` 123),
   `--cache` w `$TMPDIR`, `.editorconfig`, kolejność `prettier → bramka/oxlint/tsc/stylelint`.

## 11. Licencja

Prettier — licencja MIT (Copyright © James Long and contributors; tekst w
`/danaco-nexus/danaco-programs/kod/node/lib/node_modules/prettier/LICENSE`). Wolny do użytku komercyjnego,
modyfikacji i redystrybucji, bez opłat licencyjnych i bez ograniczeń dla projektów klienckich.
