---
name: node
description: "Uruchamianie kodu JavaScript/TypeScript i zarządzanie pakietami Node.js (node, npm, npx) na serwerze Danaco Nexus. Użyj tego skilla, gdy trzeba: uruchomić skrypt `.js`/`.mjs`/`.cjs` albo lekki serwer HTTP w Node, zainstalować lub zaktualizować zależności projektu JS/TS (`npm install`, `npm ci`), wykonać skrypt z `package.json` (`npm run <nazwa>`), jednorazowo uruchomić narzędzie z rejestru npm bez trwałej instalacji (`npx <pakiet>`), zdiagnozować błąd `npm ERR!`, konflikt wersji Node, brakujący `node_modules` albo rozjazd `package-lock.json`, albo gdy trzeba sprawdzić, którym środowiskiem menedżera pakietów (npm vs pnpm) posługuje się dany projekt. To jest RUNTIME i menedżer pakietów bazowy dla wszystkich pozostałych narzędzi ekosystemu JS na serwerze (eslint, tsc, vite, playwright, prettier, stylelint, svgo, knip, jscpd, lighthouse, pa11y, remotion, gltf-transform, depcruise) — sięgaj po ten skill też wtedy, gdy pytanie dotyczy „którą wersję Node mamy\", „jak zainstalować zależności projektu\" albo „jak odpalić serwer deweloperski/produkcyjny w Node\"."
---

# Node.js (node, npm, npx) na serwerze Danaco Nexus

## 1. Do czego to służy i kiedy sięgać

**Node.js** to silnik JavaScript (V8) z biblioteką standardową do uruchamiania kodu poza
przeglądarką: skrypty, serwery HTTP/WebSocket, narzędzia CLI, procesy budowania. W tej samej
dystrybucji są **npm** (instalacja pakietów, `package.json`/`package-lock.json`, skrypty) i **npx**
(jednorazowe uruchomienie binarki pakietu).

Node jest fundamentem całego ekosystemu JS na serwerze: eslint, tsc, vite, vitest, jest, playwright,
prettier, stylelint, svgo, knip, jscpd, lighthouse, pa11y, depcruise i inne to pakiety w
`/danaco-nexus/danaco-programs/kod/node/lib/node_modules`, uruchamiane tym samym interpreterem.

**Co odróżnia dobrą pracę z Node od przeciętnej:**
- instalacja jest **odtwarzalna** (lockfile w repozytorium, `npm ci` w automatyzacji, jeden menedżer
  pakietów na projekt);
- skrypt zachowuje się tak samo u klienta (zgodność `engines`, ESM/CJS ustalone świadomie, brak
  zależności od globalnie zainstalowanych pakietów);
- błędy kończą proces niezerowym kodem wyjścia (nie tylko `console.error`), a procesy w tle są
  zatrzymywane;
- wydajność i pamięć diagnozuje się pomiarem (`--cpu-prof`, `--heap-prof`), nie zgadywaniem.

**Kiedy NIE używać:**
- Projekt ma `pnpm-lock.yaml` → skill `pnpm` (dwa menedżery w jednym projekcie dają dwa różne drzewa
  zależności). Ma `yarn.lock` → yarn przez `corepack` (`/usr/bin/corepack`, pakiet systemowy).
- Wymagana inna główna wersja Node (np. Ghost wymaga 24) → skill `node24-i-ghost` (`node24`, `npm24`).
- Budowa SPA → skill `vite`; testy z mockami i snapshotami → skille `vitest`/`jest`; samo sprawdzenie
  typów → skill `tsc`.
- Statyczna strona bez logiki serwera → gotowy serwer statyczny zamiast własnego serwera Node.

## 2. Wersja i uruchamianie na serwerze Nexusa

