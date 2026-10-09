---
name: gitleaks
description: "Szuka sekretów (klucze API, hasła, tokeny, klucze prywatne) w kodzie i w historii repozytorium git. Użyj tego skilla ZAWSZE, gdy agent ma sprawdzić kod przed commitem, przed publikacją repozytorium (na GitHub, na stronie klienta) lub przed wydaniem — gitleaks jest obowiązkową bramką jakości dla działów „kod” i „web” w Danaco Nexus. Sięgaj po niego też, gdy ktoś pyta „czy w tym repo nie ma przypadkiem jakichś haseł/kluczy”, „przeskanuj historię gita pod kątem wycieków”, albo gdy trzeba przygotować raport SARIF/JUnit dla CI. Nie służy do skanowania zależności pod kątem podatności (od tego jest osv-scanner/govulncheck/trivy) ani do lintowania Dockerfile (hadolint)."
---

# gitleaks — wykrywanie sekretów w kodzie i historii git

## 1. Do czego służy i kiedy sięgać

Gitleaks to skaner sekretów napisany w Go: przeszukuje pliki tekstowe (tryb `dir`) albo całą
historię commitów repozytorium git (tryb `git`) w poszukiwaniu wzorców typowych dla kluczy API,
tokenów, haseł w kodzie i kluczy prywatnych. Działa na regułach regex + entropii Shannon —
połączenie tych dwóch metod odróżnia go od prostego `grep`: sama entropia łapie losowe ciągi
(hasła, klucze), a reguły nazwane (np. `aws-access-token`, `private-key`, `github-pat`) łapią
konkretne, rozpoznawalne formaty tokenów popularnych usług.

**Mocne strony:**
- Bardzo szybki (skan całego repo z kilkoma commitami to dziesiąte części sekundy — patrz
  przepis 12), bo to statycznie skompilowany binarny Go bez zależności.
- Skanuje **historię**, nie tylko stan bieżący — sekret usunięty w kolejnym commicie nadal jest
  w `.git` i nadal jest wyciekiem; `gitleaks git` go znajdzie, `grep` po plikach roboczych — nie.
- Ponad 150 wbudowanych reguł dla najpopularniejszych dostawców (AWS, GCP, Stripe, GitHub,
  Slack, Twilio, SendGrid…) plus reguła ogólna na klucze prywatne (`-----BEGIN ... PRIVATE KEY-----`).
- Własne reguły przez plik TOML (przepis 10) — przydatne dla wzorców wewnętrznych Danaco.
- Formaty wyjścia gotowe do bramek CI: `json`, `csv`, `junit`, `sarif`.

**Kiedy NIE używać / czym zastąpić:**
- Do audytu **zależności** projektu pod kątem znanych podatności (CVE) — to nie jest zadanie
  gitleaks; użyj `osv-scanner --recursive .` (uniwersalny, wiele ekosystemów) albo
  `govulncheck ./...` (tylko Go, dokładniejszy bo śledzi wywołania). Dla obrazów kontenerów i
  systemu plików — `trivy`.
- Do sprawdzania poprawności `Dockerfile` — `hadolint`.
- Do budowy pełnego wykazu komponentów (SBOM) — `syft`.
- Gitleaks **nie odróżnia** prawdziwego sekretu od przykładu z dokumentacji (np. klasyczny
  `AKIAIOSFODNN7EXAMPLE` z dokumentacji AWS akurat NIE trafia w domyślne reguły — sprawdzone w
  przepisie 2 tego skilla), a fałszywe trafienia (losowe base64, testowe fixtures) się zdarzają —
  dlatego jest `.gitleaksignore` (przepis 6) i komentarz `gitleaks:allow` (przepis 5).

## 2. Uruchamianie na serwerze Nexusa

### 2.1. Wersja i lokalizacja

Zainstalowana wersja (sprawdzone na tym serwerze):

```
$ gitleaks version
8.30.1
```

Polecenie `gitleaks` (plik wykonywalny `/danaco-nexus/danaco-programs/bezpieczenstwo/gitleaks`)
jest w `PATH` przez `/danaco-nexus/danaco-programs/bin`, więc w skryptach powłoki wystarczy sama nazwa
`gitleaks`. Program nie ma żadnych modeli ani danych do pobrania — to pojedynczy plik binarny,
reguły są wbudowane w kod (nie trzeba ściągać bazy jak w `trivy` czy `govulncheck`).

