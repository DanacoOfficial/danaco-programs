---
name: codeql
description: "CodeQL 2.27.1 — narzędzie GitHuba do analizy statycznej i śledzenia przepływu danych w kodzie (15 języków wbudowanych, w tym Python, JavaScript/TypeScript, Java, C#, Go, C++, Ruby, Rust, Swift, Actions), z gotowymi pakietami zapytań bezpieczeństwa (CWE) i wynikiem w formacie SARIF/CSV do integracji z resztą narzędzi. Sięgaj po ten skill, gdy trzeba znaleźć konkretną klasę podatności (wstrzyknięcie polecenia, SQL, XSS, twarde hasła, niebezpieczna deserializacja...) w kodzie źródłowym przez faktyczne śledzenie przepływu danych (nie tylko wzorce tekstowe jak `semgrep`), zbudować bazę danych kodu do wielokrotnego odpytywania, albo wygenerować raport SARIF do dalszej integracji. WAŻNE OGRANICZENIE LICENCYJNE: bezpłatne użycie CodeQL jest ograniczone do kodu open source (licencja OSI) i celów demonstracyjnych/badawczych — analiza zamkniętego, komercyjnego kodu klienta bez licencji GitHub Advanced Security narusza warunki (`codeql --license`, sekcja 8)."
license: "Licencja warunkowa GitHuba (nie open source mimo darmowej dystrybucji) — dozwolone: analiza kodu open source (licencja zatwierdzona przez OSI), demonstracja narzędzia, badania akademickie, testowanie zapytań CodeQL wydanych na licencji OSI. NIEDOZWOLONE bez osobnej licencji GitHub Advanced Security: analiza kodu zamkniętego/komercyjnego (w tym kodu klienta bez licencji OSI), generowanie baz danych do zautomatyzowanej analizy/CI/CD poza repozytoriami GitHub.com. Pełny tekst: `codeql --license`."
---

# codeql — analiza statyczna i przepływ danych CodeQL

## 1. Do czego służy ta paczka i kiedy sięgać

CodeQL kompiluje kod źródłowy do **bazy danych** reprezentującej jego strukturę (AST, graf wywołań,
przepływ danych), a następnie odpytuje ją zapytaniami w języku QL — w tym gotowymi zapytaniami
bezpieczeństwa oznaczonymi numerami CWE (`CWE-078` wstrzyknięcie polecenia, `CWE-089` SQL, `CWE-502`
niebezpieczna deserializacja, `CWE-798` dane uwierzytelniające na sztywno, i dziesiątki innych na
język). W przeciwieństwie do `semgrep` (dopasowanie wzorców składniowych, szybkie, ale bez pełnego
śledzenia przepływu danych między funkcjami), CodeQL faktycznie **śledzi**, czy wartość z rozpoznanego
źródła (np. parametr żądania HTTP) dociera do niebezpiecznej funkcji (np. `os.system`) — mniej
fałszywych alarmów przy złożonym kodzie, kosztem znacznie dłuższego czasu budowy i analizy.

**WAŻNE OGRANICZENIE LICENCYJNE — przeczytaj przed użyciem przy zadaniu klienta**: CodeQL jest
darmowe, ale **nie jest oprogramowaniem open source** — licencja (`codeql --license`, sekcja 8)
pozwala na analizę **wyłącznie** kodu wydanego na licencji zatwierdzonej przez OSI, plus demonstrację
narzędzia i badania akademickie. **Analiza zamkniętego, komercyjnego kodu klienta Danaco bez osobnej
licencji GitHub Advanced Security narusza te warunki** — przed użyciem tego narzędzia na repozytorium
klienta zawsze sprawdź, czy kod jest open source (ma jawną licencję OSI) albo czy klient/Danaco
dysponuje licencją GitHub Advanced Security; w przeciwnym razie użyj `semgrep` (bez takiego
ograniczenia, inny skill tej platformy) do analogicznego celu.

**Kiedy NIE używać i czym zastąpić:**
- Kod zamknięty/komercyjny bez licencji GitHub Advanced Security → `semgrep` (reguły bezpieczeństwa
  bez ograniczeń licencyjnych tego rodzaju).
- Szybki, jednorazowy skan bez budowy bazy danych → `semgrep --config auto` znacznie szybszy do
  pierwszego przeglądu; CodeQL ma sens przy głębszej, powtarzalnej analizie tego samego kodu.
