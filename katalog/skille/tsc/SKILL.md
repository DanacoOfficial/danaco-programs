---
name: tsc
description: "Kompilator i sprawdzanie typów TypeScriptu poleceniem `tsc` (TypeScript 7, silnik natywny) na serwerze Danaco Nexus. Użyj tego skilla, gdy trzeba: sprawdzić poprawność typów w projekcie TypeScript przed commitem (`tsc --noEmit`), skompilować `.ts` do `.js` (z opcjonalnymi deklaracjami `.d.ts`), założyć nowy `tsconfig.json` (`tsc --init`), zdiagnozować komunikat błędu `TSxxxx` (np. „Type 'number' is not assignable to type 'string'\", „implicitly has an 'any' type\"), dobrać `target`/`module` pod docelowe środowisko (przeglądarka, Node), albo wyjaśnić różnicę między tym co łapie `tsc` a co łapie `eslint`. Sięgaj po ten skill przy każdej zmianie w kodzie TypeScript na serwerze Nexusa — `tsc` jest narzędziem „w bramce\" (`w_bramce: true` w rejestrze programów), czyli obowiązkową kontrolą jakości obok `eslint` i `prettier`, i jest JEDYNYM narzędziem tu opisanym, które realnie sprawdza zgodność typów — żadne inne (nie eslint, nie sam edytor) tego nie robi."
---

# TypeScript Compiler (tsc) na serwerze Danaco Nexus

## 1. Do czego to służy

`tsc` to kompilator TypeScriptu: wczytuje pliki `.ts`/`.tsx`, sprawdza zgodność typów według
zadeklarowanych sygnatur i (opcjonalnie) emituje czysty JavaScript plus pliki deklaracji `.d.ts`. To
**jedyne** narzędzie w tym zestawie, które realnie rozumie system typów TypeScriptu — sprawdza, czy
wywołanie funkcji pasuje do jej sygnatury, czy przypisanie jest zgodne z deklarowanym typem, czy
właściwość istnieje na danym typie obiektu, itd. ESLint (nawet z `typescript-eslint`) tego nie robi
w trybie domyślnym — to zostało potwierdzone bezpośrednio w testach do skilla `eslint` na tym
serwerze: `typescript-eslint` w presecie `recommended` przepuścił błędne przypisanie
`const x: number = "napis"`, a `tsc` złapał je natychmiast.

**Mocne strony:** kompletny system typów strukturalnych, wnioskowanie typów (nie trzeba adnotować
wszystkiego ręcznie), tryb `--noEmit` do samej kontroli bez generowania plików wyjściowych (typowy w
bramkach jakości, gdy budowaniem zajmuje się `vite`/`webpack`), tryb `-b` do budów przyrostowych
wieloprojektowych (monorepo), generowanie `.d.ts` dla bibliotek publikowanych do innych projektów.

**Kiedy NIE używać / czym zastąpić:**
- Do właściwego bundlowania aplikacji produkcyjnej (dzielenie na chunki, tree-shaking, minifikacja,
  obsługa CSS/assetów) — `tsc` sam w sobie tylko transpiluje i sprawdza typy plik po pliku; użyj
  `vite build` (skill `vite`), który wewnętrznie i tak korzysta z typescriptu do transformacji, ale
  dokłada cały bundling. `tsc --noEmit` obok `vite build` (typy sprawdza `tsc`, bundluje `vite`) to
  standardowy układ, nie duplikacja.
- Do lintowania stylu/wzorców kodu (nieużywane zmienne, `==` zamiast `===`, zasady Hooków Reacta) —
  to robi `eslint`; `tsc` zgłasza tylko błędy **typów**, nie jakości kodu.
- Do formatowania — to `prettier`.
- Do uruchamiania kodu TypeScript bez kompilacji — Node 26 uruchamia `.ts` wprost w trybie
  „strip-only" (skill `node`, sprawdzone 01.10.2026); `tsc` wtedy tylko sprawdza typy
  (`--noEmit`), a opcja `erasableSyntaxOnly` (sekcja 3a) pilnuje, by kod dał się tak uruchomić.

## 2. Wersja i uruchamianie na serwerze Nexusa