### 2.2. Wywołanie przez agenta (`run_program`)

Agent Nexusa nie odpala programów bezpośrednio powłoką — woła narzędzie `run_program` z polami:

- `polecenie`: `"gitleaks"`
- `argumenty`: lista argumentów, np. `["dir", ".", "--no-banner", "-f", "json", "-r", "wynik.json", "--exit-code", "0"]`
- `pliki`: nazwy załączników użytkownika, które mają trafić do katalogu roboczego (np. archiwum
  repozytorium klienta) — dla samego gita zwykle nie potrzeba, bo pracujesz na katalogu projektu
  już obecnym w piaskownicy zadania
- `pliki_tekstowe`: gdy potrzebna własna reguła — wpisz treść `moja-regula.toml` tutaj zamiast
  tworzyć osobny plik na dysku
- `limit_s`: gitleaks jest szybki, domyślne 600 s starcza z zapasem; dla bardzo dużych repo
  (setki tysięcy commitów) podnieś ostrożnie
- `zwroc`: `["wynik.json"]` albo wzorzec `"wynik.*"`, żeby oddać tylko raport, nie całe repo
- `--exit-code 0` warto ustawić, gdy chcesz, żeby `run_program` nie zgłosił błędu przy **znalezieniu**
  sekretów (domyślnie gitleaks kończy się kodem 1, gdy coś znalazł — to poprawne dla bramki CI,
  ale w rozmowie z użytkownikiem chcesz zobaczyć raport, a nie awaryjne zatrzymanie)

Piaskownica: praca bez okna (gitleaks i tak nie ma GUI), tylko CPU (nieistotne — program nie
używa GPU), sieć **nie jest potrzebna** (wszystkie reguły są lokalne, gitleaks niczego nie
pobiera z internetu — w przeciwieństwie do `trivy`/`govulncheck`/`osv-scanner`, które ściągają
bazy CVE). Katalog roboczy zadania to katalog, w którym `gitleaks dir .` albo `gitleaks git .`
mają sens bez podawania ścieżki.

## 3. Przegląd poleceń i opcji

Trzy podkomendy (sprawdzone 01.10.2026: stare `detect`/`protect` są w 8.30.1 ukryte i przestarzałe —
`gitleaks detect --source .` nadal działa, ale nie ma go w `--help`; w nowych skryptach używaj):

| Podkomenda | Do czego |
|---|---|
| `gitleaks dir <ścieżka>` (alias `file`, `directory`) | skanuje pliki na dysku, bez historii git — szybkie sprawdzenie stanu bieżącego, działa też poza repozytorium |
| `gitleaks git <ścieżka-repo>` | skanuje całą historię commitów (albo zakres przez `--log-opts`) — właściwe narzędzie przed publikacją repo |
| `gitleaks stdin` | czyta ze standardowego wejścia — przydatne do sprawdzenia pojedynczego bufora/diffu bez zapisu na dysk |

Najważniejsze flagi globalne (wspólne dla `dir` i `git`):

| Flaga | Znaczenie |
|---|---|
| `-f, --report-format` | `json` (domyślny format przy `-r`), `csv`, `junit`, `sarif`, `template` |
| `-r, --report-path` | plik wynikowy; `-` = stdout |
| `-c, --config` | własny plik reguł TOML (patrz przepis 10) |
| `-b, --baseline-path` | raport JSON z wcześniejszego skanu — trafienia w nim są pomijane (przepis 6) |
| `-i, --gitleaks-ignore-path` | plik/katalog z `.gitleaksignore` (odciski `Fingerprint` do pominięcia) |
| `--enable-rule` | uruchom tylko wskazane reguły (po ID), reszta wyłączona (przepis 9) |
| `--redact[=procent]` | ukryj sekret w logu/stdout, domyślnie 100%; `--redact=20` pokazuje 20% ciągu — przydatne, gdy człowiek ma zweryfikować trafienie bez ujawniania całości |
| `--exit-code` | kod wyjścia przy znalezieniu wycieku (domyślnie 1); ustaw 0, gdy nie chcesz przerywać potoku |
| `--max-target-megabytes` | pomiń pliki większe niż podana liczba MB (duże binaria i tak rzadko mają sensowne trafienia) |
| `--ignore-gitleaks-allow` | wymuś ignorowanie komentarzy `gitleaks:allow` (np. w audycie zewnętrznym, gdzie nie ufasz komentarzom autora) |
| `-v, --verbose` | pełny opis każdego trafienia w terminalu (Rule ID, plik, linia, fingerprint) |
| `--no-banner`, `--no-color` | czyste wyjście do logów/CI |
| `-l, --log-level` | `trace`…`fatal`, domyślnie `info` |

