---
name: golangci-lint
description: "golangci-lint 2.13.2 — uruchamia naraz dziesiątki linterów Go (117 dostępnych; domyślnie errcheck, govet, staticcheck, unused, ineffassign; włączalne gosec, revive, gocritic i inne) sterowanych plikiem `.golangci.yml` w formacie v2, z `--fix`, formaterami (`golangci-lint fmt`) i pamięcią podręczną. Sięgaj po ten skill przy „przejrzyj kod Go pod kątem błędów i stylu\", „lint Go w CI/przed scaleniem\", „włącz staticcheck/gosec/revive\", „tylko nowe ustalenia względem main\", „konfiguracja .golangci.yml v2\". UWAGA: flagi `--enable-all`/`--disable-all` z v1 zostały USUNIĘTE — zestaw linterów ustawia się w `.golangci.yml`."
license: golangci-lint — GPL-3.0 (narzędzie); poszczególne lintery na własnych licencjach permisywnych.
---

# golangci-lint — agregator linterów Go

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`golangci-lint` uruchamia wiele analizatorów kodu Go jednym poleceniem, zbiera ich ustalenia w spójny
raport z lokalizacją `plik:linia:kolumna` i przyspiesza kolejne przebiegi własną pamięcią podręczną. To
główne narzędzie kontroli jakości kodu Go na tym serwerze — znacznie szersze niż wbudowany `go vet`.

**Mocne strony na tym serwerze:**
- 117 linterów w jednym przebiegu: od wykrywania błędów (`errcheck`, `staticcheck`, `gosec`) po styl
  (`revive`, `gocritic`, `wsl`).
- Konfiguracja projektu w `.golangci.yml` (format v2), z białą (`default: none`) i czarną (`default: all`) listą.
- `--new-from-rev` ogranicza ustalenia do zmian względem rewizji git — czysty przegląd PR bez starego długu.
- Wyjście JSON (`--output.json.path`) do agregacji z innymi narzędziami bramki.
- Formatery (`golangci-lint fmt`) i częściowy `--fix`.

**Kiedy NIE używać i czym zastąpić:**
- **Szybka bramka po zmianie** → `bramka` (uruchamia `go vet` + testy dotknięte zmianą); golangci-lint to
  cięższy, pełny lint — komplementarny, nie zastępczy (sekcja 6).
- **Sam błąd kompilacji/typów** → `go build`/`go vet`; golangci-lint zakłada, że moduł się buduje.
- **Inne języki** → `ruff` (Python), `oxlint`/`eslint` (JS/TS), `clippy` (Rust); golangci-lint jest wyłącznie dla Go.
- **Podatności zależności** → `govulncheck`; golangci-lint analizuje kod projektu, nie CVE w bibliotekach.

**Rola w utrzymaniu jakości Go na tym serwerze.** golangci-lint jest tu „ciężkim" filarem bramki kodu Go:
tam, gdzie `bramka` w trybie szybkim puszcza jedynie `go vet` (podstawowe, szybkie kontrole) i testy
dotknięte zmianą, golangci-lint dokłada dziesiątki analizatorów, których vet nie ma — `staticcheck`
(najbogatszy zestaw reguł poprawności), `gosec` (bezpieczeństwo), `revive`/`gocritic` (styl i diagnostyka).
Praktyczny podział: `bramka` po każdej zmianie (sekundy, poprawność), golangci-lint przed scaleniem i w CI
(pełny lint). Konfiguracja `.golangci.yml` jest wersjonowana w repozytorium, więc cały zespół i CI widzą
ten sam zestaw reguł — to ona, a nie flagi w wywołaniu, definiuje profil jakości projektu.

## 2. Ścieżki na serwerze

```
golangci-lint --version   # golangci-lint has version 2.13.2 built with go1.27.0 … 2026-08-27
command -v golangci-lint    # /danaco-nexus/danaco-programs/kod/go/golangci-lint/golangci-lint
go version                  # go version go1.26.0 linux/amd64
```