Ścieżka: `/danaco-nexus/danaco-programs/kod/node/bin/tsc` (pakiet `typescript` w globalnym `node_modules`).
Zweryfikowana wersja (01.10.2026): **Version 7.0.2** — to najnowsza gałąź TypeScriptu z natywnym (skompilowanym) silnikiem, zauważalnie
szybsza od starszych wersji opartych czysto na JS (typowy pojedynczy plik sprawdza się w
20–200 ms w testach na tym serwerze, patrz sekcja 5).

**Katalog:** razem z całym ekosystemem node, pod `/danaco-nexus/danaco-programs/kod/node/bin/tsc`. Osobno
`ts-lsp` leży pod `/danaco-nexus/danaco-programs/kod/narzedzia/ts-lsp` — to
**inny** program (serwer języka `tsserver`, patrz skill `typescript-language-server`), nie mylić z
samym kompilatorem `tsc`, który zawsze pochodzi z paczki `typescript` w `node/bin`.

**Warunki pracy:** bez okna, tylko CPU (kompilacja typów to czysto procesorowe zadanie, natywny
silnik w TS 7 wykorzystuje to efektywniej niż starsze wersje JS-owe), praca lokalna na plikach w
katalogu zadania, bez ruchu sieciowego (chyba że trzeba doinstalować `@types/*` dla bibliotek
zewnętrznych przez `npm install -D @types/nazwa`).

## 3a. Ścisłość, która łapie realne błędy (sprawdzone 01.10.2026)

`"strict": true` to minimum, nie maksimum. Plik próbny z czterema typowymi błędami przeszedł
`tsc -p .` ze `strict` **bez żadnego błędu** (kod 0):
```ts
export enum Stan { Nowa, Oplacona }                          // enum — nie da się uruchomić w Node bez kompilacji
export class Konto { constructor(private saldo: number) {} } // właściwość parametru — j.w.
const ceny: Record<string, number> = { a: 1 };
export const x: number = ceny["b"] + 1;                      // brak klucza → NaN w runtime
interface Opcje { limit?: number }
export const o: Opcje = { limit: undefined };                // „brak" ≠ „jawne undefined"
```
Ten sam plik z trzema dodatkowymi opcjami — 4 błędy, kod 1:

| Opcja | Kod błędu | Co łapie |
|---|---|---|
| `noUncheckedIndexedAccess` | `TS2532: Object is possibly 'undefined'` | odczyt z `Record`/tablicy po indeksie bez sprawdzenia — najczęstsze źródło `undefined`/`NaN` w produkcji |
| `exactOptionalPropertyTypes` | `TS2375` | różnicę między brakiem pola a polem `undefined` (ważne przy `Object.keys`, `in`, serializacji JSON, PATCH w API) |
| `erasableSyntaxOnly` | `TS1294` (×2) | składnię wymagającą transformacji (`enum`, `namespace`, właściwości parametrów) — kod musi dać się uruchomić w Node przez samo usunięcie typów |

Zalecany zestaw dla **nowego** projektu Danaco: `strict`, `noUncheckedIndexedAccess`,
`exactOptionalPropertyTypes`, `noImplicitOverride`, `noFallthroughCasesInSwitch`,
`verbatimModuleSyntax` (importy typów pisane jawnie `import type`), a dla kodu uruchamianego przez
Node bez budowania także `erasableSyntaxOnly`.

**Wdrożenie w istniejącym projekcie — z pomiaru, nie na ślepo:**
```bash
tsc -p . --noEmit --pretty false --noUncheckedIndexedAccess \
  | grep -oE 'error TS[0-9]+' | sort | uniq -c | sort -rn
```
Na pliku próbnym (wszystkie trzy opcje): `2 TS1294`, `1 TS2532`, `1 TS2375`. Kolejność wdrażania:
opcja z najmniejszą liczbą błędów najpierw; każdą osobnym commitem; liczbę błędów zapisuj w opisie
zmiany. Przy setkach błędów: osobny `tsconfig.strict.json` (`extends` + dodatkowa opcja + `include`
tylko nowych katalogów) uruchamiany w bramce obok głównego.

**Wydajność (pomiar 01.10.2026, projekt z `@types/node`, 179 plików wejściowych wg `--listFilesOnly`):**

| Wariant | Czas |
|---|---|
| `tsc` 7.0.2 (globalny, natywny), `skipLibCheck: false` | 0,20 s |
| to samo, `skipLibCheck: true` | 0,05 s |
| `npx tsc` 5.9.3 (lokalny w projekcie), `skipLibCheck: false` | 1,00 s |
| TS 7 `--incremental`, drugi przebieg bez zmian | 0,05 s (`.tsbuildinfo` 45 KB) |

