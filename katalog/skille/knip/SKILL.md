---
name: knip
description: "knip 6.37.0 na serwerze Danaco: martwy kod w projektach JS/TS na podstawie całego grafu importów, czyli nieużywane pliki, eksporty, typy i elementy enumów, nieużywane i brakujące zależności package.json, binarki ze skryptów, nierozwiązane importy i cykle (--cycles). Obsługuje monorepo (--workspace), raporty JSON, SARIF, Markdown i GitHub Actions oraz naprawę --fix (z przeglądem diffu). Zawiera pułapki: binarki bez node_modules, wykonywanie plików konfiguracyjnych, cache w node_modules. Sięgaj, gdy pada: martwy kod, nieużywane zależności, nieużywane eksporty, knip, sprzątanie repo JS/TS."
---

# knip 6.37.0 — martwy kod i zależności w projektach JS/TS

knip analizuje cały projekt JavaScript/TypeScript jako graf importów. Zaczyna od punktów wejścia
(`main`, skrypty z `package.json`, pliki konfiguracyjne frameworków i testów) i zgłasza to, do czego nic
nie prowadzi:

- nieużywane pliki;
- nieużywane eksporty, typy i elementy enumów;
- nieużywane i brakujące zależności `package.json`;
- binarki wywoływane w skryptach, ale nieobecne w zależnościach;
- nierozwiązane importy;
- z `--cycles` także cykle między modułami.

Część problemów potrafi naprawić sam (`--fix`).

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (host `danaco-nexus`) na projekcie
testowym `sklep-demo` w `$TMPDIR/rozb/knip` i na szablonie Payload CMS
(`/danaco-nexus/danaco-programs/aplikacje/payload/program`).

## Do czego służy i kiedy sięgać

- porządki przed refaktoryzacją, przekazaniem projektu klientowi albo wydaniem;
- zależności do usunięcia z `package.json` i te, których brakuje (użyte w kodzie, ale niezadeklarowane);
- pliki-sieroty po zmianach i eksporty, których nikt nie importuje;
- cykle importów (`--cycles`), które psują inicjalizację modułów;
- monorepo z `workspaces`: raport dla każdego pakietu;
- raporty do CI: JSON, SARIF, Code Climate, adnotacje GitHub Actions, Markdown.

### Czym różni się od podobnych narzędzi na serwerze

| Narzędzie | Co widzi | Różnica wobec knip |
|---|---|---|
| `eslint` (`no-unused-vars`) | nieużywane zmienne w jednym pliku | nie widzi grafu między plikami; knip nie widzi zmiennych lokalnych, więc narzędzia się uzupełniają |
| `tsc --noEmit` (`noUnusedLocals`) | typy i lokalne nieużyte symbole | nie wie, czy eksport jest importowany gdzie indziej |
| `depcruise` (skill, jeśli projekt go używa) | reguły architektury: kto może importować co | knip odpowiada, czy coś jest używane, a nie czy powinno być |
| `jscpd` | duplikaty kodu | inny problem: kod użyty, ale skopiowany |
| `npm ls`, `npm prune` | zainstalowane pakiety | knip analizuje deklaracje i importy, nie `node_modules` |
| `deadcode` (Go), `vulture` (Python) | martwy kod w innych językach | knip tylko dla JS/TS |
| `bramka` | dla JS/TS: oxlint albo biome, tsc, vitest | **knip nie jest w bramce**; uruchamiaj go okresowo, bo martwy kod rzadko powstaje w jednym commicie |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/kod/node/bin/knip` → `../lib/node_modules/knip/bin/knip.js` (Node v26.8.2) |
| Wariant Bun | `/danaco-nexus/danaco-programs/kod/node/bin/knip-bun` → `knip-bun.js` (Bun 1.4.2), ten sam program |
| Wersja | `knip --version` → `6.37.0` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`: `knip` (wywołanie `knip --production --reporter compact`) i `knip-bun`, status „dziala”, zweryfikowano 2026-09-29 |
| Dodatkowy materiał | `/danaco-nexus/danaco-programs/katalog/skille/knip/references/konfiguracja-i-pluginy.md`: wtyczki frameworków, monorepo, wyciszanie fałszywych alarmów, raport dla wielu projektów |