Binarka w `/danaco-nexus/danaco-programs/kod/go/golangci-lint/`, na PATH przez `sciezki.sh`. Wymaga działającego Go (1.26.0 na serwerze) do analizy typów — samo narzędzie zbudowano nowszym go1.27.0, ale analizuje kod pod wersję Go zadeklarowaną w `go.mod` modułu, nie pod wersję kompilatora narzędzia. Rejestr: `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, dział `kod`,
próba `golangci-lint --version`. Praca headless, CPU; analiza lokalna na pobranych zależnościach modułu.

**Pułapka wersji 2 (kluczowa):** flagi `--enable-all`/`--disable-all` z v1.x **zostały USUNIĘTE**:
```
golangci-lint run --enable-all ./...      # BŁĄD: unknown flag: --enable-all
```
Odpowiednik w v2 to konfiguracja: `linters.default: all` (= dawne `--enable-all`) albo `default: none`
(= `--disable-all`). Zawsze steruj zestawem przez `.golangci.yml`, nie flagami.

## 3. Pliki tymczasowe i cache

- **Pamięć podręczna** przyspiesza kolejne przebiegi. Domyślnie w `$XDG_CACHE_HOME` / `~/.cache`, ale `~`
  jest zamknięty do zapisu — ustaw `GOLANGCI_LINT_CACHE=/danaco-nexus/danaco-cache/konta/$USER/go/gcicache` (oraz
  `GOCACHE`/`GOPATH` w `/danaco-nexus/danaco-cache/konta/$USER/go`), inaczej pierwsze uruchomienie może zgłosić błąd
  zapisu cache. Zmienne wczytaj z `/etc/profile.d/51-danaco-cache.sh`, jeśli sesja ich nie ma.
- **`.golangci.yml`** (format v2, `version: "2"`) to jedyny plik konfiguracyjny w projekcie — wersjonowany
  w repozytorium, wspólny dla zespołu i CI.
- Próby, wyniki JSON i moduły testowe trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nie w projekcie ani `~`.
- Analiza czysto lokalna; jeśli moduł ma niedociągnięte zależności, golangci-lint wywoła odpowiednik
  `go build`, co może pośrednio wymagać sieci (jak każde budowanie modułu).
- Cache jest zależny od wersji Go, wersji golangci-lint i treści plików — po aktualizacji którejkolwiek
  wersji pierwszy przebieg znów się „rozgrzewa". `golangci-lint cache clean` czyści go, gdy podejrzewasz
  nieaktualne wyniki; `cache status` pokazuje jego rozmiar i lokalizację.
- Analiza wymaga, by moduł się budował: golangci-lint parsuje i typuje kod jak kompilator, więc błąd
  składni/typów zatrzyma lint z komunikatem budowania, a nie z ustaleniami linterów.

## 4. Przegląd opcji i konfiguracji

| Element | Znaczenie |
|---|---|
| `golangci-lint run [ścieżki]` | analiza (bez ścieżki: bieżący katalog; `./...` rekurencyjnie) |
| `golangci-lint fmt [ścieżki]` | formatery (gofmt/gofumpt/goimports wg konfiguracji) |
| `golangci-lint linters` | lista linterów włączonych/wyłączonych przy bieżącej konfiguracji |
| `golangci-lint help linters` | wszystkie 117 z opisem i znacznikiem `[auto-fix]` |
| `golangci-lint config verify` | walidacja `.golangci.yml` |
| `--fix` | automatyczna naprawa dla linterów, które ją wspierają (nie wszystkie!) |
| `--new-from-rev=REV` | tylko ustalenia w zmianach od rewizji (`HEAD`, `origin/main`) |
| `--output.json.path=PLIK` | wynik JSON (v2: `--output.<format>.path`, nie stare `--out-format`) |
| `--timeout` | limit czasu całej analizy |
| `.golangci.yml` `linters.default` | `none`/`all`/`standard` + `enable`/`disable` + `settings` per-linter |

Domyślnie (bez pliku) włączone tylko: `errcheck`, `govet`, `ineffassign`, `staticcheck`, `unused` —
konserwatywny podzbiór. Dla realnej bramki jakości warto świadomie rozszerzyć (przepisy 4, 7).

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026; zestaw usterek 28.09.2026)

Moduł próbny: `go.mod` (`module przyklad`, `go 1.26`) + `main.go` z niesprawdzonym błędem `f.Close()`.

### Przepis 1. Czysty przebieg zestawu domyślnego
```bash
golangci-lint run ./...
```
Na czystym module: `0 issues` w kilka sekund (pierwszy przebieg zdominowany rozgrzaniem cache, nie samym
kodem). Bez `.golangci.yml` działa konserwatywny podzbiór 5 linterów. To punkt wyjścia — potwierdza, że
narzędzie widzi moduł i się buduje.

### Przepis 2. Realne usterki jednym poleceniem
```bash
golangci-lint run ./...
```
Sprawdzono: na pliku z `f, _ := os.Open(...)` + niesprawdzonym `f.Close()` narzędzie zgłasza
`main.go:13:9: Error return value of 'f.Close' is not checked (errcheck)` i kończy **kodem 1**. errcheck,
ineffassign i unused łapią trzy różne klasy błędów naraz, z precyzyjną lokalizacją `plik:linia:kolumna` —
jedno polecenie zamiast trzech osobnych narzędzi.

### Przepis 3. Wyjście JSON do agregacji
```bash
golangci-lint run ./... --output.json.path=wynik.json
jq '.Issues | length' wynik.json
```
JSON z listą `Issues` (każde: linter, pozycja, tekst) — gotowe do złożenia z `gitleaks`/`govulncheck` w
jeden raport bramki. W v2 formaty wyjścia idą przez `--output.<format>.path` (np. `--output.json.path`,
`--output.checkstyle.path`), nie przez dawne `--out-format`. Struktura JSON zawiera obok `Issues`
także `Report` (które lintery zadziałały, które pominięto) — przy diagnozie „czemu ten linter nic nie
zgłasza" sprawdź, czy w ogóle był uruchomiony. Wartość `stdout` jako ścieżka kieruje dany format na
standardowe wyjście zamiast do pliku, co upraszcza wpięcie w potok bez plików pośrednich.

### Przepis 4. Rozszerzenie zestawu przez `.golangci.yml`
```yaml
version: "2"
linters:
  enable:
    - staticcheck
    - gosec
    - revive
    - gocritic