`skipLibCheck` przyspiesza ~4×, bo pomija sprawdzanie `.d.ts` z `node_modules` — błędy we własnym
kodzie nadal są zgłaszane. Gdzie czas ucieka: `tsc -p . --extendedDiagnostics` (fazy `Parse`,
`Bind`, `Check`, liczba `Instantiations` — tysiące instancjacji na jednym typie wskazują zbyt
złożony typ generyczny); głębiej `--generateTrace katalog`.

**Skąd ten plik w kompilacji i dlaczego jest CJS/ESM:** `tsc -p . --explainFiles` — np.
`index.ts / Part of 'files' list in tsconfig.json / File is CommonJS module because 'package.json'
has field "type" whose value is not "module"`. Pierwsze polecenie przy błędach `TS1295`/`TS1287`
(sprawdzone: `import`/`export` w pliku traktowanym jako CommonJS przy `verbatimModuleSyntax`;
naprawa: `"type": "module"` w `package.json` albo rozszerzenie `.mts`).

## 3. Przegląd opcji istotnych w praktyce

| Polecenie/flaga | Działanie |
|---|---|
| `tsc` (bez argumentów) | Kompiluje projekt wg `tsconfig.json` w bieżącym katalogu. |
| `tsc plik.ts` | Kompiluje **tylko** podane pliki z domyślnymi opcjami, **ignorując** `tsconfig.json` — w TS 7 to teraz twardy błąd (`TS5112`), jeśli `tsconfig.json` istnieje w katalogu; trzeba dodać `--ignoreConfig` albo usunąć/przenieść plik podczas testu ad hoc. |
| `tsc --noEmit` | Sprawdza typy, **nie zapisuje** żadnych plików wyjściowych — standard w bramce jakości, gdy budowaniem zajmuje się inne narzędzie. |
| `tsc --init` | Tworzy `tsconfig.json` z rozsądnymi domyślnymi ustawieniami i komentarzami wyjaśniającymi każdą opcję. |
| `tsc -p ścieżka` | Kompiluje wg configu spod podanej ścieżki (plik albo katalog zawierający `tsconfig.json`). |
| `tsc -b` | Tryb budowy przyrostowej dla projektów złożonych (`"references"` w `tsconfig.json`) — kompiluje tylko to, co się zmieniło, respektując kolejność zależności między podprojektami monorepo. |
| `--strict` | Włącza cały pakiet rygorystycznych sprawdzeń naraz (`noImplicitAny`, `strictNullChecks`, `strictFunctionTypes` i inne) — zalecane dla nowych projektów Danaco. |
| `--showConfig` | Wypisuje w pełni rozwiniętą, efektywną konfigurację (po scaleniu `extends`, uwzględnieniu domyślnych wartości) zamiast kompilować — najlepsze narzędzie diagnostyczne przy „dlaczego to się kompiluje inaczej niż myślałem". |
| `--target` | Wersja JS wyjściowego (np. `es2018` dla starszych przeglądarek, `esnext`/`es2022` gdy nie trzeba wspierać starych środowisk). |
| `--module` | System modułów wyjściowych (`esnext`, `commonjs`, `nodenext` — `nodenext` dopasowuje się do pola `"type"` w `package.json`, zalecane dla nowych projektów Node). |
| `--skipLibCheck` | Pomija sprawdzanie typów wewnątrz plików `.d.ts` zależności — **prawie zawsze warto włączyć**, bo bez tego błędy typów w cudzych bibliotekach (często nieuniknione przy niezgodności wersji `@types/*`) blokują kompilację własnego kodu. |
| `--watch` / `-w` | Tryb ciągły — przelicza przy każdej zmianie pliku. Na serwerze bez interaktywnej sesji używaj ostrożnie (proces nie kończy się sam) — zawsze z `timeout`, jeśli musi się kiedyś zatrzymać automatycznie. |
| `--pretty false` | Wyłącza kolorowanie/formatowanie wyjścia — przydatne przy przechwytywaniu wyjścia do pliku logu bez kodów ANSI. |
| `--help --all` | Pełna lista opcji kompilatora (bardzo długa — normalny `--help` pokazuje tylko najważniejsze). |

## 4. Przepisy krok po kroku (przetestowane 28.09.2026)

Katalog prób: `.../skille/tsc/proby/`.