- Wykrywanie sekretów/kluczy w historii repozytorium → `gitleaks`/`trufflehog` (dedykowane, szybsze).
- Znane podatności w zależnościach (biblioteki trzecie) → `osv-scanner`/`grype`/`trivy` — CodeQL
  analizuje **własny** kod projektu, nie bazy CVE zależności.

**Zamienniki na serwerze**: `semgrep` (reguły bez ograniczeń licencyjnych analizy kodu zamkniętego),
`osv-scanner`/`grype`/`trivy` (podatności zależności), `gitleaks`/`trufflehog` (sekrety).

**Dwa niezależne pytania przy każdym zadaniu z tym narzędziem**: (1) czy licencja pozwala w ogóle
uruchomić CodeQL na tym kodzie (sekcja 9), (2) czy domyślna konfiguracja zapytań rzeczywiście obejmie
interesującą klasę wejścia — dla kodu, który nie jest aplikacją webową, odpowiedź na drugie pytanie
bywa zaskakująca (sekcja 5) i wymaga świadomego doboru `--threat-model` zamiast polegania na ustawieniach
fabrycznych pakietu zapytań.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
codeql --version
codeql --help
codeql resolve languages
```

W `PATH` przez `/danaco-nexus/danaco-programs/bin/codeql`. **Budowa bazy danych i analiza to procesy ciężkie**
(wieloprocesowa ekstrakcja + ewaluator QL) — zawsze przez
`flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 900 codeql ...`,
zgodnie z zasadą serwera współdzielonego. **Potwierdzone w testach**: `flock` może kazać czekać na
zwolnienie blokady przez inny, równoległy proces ciężki innego zadania na tym samym serwerze — jeśli
polecenie z `timeout` zwróci kod **124** zaraz po starcie, zanim `codeql` zdążyłby cokolwiek zrobić,
spróbuj ponownie z dłuższym `timeout` zamiast zakładać, że sam CodeQL się zawiesił (w tym skillu
identyczne polecenie po ponownej próbie zakończyło się w **3 s** zamiast przekroczyć limit 40 s —
przyczyną była kolejka do blokady, nie awaria narzędzia).

**Uwaga o zwracaniu wyników zadania**: katalog roboczy zadania agenta wraca w całości jako wynik
(`run_program`, limit 40 plików i 1,5 GB razem) — **baza CodeQL potrafi łatwo przekroczyć te limity**
nawet dla drobnego kodu (w tym skillu 41,91 KiB relacji dla kilkunastu linii Pythona, ale bazy dla
realnych, wieloplikowych projektów rosną szybko do dziesiątek/set megabajtów, złożone z tysięcy
plików wewnętrznych). Buduj bazę **poza** katalogiem zwracanym jako wynik (własny `/tmp` zadania, nie
zwracany) i kopiuj do katalogu wynikowego **wyłącznie** finalny raport (`--format=sarif-latest`/`csv`,
zwykle kilkanaście–kilkadziesiąt KB), albo jawnie usuń katalog bazy (`rm -rf`) przed zakończeniem
zadania, jeśli baza musiała powstać w katalogu roboczym.

15 języków wbudowanych, potwierdzone `codeql resolve languages`: `actions`, `csv`, `properties`,
`rust`, `ruby`, `html`, `javascript`, `python`, `swift`, `go`, `csharp`, `yaml`, `java`, `xml`, `cpp` —
ekstraktory i standardowe pakiety zapytań już na dysku, **bez pobierania** z internetu.

**Ograniczenia piaskownicy**: analiza kompilowanych języków (Java, C#, Go, C++, Rust) zwykle wymaga
**zbudowania** projektu (CodeQL obserwuje rzeczywisty proces kompilacji, żeby poznać graf wywołań) —
w piaskownicy agenta oznacza to, że projekt musi się dać zbudować tymi samymi narzędziami co zwykle
(`cargo`/`go build`/`javac`/`cmake`, wszystkie dostępne na serwerze). Języki interpretowane (Python,
JavaScript, Ruby) ekstrahuje się **bez budowy** — prościej i szybciej, użyte we wszystkich przepisach
tego skilla.

## 3. Przegląd architektury i opcji istotnych w praktyce

Cykl pracy: `codeql database create` (ekstrakcja kodu do bazy) → `codeql database analyze`
(uruchomienie zapytań, zapis wyniku SARIF/CSV) → interpretacja wyniku. Alternatywnie, niżej-poziomowo:
`codeql query run` (jedno zapytanie ad hoc) → `codeql bqrs decode` (odczyt binarnego wyniku `.bqrs`).

- `--language=JEZYK` (wymagane przy `database create` dla większości języków, chyba że baza
  wielojęzykowa) — jeden z 15 z sekcji 2.
- `--source-root=KATALOG` — katalog źródeł do analizy.
- `--overwrite` — nadpisz istniejącą bazę zamiast błędu przy powtórnym uruchomieniu.
- Specyfikator zapytań przy `database analyze`: nazwa pakietu (`codeql/python-queries` — domyślny
  zestaw pakietu), ścieżka do pojedynczego pliku `.ql`, albo plik `.qls` (suita) — **każdy z trzech
  poziomów przetestowany w tym skillu**, patrz sekcja 5.
- `--format={sarif-latest,csv,...}` — SARIF (standard branżowy, pełny graf przepływu danych) albo CSV
  (płaski, prostszy do szybkiego przetworzenia tabelarycznego) — oba przetestowane, sekcja 6.
- `--threat-model={default,all,NAZWA,!NAZWA}` — **kluczowa, łatwa do przeoczenia opcja** (sekcja 5,
  przepisy 3–5): kontroluje, jakie kategorie źródeł danych są traktowane jako „niezaufane” przy
  śledzeniu przepływu. Domyślnie aktywne są głównie źródła **zdalne/sieciowe** (żądania HTTP);
  argumenty wiersza poleceń (`sys.argv`), zmienne środowiskowe i podobne źródła **lokalne** wymagają
  jawnego rozszerzenia (`--threat-model=all` albo konkretna nazwa kategorii).
- `--rerun` — wymuś ponowną ewaluację zapytania zamiast użycia zbuforowanego wyniku `.bqrs`
  (przydatne przy zmianie `--threat-model` na tej samej bazie, patrz sekcja 5).

## 4. Budowa bazy danych — przepisy przetestowane

**1. Budowa bazy Python z małego, jednoplikowego źródła.**
```bash
flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 900 \
  codeql database create baza-py --language=python --source-root=zrodlo --overwrite
