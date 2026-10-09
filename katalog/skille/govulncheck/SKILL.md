---
name: govulncheck
description: "Sprawdza kod i zależności projektu w języku Go pod kątem znanych podatności (CVE z bazy vuln.go.dev), a co ważniejsze — analizuje, czy podatny kod jest w ogóle WYWOŁYWANY przez Twój program (analiza dosięgalności), więc nie zalewa fałszywymi alarmami dla zależności, których podatna funkcja nigdy nie jest użyta. Użyj tego skilla ZAWSZE przed wydaniem projektu Go, po każdej zmianie w go.mod/go.sum, oraz gdy ktoś pyta „czy nasze zależności Go mają luki bezpieczeństwa” — to obowiązkowa bramka jakości dla działu „kod” w Danaco Nexus. Nie używaj do projektów spoza ekosystemu Go (tam osv-scanner) ani do skanowania obrazów kontenerów (trivy) czy sekretów w kodzie (gitleaks)."
---

# govulncheck — podatności w zależnościach Go z analizą dosięgalności

## 1. Do czego służy i kiedy sięgać

`govulncheck` to oficjalne narzędzie zespołu Go (moduł `golang.org/x/vuln`) do wykrywania znanych
podatności w module Go. Różni je od typowych skanerów CVE jedna kluczowa cecha: **analiza
dosięgalności (reachability)** na poziomie symboli. Skaner nie tylko sprawdza, czy `go.mod`
wymienia podatną wersję biblioteki — buduje graf wywołań całego programu i sprawdza, czy Twój
kod faktycznie **wywołuje** konkretną podatną funkcję. Skutek: projekt może zależeć (pośrednio,
przez inny pakiet) od dziesiątek modułów ze zgłoszonymi CVE, ale jeśli żadna podatna funkcja nie
jest wywoływana z Twojego kodu, `govulncheck` powie to wprost i nie zaśmieci raportu.

**Mocne strony:**
- Analiza dosięgalności redukuje szum: w teście na tym serwerze (przepis 2) moduł zależał od
  33 modułów ze zgłoszonymi podatnościami, ale tylko **1** była faktycznie wywoływana z kodu —
  to jest liczba, na której warto się skupić.
- Baza `vuln.go.dev` jest utrzymywana przez zespół Go i aktualizowana na bieżąco (sprawdzone: baza
  z 24.09.2026, dzień przed testem).
- Tryb `-mode binary` pozwala sprawdzić już **skompilowany** plik wykonywalny bez dostępu do
  kodu źródłowego — przydatne przy audycie artefaktów dostarczonych przez podwykonawcę.
- Kilka poziomów szczegółowości (`-scan symbol/package/module`) — od bardzo precyzyjnego po
  szybki "czy w ogóle coś jest nie tak".

**Kiedy NIE używać / czym zastąpić:**
- Projekt nie jest w Go (Python, JS, Rust…) — użyj `osv-scanner --recursive .`, który obsługuje
  wiele ekosystemów naraz (npm, PyPI, cargo, go.mod też, ale bez analizy dosięgalności).
- Audyt obrazu kontenera / systemu plików pod kątem pakietów systemowych (apt, apk) — `trivy`.
- Szukanie sekretów w kodzie — `gitleaks`. Lintowanie/martwy kod niebędący podatnością —
  `staticcheck`, `deadcode`, `golangci-lint`.
- `govulncheck` **nie wykryje** podatności we własnym kodzie, które nie są w bazie CVE (to nie
  jest analizator bezpieczeństwa statycznego typu semgrep) — łącz go z `semgrep`/`golangci-lint`
  dla pełnego obrazu.

## 2. Uruchamianie na serwerze Nexusa

### 2.1. Wersja i lokalizacja

```
$ govulncheck -version
Go: go1.26.0
Scanner: govulncheck@v1.8.0
DB: https://vuln.go.dev
DB updated: 2026-09-24 20:07:49 +0000 UTC
```

Polecenie `govulncheck` (ścieżka `/danaco-nexus/danaco-programs/bezpieczenstwo/govulncheck`) jest w `PATH`
przez `/danaco-nexus/danaco-programs/bin`. Kompilator Go używany do budowy grafu wywołań to
`/danaco-nexus/danaco-programs/kod/go/go/bin/go` (musi być też w `PATH`, bo `govulncheck` w trybie źródłowym
wewnętrznie woła `go build`/`go list`).

### 2.2. Sieć — WYMAGANA (inaczej niż gitleaks)