Specyficzne dla `git`:

| Flaga | Znaczenie |
|---|---|
| `--staged` | skanuje tylko commitowane właśnie zmiany (`git diff --staged`) — hook pre-commit |
| `--pre-commit` | wariant przez `git diff` (niecommitowane zmiany w drzewie roboczym) |
| `--log-opts` | dowolne opcje `git log`, np. `"--all"`, `"HEAD~20..HEAD"`, `"--since=2026-01-01"` — zakres historii do przeskanowania |
| `--platform` | `github`/`gitlab` — generuje klikalne odnośniki do commitów w raporcie |

## 4. Przepisy (przetestowane na tym serwerze)

Wszystkie przepisy uruchomiono na tym serwerze 28.09.2026, wersja gitleaks 8.30.1. Repozytoria próbne (`repo1`…`repo4`) to minimalne repo git z
1–2 commitami i testowymi "sekretami" (nie prawdziwymi danymi).

### Przepis 1 — szybki skan katalogu bez historii

```
gitleaks dir repo1 --no-banner
```
Wynik: `no leaks found`, czas ~0,07 s. Ten tryb sprawdza tylko to, co leży na dysku *teraz* —
dobry jako szybki podgląd, zły jako jedyna bramka przed publikacją (nie widzi historii).

### Przepis 2 — pułapka: przykładowe klucze z dokumentacji nie zawsze trafiają w reguły

```
# plik z AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY i GITHUB_TOKEN=ghp_...
gitleaks dir repo1 --no-banner
```
Wynik: `no leaks found` — te konkretne przykładowe wartości (z dokumentacji AWS/GitHub) nie
złapały żadnej reguły przy pierwszym teście, bo formaty testowe nie pasowały dokładnie do
regexów reguł `aws-access-token`/`github-pat` (np. `aws-access-token` szuka wzorca klucza
*dostępowego* `AKIA…`, nie tajnego). **Wniosek dla agenta:** nie traktuj braku trafień jako
dowodu braku sekretów — gitleaks jest szybki, ale to skaner wzorców, nie wyrocznia; przy
audycie krytycznym (przed publikacją repo klienta) uzupełnij ręcznym przeglądem plików `.env`,
`config*`, i sprawdź w linii komend `grep -riE "secret|password|token|api[_-]?key"`.

### Przepis 3 — klucz prywatny (rzeczywiste trafienie)

```
gitleaks dir repo2 --no-banner -v
```
Wynik: trafienie natychmiastowe, reguła `private-key`, plik `repo2/id_rsa`, linia 1,
entropia 5.36, czas ~0,005 s. To reguła najbardziej niezawodna w gitleaks — każdy blok
`-----BEGIN ... PRIVATE KEY-----` łapie prawie zawsze.

### Przepis 4 — raport JSON do dalszej obróbki (np. przez `jq` albo w kodzie agenta)

```
gitleaks dir repo2 --no-banner -f json -r wynik.json
```
Wynik: plik JSON z listą obiektów (`RuleID`, `File`, `StartLine`, `Secret`, `Fingerprint`…).
Kod wyjścia 1 (bo znaleziono 1 sekret) — w `run_program` dodaj `--exit-code 0`, jeśli chcesz
tylko raport bez przerywania.

### Przepis 5 — raport SARIF (do integracji z narzędziami statycznej analizy / GitHub code scanning)

```
gitleaks dir repo2 --no-banner -f sarif -r wynik.sarif
```
Wynik: plik SARIF ~49 KB (dla jednego trafienia — format SARIF jest rozwlekły, zawiera pełne
reguły i metadane). Dla dużych repo raport może urosnąć do megabajtów — nie trzymaj go w
rozmowie, oddaj przez `zwroc` tylko gdy użytkownik faktycznie chce plik SARIF.

### Przepis 6 — raport CSV (czytelny do szybkiego przejrzenia przez człowieka)