```
Wynik (plik `.py` z dwiema funkcjami, kilkanaście linii): **47 s** rzeczywistego czasu, baza z
relacjami wielkości **41,91 KiB** plus **2,06 MiB** puli łańcuchów znaków — większość czasu to narzut
startowy środowiska ekstrakcji (inicjalizacja wieloprocesowa, kilkadziesiąt równoległych wątków
ekstraktora widocznych w logu), nie rozmiar samego źródła; na większym, realnym projekcie narzut
startowy jest relatywnie mniejszy w stosunku do czasu ekstrakcji właściwej. Ostrzeżenia `Failed to
find dynload path` na `stderr` są nieszkodliwe (sondowanie modułów binarnych Pythona nieużywanych w
analizowanym pliku) — nie traktuj ich jako sygnału błędu ekstrakcji, dopóki polecenie kończy się
komunikatem `Successfully created database`.

**2. Błąd: nieistniejąca ścieżka bazy danych przy analizie.**
```bash
codeql database analyze /nieistnieje/baza codeql/python-queries --format=sarif-latest --output=w.sarif
```
Wynik: `A fatal error occurred: Database root /nieistnieje/baza does not exist.` — czytelny, natychmiastowy
błąd, bez śladu próby interpretacji.

## 5. Śledzenie przepływu danych i modele zagrożeń (`--threat-model`) — przepisy przetestowane

Ta sekcja dokumentuje **rzeczywiste, empiryczne odkrycie** tego skilla: domyślna konfiguracja CodeQL
nie oznacza „wszystko, co pochodzi spoza programu, jest niezaufane” — trzeba to zrozumieć, żeby nie
uznać braku wyniku za dowód braku podatności.

**1. Parametr funkcji bez wywołania z realnego źródła — zero wyników, POPRAWNIE.**
```python
def uruchom(nazwa_pliku):
    os.system('cat ' + nazwa_pliku)