W przeciwieństwie do `gitleaks`, `govulncheck` **musi** mieć dostęp do sieci przy pierwszym
uruchomieniu (i przy każdym kolejnym, chyba że użyjesz lokalnej kopii bazy) — pobiera listę
znanych podatności z `https://vuln.go.dev`. Test na tym serwerze potwierdza działanie: pełny
skan z pobraniem świeżej bazy zajął 0,80 s (patrz przepis 9). W piaskownicy `run_program`
działa to bez dodatkowej konfiguracji, bo ruch wychodzący do adresów publicznych idzie przez
pośrednika automatycznie (zmienne `HTTP_PROXY`/`HTTPS_PROXY` ustawia sama piaskownica) —
`vuln.go.dev` to adres publiczny, więc jest dozwolony.

Dla pracy offline/bez zaufania do sieci zewnętrznej: flaga `-db file:///ścieżka/do/kopii-bazy`
pozwala wskazać lokalną kopię bazy (format taki jak `vulndb` — repozytorium git klonowane
lokalnie). Nie testowane na tym serwerze (brak lokalnej kopii bazy), ale to udokumentowany
mechanizm — próba z nieistniejącą ścieżką dała czytelny błąd `creating client: stat ...: no
such file or directory`, co potwierdza że flaga jest rozpoznawana i warta przygotowania na
przyszłość, jeśli Nexus zechce trzymać własne lustro bazy CVE.

### 2.3. Wywołanie przez `run_program`

- `polecenie`: `"govulncheck"`
- `argumenty`: np. `["-format", "json", "./..."]` albo domyślnie `["./..."]` dla tekstu
- `pliki`/`pliki_tekstowe`: kod projektu (jeśli nie jest już w katalogu roboczym zadania) —
  pamiętaj, że musi być kompletny moduł Go z `go.mod`, bo `govulncheck` w trybie źródłowym
  wymaga poprawnie rozwiązywalnego grafu zależności (czyli też `go.sum`, albo dostępu do sieci
  żeby go dociągnąć przez `go mod tidy`)
- `limit_s`: dla małych projektów wystarczy domyślne 600 s z zapasem (test: 0,6–0,8 s); dla
  bardzo dużych monorepo z tysiącami zależności podnieś ostrożnie
- Kod wyjścia: **3**, gdy znaleziono podatności wywoływane przez kod (potwierdzone testem —
  `echo $?` po skanie z realną podatnością zwróciło 3, nie 1); 0 = czysto. W `run_program`
  traktuj kod 3 jako "raport gotowy, są ustalenia", nie jako awarię wykonania.

## 3. Przegląd opcji

| Flaga | Znaczenie |
|---|---|
| `-mode source\|binary\|extract` | `source` (domyślny) analizuje kod źródłowy z pełnym grafem wywołań; `binary` analizuje skompilowany plik (mniej precyzyjne — brak analizy na poziomie symboli, patrz przepis 7); `extract` zapisuje pośredni wynik analizy do ponownego użycia |
| `-scan symbol\|package\|module` | `symbol` (domyślny, najdokładniejszy — dosięgalność funkcji); `package` — czy podatny **pakiet** jest zaimportowany, bez sprawdzania czy funkcja jest wołana (więcej fałszywych alarmów, ale szybsze); `module` — najgrubsza ziarnistość, wymaga wskazania modułu, nie wzorca pakietów |
| `-format text\|json\|sarif\|openvex` | `text` czytelny dla człowieka (domyślny); `json` strumień obiektów NDJSON do dalszej obróbki (przepis 3); `sarif`/`openvex` do integracji z narzędziami zgodności |
| `-show traces,color,version,verbose` | dodatkowe sekcje w wyjściu tekstowym — `verbose` pokazuje też podatności package-level bez pełnego śladu wywołań |
| `-db url` | adres bazy danych, domyślnie `https://vuln.go.dev`; wspiera `file://` dla lokalnej kopii |
| `-C dir` | zmień katalog roboczy przed uruchomieniem (odpowiednik `cd dir && govulncheck`) |
| `-tags lista` | tagi budowania Go (`-tags integration,linux`) — istotne, gdy podatny kod jest za flagą kompilacji |
| `-test` | analizuj też pliki `_test.go` (tylko tryb `source`) — podatności użyte tylko w testach normalnie są pomijane |
| `-json` | starszy odpowiednik `-format json` (zachowany dla zgodności) |

## 4. Przepisy

Przepisy 2, 3, 6 i 7 powtórzono 01.10.2026 na danaco-nexus (`govulncheck@v1.8.0`, Go 1.26.0, baza
z 01.10.2026 20:24 UTC, próbny moduł w `proby/mod2`); pozostałe pochodzą z 28.09.2026.

### Przepis 1 — projekt bez wywoływanych podatności