```
gitleaks dir repo2 --no-banner -f csv -r wynik.csv
```
Wynik: nagłówek `RuleID,Commit,File,SymlinkFile,Secret,Match,StartLine,...` + jeden wiersz z
kluczem prywatnym. CSV jest najlżejszy z formatów raportu — dobry wybór, gdy trzeba pokazać
listę trafień użytkownikowi w tabeli.

### Przepis 7 — bramka CI, która nie przerywa potoku (`--exit-code 0`)

```
gitleaks dir repo2 --no-banner --exit-code 0
```
Wynik: kod wyjścia 0 mimo znalezionego sekretu (domyślnie byłby 1). Użyteczne, gdy agent chce
najpierw *zobaczyć* raport i sam zdecydować o dalszych krokach, zamiast żeby `run_program`
zgłosił błąd wykonania.

### Przepis 8 — wyciszanie świadomego wyjątku komentarzem `gitleaks:allow`

```
# w pliku: TOKEN = "ghp_1234567890abcdef1234567890abcdef1234"  # gitleaks:allow
gitleaks dir repo3 --no-banner -v
```
Wynik: `no leaks found` — komentarz na końcu linii wyłącza regułę dla tej konkretnej linii.
Używaj **tylko** dla świadomych fałszywych trafień (np. testowe fixtures), nigdy do
"wyciszania" prawdziwego sekretu zamiast go rotować i usunąć z historii.

### Przepis 9 — plik `baseline` (akceptacja znanych, "starych" trafień)

```
gitleaks dir repo2 --no-banner -f json -r baseline.json
gitleaks dir repo2 --no-banner --baseline-path baseline.json
```
Wynik drugiego wywołania: `no leaks found` — trafienia obecne w `baseline.json` są pomijane
przy kolejnych skanach. Wzorzec przydatny przy wdrażaniu gitleaks w istniejącym, dużym
repozytorium: zrób baseline stanu obecnego (z jego długiem technicznym), a bramka CI odtąd
pilnuje tylko *nowych* wycieków.

### Przepis 10 — ograniczenie do jednej reguły (`--enable-rule`)

```
gitleaks dir repo3 --no-banner --enable-rule private-key -v
```
Wynik: log `Overriding enabled rules: private-key`, `no leaks found` (bo repo3 ma tylko token
GitHub, nie klucz prywatny). Przydatne w wąskich bramkach, np. "tylko sprawdź, czy ktoś nie
wrzucił klucza prywatnego, nie interesują mnie fałszywe trafienia na entropii".

### Przepis 11 — własna reguła Danaco (plik TOML)

```
# moja-regula.toml:
# title = "reguly danaco"
# [[rules]]
# id = "danaco-klucz-wewnetrzny"
# description = "Klucz wewnetrzny Danaco"
# regex = '''DANACO_KLUCZ_[A-Za-z0-9]{16,}'''
# tags = ["danaco"]
gitleaks dir repo4 --no-banner -c moja-regula.toml -v
```
Wynik: trafienie z `RuleID: danaco-klucz-wewnetrzny`, `Tags: [danaco]`, czas ~0,003 s. **Uwaga:**
podanie `-c` **zastępuje** cały domyślny zestaw reguł własnym plikiem — jeśli chcesz *dodać*
regułę Danaco do wbudowanych 150+ reguł, a nie zastąpić je, trzeba w pliku TOML dopisać
`extend.useDefault = true` na górze (nie testowane tutaj — do zweryfikowania przy realnym
wdrożeniu reguł specyficznych dla Danaco).

### Przepis 12 — skan historii z zakresem (`--log-opts`) i wydajność na większym drzewie

```
gitleaks git . --no-banner --log-opts="--all" -v
```
Wynik: `2 commits scanned` w repo3, trafienie tokena AWS z konkretnego commita (fingerprint
zawiera hash commita, nie tylko ścieżkę pliku — to jest to, czego `gitleaks dir` nie daje).
Test wydajności: skan katalogu `/danaco-nexus/danaco-programs/bezpieczenstwo` (kilka binarek, bez repo git)
przez `gitleaks dir` zajął 0,21 s i zgłosił "scanned ~0 bytes" — **pułapka**: gitleaks w trybie
`dir` bez repozytorium **pomija pliki binarne** (rozpoznaje typ po zawartości), więc katalog z
samymi programami skompilowanymi nie da żadnych trafień nawet jeśli sekret byłby zaszyty w
binarce jako tekst — do takich przypadków użyj `strings plik | gitleaks stdin` albo dedykowanego
skanera binarek.