| Polecenie | Ścieżka | Wersja (sprawdzone 01.10.2026) |
|---|---|---|
| `node` | `/danaco-nexus/danaco-programs/bin/node` → `/danaco-nexus/danaco-programs/kod/node/bin/node` | v26.8.2 |
| `npm` | `/danaco-nexus/danaco-programs/bin/npm` | 11.19.1 |
| `npx` | `/danaco-nexus/danaco-programs/bin/npx` | 11.19.1 |

Konfiguracja npm na serwerze (sprawdzone 01.10.2026): `npm config get cache` → `/danaco-nexus/danaco-cache/npm`
(wspólny cache, zmienne `NPM_CONFIG_CACHE`/`npm_config_cache`), `prefix` →
`/danaco-nexus/danaco-programs/kod/node` (katalog programów — **nie** instaluj tam `-g`), rejestr
`https://registry.npmjs.org/` z bezpośrednim dostępem (bez pośrednika), `ignore-scripts=false`.
Ustawiona jest też `NODE_COMPILE_CACHE` (pamięć skompilowanego kodu V8 między uruchomieniami).

Skąd npm czyta, dokąd pisze (stan 02.10.2026): na kontach `admin` i `agent` wspólny `/danaco-nexus/danaco-cache/npm`
(zapis grupy `programy-zapis`) — sprawdzone `npm install left-pad`, kod 0 na obu kontach. Nakładki `npm`,
`npx` (i `storybook`, `shadcn`, `evidence-nowy`, `starlight-nowy`) wczytują `bin/.zapis-konta.sh`: gdy
cache nie przyjmuje zapisu (piaskownica Nexusa — `/danaco-nexus/danaco-cache` tylko do odczytu, wcześniej `npm error
code EROFS`), ustawiają `npm_config_cache=$DANACO_KONTO/npm`, czyli katalog zadania. Sprawdzone
w symulacji piaskownicy (`bwrap`, `/danaco-nexus/danaco-cache` tylko do odczytu): `npm install` kod 0. W takim
przypadku `npm config get cache` pokazuje ścieżkę prywatną, a pakiety pobierane są od nowa.

Zasady pracy:
- Projekt i `node_modules` trzymaj w katalogu zadania albo w `$TMPDIR` (nie w `~`, nie w
  `/danaco-nexus/danaco-programs`). Serwer HTTP w próbach: port `0` (system wybiera wolny) albo port z puli
  przydzielonej zadaniu, nasłuch `127.0.0.1`, zatrzymanie po teście.
- Bez `npm install -g`: narzędzie jednorazowo → `npx --yes pakiet`, wielokrotnie w projekcie →
  `npm install -D pakiet` i `npm run`.
- Kod wyjścia zawsze sprawdzaj wprost; w potoku `polecenie | tail` kod pochodzi od `tail` — użyj
  `${PIPESTATUS[0]}` albo zapisz wynik do pliku.

## 3. Wiedza, która decyduje o jakości

### 3.1 ESM czy CommonJS
- `.mjs` = zawsze ESM, `.cjs` = zawsze CommonJS, `.js` = według pola `"type"` najbliższego
  `package.json` (`"module"` → ESM; brak albo `"commonjs"` → CJS). `npm init -y` tworzy
  `"type": "commonjs"`.
- Nowy kod pisz jako ESM (`"type": "module"`): `import`, `top-level await`, `import.meta.dirname`.
- Objaw pomyłki: `Cannot use import statement outside a module` (ESM w trybie CJS) albo
  `require is not defined in ES module scope` (odwrotnie).

