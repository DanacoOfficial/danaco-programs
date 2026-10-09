---
name: stylelint
description: "Stylelint 17.15.0 — linter CSS (SCSS/Less przez `--custom-syntax`) wykrywający realne błędy arkuszy: nieprawidłowe wartości, duplikaty właściwości i selektorów, nieznane właściwości, puste bloki, z poprawkami `--fix`. UWAGA na tym serwerze: brak globalnych pakietów konfiguracji (`stylelint-config-standard` NIE jest zainstalowany — `extends` zawodzi), więc podaj reguły jawnie w `.stylelintrc.json` albo zainstaluj konfigurację w projekcie; Stylelint 16+ USUNĄŁ reguły stylistyczne (`indentation`, `unit-case`, `string-quotes`…) — formatowanie należy do prettiera. Sięgaj przy „sprawdź CSS pod kątem błędów\", „duplikaty w arkuszu\", „lint SCSS\", „popraw CSS automatycznie\"."
license: Stylelint — MIT — bez ograniczeń użycia komercyjnego.
---

# stylelint — linter CSS/SCSS

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`stylelint` analizuje arkusze stylów i wskazuje **błędy poprawności**: nieprawidłowe wartości (zły hex,
pusta wartość), duplikaty właściwości i selektorów, nieznane właściwości, puste bloki. Od wersji 16
narzędzie skupia się wyłącznie na poprawności — **reguły stylistyczne (formatowanie) zostały usunięte** i
należą teraz do formatera (prettier). To jedyny linter CSS na serwerze.

**Mocne strony na tym serwerze:**
- Wykrywa realne błędy CSS, których nie widać gołym okiem: zduplikowana właściwość, niepoprawny hex,
  nieznana właściwość, pusty blok, zduplikowany selektor.
- SCSS i Less przez `--custom-syntax` (wymaga doinstalowania składni w projekcie — patrz sekcja 2).
- `--fix` naprawia część ustaleń automatycznie.
- Kod wyjścia i formatery (`--formatter json`) do wpięcia w bramkę CI.

**Kiedy NIE używać i czym zastąpić:**
- **Formatowanie CSS** (wcięcia, cudzysłowy, wielkość hex) → `prettier`; Stylelint 16+ te reguły usunął
  (zgłasza je jako `Unknown rule`). Podział: prettier formatuje, stylelint łapie błędy.
- **JS/TS** → `oxlint`/`eslint` (i `bramka`); stylelint jest tylko dla arkuszy stylów.
- **Szybka bramka po zmianie** → `bramka` obsługuje JS/TS/Go/Rust, ale **nie CSS** — stylelint jest tu
  uzupełnieniem bramki dla warstwy stylów (sekcja 6).
- **Optymalizacja/minifikacja CSS** → narzędzia budujące (postcss w potoku `vite`); stylelint tylko diagnozuje.

**Dlaczego „poprawność, nie formatowanie" zmienia sposób użycia.** Do 2023 stylelint był jednocześnie
linterem i formaterem — dlatego stare konfiguracje pełne są reguł typu `indentation`, `string-quotes`,
`color-hex-case`. Wersja 16 wydzieliła całe formatowanie (bo robi je lepiej i szybciej prettier) i
zostawiła w stylelincie tylko to, czego prettier nie sprawdza: czy hex jest prawidłowy, czy nie ma
zduplikowanej właściwości, czy właściwość istnieje, czy selektor się nie powtarza, czy blok nie jest
pusty. Praktyczny wniosek na tym serwerze: formatuj `prettier --write`, a stylelinta konfiguruj wyłącznie
regułami poprawności — inaczej połowa konfiguracji z internetu wywali się na `Unknown rule`.

## 2. Ścieżki, wersja i pułapki konfiguracji

```
stylelint --version   # 17.15.0
command -v stylelint    # /danaco-nexus/danaco-programs/kod/node/bin/stylelint
```

Na PATH przez `sciezki.sh` (`node/bin`). Rejestr: `/danaco-nexus/danaco-programs/katalog/rejestr/web.json`, dział `web`,
próba `stylelint --version`. **Dwie kluczowe pułapki tego serwera (zweryfikowane):**