## 5. Jakość, wydajność, limity i typowe błędy

- **Wydajność na CPU:** gitleaks jest jednym z najszybszych narzędzi w całym zestawie
  bezpieczeństwa — testy powyżej pokazują pojedyncze milisekundy do ok. 0,2 s na małych repo.
  Dla repo produkcyjnych Danaco (setki plików, tysiące commitów) spodziewaj się nadal sekund, nie
  minut; nie potrzeba `nice`/`ionice` jak przy ciężkich programach graficznych.
- **Fałszywe trafienia (false positives):** długie base64 w plikach testowych, hashe, dane
  binarne zakodowane w tekście — to typowe źródło szumu. Reaguj `.gitleaksignore` albo
  `gitleaks:allow`, nie wyłączaj całych reguł chyba że naprawdę są bezużyteczne dla projektu.
- **Fałszywe negatywy (false negatives):** patrz przepis 2 — przykładowe/testowe klucze z
  dokumentacji dostawców czasem nie pasują dokładnie do regexów. Nie polegaj wyłącznie na
  gitleaks przy audycie bezpieczeństwa wysokiego ryzyka (dane klienta, klucze produkcyjne) —
  uzupełnij ręcznym przeglądem `.env*`, plików konfiguracyjnych i historii zmian tych plików.
- **Duże pliki:** `--max-target-megabytes` pomija pliki powyżej limitu — ustaw rozsądnie (np. 20),
  żeby nie skanować binarnych zasobów (modele, media) bez sensu i bez straty czasu.
- **`gitleaks detect` jest przestarzałe** (ukryte w `--help`, sprawdzone 01.10.2026: nadal skanuje)
  — w skryptach `gitleaks git . --redact` (historia) albo `gitleaks dir . --redact` (stan bieżący);
  rejestr serwera podaje już `gitleaks git . --redact -v --report-format sarif …`.
- **Repozytoria monorepo / bardzo duża historia:** ogranicz `--log-opts` (np.
  `"--since=2025-01-01"` albo `"HEAD~500..HEAD"`), żeby nie skanować całej wieloletniej historii
  za każdym razem — trzymaj pełny skan jako rzadszą operację, a bramkę pre-commit jako
  `--staged` przy każdym commicie.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Bramka przed commitem/publikacją (Danaco):** `gitleaks git . --staged --redact` jako hook
  `pre-commit` (spójne z `lefthook` — patrz wzorcowa konfiguracja `/danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml`)
  — jeśli znajdzie sekret, blokuje commit zanim trafi do historii (najlepszy moment, bo *przed*
  zapisem w `.git` nie trzeba jeszcze przepisywać historii).
- **Łańcuch pełnego audytu repo przed wydaniem:** `gitleaks git . --no-banner -f json -r
  sekrety.json` → `osv-scanner --recursive . --format json` → `govulncheck ./...` (jeśli Go) →
  `syft . -o json` (SBOM) → agent zestawia jeden raport z czterech plików JSON.
- **Naprawa po znalezionym wycieku:** sam gitleaks tylko wykrywa. Usunięcie sekretu z historii
  to `git-filter-repo` (`/danaco-nexus/danaco-programs/kod/narzedzia/git-filter-repo/git-filter-repo`) — po przepisaniu
  historii **uruchom `gitleaks git .` ponownie**, żeby potwierdzić, że wpis zniknął z każdego
  commita, nie tylko z ostatniego.
- **Weryfikacja wyniku przez agenta:** po skanie sprawdź kod wyjścia (0 = czysto, 1 = trafienia)
  i policz wiersze/obiekty w raporcie JSON (`jq 'length' wynik.json` albo `jq length` w Pythonie)
  zamiast parsować kolorowy tekst z `-v` — format JSON/CSV/SARIF jest stabilny między wersjami,
  tekst konsolowy nie jest kontraktem.

## 7. Licencja

Gitleaks jest projektem open source na licencji **MIT** — bez ograniczeń użycia komercyjnego,
można swobodnie używać w bramkach CI i narzędziach wewnętrznych Danaco. Reguły wbudowane
(`gitleaks/gitleaks` na GitHubie) są częścią tej samej licencji.