```
Sprawdzono: po włączeniu revive doszło ustalenie stylu (np. `package-comments: should have a package
comment (revive)`), którego konserwatywny domyślny zestaw w ogóle nie sprawdza. `gosec` dodaje reguły
bezpieczeństwa, `gocritic` diagnostykę wydajności/stylu. Tu dobiera się profil jakości pod projekt. staticcheck sam w
sobie zastępuje kilka starszych, osobnych narzędzi (gosimple, unused, stylecheck zostały w nim scalone),
więc jego włączenie to największy pojedynczy skok w zakresie kontroli poprawności. Nazwy linterów bierz z
`help linters` — część zmieniła nazwy między v1 a v2 (np. dawne `golint` jest zastąpione przez `revive`).

### Przepis 5. Biała lista (`default: none`) i czarna lista (`default: all`)
```yaml
linters: { default: none, enable: [errcheck] }          # tylko jeden linter
linters: { default: all, disable: [exhaustruct, wsl] }   # wszystkie oprócz wyjątków
```
Sprawdzono: `default: all` (~pełne 117) na małym module dał ustalenia z ośmiu linterów naraz w ~1,2 s —
pokazuje, jak surowy staje się kod pod pełną kontrolą. Część linterów (`wsl` — styl odstępów,
`gochecknoglobals`) jest bardzo rygorystyczna stylistycznie; włączaj je świadomie, nie hurtowo. Strategia
wprowadzania w istniejącym projekcie: zacznij od `default: standard` albo wąskiej białej listy
sprawdzonych linterów poprawności, ustal `.golangci.yml`, przejdź istniejące ustalenia, i dopiero potem
rozważ dokładanie linterów stylu — inaczej pierwszy przebieg `default: all` zasypie setkami ustaleń, z
których większość to kwestia gustu, nie błędy.

### Przepis 6. `--fix` nie zawsze coś zmienia (pułapka)
```bash
cp main.go main.go.bak
golangci-lint run --fix ./...
diff main.go main.go.bak && echo "bez zmian"
```
**Nie zakładaj, że `--fix` naprawi wszystko.** Auto-fix ma tylko część linterów (oznaczone `[auto-fix]` w
`help linters`, np. część `staticcheck`, `copyloopvar`); errcheck/unused zwykle nie. Zawsze sprawdź
`git diff` po `--fix`, zanim zgłosisz „naprawione automatycznie".

### Przepis 7. Tylko nowe ustalenia względem gałęzi (`--new-from-rev`)
```bash
golangci-lint run --new-from-rev=origin/main ./...
```
Filtruje ustalenia do linii **zmienionych** względem rewizji — do przeglądu PR bez zalewu starym długiem
z całego repozytorium. Idealne do bramki „nie dodawaj nowych problemów", gdy istniejący kod jeszcze nie
przeszedł pełnego linta. W CI porównuj z `origin/main`, lokalnie z `HEAD`.

### Przepis 8. Ustawienia per-linter (`linters.settings`)
```yaml
version: "2"
linters:
  default: none
  enable: [revive, gosec]
  settings:
    gosec:
      excludes: [G104]        # wyłącz konkretną regułę gosec
    revive:
      rules:
        - name: exported      # wymagaj komentarzy przy eksportowanych symbolach