Moduł z `golang.org/x/text@v0.3.7` (wersja już załatana), wywołujący `language.Make`:
```
govulncheck ./...
```
Wynik: `No vulnerabilities found. Your code is affected by 0 vulnerabilities.` (ale informuje
osobno o 4 podatnościach w zaimportowanych pakietach i 31 w wymaganych modułach, niewywoływanych
— to normalne dla dużego drzewa zależności i nie jest powodem do alarmu). Czas: 0,80 s.

### Przepis 2 — realna podatność, faktycznie wywoływana (analiza dosięgalności w akcji)

Moduł z celowo starą wersją `golang.org/x/text@v0.3.0` i kodem wołającym
`language.Parse("en-US-u-va-posix")`:
```
govulncheck ./...
```
Wynik:
```
Vulnerability #1: GO-2021-0113
    Out-of-bounds read in golang.org/x/text/language
  Module: golang.org/x/text
    Found in: golang.org/x/text@v0.3.0
    Fixed in: golang.org/x/text@v0.3.7
    Example traces found:
      #1: main.go:9:28: mod2.main calls language.Parse

Your code is affected by 1 vulnerability from 1 module.
```
Powtórzone 01.10.2026: ten sam wynik, kod wyjścia **3**, czas ~1 s; dodatkowo „4 vulnerabilities in
packages you import and 32 … in modules you require” (niewywoływane). Ślad wywołania (`Example traces`) pokazuje dokładnie **którą linię** poprawić — to jest
przewaga nad zwykłymi skanerami CVE, które tylko powiedzą "masz starą wersję pakietu".

### Przepis 3 — raport JSON (NDJSON — strumień obiektów, nie jedna tablica)

```
govulncheck -format json ./... > wynik.json
```
Wynik: plik ~400 KB (dla drzewa z ~30 modułami-zależnościami — JSON zawiera pełny SBOM),
osobne obiekty JSON po kolei: `config` (wersje narzędzia/bazy/Go), `SBOM` (lista modułów),
kolejne `finding` dla każdej wykrytej podatności. **Ważne dla parsowania w kodzie agenta:**
to NIE jest jeden dokument JSON ani JSON Lines z jednym obiektem na linię — trzeba czytać
strumieniowo (`json.RawDecoder` w Go, albo w Pythonie dekodować wielokrotnie
`json.JSONDecoder().raw_decode()` w pętli), zwykłe `json.loads()` na całym pliku rzuci błąd.

### Przepis 4 — `-scan package` (szybsze, mniej precyzyjne)

```
govulncheck -scan package ./...
```
Wynik: `Your code may be affected by 5 vulnerabilities` (zamiast dokładnego "1 vulnerability" z
trybu `symbol`) — bo ten tryb sprawdza tylko import pakietu, nie wywołanie konkretnej funkcji.
Czas: 0,25 s (szybciej niż domyślny `symbol`, bo bez budowania pełnego grafu wywołań). Dobry
kompromis do szybkiej bramki pre-commit, gdy pełny `symbol`-scan jest za wolny na dużym repo.

### Przepis 5 — `-scan module` wymaga innego formatu argumentów

```
govulncheck -scan module ./...
```
Wynik: błąd `patterns are not accepted for module only scanning` — `-scan module` **nie**
przyjmuje wzorców pakietów (`./...`), tylko samą ścieżkę modułu bez argumentu albo z `-C`.
Pułapka: nie kopiuj mechanicznie `./...` między trybami skanowania.

### Przepis 6 — `-show verbose`

```
govulncheck -show verbose ./...
```
Wynik: dodatkowa sekcja z podatnościami na poziomie pakietu/modułu (te "niewywoływane"),
opisanymi tym samym formatem co główne trafienia — przydatne przy audycie, gdzie trzeba pokazać
*pełny* obraz ryzyka zależności, nie tylko to, co jest aktualnie wywoływane (bo kod może zacząć
wołać tę funkcję w przyszłości).

### Przepis 7 — `-mode binary` (audyt skompilowanego pliku)

```
go build -o app.bin .
govulncheck -mode binary app.bin
```
Wynik: to samo trafienie `GO-2021-0113`, ale sekcja `Vulnerable symbols found` zamiast
`Example traces found` (brak numerów linii — binarka nie ma informacji o miejscu wywołania w
źródle, tylko o tym, że podatny symbol jest w ogóle zlinkowany i osiągalny). Przydatne przy
audycie dostarczonego przez podwykonawcę pliku wykonywalnego bez dostępu do repozytorium.

### Przepis 8 — błąd przy niedostępnej bazie (`-db`)