Polecenie jest w PATH po `. /danaco-nexus/danaco-programs/katalog/sciezki.sh` (katalog `/danaco-nexus/danaco-programs/kod/node/bin`).

## Pliki tymczasowe, pamięć podręczna i bezpieczeństwo

- Bez `--cache` i `--fix` knip **niczego nie zapisuje**, więc można go uruchomić nawet w katalogu tylko
  do odczytu (próba na szablonie Payload należącym do roota).
- **`--cache` zapisuje do `node_modules/.cache/knip` w projekcie** i tworzy `node_modules`, nawet gdy go
  nie było. Powstały pliki `gitignore-6.37.0.cache`, `glob-6.37.0.cache` i `plugins--6.37.0`. Własne
  miejsce ustawisz przez `--cache-location /danaco-nexus/danaco-cache/konta/$USER/knip-cache/<projekt>` (sprawdzone).
- `--fix` i `--allow-remove-files` zmieniają pliki projektu (przepis 7). Zawsze pracuj na czystym
  stanie gita.
- **knip wykonuje pliki konfiguracyjne projektu** (`vitest.config.ts`, `playwright.config.ts` i inne),
  żeby odczytać ich ustawienia. Próba: `vitest.config.ts` z `writeFileSync` zapisał plik poza projektem.
  Obcych repozytoriów nie analizuj bez piaskownicy (przepis 13).
- Raporty (`--reporter json` i inne) zapisuj w katalogu projektu albo w `$TMPDIR`, nie w `~`.

## Przegląd opcji