**1. Wersja.**
```bash
tsc --version
```
Wynik: `Version 7.0.2`, natychmiast.

**2. Złapanie realnego błędu typu (nie stylu).**
```bash
cat > zly.ts << 'EOF'
function dodaj(a: number, b: number): number { return a + b; }
const wynik: string = dodaj(1, 2);
console.log(wynik);
EOF
tsc --noEmit zly.ts
```
Wynik próby: `zly.ts(4,7): error TS2322: Type 'number' is not assignable to type 'string'.`, kod
wyjścia `1`, czas ~0,19 s (pierwsze uruchomienie w katalogu, wolniejsze niż kolejne — silnik natywny
ma narzut rozgrzewki przy pierwszym starcie w danym katalogu roboczym).

**3. Poprawny plik — kontrola pozytywna.**
```bash
cat > dobry.ts << 'EOF'
function dodaj(a: number, b: number): number { return a + b; }
console.log(dodaj(1, 2));
EOF
tsc --noEmit dobry.ts
```
Wynik: kod wyjścia `0`, brak wyjścia na stdout — `tsc` przy sukcesie milczy (kontrastuje to z eslint,
który zawsze coś wypisuje choćby przy 0 błędach w niektórych formatterach) — sprawdzaj kod wyjścia,
nie tylko obecność tekstu.

**4. Zakładanie `tsconfig.json` od zera dla nowego projektu.**
```bash
tsc --init
```
Wynik: plik z sensownymi domyślnymi wartościami i wbudowanymi komentarzami wyjaśniającymi (np.
`"module": "nodenext"`, `"target": "esnext"`) — czytelniejszy punkt startowy niż pisanie configu od
zera. Przejrzyj wygenerowane komentarze — dokumentują trade-offy wprost w pliku.

**5. Kompilacja w trybie projektu (`-p`), wychwycenie błędu z kontekstu wielu plików.**
```bash
cat > tsconfig.json << 'EOF'
{ "compilerOptions": { "target": "es2022", "module": "esnext", "strict": true, "noEmit": true, "skipLibCheck": true }, "include": ["*.ts"] }
EOF
tsc -p .
```
Wynik próby: dodatkowy błąd `TS2393: Duplicate function implementation` — bo `dobry.ts` i `zly.ts`
razem w projekcie deklarowały funkcję `dodaj` o tej samej nazwie w tym samym zasięgu modułowym (w
teście pliki nie miały `export`, więc trafiły do wspólnego zasięgu globalnego skryptu). Wniosek
praktyczny: pliki `.ts` bez żadnego `import`/`export` są traktowane jako skrypty w zasięgu globalnym,
nie moduły — dodaj choćby `export {}` na końcu pliku, żeby wymusić traktowanie go jako modułu z
własnym zasięgiem, jeśli plik nie ma naturalnych eksportów.

**6. Emisja plików wyjściowych z deklaracjami typów (`.d.ts`) — do publikacji biblioteki.**
```bash
cat > tsconfig2.json << 'EOF'
{ "compilerOptions": { "target": "es2022", "module": "esnext", "declaration": true, "outDir": "dist", "strict": true }, "include": ["dobry.ts"] }
EOF
tsc -p tsconfig2.json
ls dist/
```
Wynik: `dist/dobry.js` (czysty JS) i `dist/dobry.d.ts` (deklaracje typów) — `.d.ts` jest tym, co
konsumenci pakietu npm widzą jako typy przy `import` z Twojej biblioteki; generuj je zawsze, gdy
projekt jest paczką do współdzielenia między repozytoriami Danaco, nie tylko aplikacją końcową.

**7. Wychwycenie niejawnego `any` (typowa luka w słabo otypowanym kodzie klienta).**
```bash
cat > any.ts << 'EOF'
function f(a) { return a + 1; }
EOF
tsc --noEmit any.ts
```
Wynik próby: `error TS7006: Parameter 'a' implicitly has an 'any' type.` — **zaobserwowane na tym
serwerze: ten błąd pojawia się nawet bez jawnej flagi `--strict`** w bieżącej konfiguracji domyślnej
tsc 7 przy kompilacji pojedynczego pliku bez `tsconfig.json`. Nie zakładaj więc automatycznie, że brak
`--strict` oznacza brak sprawdzania niejawnego `any` — zawsze sprawdź realne zachowanie na danym
projekcie (`tsc --showConfig`) zamiast polegać na pamięci o starszych wersjach TypeScriptu.