```
```bash
codeql database analyze baza codeql/python-queries --format=sarif-latest --output=w1.sarif
```
Wynik: **0 wyników** w polu `results`. Poprawne zachowanie — funkcja nigdy nie jest wywoływana znikąd w
tym pliku, więc formalnie nie ma potwierdzonej ścieżki od żadnego źródła do sinka.

**2. PUŁAPKA POWAŻNA potwierdzona testem: `sys.argv` z domyślnym `--threat-model` — również zero
wyników, MIMO że to realna, znana klasa podatności (argumenty wiersza poleceń).**
```python
def glowna():
    nazwa_pliku = sys.argv[1]
    os.system('cat ' + nazwa_pliku)
```
Wynik z domyślnym modelem zagrożeń: **0 wyników** — zaskakujące dla kogoś, kto oczekuje, że CodeQL
automatycznie uzna `sys.argv` za niezaufane wejście. Domyślny zestaw aktywnych źródeł
(„threat model”) standardowego pakietu `codeql/python-queries` koncentruje się na źródłach
**zdalnych/sieciowych** (żądania HTTP frameworków jak Flask/Django) — argumenty wiersza poleceń
nie są w nim domyślnie aktywne.

**3. Ten sam wzorzec z realnym źródłem sieciowym (Flask `request.args`) — WYKRYTE od razu, domyślnie.**
```python
from flask import Flask, request
@app.route('/uruchom')
def uruchom():
    nazwa_pliku = request.args.get('plik')
    os.system('cat ' + nazwa_pliku)
```
Wynik: **1 wynik**, `py/command-line-injection` — „This command line depends on a
[user-provided value](1).” — z pełną, wieloetapową ścieżką przepływu danych w `codeFlows`
(`ImportMember` → `request` → `.args` → `.get()` → `nazwa_pliku` → wyrażenie w `os.system`)
zapisaną w SARIF, gotową do wizualizacji w dowolnym przeglądarce SARIF. Potwierdza: standardowe
zapytania **działają poprawnie** na kodzie webowym bez żadnej dodatkowej konfiguracji.

**4. Naprawa przepisu 2 — `--threat-model=all` ujawnia dokładnie to samo `sys.argv`.**
```bash
codeql database analyze baza-argv .../CommandInjection.ql --threat-model=all \
  --format=sarif-latest --output=w4.sarif --rerun