```
`linters.settings.<linter>` dostraja pojedyncze reguły bez wyłączania całego lintera — np. wyciszenie
jednej reguły `gosec`, która jest zbyt hałaśliwa, przy zachowaniu reszty. To sposób na dopasowanie do
konwencji projektu zamiast wyłączania hurtem.

### Przepis 9. Formatowanie kodu (`golangci-lint fmt`)
```bash
golangci-lint fmt ./...
```
Sprawdzono: `fmt` stosuje formatery skonfigurowane w `.golangci.yml` (gofmt/gofumpt/goimports) — porządkuje
odstępy, importy, wcięcia. Osobne od `run` (analiza). W potoku: najpierw `fmt` (formatowanie), potem `run`
(analiza), żeby lint nie zgłaszał problemów formatowania, które formater i tak naprawi. `fmt` zmienia
pliki w miejscu, więc uruchamiaj go na czystym drzewie git (albo po commicie), żeby `git diff` pokazał
wyłącznie zmiany formatera. W CI zwykle sprawdza się tylko, czy `fmt` niczego by nie zmienił (drzewo już
sformatowane), zamiast formatować w locie.

### Przepis 10. Walidacja konfiguracji i przegląd aktywnych linterów
```bash
golangci-lint config verify           # sprawdź poprawność .golangci.yml
golangci-lint linters                 # co jest włączone/wyłączone przy tej konfiguracji
```
`config verify` łapie literówki i nieznane klucze w `.golangci.yml` (v2 ma inny schemat niż v1 — częste
źródło błędów po migracji). `linters` pokazuje realnie aktywny zestaw, żeby nie zgadywać, co się uruchomi.

### Przepis 11. Wybór/ograniczenie w wierszu poleceń (`--enable-only`, ścieżki)
```bash
golangci-lint run --enable-only=errcheck,govet ./wewnętrzny/...
```
Do jednorazowego zawężenia (bez zmiany `.golangci.yml`) użyj `--enable-only` na wskazanym zestawie i podaj
konkretne ścieżki zamiast `./...`. Przydatne, gdy chcesz szybko sprawdzić jeden pakiet jednym linterem,
nie uruchamiając całego profilu na całym repozytorium.

### Przepis 12. Pełny profil jakości przed scaleniem
```bash
golangci-lint fmt ./... && golangci-lint run --new-from-rev=origin/main ./...
```
Typowy krok przed scaleniem: sformatuj, potem sprawdź tylko nowe ustalenia względem gałęzi głównej.
Połącz z `bramka --przed-scaleniem` (testy + pokrycie) — golangci-lint pokrywa lint, bramka poprawność.

### Przepis 13. Wyjście dla systemów CI (checkstyle, wiele formatów)
```bash
golangci-lint run ./... --output.checkstyle.path=raport.xml --output.text.path=stdout
```
Format `checkstyle` (XML) czytają systemy przeglądu kodu i CI (GitLab, Jenkins), pokazując ustalenia jako
adnotacje przy zmienionych liniach. W v2 można podać kilka wyjść naraz (`--output.text.path=stdout` do
logu + `--output.checkstyle.path=plik` dla CI) — jeden przebieg zasila i człowieka, i maszynę.

### Przepis 14. Wykluczenia ścieżek i reguł (`.golangci.yml`)
```yaml
version: "2"
linters:
  exclusions:
    paths:
      - ".*_gen\.go$"        # pomiń kod generowany
      - "vendor/"
    rules:
      - path: "_test\.go"
        linters: [errcheck]    # w testach nie wymagaj sprawdzania każdego błędu