### 3.2 TypeScript bez kompilacji
Node 26 uruchamia `.ts` wprost (usuwanie typów, „strip-only"). Sprawdzone 01.10.2026: plik z
interfejsem i adnotacjami działa (`node typy.ts`, 28 ms). Składnia wymagająca **transformacji**
kończy się błędem `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX` — dotyczy `enum`, `namespace` z kodem,
właściwości parametrów konstruktora (`constructor(private x: number)`). Flaga
`--experimental-transform-types` w Node 26 **już nie istnieje** (`bad option`). Wniosek: w kodzie
uruchamianym wprost zamiast `enum` użyj obiektu `as const`; typy sprawdzaj osobno `tsc --noEmit`
(Node ich nie sprawdza — błędny typ nie zatrzyma uruchomienia).

### 3.3 Wersje zależności i lockfile
- `^1.4.2` dopuszcza 1.x.y ≥ 1.4.2; `~1.4.2` tylko 1.4.y; dokładna wersja `1.4.2` — tylko ona.
  Dla `0.x` daszek jest węższy: `^0.4.2` = `>=0.4.2 <0.5.0`.
- `package-lock.json` zapisuje dokładne wersje i sumy kontrolne całego drzewa. Zawsze w repozytorium.
- `npm install` może zmienić lockfile; `npm ci` nigdy — instaluje dokładnie z lockfile'a, kasując
  `node_modules`, a przy rozjeździe z `package.json` **kończy się błędem** (pożądane w CI).
- `npm outdated` zwraca kod **1**, gdy są nowsze wersje (sprawdzone) — w skrypcie traktuj to jako
  informację, nie awarię.

### 3.4 Bezpieczeństwo łańcucha dostaw
- Pakiety mogą mieć skrypty `preinstall`/`install`/`postinstall` wykonywane przy instalacji.
  Dla nieznanego projektu: `npm ci --ignore-scripts`, potem `npm rebuild <pakiet>` tylko dla
  zaufanych pakietów, które tego wymagają. Sprawdzone 01.10.2026: esbuild 0.25 działa po
  `--ignore-scripts` (binarka przychodzi jako zależność opcjonalna `@esbuild/linux-x64`).
- Lista pakietów ze skryptami instalacyjnymi: `npm query ':attr(scripts, [postinstall])'`.
- `npm audit --omit=dev` (podatności w zależnościach produkcyjnych), `npm audit signatures`
  (podpisy i atestacje rejestru). Głębszy skan: skille `osv-scanner`, `trivy`.
- Sekretów nie trzymaj w `package.json` ani w `.npmrc` repozytorium; `.env` ładuj `--env-file`.

## 4. Przegląd poleceń istotnych w praktyce

### node

| Polecenie | Co robi |
|---|---|
| `node plik.mjs` / `node plik.ts` | uruchamia skrypt (TS w trybie strip-only, 3.2) |
| `node -e "kod"` / `node -p "wyrażenie"` | kod inline / wypisanie wartości wyrażenia |
| `node --check plik.js` | sama kontrola składni |
| `node --run nazwa` | uruchamia skrypt z `package.json` bez npm — szybciej, ale **bez** hooków `pre`/`post` |
| `node --watch plik.js` | restart przy zmianie pliku (zamiennik nodemon) |
| `node --test` | wbudowany runner testów (`*.test.js`, `test/**`) |
| `--experimental-test-coverage`, `--test-coverage-lines=N` | pokrycie i próg (niespełniony próg → kod 1) |
| `--env-file=plik` / `--env-file-if-exists=plik` | zmienne z pliku `.env`; brak pliku → kod 9 / tylko ostrzeżenie |
| `--cpu-prof --cpu-prof-dir=d` | profil CPU `.cpuprofile` (DevTools, speedscope, 0x) |
| `--heap-prof`, `--heapsnapshot-near-heap-limit=1` | profil/zrzut sterty przy problemach z pamięcią |
| `--max-old-space-size=MB` | limit sterty V8 |
| `--permission --allow-fs-read=… --allow-fs-write=…` | model uprawnień: zablokuj zapis/sieć/procesy potomne dla niezaufanego skryptu |

### npm

| Polecenie | Co robi |
|---|---|
| `npm init -y`, `npm pkg set/get pole=wartość` | `package.json` bez edycji ręcznej |
| `npm install [-D] pakiet@zakres` | dodanie zależności (prod / dev) |
| `npm ci [--omit=dev] [--ignore-scripts]` | odtwarzalna instalacja z lockfile'a |
| `npm run` / `npm run nazwa` / `npm test` | lista skryptów / uruchomienie (z hookami `pre`/`post`) |
| `npm ls --depth=0`, `npm explain pakiet` | co jest zainstalowane i **dlaczego** (kto wymaga) |
| `npm outdated`, `npm view pakiet versions` | nowsze wersje |
| `npm audit`, `npm audit signatures` | podatności, podpisy |
| `npm query 'selektor'` | zapytania CSS-podobne o drzewo zależności |
| `npm pack --dry-run` | lista plików, które trafiłyby do publikowanej paczki |
| `npm cache verify` / `npm cache clean --force` | naprawa uszkodzonego cache (`EINTEGRITY`) |

### npx
`npx --yes pakiet` (bez pytania), `npx --no-install pakiet` (tylko lokalne `node_modules/.bin`,
zabezpieczenie przed pobraniem z sieci), `npx -p pakiet polecenie` (binarka o innej nazwie niż pakiet).

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026 w `$TMPDIR`)