1. **Brak globalnej konfiguracji.** `stylelint-config-standard` (ani inne `stylelint-config-*`) **nie jest
   zainstalowany globalnie** — `{"extends":"stylelint-config-standard"}` kończy się `ConfigurationError:
   Could not find "stylelint-config-standard"` (exit 78). Podaj reguły **jawnie** w `.stylelintrc.json`
   (przepis 2) albo zainstaluj konfigurację lokalnie w projekcie (`npm i -D stylelint-config-standard`).
2. **Stylelint 16+ usunął reguły stylistyczne.** Zweryfikowano: `indentation`, `color-hex-case`,
   `number-leading-zero`, `string-quotes`, `unit-case`, `declaration-colon-space-after` — wszystkie dają
   `Unknown rule` w wersji 17. Formatowanie to zadanie prettiera; stylelint sprawdza poprawność.
3. **SCSS/Less wymaga składni.** `--custom-syntax postcss-scss`/`postcss-less` potrzebuje tych pakietów —
   **też nie ma ich globalnie**, więc do lintowania SCSS zainstaluj `postcss-scss` w projekcie.

## 3. Pliki tymczasowe i cache

- **Konfiguracja `.stylelintrc.json`** (albo `.stylelintrc.yml`, `stylelint.config.mjs`) w katalogu
  projektu — jedyny plik reguł, wersjonowany w repozytorium.
- `--cache` przyspiesza kolejne przebiegi (plik `.stylelintcache`); domyślnie w katalogu roboczym —
  trzymaj go poza katalogiem wynikowym albo w `.gitignore`.
- Stylelint sam nic nie pobiera z sieci; potrzebne pakiety (configi, składnie) instaluje się z góry w projekcie.
- Próby, arkusze testowe i cache trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nie w projekcie ani `~`.
- **Odnajdywanie konfiguracji:** bez `--config` stylelint szuka `.stylelintrc*`/`stylelint.config.*` w
  katalogu pliku i w górę drzewa, aż do korzenia projektu — jak wiele narzędzi Node. Przy nieoczekiwanym
  zestawie reguł sprawdź `--print-config` (przepis 10), która konfiguracja faktycznie zadziałała.
- Pakiety instalowane lokalnie (`stylelint-config-*`, `postcss-scss`, wtyczki reguł) trafiają do
  `node_modules/` projektu i tam stylelint ich szuka; globalny `node/bin/stylelint` sam z siebie ich nie ma.

## 4. Przegląd opcji

| Opcja | Działanie |
|---|---|
| `stylelint 'wzorzec'` | lint plików pasujących do globa (`'src/**/*.css'`) |
| `--config PLIK` | wskaż konfigurację (domyślnie szuka `.stylelintrc*` w górę drzewa) |
| `--fix` | napraw automatycznie ustalenia, które to wspierają |
| `--custom-syntax P` | parser składni: `postcss-scss`, `postcss-less` (wymaga instalacji) |
| `--formatter F` | format wyjścia: `string` (domyślny), `json`, `compact`, `github`, `verbose` |
| `--quiet` / `-q` | tylko błędy (bez ostrzeżeń) |
| `--max-warnings N` | exit ≠ 0, gdy ostrzeżeń więcej niż N (bramka) |
| `--cache` / `--cache-location` | pamięć podręczna wyników |
| `--ignore-path` | plik wzorców do pominięcia (jak `.gitignore`) |
| `--print-config PLIK` | pokaż złożoną konfigurację dla pliku (diagnostyka) |
| `--allow-empty-input` | nie kończ błędem, gdy glob nic nie dopasował |

Kody wyjścia: `0` bez błędów, `2` znaleziono ustalenia, `78` błąd konfiguracji (np. brak `extends`). Kod `78`
(błąd konfiguracji) łatwo pomylić z „są ustalenia" (`2`) — w bramce CI rozróżniaj je: `78` znaczy, że
konfiguracja jest zepsuta i lint się w ogóle nie wykonał (trzeba naprawić `.stylelintrc`), a `2` że kod
CSS ma realne problemy. Traktowanie `78` jak zwykłego „nie przeszło" ukryłoby fakt, że kontrola nie działała.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Arkusz próbny `style.css` z duplikatem właściwości `color`, duplikatem selektora `.a` i jednostką `10PX`.

**Sprawdzone ponownie 02.10.2026 (stylelint 17.15.0)** na arkuszu z błędami celowymi:

```css
.a{color:#ff0;color:red}  .a{width:10PX}  .b{}  .c{colr:red;margin:10pxx}  .d{display:flexx}
```