```
Sekcja `exclusions` (v2) wyłącza całe ścieżki (kod generowany, `vendor/`) albo konkretne lintery na
wybranych plikach (np. luźniejsze reguły w testach). To sposób na uniknięcie fałszywych ustaleń w kodzie,
którego i tak nie utrzymujesz ręcznie, bez wyłączania lintera globalnie.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `bramka` | **komplementarne**: bramka w trybie szybkim uruchamia `go vet` + `go test` na pakietach dotkniętych zmianą; golangci-lint to pełny, cięższy lint (staticcheck, gosec, revive…), którego bramka nie robi. W CI: golangci-lint na lint, bramka na testy/pokrycie |
| `go`/`go vet` | golangci-lint wymaga działającego Go; `go vet` to podzbiór tego, co robi govet w agregatorze |
| `govulncheck` | podatności zależności — osobno od analizy kodu golangci-lint |
| `gitleaks` | sekrety w repo — trzeci filar bramki jakości obok lint i testów |
| `jq` | agregacja `--output.json.path` z innymi raportami (przepis 3) |
| `git` | `--new-from-rev` filtruje do zmian; `difft` do przeglądu samej zmiany |
| `lefthook`/haki | golangci-lint jako hak pre-commit/pre-push obok bramki |

Praktyczny układ bramki Go w projekcie Danaco: `.golangci.yml` (`version: "2"`, sprawdzony zestaw
poprawności plus wybrane reguły stylu) wersjonowany w repo; hak pre-push (lefthook) uruchamia
`golangci-lint run --new-from-rev=origin/main` oraz `bramka`; CI na gałęzi głównej uruchamia pełny
`golangci-lint run ./...`, `bramka --pelna`, `govulncheck` i `gitleaks`. Każde narzędzie pokrywa inny
wymiar (lint / testy / podatności / sekrety), a golangci-lint odpowiada za najszerszą warstwę statycznej
analizy poprawności i stylu kodu Go.

## 7. Wydajność

- Pierwszy przebieg na projekcie jest zdominowany **rozgrzaniem cache** (parsowanie, analiza typów);
  kolejne są znacznie szybsze dzięki `GOLANGCI_LINT_CACHE`. Ustaw cache w `/danaco-nexus/danaco-cache/konta/$USER`, bo `~` jest zamknięty.
- Liczba linterów wprost przekłada się na czas: domyślne 5 jest szybkie, `default: all` (~117) wolniejsze
  (na małym module ~1,2 s, na dużym repozytorium licz się z minutami — podnieś `--timeout`).
- Niektóre lintery są kosztowniejsze (analiza przepływu, duplikaty) — jeśli czas przeszkadza, wyłącz
  najcięższe w `.golangci.yml`, zamiast rezygnować z całości.
- Do szybkiej pętli deweloperskiej używaj `--new-from-rev` (mniej ustaleń do policzenia i wyświetlenia)
  albo węższego zestawu; pełny profil zostaw na CI/przed scaleniem.
- Równoległość: golangci-lint domyślnie używa wielu rdzeni (`--concurrency` steruje liczbą); na
  współdzielonej maszynie z ciężkim procesem (blender, sd-cpp) ogranicz ją, by nie rywalizować o CPU.
- Najdroższy jest zwykle pierwszy przebieg po zmianie wersji Go/narzędzia (pełne przeanalizowanie i
  zbudowanie cache typów); w stabilnym środowisku kolejne linty tego samego repo są znacznie szybsze.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `unknown flag: --enable-all` / `--disable-all` | flagi z v1 usunięte w v2 | `linters.default: all`/`none` w `.golangci.yml` (sekcja 2) |
| błąd zapisu cache przy pierwszym przebiegu | `~` zamknięty do zapisu | `GOLANGCI_LINT_CACHE=/danaco-nexus/danaco-cache/konta/$USER/go/gcicache` |
| `--out-format` nie działa | v2 zmieniło format wyjścia | `--output.<format>.path=…` (przepis 3) |
| błędy „cannot find package"/typów | moduł się nie buduje / brak zależności | najpierw `go build ./...`, dociągnij zależności |
| `.golangci.yml` ignorowany / błąd schematu | plik w formacie v1 albo literówka | `version: "2"` + `config verify` (przepis 10) |
| `--fix` „nic nie naprawił" | dany linter nie ma auto-fix | sprawdź `[auto-fix]` w `help linters`; napraw ręcznie (przepis 6) |
| analiza trwa bardzo długo | `default: all` na dużym repo | zawęź zestaw / `--new-from-rev` / podnieś `--timeout` |
| zalew ustaleń stylistycznych | włączone rygorystyczne lintery (`wsl`) | wyłącz je świadomie w `disable` (przepis 5) |
| linter milczy, choć powinien coś zgłosić | nie był uruchomiony (poza zestawem albo pominięty) | sprawdź `linters` i sekcję `Report` w JSON (przepisy 3, 10) |

## 9. Checklista

- [ ] `.golangci.yml` w formacie `version: "2"`; zestaw przez `default`/`enable`/`disable`, nie flagami v1.
- [ ] `GOLANGCI_LINT_CACHE`/`GOCACHE`/`GOPATH` w `/danaco-nexus/danaco-cache/konta/$USER` (nie w `~`).
- [ ] Moduł się buduje (`go build ./...`) przed lintem.
- [ ] Do PR: `--new-from-rev=origin/main` (tylko nowe ustalenia).
- [ ] `--fix` zweryfikowany `git diff` (nie wszystko ma auto-fix).
- [ ] Potok: `fmt` → `run`; golangci-lint (lint) obok `bramka` (testy/pokrycie).
- [ ] `config verify` po zmianie konfiguracji; `linters` do sprawdzenia aktywnego zestawu.
- [ ] `config verify` po każdej zmianie `.golangci.yml`; `golangci-lint linters` do potwierdzenia zestawu.
- [ ] Próby i moduły testowe w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **Podstawa (10 min).** Przepisy 1–2: `run ./...`, czytanie ustaleń `plik:linia:kolumna`, kod wyjścia.
2. **Konfiguracja v2.** Sekcja 2, przepisy 4–5: `.golangci.yml`, `default: none/all`, pułapka usuniętych flag.
3. **Dostrajanie.** Przepisy 8, 10: `settings` per-linter, `config verify`, `linters`.
4. **Przepływ pracy.** Przepisy 7, 9, 12: `--new-from-rev`, `fmt`, profil przed scaleniem.
5. **Automatyzacja i CI.** Przepisy 3, 6, 11, 13–14: JSON/checkstyle, pułapka `--fix`, `--enable-only`, wykluczenia ścieżek/reguł; agregacja z innymi narzędziami.
6. **Miejsce w potoku.** Sekcja 6: golangci-lint (pełny lint) obok `bramka` (`go vet`+testy), `govulncheck`,
   `gitleaks`; haki i CI.

## 11. Licencja

golangci-lint (narzędzie) — **GPL-3.0**: swobodne użycie do analizy własnego i cudzego kodu; poszczególne
lintery, które agreguje (staticcheck, revive, gosec…), mają własne licencje (głównie MIT/BSD). Użycie do
kontroli jakości kodu komercyjnego jest bez ograniczeń — GPL dotyczy dystrybucji samego golangci-lint,
nie kodu, który analizuje. Wersja 2.13.2 na tym serwerze obejmuje 117 linterów i format konfiguracji v2.