**Przepis 1 — rozpoznanie projektu przed jakąkolwiek zmianą.**
```bash
node --version; npm --version
ls package.json package-lock.json pnpm-lock.yaml yarn.lock 2>/dev/null
npm pkg get type engines packageManager scripts
```
Decyzje: lockfile pnpm → skill `pnpm`; `engines.node` wymaga innej głównej wersji niż 26 → odnotuj
ryzyko albo użyj `node24`; `packageManager: "yarn@…"` → `corepack yarn`.

**Przepis 2 — nowy projekt ESM z testami i progiem pokrycia.**
```bash
npm init -y && npm pkg set type=module scripts.test="node --test"
# src/vat.js: brutto(netto, stawka), stawkaDla(kategoria); test/vat.test.js: node:test + assert/strict
node --test --experimental-test-coverage --test-coverage-lines=90
```
Wynik: `pass 2`, tabela pokrycia `vat.js | 71.43 | 100.00 | 50.00 | 6-7` (kolumna „uncovered lines"
wskazuje nieprzetestowaną funkcję `stawkaDla`), komunikat `71.43% line coverage does not meet
threshold of 90%` i **kod 1**. Próg w CI = test, który nie przepuści kodu bez testów.

**Przepis 3 — odtwarzalna instalacja i wykrycie rozjazdu lockfile'a.**
```bash
npm install zod@3            # 0,39 s, lockfile powstaje
npm pkg set dependencies.zod="^4.0.0"
npm ci                       # błąd EUSAGE, kod 1
```
Wynik: `npm ci can only install packages when your package.json and package-lock.json … are in
sync` oraz `Invalid: lock file's zod@3.25.76 does not satisfy zod@4.6.5`. Naprawa: świadome
`npm install` (aktualizacja lockfile'a) i przegląd `git diff package-lock.json` — nie kasuj lockfile'a.

**Przepis 4 — konflikt `ERESOLVE` (peer dependencies) i jego naprawa.**
```bash
npm install react@18 react-dom@19
```
Wynik: `ERESOLVE unable to resolve dependency tree`, `Found: react@18.3.1`, `Could not resolve
dependency: peer react@"^19.3.0" from react-dom@19.3.0`, kod 1. Czytaj komunikat od „Found" (co
jest) do „peer … from" (kto czego wymaga). Naprawa: wyrównaj wersje (`react@19 react-dom@19` albo
oba 18). `--legacy-peer-deps` instaluje mimo konfliktu — ostateczność, bo przenosi błąd do runtime.

**Przepis 5 — dlaczego ta zależność jest w projekcie.**
```bash
npm explain zod        # zod@3.25.76 ← zod@"^3.0.0" from the root project
npm outdated           # Current 3.25.76, Wanted 3.25.76, Latest 4.6.5; kod 1
```
`Wanted` ≠ `Current` → wystarczy `npm update`; `Latest` > `Wanted` → zmiana zakresu = zmiana główna,
czytaj informacje o zmianach przed podniesieniem.