Zestaw reguł z przepisu 1 plus `unit-no-unknown` i `declaration-property-value-no-unknown` zgłosił
**7 błędów** (kod 2): zduplikowana `color`, zduplikowany `.a`, pusty `.b`, nieznana właściwość
`colr`, nieznana wartość `10pxx` dla `margin`, nieznana jednostka `pxx`, nieznana wartość `flexx`
dla `display`. `10PX` **nie** jest błędem (jednostki CSS są niewrażliwe na wielkość liter — to
sprawa formatowania, nie poprawności). `declaration-property-value-no-unknown` to najcenniejsza
reguła zestawu: łapie literówki w wartościach, których przeglądarka po cichu nie zastosuje.
`npm init -y && npm i -D stylelint-config-standard` w katalogu projektu trwało 1,5 s (cache npm) —
po tym `extends` działa (ten sam arkusz: 8 ustaleń, kod 2); bez instalacji: kod 78.

### Przepis 1. Konfiguracja jawnymi regułami (podejście działające na tym serwerze)
```json
{
  "rules": {
    "color-no-invalid-hex": true,
    "declaration-block-no-duplicate-properties": true,
    "no-duplicate-selectors": true,
    "block-no-empty": true,
    "property-no-unknown": true
  }
}
```
Sprawdzono: taki `.stylelintrc.json` (bez `extends`) działa i wykrywa błędy. To **zalecany punkt wyjścia
na tym serwerze**, bo nie zależy od nieobecnych pakietów konfiguracji. Dodawaj reguły z dokumentacji
stylelinta w miarę potrzeb — wszystkie z rodziny „no-…"/„*-no-*" to reguły poprawności, które w v17 istnieją. Rozsądny zestaw startowy to reguły łapiące realne błędy: `color-no-invalid-hex`,
`declaration-block-no-duplicate-properties`, `no-duplicate-selectors`, `block-no-empty`,
`property-no-unknown`, `unit-no-unknown`, `no-invalid-double-slash-comments`. Każda zgłasza konkretny błąd,
nie kwestię gustu — dlatego nie generują szumu jak reguły stylistyczne.

### Przepis 2. Lint arkusza
```bash
stylelint 'style.css'
```
Sprawdzono: przy powyższej konfiguracji wynik to `Duplicate property "color"`, `Duplicate selector ".a"`,
z lokalizacją `linia:kolumna`, **exit 2**. Bez pliku konfiguracji stylelint nie ma żadnych reguł i nic nie
zgłosi — konfiguracja jest obowiązkowa.

### Przepis 3. Pułapka: `extends` nie działa globalnie
```bash
echo '{"extends":"stylelint-config-standard"}' > .stylelintrc.json
stylelint 'style.css'    # ConfigurationError: Could not find "stylelint-config-standard" (exit 78)
```
Sprawdzono: exit **78**. Popularne tutoriale zaczynają od `extends: stylelint-config-standard`, ale tu
tego pakietu nie ma globalnie. Albo zainstaluj go w projekcie (`npm i -D stylelint-config-standard`), albo
używaj jawnych reguł (przepis 1). To najczęstsze zaskoczenie przy pierwszym uruchomieniu.

### Przepis 4. Pułapka: reguły stylistyczne to `Unknown rule`
```bash
echo '{"rules":{"indentation":2,"unit-case":"lower"}}' > .stylelintrc.json
stylelint 'style.css'    # ✖ Unknown rule indentation / Unknown rule unit-case
```
Sprawdzono: `indentation`, `unit-case`, `string-quotes`, `color-hex-case`, `number-leading-zero` i inne
reguły formatujące dają `Unknown rule` — Stylelint 16 je usunął. **Formatowanie CSS rób prettierem**, a
stylelintem sprawdzaj poprawność. Konfiguracje z internetu sprzed 2024 często zawierają te reguły i nie zadziałają.