```
Wynik: **1 wynik**, identyczny `py/command-line-injection`, na **tej samej** bazie i **tym samym**
kodzie z przepisu 2, różnica wyłącznie we fladze `--threat-model`. **Wniosek praktyczny**: przy
analizie narzędzi wiersza poleceń/skryptów (nie aplikacji webowych) **zawsze** dodawaj
`--threat-model=all` (albo świadomie dobraną, węższą kategorię) — bez tego CodeQL może milcząco
pominąć całe klasy realnych podatności, dając fałszywe poczucie bezpieczeństwa. `--rerun` był
konieczny, żeby wymusić ponowną ewaluację zamiast odczytania zbuforowanego (zerowego) wyniku
`.bqrs` z poprzedniego uruchomienia na tej samej bazie.

**5. Błąd: nieistniejący pakiet zapytań.**
```bash
codeql database analyze baza codeql/nieistniejacy-pakiet-xyz --format=sarif-latest --output=w.sarif
```
Wynik: `A fatal error occurred: Query pack codeql/nieistniejacy-pakiet-xyz cannot be found. Check the
spelling of the pack.` — jasny błąd zamiast cichego pominięcia.

**6. `codeql resolve packs` (następca przestarzałego `resolve qlpacks`) — PUŁAPKA: dwuznaczność
pakietów współdzielonych.**
```bash
codeql resolve qlpacks
```
Wynik: ostrzeżenie `deprecated`, plus dla wspólnych pakietów bibliotecznych (`codeql/concepts`,
`codeql/controlflow`) — „is found in 12/18 same-priority locations, so attempts to resolve it will
fail”, ponieważ ten sam pakiet biblioteczny jest zagnieżdżony wewnątrz wielu pakietów zapytań
językowych (`python-queries`, `javascript-queries`, itd.) jednocześnie na tym samym poziomie
priorytetu. Nie jest to błąd instalacji — użyj `codeql resolve packs` (następcy) i/albo zawsze
odwołuj się do **konkretnego** pakietu zapytań językowych (np. `codeql/python-queries`) zamiast
próbować rozwiązać wspólną bibliotekę samodzielnie z linii poleceń.

**7. Ten sam wzorzec w drugim języku (JavaScript/Express) — potwierdza regułę „domyślnie aktywne są
źródła webowe”, nie tylko dla Pythona.**
```javascript
const { exec } = require('child_process');
app.get('/uruchom', (req, res) => {
  const nazwaPliku = req.query.plik;
  exec('cat ' + nazwaPliku, (err, stdout) => { res.send(stdout); });
});
```
```bash
codeql database create baza-js --language=javascript --source-root=zrodlo --overwrite
codeql database analyze baza-js codeql/javascript-queries --format=sarif-latest --output=w.sarif
```
Wynik: baza w **3 s** (relacje 3,07 MiB — większe niż Python dla porównywalnego pliku, bo ekstraktor
JavaScript dolicza wbudowane definicje `externs` standardowej biblioteki), analiza w **8 s**, **3
wyniki jednocześnie**: `js/command-line-injection` (ten sam typ co w Pythonie, potwierdza że
`req.query` w Express jest domyślnie aktywnym źródłem, dokładnie jak `request.args` we Flasku),
`js/unnecessary-use-of-cat` (sugestia jakości kodu, nie bezpieczeństwa — `cat` dałoby się zastąpić
`fs.readFile`) i `js/missing-rate-limiting` (dodatkowe, powiązane ostrzeżenie: ten sam punkt końcowy
wykonujący polecenie systemowe nie ma ograniczenia częstości żądań — realne ryzyko DoS niezależne od
samego wstrzyknięcia). Potwierdza, że reguła „domyślne źródła = webowe” z przepisów 2–3 dotyczy
**pakietów zapytań wielu języków**, nie jest specyfiką samego Pythona.

## 6. Formaty wyniku — przepisy przetestowane

**1. SARIF ze skróconym wynikiem — pełna ścieżka przepływu danych.**
Zobacz sekcję 5, przepis 3 — pojedynczy wpis SARIF zawiera nie tylko lokalizację, ale **cały łańcuch**
`codeFlows`/`threadFlows` od źródła do sinka, gotowy do zaimportowania w dowolnym narzędziu zgodnym z
SARIF 2.1.0 (w tym `github` CLI, `dss-webapp` jeśli obsługuje SARIF, albo zwykłe `jq`/Python).

**2. CSV jako prostsza alternatywa do szybkiego przetworzenia tabelarycznego.**
```bash
codeql database analyze baza .../CommandInjection.ql --format=csv --output=w.csv --rerun
```
Wynik: jeden wiersz na alarm, kolumny: nazwa reguły, opis, dotkliwość, wiadomość (z odnośnikiem
markdown do wartości źródłowej), ścieżka pliku, zakres linii/kolumn — wystarczające do szybkiego
`grep`/importu do arkusza bez potrzeby parsowania zagnieżdżonego JSON SARIF, kosztem utraty pełnej
ścieżki przepływu danych (tylko SARIF ją zawiera).

**3. `codeql query run` + `codeql bqrs decode` — warstwa niżej niż `database analyze`.**
```bash
codeql query run --database=baza .../Summary/LinesOfCode.ql --output=lines.bqrs
codeql bqrs decode --format=csv lines.bqrs
```
Wynik: `"col0" / 8` — realna liczba linii kodu pliku źródłowego. Przydatne przy **jednym** zapytaniu ad
hoc (np. własnym, pisanym na potrzeby zadania) bez narzutu interpretacji SARIF całego pakietu — wynik
trzeba jednak osobno zdekodować z formatu binarnego `.bqrs`, w przeciwieństwie do `database analyze`,
które od razu zapisuje format czytelny (SARIF/CSV).

## 7. Jakość studyjna, wydajność, limity, pułapki — zbiorczo

- **Czas budowy bazy zdominowany przez narzut startowy, nie rozmiar kodu** (sekcja 4, przepis 1) — na
  pliku kilkunastoliniowym 47 s; licz z podobnym narzutem minimalnym nawet dla bardzo małych zadań,
  planuj limit czasu (`timeout 900`) z zapasem.
- **Domyślny model zagrożeń jest zorientowany na aplikacje webowe** (sekcja 5, przepisy 2–4) —
  **najważniejsza pułapka tego narzędzia**: brak wyniku dla kodu wiersza poleceń/skryptów **nie
  oznacza** braku podatności, jeśli nie dodano `--threat-model=all` (albo węższej, świadomie dobranej
  kategorii źródeł).
- **Wspólne pakiety biblioteczne są niejednoznaczne przy próbie bezpośredniego rozwiązania z linii
  poleceń** (sekcja 5, przepis 6) — odwołuj się zawsze do konkretnego pakietu językowego zapytań.
- **`flock` na współdzielonym serwerze może opóźnić start nawet o dziesiątki sekund** — kod wyjścia
  124 zaraz po starcie niekoniecznie oznacza zawieszenie samego CodeQL; sprawdź, czy ponowna próba z
  dłuższym `timeout` kończy się szybko (sekcja 2).
- **SARIF niesie pełną ścieżkę przepływu danych, CSV — tylko wynik końcowy** (sekcja 6) — wybieraj
  format według tego, czy odbiorca (człowiek/narzędzie dalszego przetwarzania) potrzebuje zrozumieć
  **dlaczego** coś jest podatnością, czy tylko **że** jest.
- **Licencja ogranicza zastosowanie do kodu open source** (sekcja 1) — to jedyne narzędzie
  bezpieczeństwa tej partii z tego rodzaju ograniczeniem; zawsze sprawdzaj status licencyjny
  analizowanego kodu, zanim uruchomisz to narzędzie na repozytorium klienta.

## 8. Łączenie z innymi programami serwera i weryfikacja wyniku

- **SARIF → dalsze narzędzia**: wynik SARIF 2.1.0 to standard branżowy — ten sam format, co
  `semgrep --sarif`, `trivy --format sarif`, `eslint` z odpowiednią wtyczką — możliwe scalenie
  wyników wielu narzędzi bezpieczeństwa tej partii w jeden raport zbiorczy dla klienta (np. przez
  `jq` łączący tablice `runs[]` kilku plików SARIF).
- **CodeQL → `pandoc`/`weasyprint`**: wynik CSV/SARIF przekształcony do Markdown/HTML/PDF jako
  czytelny raport bezpieczeństwa dla klienta nietechnicznego, zamiast surowego JSON.
- **`git`/`gh` → CodeQL**: analiza konkretnego commitu/gałęzi przez `git worktree`/`git clone --depth 1`
  do świeżego katalogu jako `--source-root`, bez ryzyka dla głównej kopii roboczej zadania.
- **Weryfikacja wyniku, zbiorczo**: (1) kod wyjścia procesu (`0` sukces, komunikat `fatal error` dla
  błędów konfiguracji — sekcje 4–5); (2) pole `results` w SARIF — **licz wpisy**, nie tylko sprawdzaj,
  czy plik istnieje (plik SARIF istnieje i jest poprawny nawet przy zerowych wynikach, sekcja 5
  przepis 1); (3) przy zerowych wynikach na kodzie spoza typowej aplikacji webowej — **zawsze**
  zweryfikuj `--threat-model` przed uznaniem kodu za wolny od podatności (sekcja 5, najważniejsza
  lekcja tego skilla).

## 9. Licencja

CodeQL to oprogramowanie **darmowe, ale nie open source** — licencja własna GitHuba (pełny tekst:
`codeql --license`). Dozwolone bez dodatkowej licencji: analiza kodu wydanego na licencji zatwierdzonej
przez OSI (Open Source Codebase), demonstracja narzędzia, badania akademickie, testowanie zapytań
CodeQL wydanych na licencji OSI. **Wyraźnie niedozwolone** bez osobnej licencji GitHub Advanced
Security: użycie w jakimkolwiek innym kontekście, w tym generowanie baz danych do zautomatyzowanej
analizy/CI/CD poza repozytoriami hostowanymi i utrzymywanymi na GitHub.com, oraz analiza jakiegokolwiek
kodu, który nie jest Open Source Codebase. **Praktyczna konsekwencja dla pracy z klientami Danaco**:
przed użyciem tego narzędzia na repozytorium konkretnego klienta zawsze ustal, czy ten kod ma jawną
licencję OSI (wtedy użycie jest zgodne z warunkami) — w przeciwnym razie sięgnij po `semgrep` do
analogicznego celu, chyba że klient/Danaco dysponuje osobną licencją GitHub Advanced Security dla tego
repozytorium. Same zapytania standardowych pakietów (`codeql/*-queries`) są wydane na licencji MIT.