| Grupa | Opcje |
|---|---|
| Konfiguracja | `-c, --config PLIK` (domyślnie `[.]knip.json[c]`, `knip.(js\|ts)`, `knip.config.(js\|ts)`, pole `knip` w `package.json`); `-t, --tsConfig`; `--use-tsconfig-files` |
| Tryb | `-p, --production` (bez testów i devDependencies); `-s, --strict` (tylko zależności bieżącego workspace'u); `--include-entry-exports`; `--no-gitignore`; `-w, --watch`; `--cache`, `--cache-location` |
| Zakres | `-W, --workspace FILTR` (nazwa, katalog, glob, `!` wyklucza); `-D, --directory`; `--include`/`--exclude TYP`; skróty `--dependencies`, `--exports`, `--files`, `--cycles`; `--tags` |
| Naprawa | `-f, --fix`; `--fix-type` (dependencies, exports, types, files, catalog); `--allow-remove-files`; `-F, --format` (lokalny formater po naprawie) |
| Wyjście | `--reporter` (symbols domyślnie, compact, json, markdown, codeclimate, sarif, github-actions, codeowners, cycles, disclosure albo ścieżka własnego modułu); `--reporter-options`, `--preprocessor`; `--max-issues N`, `--max-show-issues N`, `--no-exit-code`; `--no-config-hints`, `--treat-config-hints-as-errors` |
| Diagnostyka | `-u, --duration`, `--performance`, `--memory`, `-d, --debug`, `--trace`, `--trace-export NAZWA`, `--trace-file PLIK`, `--trace-dependency NAZWA` |

Typy zgłoszeń: `files`, `dependencies`, `unlisted`, `unresolved`, `exports`, `nsExports`, `types`, `nsTypes`,
`enumMembers`, `namespaceMembers`, `duplicates`, `catalog`, `catalogReferences`, `cycles`, a w raportach
także `binaries`, `devDependencies`, `optionalPeerDependencies`.

### Kody wyjścia (sprawdzone)

| Kod | Kiedy |
|---|---|
| 0 | brak zgłoszeń, a także przy samych cyklach (`--cycles` wypisał cykl i zakończył się kodem 0), `--no-exit-code` albo liczba zgłoszeń ≤ `--max-issues` |
| 1 | są zgłoszenia ponad `--max-issues` (domyślnie 0), a także nieznana opcja (`Unknown option '--nie-ma'` i pomoc) |
| 2 | błąd wykonania: nie udało się wczytać reportera (`ERROR: Error loading nieznany`) albo konfiguracji wtyczki (`Error loading playwright.config.ts (Cannot find module 'dotenv/config')`) |

## Przepisy krok po kroku

Projekt testowy `sklep-demo` (TypeScript, `"type": "module"`) zawiera:

- zależności `zod` i `is-odd` oraz devDependencies `typescript`, `vitest` i `left-pad`;
- skrypty `build: tsc`, `test: vitest run`, `lint: eslint .`, `cli: tsx src/cli.ts`;
- `src/index.ts` z importem niezadeklarowanego `dayjs` i nieistniejącego `./brak.js`;
- `src/lib/cena.ts` z enumem, typem, eksportami i aliasem;
- cykl `a.ts` ↔ `b.ts`, sierotę `src/martwy.ts` i test `src/index.test.ts`.

`node_modules` nie istnieje.

### 1. Pełna analiza bez konfiguracji

```bash
knip
```

```text
Unused files (1)                src/martwy.ts
Unused devDependencies (1)      left-pad  package.json:18:6
Unlisted dependencies (1)       dayjs  src/index.ts:2:19
Unlisted binaries (4)           tsc, vitest, eslint, tsx  package.json
Unresolved imports (1)          ./brak.js  src/index.ts:5:8
Unused exports (2)              netto (function) src/lib/cena.ts:4:17; cenaBrutto src/lib/cena.ts:7:20
Unused exported types (1)       Waluta  src/lib/cena.ts:2:13
Unused exported enum members (2) Obnizona, Zerowa (Stawka)
```

Czas 0,17 s, kod 1. Co wykrył sam:

- plik testowy jako punkt wejścia (wtyczka vitest, bo `vitest` jest w devDependencies);
- `src/cli.ts` ze skryptu `tsx src/cli.ts`, dlatego `is-odd` nie jest zgłoszone;
- eksport oznaczony JSDoc `/** @public */` (`zaokraglij`), który został pominięty.

Cykl `a.ts` ↔ `b.ts` bez `--cycles` nie jest zgłaszany.

### 2. Binarki bez `node_modules` to fałszywe alarmy

```bash
mkdir -p node_modules/typescript node_modules/vitest
printf '{"name":"typescript","bin":{"tsc":"./bin/tsc"}}\n' > node_modules/typescript/package.json
printf '{"name":"vitest","bin":{"vitest":"./vitest.mjs"}}\n' > node_modules/vitest/package.json
knip --include binaries,dependencies,unlisted
```

Bez zainstalowanych pakietów knip nie wie, że `tsc` pochodzi z `typescript`, a `vitest` z `vitest`, więc
zgłasza je jako „Unlisted binaries”. Gdy w `node_modules` pojawiły się `package.json` z polem `bin`,
zostały tylko `eslint` i `tsx`, których naprawdę brak w zależnościach. **Pełny i wiarygodny raport wymaga
`npm ci`.** Pliki, eksporty i nieużywane zależności działają też bez instalacji.

### 3. Cykle importów

```bash
knip --cycles
```

Wynik: `Circular dependencies (1)`, `src/lib/a.ts → src/lib/b.ts`, kod **0**. Cykle nie zmieniają kodu
wyjścia. `--reporter cycles` rysuje ścieżkę:

```text
src/lib/a.ts:1:10
└── import ./b.js → src/lib/b.ts:1:10
    └── import ./a.js → src/lib/a.ts:1:10 ↩
```

W bramce policz cykle z JSON i zakończ skrypt błędem, gdy wynik jest większy od zera:
`knip --cycles --reporter json | jq '[.issues[] | select((.cycles // []) | length > 0)] | length'`.

### 4. Tylko kod produkcyjny

```bash
knip --production
knip --production --strict --reporter compact
```

`--production` pominął `left-pad` (devDependency) i binarki ze skryptów deweloperskich, a zostawił pliki,
eksporty, `dayjs` i `./brak.js`. `--strict` dodatkowo liczy tylko bezpośrednie zależności workspace'u.
Format `compact` grupuje według pliku, np. `src/lib/cena.ts: netto, cenaBrutto`.

### 5. Raporty do CI

```bash
knip --reporter json > raport.json
jq -c '[.issues[] | {file, exports: [.exports[]?.name], types: [.types[]?.name]}] | map(select((.exports|length)>0 or (.types|length)>0))' raport.json
knip --reporter markdown > knip.md
knip --reporter github-actions
knip --reporter sarif > knip.sarif
knip --reporter codeclimate > knip-cc.json
```

Wyniki:

- JSON ma klucz `issues`, czyli listę plików z polami `files`, `dependencies`, `devDependencies`,
  `unlisted`, `binaries`, `unresolved`, `exports`, `types`, `enumMembers`, `duplicates` i innymi. Zapytanie
  `jq` zwróciło `[{"file":"src/lib/cena.ts","exports":["netto","cenaBrutto"],"types":["Waluta"]}]`.
- Markdown to tabele `| Name | Location | Severity |`.
- github-actions wypisuje linie
  `::error file=src/martwy.ts,line=1,…,title=✂️ Knip / Unused files::src/martwy.ts`.
- SARIF zawierał 13 wyników.
- Code Climate: `{"check_name":"Unused files","severity":"major",…}`.

### 6. Konfiguracja projektu i podpowiedzi

```json
{
  "$schema": "https://unpkg.com/knip@6/schema.json",
  "entry": ["src/index.ts", "src/cli.ts"],
  "project": ["src/**/*.ts"],
  "ignore": ["src/martwy.ts"],
  "ignoreDependencies": ["left-pad"],
  "ignoreBinaries": ["eslint", "tsx", "tsc", "vitest"],
  "ignoreExportsUsedInFile": true
}
```

Z takim `knip.json` zniknęły zgłoszenia pliku, `left-pad` i binarek. Doszła podpowiedź
`Configuration hints (1)`: `src/cli.ts  knip.json  Remove redundant entry pattern`, bo knip wykrył ten plik
sam ze skryptów. Czytaj podpowiedzi, bo upraszczają konfigurację. `--treat-config-hints-as-errors` robi
z nich błąd. Każdy wpis `ignore*` opisz w repozytorium (dlaczego jest bezpieczny).

### 7. Naprawa automatyczna i jej skutki

```bash
git stash -u || true            # albo praca na gałęzi
knip --fix --fix-type exports,types
knip --fix --fix-type dependencies
knip --fix --fix-type files --allow-remove-files
git diff
```

Zmiany w `cena.ts`:

- `export function netto` → `function netto`, `export type Waluta` → `type Waluta`;
- **usunięte elementy enumu**: `export enum Stawka { Podstawowa = 23, }`, bez `Obnizona` i `Zerowa`,
  mimo że typ naprawy obejmował tylko eksporty i typy;
- `export { brutto as cenaBrutto };` zamieniło się w samotny `;`.

Zmiany w pozostałych plikach:

- z `package.json` zniknęło `"left-pad": "1.3.0"`, ale `node_modules` i plik blokady zostały bez zmian,
  więc potem trzeba uruchomić `npm install`;
- `src/martwy.ts` został skasowany.

Po naprawie zostały zgłoszenia, których knip nie naprawia: `dayjs`, binarki i `./brak.js`. Wnioski:

- elementy enumu mogą być używane dynamicznie (`Object.values(Stawka)`, odwrotne mapowanie, konsumenci
  biblioteki), więc przejrzyj ten diff;
- po naprawie uruchom formater (`-F`/`--format` albo `prettier`/`biome`), `tsc --noEmit`, lint i testy.

### 8. Skąd się bierze zgłoszenie

```bash
knip --trace-export netto          # src/lib/cena.ts:netto └── (no imports found) ✗
knip --trace-dependency zod        # src/index.ts:1:19  zod
knip -u --reporter compact         # Total running time: 49ms
```

Śledzenie pokazuje, że eksportu nikt nie importuje, i wskazuje pliki, które używają zależności. Przydaje
się, zanim coś usuniesz albo wyciszysz.

### 9. Eksporty pliku wejściowego

```bash
knip                              # czysty projekt: brak wyniku, kod 0
knip --include-entry-exports      # Unused exports (1): x  src/index.js:1:14
```

Eksporty plików wejściowych (np. `main` biblioteki) domyślnie traktowane są jako publiczne API i nie są
zgłaszane. W aplikacji, która niczego nie udostępnia na zewnątrz, włącz `--include-entry-exports`.

### 10. Monorepo z workspaces

```bash
# package.json: {"workspaces":["pakiety/*"]}; pakiety/a używa @demo/b i lodash/chunk.js; pakiety/b ma chalk
knip
knip --workspace pakiety/b
```

Wynik: `Unused dependencies: chalk  pakiety/b/package.json` i `Unlisted dependencies:
lodash/chunk.js  pakiety/a/src/index.js:2:19`. Import `@demo/b` rozwiązał się przez workspace bez
`node_modules`. Nieużywana `roznica` z `pakiety/b` nie została zgłoszona, bo to eksport pliku `main`
pakietu. `--workspace pakiety/b` zawęził raport do jednego pakietu. Konfigurację dla wielu workspace'ów
opisuje `references/konfiguracja-i-pluginy.md`.

### 11. Prawdziwy projekt: szablon Payload CMS

```bash
cd /danaco-nexus/danaco-programs/aplikacje/payload/program && knip --no-progress --reporter compact
```

Wynik: 1,55 s, 388 MB RAM, kod **2**. `ERROR: Error loading playwright.config.ts (Cannot find module
'dotenv/config')`, a potem m.in.:

- `Unused files`: `tests/e2e/*.e2e.spec.ts`, `tests/helpers/*`;
- `Unused dependencies`: `@payloadcms/ui`;
- `Unlisted dependencies`: `dotenv`.

Pliki e2e są zgłoszone tylko dlatego, że wtyczka Playwright nie wczytała konfiguracji. **Gdy konfiguracja
wtyczki się nie ładuje, część raportu to fałszywe alarmy.** Zainstaluj zależności albo dopisz wzorce
w `entry`.

### 12. knip na Bun

```bash
hyperfine -N -i 'knip --reporter compact' 'knip-bun --reporter compact'
```

Wynik: 161,8 ms wobec 123,2 ms, czyli wersja z Bun jest 1,31 raza szybsza, a raport ten sam. Używaj jej
w projektach na Bun albo z `knip.ts`, które wymaga Bun.

### 13. Obce repozytorium w piaskownicy

```bash
bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --setenv TMPDIR /tmp \
  --bind "$PWD" "$PWD" --unshare-all --die-with-parent knip --reporter compact
```

`vitest.config.ts` próbujący zapisać plik poza projektem dostał `EROFS`, a knip i tak wypisał raport.
`--unshare-all` odcina też sieć. Zapis jest możliwy tylko w katalogu projektu. Jeśli nie ufasz także
jego zawartości, skopiuj projekt do `$TMPDIR`.

### 14. Tagi, eksporty używane w pliku i duplikaty

`src/lib.js` zawiera `/** @internal */ export function wewnetrzna()`, eksport `pomocnicza` używany tylko
w tym samym pliku oraz `export const stala` z aliasem `export { stala as STALA }`. Do tego `dup.js`
z `export function f` i `export default f`.

```bash
knip --reporter compact                 # Unused exports: wewnetrzna, pomocnicza
knip --tags=-internal --reporter compact    # zostaje tylko pomocnicza
printf '{"ignoreExportsUsedInFile": true}\n' > knip.json && knip --reporter compact   # zostaje wewnetrzna
knip --include duplicates               # Duplicate exports (1): f|default  src/dup.js
```

Wyniki:

- `--tags=-internal` wyłącza z raportu eksporty oznaczone tagiem JSDoc, a `@public` wyłącza je zawsze
  (przepis 1).
- `ignoreExportsUsedInFile` ukrywa eksporty używane w tym samym pliku, bo słowo `export` jest tam
  tylko zbędne.
- Duplikat to ta sama wartość pod dwiema nazwami (`f` i `default`). Alias `stala`/`STALA`, gdy obie
  nazwy są importowane, nie jest zgłaszany.
- Na liście typów w `knip --help` nie ma nieużywanych składowych klas. Metody i pola klas sprawdza
  TypeScript (`noUnusedLocals` tylko dla prywatnych) albo ESLint.

## Integracja z innymi programami serwera

- **Sekwencja porządków:** `knip --dependencies` → `npm uninstall …` → `knip --files` → przegląd →
  `knip --fix --fix-type exports,types` → formater (`prettier`/`biome`) → `eslint .` albo `oxlint` →
  `tsc --noEmit` → testy (`vitest`, `playwright test`).
- **CI:** `knip --reporter github-actions` w GitHub Actions (sprawdź `actionlint`), `--reporter sarif`
  do skanerów kodu, `--reporter markdown` do komentarza w PR.
- **Hooki:** pre-commit i lefthook raczej nie, bo cały graf liczy się przy każdym commicie. Lepsze jest
  osobne zadanie okresowe.
- **jq i duckdb:** zestawienia z `--reporter json` dla wielu projektów (wzorzec w `references/`).

## Wydajność

- Mały projekt: około 0,16 s (Node) albo 0,12 s (Bun), a wewnętrzny czas analizy wynosi 49 ms.
- Szablon Payload (Next.js, Vitest, Playwright): 1,55 s i 388 MB.
- `--cache` przyspiesza powtórki w dużych repozytoriach. Wskaż `--cache-location` poza `node_modules`,
  jeśli projekt jest tylko do odczytu albo nie chcesz tworzyć `node_modules`.
- `--performance` i `--memory` pokazują, które funkcje i wtyczki kosztują najwięcej.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Unlisted binaries: tsc, vitest …`, choć pakiety są w devDependencies | brak `node_modules`, więc knip nie zna pola `bin` | `npm ci` przed analizą (przepis 2) |
| `ERROR: Error loading playwright.config.ts (Cannot find module …)`, kod 2, pliki testów jako „unused” | wtyczka nie wczytała konfiguracji | instalacja zależności albo `entry` w `knip.json` |
| cykl w raporcie, a kod 0 | `--cycles` nie wpływa na kod wyjścia | sprawdzaj JSON albo liczbę linii raportu |
| po `--fix` zniknęły elementy enumu | knip usuwa nieużywane elementy enumów | przegląd diffu; `ignore`/tag przy enumach używanych dynamicznie |
| samotny `;` po `--fix` | usunięty `export { … as … }` | `--format` albo formater projektu |
| `package.json` bez zależności, a `node_modules` bez zmian | `--fix` nie odinstalowuje | `npm install` albo `npm prune` |
| niepotrzebny `node_modules/.cache/knip` w repozytorium | `--cache` | `--cache-location` poza projektem, `.gitignore` |
| fałszywie „unused”, bo import jest dynamiczny (`import(\`./x/${n}.js\`)`) albo przez konwencję frameworka | analiza statyczna | `entry` w `knip.json` albo tag `@public` |
| `Unknown option '--…'` i pomoc, kod 1 | literówka | `knip --help` |
| `ERROR: Error loading <reporter>`, kod 2 | nieznany reporter | nazwy z `knip --help` |

## Checklista

- [ ] Zależności są zainstalowane (`npm ci`), albo raport binarek i konfiguracji traktujesz jako niepełny.
- [ ] Cudzy projekt analizujesz w piaskownicy (przepis 13).
- [ ] Przeczytane są „Configuration hints”, a wpisy `ignore*` mają uzasadnienie w repozytorium.
- [ ] Przed `--fix` stan gita jest czysty. Po `--fix` przejrzany diff (enumy, aliasy), formater, `tsc`,
  lint i testy.
- [ ] Po usunięciu zależności z `package.json` uruchomiono `npm install` albo `npm prune`, a plik blokady
  jest zaktualizowany.
- [ ] Cykle sprawdzane osobno (`--cycles`), bo nie zmieniają kodu wyjścia.
- [ ] Cache (jeśli używany) jest poza repozytorium albo w `.gitignore`.

## Ścieżka nauki

1. **Podstawy:** `knip`, czytanie kategorii zgłoszeń, `--reporter compact` (przepis 1).
2. **Wiarygodność wyniku:** instalacja zależności, `--production`, `--strict`, eksporty wejść
   (przepisy 2, 4 i 9).
3. **Konfiguracja:** `knip.json` z `entry`, `project`, `ignore*`, podpowiedziami i tagiem `@public`
   (przepis 6).
4. **Naprawa:** `--fix` z `--fix-type`, `--allow-remove-files`, przegląd diffu (przepis 7).
5. **Diagnostyka:** `--trace-export`, `--trace-dependency`, `--debug`, `--performance` (przepis 8).
6. **Skala:** monorepo i `--workspace`, raporty CI, cache, Bun, piaskownica, tagi (przepisy 5 i 10–14).
   Dokumentacja: `https://knip.dev`.

## Licencja

knip jest wydany na licencji **ISC**, permisywnej jak MIT: `"license": "ISC"` w `package.json` pakietu
w `/danaco-nexus/danaco-programs/kod/node/lib/node_modules/knip`. Użycie komercyjne jest wolne, a analizowany kod
niczego nie dziedziczy.