### Przepis 5. Automatyczna naprawa (`--fix`)
```bash
stylelint 'style.css' --fix
```
`--fix` naprawia ustalenia, które to wspierają (część reguł „no-duplicate", porządek), i zostawia resztę
do ręcznej poprawki. Jak przy każdym auto-fixie: uruchamiaj na czystym drzewie git i sprawdź `git diff`,
bo nie wszystko jest naprawiane, a niektóre poprawki zmieniają semantykę (usunięcie duplikatu właściwości). Usunięcie zduplikowanej właściwości to zmiana zachowania (zostaje ostatnia wartość) — jeśli
duplikat był celowym fallbackiem dla starszych przeglądarek, `--fix` go skasuje. Dlatego auto-fix reguł
poprawności traktuj ostrożniej niż formatowanie: przejrzyj każdą zmianę, nie scalaj w ciemno.

### Przepis 6. Wynik JSON do bramki/CI
```bash
stylelint 'src/**/*.css' --formatter json | jq '[.[].warnings[]] | length'
```
`--formatter json` daje strukturę per plik z listą `warnings` (każde: reguła, linia, kolumna, tekst,
severity). Przez `jq` łatwo policzyć ustalenia albo zbudować raport CI. Formatery `compact`/`github` nadają się do adnotacji w pull requeście, a `verbose` pokazuje pełną listę reguł i statystyki (ile plików, ile ustaleń per reguła) — dobre do jednorazowego audytu stanu arkuszy projektu przed decyzją, które reguły włączyć na stałe.

### Przepis 7. Bramka „zero ostrzeżeń" (`--max-warnings`)
```bash
stylelint 'src/**/*.css' --max-warnings 0
```
Ustala twardy próg: exit ≠ 0, gdy pojawi się choć jedno ostrzeżenie. W CI to zamienia stylelint w bramkę
blokującą scalenie arkuszy z ustaleniami. Reguły oznaczone jako `warning` (a nie `error`) inaczej nie
przerwałyby przebiegu.

### Przepis 8. Lint SCSS (`--custom-syntax`)
```bash
# najpierw w projekcie: npm i -D postcss-scss
stylelint 'src/**/*.scss' --custom-syntax postcss-scss
```
SCSS ma składnię, której domyślny parser CSS nie rozumie (zagnieżdżenia, `$zmienne`, `@mixin`) —
`--custom-syntax postcss-scss` przełącza parser. **Pakiet `postcss-scss` nie jest globalny na tym
serwerze**, więc zainstaluj go w projekcie. Dla Less analogicznie `postcss-less`.

### Przepis 9. Ograniczenie do błędów (`--quiet`)
```bash
stylelint 'src/**/*.css' --quiet
```
`--quiet` pomija ostrzeżenia i pokazuje tylko błędy (`error`) — do szybkiego przeglądu, gdy interesują
wyłącznie problemy blokujące, a nie sugestie. Poziom (`error`/`warning`) ustawiasz per reguła w konfiguracji.

### Przepis 10. Diagnostyka złożonej konfiguracji (`--print-config`)
```bash
stylelint --print-config style.css | jq '.rules | keys'
```
`--print-config` pokazuje pełną, złożoną konfigurację zastosowaną do danego pliku (po `extends`,
nadpisaniach `overrides`) — do diagnozy „czemu ta reguła nie działa" / „skąd ta reguła się wzięła".
Wypisuje wynikowy zestaw reguł, nie plik źródłowy.

### Przepis 11. Pomijanie plików (`--ignore-path`, komentarze)
```bash
stylelint 'src/**/*.css' --ignore-path .stylelintignore
```
Plik `.stylelintignore` (jak `.gitignore`) wyłącza ścieżki (wygenerowane, `vendor/`). W samym CSS
komentarz `/* stylelint-disable */` … `/* stylelint-enable */` wyłącza reguły dla fragmentu, a
`/* stylelint-disable-next-line reguła */` dla jednej linii — do świadomych wyjątków.

### Przepis 12. Cache dla szybszych kolejnych przebiegów
```bash
stylelint 'src/**/*.css' --cache --cache-location "$TMPDIR/.stylelintcache"
```
`--cache` pomija pliki niezmienione od ostatniego przebiegu (na podstawie treści) — istotne przy dużych
projektach i częstym uruchamianiu. Kieruj `--cache-location` poza katalog projektu, żeby nie commitować cache.

### Przepis 13. Pusty glob bez błędu (`--allow-empty-input`)
```bash
stylelint 'src/**/*.css' --allow-empty-input
```
Bez tej flagi stylelint kończy błędem, gdy glob nic nie dopasuje (np. projekt bez CSS) — co psuje bramkę
CI uruchamianą warunkowo. `--allow-empty-input` czyni brak plików sukcesem.

### Przepis 14. Reguły z opcjami (np. dozwolone jednostki)
```json
{"rules":{"unit-no-unknown":true,"declaration-property-value-no-unknown":true,"selector-max-id":0}}
```
Wiele reguł przyjmuje opcje: `selector-max-id: 0` zabrania selektorów po ID (wymuszając klasy),
`unit-no-unknown` łapie literówki jednostek. To reguły *poprawności/konwencji*, które w v17 działają —
w odróżnieniu od usuniętych reguł formatowania (przepis 4).

### Przepis 15. Różne reguły dla różnych plików (`overrides`)
```json
{
  "rules": { "color-no-invalid-hex": true },
  "overrides": [
    { "files": ["**/*.scss"], "customSyntax": "postcss-scss",
      "rules": { "scss/dollar-variable-pattern": "^[a-z]" } }
  ]
}
```
`overrides` stosuje inny zestaw reguł i składnię do wybranych plików (np. reguły `scss/*` z wtyczki
`stylelint-scss` tylko do `.scss`, a bazowe reguły CSS do reszty). Pozwala trzymać jeden `.stylelintrc.json`
dla projektu mieszającego CSS i SCSS, zamiast dwóch osobnych konfiguracji. Wtyczka `stylelint-scss` musi być w projekcie.

### Przepis 16. Poziom ustalenia per reguła (error vs warning)
```json
{"rules":{"no-duplicate-selectors":true,"property-no-unknown":[true,{"severity":"warning"}]}}
```
Druga forma reguły (`[true, {opcje}]`) pozwala ustawić `severity: "warning"` — ustalenie pojawi się, ale
nie przerwie przebiegu (chyba że `--max-warnings 0`). Tak stopniuje się wprowadzanie reguł: nowe zaczynasz
jako `warning`, a po uprzątnięciu kodu podnosisz do `error`. To odpowiednik strategii baseline z innych linterów.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `prettier` | **formatowanie** CSS (wcięcia, cudzysłowy, hex) — to, co stylelint 16+ przestał robić; podział ról |
| `bramka` | bramka lintuje JS/TS (oxlint), Go, Rust, ale **nie CSS** — stylelint uzupełnia bramkę o warstwę arkuszy |
| `vite` | postcss w potoku budowania; stylelint diagnozuje przed budową |
| `jq` | obróbka `--formatter json` (przepis 6) do progów i raportów |
| `prettier` + stylelint | typowy potok: `prettier --write` (format) → `stylelint --fix` (poprawność) |
| `git`/haki | stylelint w haku pre-commit dla plików CSS/SCSS obok bramki dla kodu |

Zalecany potok stylów w projekcie Danaco: `.stylelintrc.json` z regułami poprawności (bez reguł
stylistycznych), formatowanie przez `prettier --write '**/*.{css,scss}'`, a poprawność przez
`stylelint '**/*.{css,scss}' --custom-syntax postcss-scss --max-warnings 0`. Hak pre-commit uruchamia oba
na zmienionych plikach, a CI na całej bibliotece stylów z `--cache`. Ponieważ `bramka` nie obejmuje CSS,
to stylelint jest jedyną maszynową kontrolą jakości arkuszy — bez niego błędy w CSS przechodzą niezauważone
aż do przeglądarki.

## 7. Wydajność

- Lint pojedynczych arkuszy jest szybki; koszt rośnie z liczbą plików i reguł. `--cache` eliminuje
  ponowne sprawdzanie niezmienionych plików — kluczowe przy dużych bibliotekach stylów.
- Reguły oparte na parsowaniu wartości (wartości właściwości, selektory) są droższe niż proste kontrole
  strukturalne, ale dla typowych arkuszy różnica jest nieistotna.
- `--custom-syntax` (SCSS/Less) dokłada koszt parsera składni; dla czystego CSS go nie używaj.
- W CI łącz `--cache` z lintowaniem tylko zmienionych plików (glob z listy `git diff`), żeby nie
  przechodzić całej biblioteki stylów przy każdej zmianie.
- Stylelint działa na Node z `node/bin`; start interpretera to stały narzut kilkuset ms — przy wielu
  wywołaniach (pętla per plik) opłaca się jedno wywołanie z globem `'src/**/*.css'` zamiast wołać
  stylelinta osobno dla każdego pliku.
- Duża liczba reguł z parsowaniem wartości i selektorów podnosi koszt; jeśli lint całej biblioteki jest
  wolny, ogranicz zestaw do najważniejszych reguł poprawności i włącz `--cache`.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ConfigurationError: Could not find "stylelint-config-standard"` (exit 78) | brak pakietu configu globalnie | jawne reguły (przepis 1) albo instalacja w projekcie |
| `Unknown rule indentation`/`unit-case`/… | reguła stylistyczna usunięta w v16+ | formatuj prettierem; usuń te reguły z konfiguracji (przepis 4) |
| nic nie zgłasza mimo błędów w CSS | brak `.stylelintrc*` (zero reguł) | dodaj konfigurację z regułami |
| SCSS: masa błędów składni | domyślny parser CSS nie rozumie SCSS | `--custom-syntax postcss-scss` (+ instalacja pakietu) |
| błąd przy pustym projekcie CSS | glob nic nie dopasował | `--allow-empty-input` |
| ostrzeżenia nie przerywają CI | severity `warning`, brak progu | `--max-warnings 0` |
| cache commitowany do repo | domyślna lokalizacja w projekcie | `--cache-location "$TMPDIR/…"` + `.gitignore` |
| `--fix` „nic nie zmienił" | dana reguła nie ma auto-fix | popraw ręcznie; sprawdź `git diff` |
| `scss/*` reguły to `Unknown rule` | brak wtyczki `stylelint-scss` w projekcie | zainstaluj `stylelint-scss` i dodaj `plugins` w konfiguracji |
| zła/nieoczekiwana konfiguracja zadziałała | stylelint znalazł `.stylelintrc*` wyżej w drzewie | sprawdź `--print-config`; podaj jawnie `--config` |
| duplikat właściwości zniknął po `--fix`, psując fallback | auto-fix usunął celowy duplikat | trzymaj fallbacki świadomie; przejrzyj `git diff` po fix |

## 9. Checklista

- [ ] Jest `.stylelintrc*` z jawnymi regułami (albo config zainstalowany w projekcie) — bez tego zero kontroli.
- [ ] Nie używasz usuniętych reguł stylistycznych (`indentation`, `unit-case`…) — to zadanie prettiera.
- [ ] SCSS/Less → `--custom-syntax` + pakiet składni w projekcie.
- [ ] Bramka: `--max-warnings 0` i/lub exit 2 blokują scalenie; `--allow-empty-input` gdy CSS bywa nieobecny.
- [ ] `--fix` zweryfikowany `git diff`; potok `prettier` → `stylelint`.
- [ ] `--cache` poza katalogiem projektu przy dużych bibliotekach stylów.
- [ ] stylelint (CSS) obok `bramka` (JS/TS/Go/Rust) — bramka nie sprawdza arkuszy.
- [ ] W CI rozróżniaj exit `78` (zepsuta konfiguracja) od `2` (realne ustalenia w CSS).
- [ ] Próby, arkusze i cache w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **Konfiguracja (10 min).** Przepisy 1–2: jawne reguły, lint arkusza, obowiązkowość konfiguracji.
2. **Pułapki serwera.** Przepisy 3–4: brak globalnego `extends`, usunięte reguły stylistyczne (prettier vs stylelint).
3. **Naprawa i wynik.** Przepisy 5–6, 9: `--fix`, `--formatter json`, `--quiet`.
4. **Bramka.** Przepisy 7, 13: `--max-warnings`, `--allow-empty-input`; wpięcie w CI.
5. **SCSS, mieszane pliki i wyjątki.** Przepisy 8, 11, 15: `--custom-syntax`, `overrides`, `.stylelintignore`, komentarze `stylelint-disable`.
6. **Diagnostyka, poziomy i skala.** Przepisy 10, 12, 14, 16, sekcja 6: `--print-config`, `--cache`, reguły z opcjami, `severity` warning/error i stopniowe wdrażanie; podział z prettierem i miejsce obok `bramka`.

## 11. Licencja

Stylelint — **MIT**: bez ograniczeń użycia komercyjnego, dowolna modyfikacja i redystrybucja. Wersja
17.15.0 na tym serwerze skupia się na regułach poprawności (v16+ usunął reguły stylistyczne); pakiety
konfiguracji i składni (stylelint-config-standard, postcss-scss) instaluje się osobno w projekcie.