**8. Diagnostyka efektywnej konfiguracji.**
```bash
tsc --showConfig
```
Wynik: JSON z rozwiniętymi `compilerOptions`, listą plików wziętych pod uwagę (`files`) i wzorcem
`include`. Używaj tego zawsze, gdy zachowanie kompilacji różni się od oczekiwanego — pokazuje
efektywny stan po scaleniu wszystkiego, łącznie z `extends`, jeśli projekt dziedziczy z bazowego
configu.

**9. Dopasowanie `target` pod starsze środowisko docelowe (np. wsparcie starszych przeglądarek na
stronie klienta).**
```bash
tsc --target es2018 --noEmit --ignoreConfig dobry.ts
```
Użyj `--ignoreConfig`, gdy chcesz nadpisać `tsconfig.json` obecny w katalogu z wiersza poleceń zamiast
go edytować (np. do jednorazowego sprawdzenia „czy zadziała też na es2018") — bez tej flagi TS 7
odmawia kompilacji plików podanych wprost w wierszu poleceń, jeśli w katalogu jest `tsconfig.json`
(błąd `TS5112`, zweryfikowany wprost w tym teście).

**10. Kompilacja wielu plików projektu naraz z konkretnym `target`/`module` bez configu.**
```bash
tsc --target es2020 --module commonjs --outDir dist-cjs dobry.ts any.ts
```
Przydatne do szybkiego sprawdzenia „jak wyglądałby wynik dla CommonJS" bez tworzenia pełnego
`tsconfig.json` — typowe przy przenoszeniu starszego kodu klienta z CommonJS na ESM.

**11. Wyjście bez kolorów do przechwycenia w logu automatyzacji.**
```bash
tsc --noEmit --pretty false zly.ts 2>&1 | tee log.txt
```
Bez `--pretty false` wyjście zawiera kody ANSI (kolor, pogrubienie), które zaśmiecają logi zapisywane
do pliku/bazy — zawsze wyłączaj `pretty` przy przekierowywaniu do przechwytywanych logów zadań agenta.

**12. Kompilacja przyrostowa wieloprojektowa (`-b`) — szkic dla monorepo Danaco.**
```json
// tsconfig.json w katalogu głównym monorepo
{ "references": [{ "path": "./pakiet-a" }, { "path": "./pakiet-b" }], "files": [] }
```
```bash
tsc -b
```
Kompiluje `pakiet-a` i `pakiet-b` w kolejności zależności (jeśli `pakiet-b` odwołuje się do
`pakiet-a` przez `references` w swoim własnym `tsconfig.json`), buduje tylko to, co się zmieniło od
ostatniego przebiegu (plik `.tsbuildinfo` przechowuje stan) — dla wielu powiązanych pakietów w jednym
repo to szybsza alternatywa niż osobne `tsc --noEmit` w każdym katalogu za każdym razem.

## 5. Jakość, wydajność, pułapki

**Wydajność na CPU:** natywny silnik TS 7 sprawdza pojedynczy mały plik w 20–200 ms (obserwacja
własna — pierwsze uruchomienie w nowym katalogu wolniejsze niż kolejne, prawdopodobnie narzut
odczytu/cache bibliotek standardowych). Dla dużych projektów (setki plików) koszt rośnie, ale silnik
natywny jest wyraźnie szybszy od starszych wersji JS-owych TypeScriptu przy tej samej skali — jeśli
projekt klienta ma zależność `"typescript": "^5.x"` w `package.json`, a serwer ma globalnie 7.0.2,
**zawsze sprawdź**, czy lokalna instalacja projektu (`npx tsc --version` z katalogu projektu, po
`npm install`) nie różni się od globalnej — różnice w zachowaniu między majorami TS bywają istotne
(np. opisana w przepisie 7 zmiana domyślnego traktowania `any`).

**Typowe błędy i naprawa:**
- `TS5112: tsconfig.json is present but will not be loaded if files are specified on commandline` —
  nowość w TS 7 (nie istniała w starszych wersjach): podanie plików wprost w wierszu poleceń przy
  obecności `tsconfig.json` w katalogu jest teraz twardym błędem, nie cichym ignorowaniem configu.
  Napraw przez `-p .` (użyj configu) albo `--ignoreConfig` (świadomie go pomiń).
- `TS2307: Cannot find module 'x' or its corresponding type declarations` — brak paczki albo brak
  `@types/x` dla biblioteki bez własnych typów. `npm install -D @types/nazwa`, a jeśli typów w ogóle
  nie ma w DefinitelyTyped — rozważ własny plik `.d.ts` z `declare module "nazwa";` jako ostateczność
  (wyłącza sprawdzanie typów dla tego modułu, więc używaj oszczędnie).
- `TS2393: Duplicate function implementation` przy kompilacji wielu plików naraz — pliki bez
  `import`/`export` dzielą jeden globalny zasięg skryptu (patrz przepis 5); dodaj `export {}` albo
  realny eksport.
- Kompilacja przechodzi lokalnie u dewelopera, ale nie na serwerze — najczęściej różnica wersji
  `typescript` w `node_modules` projektu (lokalna) vs. globalna na serwerze. `tsc --noEmit` w bramce
  Nexusa powinien używać **lokalnej** instalacji projektu (`npx tsc` albo `./node_modules/.bin/tsc`
  po `npm install`/`npm ci`), nie globalnej `tsc` z `node/bin`, żeby wynik odpowiadał temu, co widzi
  klient we własnym CI.
- Kod przechodzi `tsc`, ale `node plik.ts` kończy się `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX` —
  `enum`/`namespace`/właściwości parametrów; włącz `erasableSyntaxOnly` (sekcja 3a), zamień `enum`
  na obiekt `as const` z typem `(typeof X)[keyof typeof X]`.
- `TS2532 Object is possibly 'undefined'` masowo po włączeniu `noUncheckedIndexedAccess` — nie
  zasypuj `!`; sprawdź wartość (`const c = ceny[k]; if (c === undefined) …`) albo użyj `Map.get`
  z jawną obsługą braku. Każde `!` to miejsce, gdzie świadomie wyłączasz kontrolę.
- Błędy typów w zależnościach (cudze `.d.ts`) blokujące kompilację własnego kodu — dodaj
  `"skipLibCheck": true`, chyba że celowo audytujesz typy samych zależności (rzadki przypadek).

**Poziom jakości:** dla nowych projektów Danaco ustawiaj `"strict": true` od początku — dołożenie
`strict` do dużego istniejącego projektu później generuje lawinę błędów trudną do ogarnięcia naraz.
Dla przejmowanych projektów klienta bez `strict` włączaj go stopniowo per katalog (`"strict"` per
plik przez komentarz `// @ts-strict` nie istnieje w standardowym TS — realna strategia to osobny
`tsconfig.strict.json` obejmujący tylko nowy kod, uruchamiany jako dodatkowy krok w bramce obok
głównego configu).

## 6. Łączenie z innymi programami i weryfikacja wyniku

`tsc --noEmit` to zwykle **drugi** krok w bramce jakości Danaco, zaraz po `eslint .` (kolejność nie
ma znaczenia funkcjonalnego — oba są niezależne — ale w logach czytelniej widzieć najpierw styl/
logikę, potem typy). Po `tsc --noEmit` bez błędów, budowanie faktycznego bundla robi `vite build`
(skill `vite`), które wewnętrznie też transpiluje TS, ale bez pełnej kontroli typów w trybie
produkcyjnym domyślnie — dlatego osobny `tsc --noEmit` w bramce jest konieczny, nie zbędny, nawet gdy
`vite build` „przechodzi". Weryfikacja wyniku: kod wyjścia `0`; dla automatyzacji zbierającej wynik do
raportu, `--pretty false` daje czysty tekst do sparsowania wzorcem `plik(linia,kolumna): error TSxxxx:
opis`.

## 7. Licencja

TypeScript (kompilator `tsc`): licencja Apache 2.0 (Microsoft) — wolna do użytku komercyjnego. Paczki
`@types/*` (DefinitelyTyped): licencja MIT — sprawdzaj przy dodawaniu do projektu, choć w praktyce
niemal wszystkie `@types/*` są MIT.

## 8. Materiały uzupełniające

`references/opcje-kompilatora.md` — pogłębiony przegląd opcji `strict*` osobno (co dokładnie włącza
każda z nich), typowych wzorców `tsconfig.json` dla różnych celów (biblioteka npm, aplikacja Node,
aplikacja przeglądarkowa budowana przez Vite) i pełniejsza lista kodów błędów `TSxxxx` napotykanych
najczęściej w projektach Danaco wraz z krótkim wyjaśnieniem każdego.