**Przepis 6 — instalacja nieznanego projektu bez wykonywania cudzych skryptów.**
```bash
npm query ':attr(scripts, [postinstall])'     # lista pakietów z postinstall
npm ci --ignore-scripts
npm rebuild esbuild                            # tylko zaufane, które tego wymagają
npx --no-install esbuild --version             # 0.25.12
```

**Przepis 7 — zmienne środowiskowe z pliku zamiast `dotenv`.**
```bash
printf 'API_URL=http://127.0.0.1:12001\nTRYB=test\n' > .env.test
node --env-file=.env.test -e 'console.log(process.env.TRYB, process.env.API_URL)'
```
Wynik: `test http://127.0.0.1:12001`. Brak pliku: `--env-file` → `not found`, kod **9**;
`--env-file-if-exists` → ostrzeżenie i kod 0. `.env*` dopisz do `.gitignore`.

**Przepis 8 — szybkie skrypty: `node --run` kontra `npm run`.**
```bash
time npm run build      # 0,071 s, wykonuje też prebuild
time node --run build   # 0,019 s, prebuild POMINIĘTY
```
W pętlach (watch, wiele wywołań) `node --run` jest ~3,5× szybszy, ale jeśli projekt polega na
hookach `pre*`/`post*`, używaj `npm run`.

**Przepis 9 — gdzie program traci czas (profil CPU).**
```bash
node --cpu-prof --cpu-prof-dir=prof wolny.mjs
```
Wynik: plik `prof/CPU.<data>.<pid>.0.001.cpuprofile`. Zsumowany czas własny funkcji (krótki skrypt
Node czytający `nodes`/`samples`/`timeDeltas`): `(garbage collector)` 28,6%, `fib` 20,9%,
`zlaczTekst` 11,0%. Wysoki udział GC = za dużo krótkotrwałych obiektów (tu: sklejanie napisów w
pętli; `Array.join` lub bufor). Wykres płomieniowy: skill `profilery-wydajnosci` (0x) albo
speedscope; pomiar przed/po poprawką: skill `hyperfine`.

**Przepis 10 — niezaufany skrypt w modelu uprawnień.**
```bash
node --permission --allow-fs-read="$PWD" -e 'require("fs").writeFileSync("x.txt","a")'
node --permission --allow-fs-read="$PWD" -e 'console.log(process.permission.has("fs.write"))'
```
Wynik: `ERR_ACCESS_DENIED … Use --allow-fs-write to manage permissions`; drugi: `false`. Pod
`--permission` zablokowane są też procesy potomne, wątki robocze i dodatki natywne, dopóki nie
dodasz odpowiedniego `--allow-*`.

**Przepis 11 — brak pamięci: rozpoznanie.**
```bash
node --max-old-space-size=64 -e 'const a=[]; while(true) a.push(new Array(1e5).fill(1))'
```
Wynik: `FATAL ERROR: Ineffective mark-compacts near heap limit … JavaScript heap out of memory`.
Najpierw sprawdź, czy dane można przetwarzać strumieniowo (`fs.createReadStream`, `readline`,
`stream/promises.pipeline`) — podniesienie limitu to dopiero drugi krok.

**Przepis 12 — co trafi do publikowanej paczki.**
```bash
npm pkg set name=@danaco/vat-demo version=0.1.0 files[0]=src
npm pack --dry-run
```
Wynik: `total files: 2` (`package.json`, `src/vat.js`), `package size: 481 B` — `.env.test`, testy i
`node_modules` poza paczką dzięki białej liście `files`. Bez `files` przejrzyj listę, zanim
cokolwiek opublikujesz.