```
govulncheck -db file:///nieistnieje ./...
```
Wynik: `creating client: stat /nieistnieje: no such file or directory` — czytelny błąd,
potwierdza że `-db file://` jest właściwym mechanizmem na lokalne/offline lustro bazy CVE, gdyby
Nexus zdecydował się nie polegać na sieci zewnętrznej przy każdym skanie.

### Przepis 9 — czas pełnego przebiegu z pobraniem świeżej bazy

```
time govulncheck ./...
```
Wynik: `0.80s elapsed, 223% CPU (wielowątkowo), 305 MB szczytowej pamięci`. Dla typowego modułu
Go w Danaco (dziesiątki-setki zależności) to rząd wielkości poniżej sekundy do kilku sekund —
`nice`/`ionice` niepotrzebne, narzędzie nie jest ciężkie obliczeniowo.

### Przepis 10 — `-C` (uruchomienie z zewnątrz katalogu modułu)

```
govulncheck -C mod2 ./...
```
Wynik: identyczny raport jak przepis 2, uruchomiony bez `cd`. Przydatne w `run_program`, gdy
katalog roboczy zadania zawiera wiele modułów obok siebie (monorepo) i nie chcesz zmieniać
katalogu bieżącego skryptu dla każdego z nich osobno.

### Przepis 11 — `-test` (analiza plików `_test.go`)

Dodano `main_test.go` wołający ten sam podatny `language.Parse`:
```
govulncheck -test ./...
```
Wynik: to samo trafienie `GO-2021-0113`, tym razem ze śladu w kodzie testowym uwzględnione w
analizie. Bez `-test` wywołania z plików `_test.go` są pomijane — dla Danaco warto włączać
`-test` w pełnym audycie przed wydaniem (podatność w kodzie testowym też jest ryzykiem, np. gdy
testy uruchamiają się na współdzielonym CI z dostępem do sieci), ale pomijać w szybkiej bramce
pre-commit (mniej szumu, szybciej).

### Przepis 12 — `-tags` (kod za flagą kompilacji)

Dodano plik `extra.go` z `//go:build extra`, wołający tę samą podatną funkcję, ale tylko gdy
tag budowania `extra` jest aktywny:
```
govulncheck -tags extra ./...
```
Wynik: trafienie `GO-2021-0113` pojawia się teraz **dwukrotnie** (raz z `main.go`, raz z
`extra.go`) — bez `-tags extra` plik `extra.go` w ogóle nie wchodzi do kompilacji i jego
wywołanie byłoby niewidoczne dla skanera. **Pułapka dla Danaco:** jeśli projekt Go używa
build tagów do włączania funkcji specyficznych dla środowiska (np. `//go:build produkcja`),
bramka CI musi uruchamiać `govulncheck` z **każdym** zestawem tagów używanym w wydaniu, inaczej
część kodu nigdy nie zostanie przeanalizowana.

## 4a. Od raportu do naprawy — proces z decyzjami (sprawdzone 01.10.2026)

Kod wyjścia: **0** — nic wywoływanego; **3** — są podatności wywoływane z kodu (bramka CI ma
odpadać na 3); inny — błąd narzędzia (sieć, moduł się nie buduje).

1. **Wywoływane (sekcja „Symbol Results”, ślad z linią)** — naprawiasz w tym wydaniu. Podnieś moduł
   do wersji z „Fixed in” albo nowszej i sprawdź ponownie:
   ```bash
   go get golang.org/x/text@v0.3.7 && go mod tidy && govulncheck ./...   # kod 0
   go get golang.org/x/text@latest && go mod tidy                       # v0.42.0
   go build ./... && go test ./...                                      # aktualizacja nie zepsuła kodu
   ```
   Wybór wersji: minimalna z „Fixed in” — najmniejsze ryzyko zmian API (łatka w obrębie tej samej
   wersji głównej); najnowsza — gdy i tak aktualizujesz zależności. Skok wersji głównej (`/v2`) to
   zmiana kodu, nie łatka.
2. **Importowane/wymagane, ale niewywoływane** (`-show verbose`) — do planu aktualizacji, nie blokują
   wydania. Wyjątek: kod wywołuje funkcję przez refleksję albo wtyczki — analiza dosięgalności tego
   nie widzi.