**Przepis 13 — lekki serwer HTTP do testu integracji.**
```js
import http from "node:http";
const srv = http.createServer((req, res) => res.end("ok " + req.url));
srv.listen(0, "127.0.0.1", async () => {
  const { port } = srv.address();
  console.log(await (await fetch(`http://127.0.0.1:${port}/test`)).text());
  srv.close();
});
```
Port `0` eliminuje `EADDRINUSE`; `srv.close()` kończy proces. Serwer w tle w powłoce: zapamiętaj
`$!`, `kill` po teście, sprawdź `ss -ltnp | /usr/bin/grep :PORT`.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `npm error code ENOENT … package.json` | złe `pwd` | przejdź do katalogu projektu |
| `ERESOLVE unable to resolve dependency tree` | niezgodne peer dependencies | przepis 4 |
| `npm ci` → `EUSAGE … not in sync` | lockfile nieaktualny | `npm install`, przegląd diffu, commit |
| `Cannot use import statement outside a module` | ESM w trybie CJS | `"type": "module"` albo `.mjs` |
| `ERR_REQUIRE_ASYNC_MODULE` / `require is not defined` | `require()` modułu ESM z `await` na najwyższym poziomie (zwykły ESM `require` w Node 26 ładuje — sprawdzone) / `require` w pliku ESM | `await import()` albo przejście całości na ESM |
| `ERR_PACKAGE_PATH_NOT_EXPORTED` | import podścieżki spoza `exports` pakietu | importuj ścieżkę publiczną |
| `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX` | `enum`/`namespace` w `.ts` uruchamianym wprost | obiekt `as const` albo kompilacja `tsc` |
| `EADDRINUSE` | zajęty port | port `0` albo wolny z puli zadania |
| `EINTEGRITY` | uszkodzony cache / zmieniona paczka | `npm cache verify`, ponowna instalacja |
| `JavaScript heap out of memory` | dane w całości w pamięci | strumienie; dopiero potem `--max-old-space-size` |
| `EACCES` przy `npm i -g` | prefix w katalogu programów | nie instaluj globalnie: `npx` albo `-D` |
| proces nie kończy się | otwarty serwer, timer, połączenie | `close()`, `clearInterval`, `--test-force-exit` w testach |

## 7. Weryfikacja wyniku i łączenie z innymi programami

**Bramki, które warto mieć w każdym projekcie Node:**
1. `npm ci` (kod 0) — instalacja zgodna z lockfile'em.
2. `tsc --noEmit` (skill `tsc`) — typy, jeśli projekt jest w TS.
3. `eslint .` lub `biome check` (skille `eslint`, `biome`) — błędy logiczne i styl.
4. `prettier --check .` (skill `prettier`).
5. `node --test --experimental-test-coverage --test-coverage-lines=80` albo `vitest run --coverage`.
6. `npm audit --omit=dev` + `osv-scanner` (podatności), `knip` (martwe zależności i eksporty),
   `depcruise` (zależności cykliczne).
7. Dla aplikacji webowej: `vite build`, potem `playwright test`, `lighthouse`/`pa11y`.

**Sprawdzenie, że wynik naprawdę działa:** kod wyjścia każdego kroku osobno; dla serwera
`curl -sf http://127.0.0.1:PORT/ > /dev/null && echo OK`; po zadaniu brak osieroconych procesów
(`ps -o pid,args -u "$(id -un)" | /usr/bin/grep '[n]ode '`).

## 8. Licencja

Node.js — MIT (OpenJS Foundation); npm (klient) — Artistic License 2.0. Każdy pakiet z rejestru ma
własną licencję: `npm view pakiet license` dla jednego, zestawienie dla projektu: `pnpm licenses list`
(skill `pnpm`) albo skill `zgodnosc-licencyjna-kodu`.

## 9. Materiały uzupełniające

`references/npm-scripts-i-package-json.md` — pola `package.json` (`type`, `exports`, `engines`,
`scripts`), wzorce skryptów (łączenie, hooki `pre`/`post`), różnice npm/pnpm/Corepack.