3. **Biblioteka standardowa (`stdlib@go1.26`)** — naprawia się wersją Go, nie `go get`.
   **Ustalenie z 01.10.2026:** po podniesieniu `x/text` do najnowszej wersji zostało 30
   niewywoływanych podatności `stdlib@go1.26` z poprawkami w `go1.26.1`…`go1.26.6` — bo Go na
   serwerze (`/danaco-nexus/danaco-programs/kod/go`) to **go1.26.0**. Każdy program budowany tym kompilatorem
   dziedziczy te podatności. Skan i budowa z łatanym toolchainem:
   ```bash
   GOTOOLCHAIN=go1.26.6 go version          # pobiera toolchain do $GOMODCACHE (~5 s), go1.26.6
   GOTOOLCHAIN=go1.26.6 govulncheck ./...   # „No vulnerabilities found.”, kod 0
   ```
   Na stałe w projekcie: dyrektywa `toolchain go1.26.6` w `go.mod` (przy `GOTOOLCHAIN=auto`, które
   jest domyślne na serwerze, `go` sam pobierze tę wersję). Przed użyciem w budowie wydania wczytaj
   zmienne (`. /etc/profile.d/51-danaco-cache.sh`) — `GOMODCACHE`, `GOCACHE` wskazują
   `/danaco-nexus/danaco-cache`.
4. **Artefakt binarny od podwykonawcy** — `govulncheck -mode binary app` (sprawdzone: to samo
   `GO-2021-0113`, kod 3, bez numerów linii) — wynik do zgłoszenia dostawcy z wersją „Fixed in”.

Liczenie wyników w automatyzacji: JSON to strumień obiektów (przepis 3). Sprawdzone: 219 obiektów,
43 `finding`; wywoływane to te, których pierwszy element `trace` ma pole `function`
(`GO-2021-0113`), pozostałe 36 identyfikatorów ma tylko `package`/`module`. Data bazy:
`config.db_last_modified`.

## 5. Jakość, wydajność, limity i typowe błędy

- **Stara wersja Go = podatności stdlib** w każdym zbudowanym programie (sekcja 4a, punkt 3).
- **Zależność od sieci:** jeśli pośrednik sieciowy piaskownicy blokuje `vuln.go.dev` (np. z
  powodu awarii pośrednika), `govulncheck` **nie zadziała w ogóle**, nawet dla projektu bez
  żadnych zależności — to jego jedyny twardy wymóg poza kompilatorem Go. Przy diagnozowaniu
  "govulncheck nic nie zwraca / wisi" sprawdź najpierw dostęp do sieci, nie kod projektu.
- **Wymaga poprawnego modułu Go:** `go.mod` musi się rozwiązywać (jeśli brakuje `go.sum` albo
  zależności nie są ściągnięte, `govulncheck` sam wywoła odpowiedniki `go build`/`go list` i
  pociągnie brakujące moduły z sieci — to wydłuża pierwszy przebieg).
- **Fałszywe poczucie bezpieczeństwa:** "0 vulnerabilities" znaczy tylko "nic w bazie
  `vuln.go.dev` dla obecnie wywoływanego kodu" — nie znaczy "kod jest bezpieczny". To skaner
  znanych CVE, nie analiza statyczna podatności (do tego `semgrep`).
- **`-scan module` wymaga innej składni argumentów** niż `symbol`/`package` — patrz przepis 5.
- **Duże monorepo:** dla wielu modułów w jednym repo uruchamiaj `govulncheck` osobno per moduł
  (z `-C ścieżka/do/modułu`) albo z poziomu katalogu z `go.work`, jeśli używacie workspace Go.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Bramka pełnego audytu Go przed wydaniem:** `gofmt -l .` (formatowanie) → `go vet ./...` →
  `golangci-lint run` → `govulncheck ./...` → `gitleaks git .` → `deadcode ./...`. Każdy krok
  osobny raport, agent zestawia jedną listę ustaleń.
- **Weryfikacja wyniku:** sprawdzaj kod wyjścia (0/3) i, przy formacie JSON, licz obiekty typu
  `finding` w strumieniu (dekoduj wielokrotnie, patrz przepis 3) zamiast parsować tekst — tekst
  konsolowy (liczby w zdaniach typu "Your code is affected by N vulnerabilities") nie jest
  stabilnym kontraktem między wersjami.
- **Uzupełnienie o zależności spoza Go** (np. frontend w tym samym repo): dopnij `osv-scanner
  --recursive .`, które obejmie `package-lock.json`/`requirements.txt` obok `go.mod`.
- **Śledzenie w czasie:** zapisuj `-format json` do pliku z datą w nazwie i porównuj między
  wydaniami — spadek/wzrost liczby dosięgalnych podatności to konkretna metryka jakości kodu.

## 7. Licencja

`govulncheck` i baza `vuln.go.dev` są częścią projektu Go, licencja **BSD 3-Clause** (taka sama
jak sam kompilator Go) — pełna swoboda użycia komercyjnego i wewnętrznego.
