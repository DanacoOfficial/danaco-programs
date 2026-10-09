---
name: osv-scanner
description: Skanuje zależności projektu (npm, PyPI, Go, Maven, cargo, RubyGems, NuGet i więcej) pod kątem znanych podatności z bazy OSV (Open Source Vulnerabilities), na podstawie plików blokady (package-lock.json, requirements.txt, go.mod, Cargo.lock…), a nie tylko manifestów. Użyj tego skilla ZAWSZE po zmianie zależności projektu i przed każdym wydaniem — to obowiązkowa bramka jakości dla działów "kod" i "web" w Danaco Nexus, i jedyne narzędzie z tego zestawu, które obejmuje WIELE ekosystemów naraz w jednym poleceniu (npm+Python+Go+inne równocześnie), więc jest pierwszym wyborem dla projektów mieszanych (np. backend Python + frontend npm w jednym repo). Dla samego Go z analizą dosięgalności użyj raczej govulncheck (dokładniejszy); dla obrazów kontenerów i pakietów systemowych — trivy.
---

# osv-scanner — podatności zależności w wielu ekosystemach naraz (baza OSV)

## 1. Do czego służy i kiedy sięgać

`osv-scanner` (Google) to skaner podatności działający na plikach blokady zależności
(lockfile) — czyta dokładne, rozstrzygnięte wersje pakietów (nie zakresy z manifestu) i
sprawdza je względem bazy **OSV.dev**, zbierającej dane z GitHub Security Advisories, PyPA,
Go vuln DB, RustSec i wielu innych źródeł pod jednym, ustandaryzowanym schematem.

**Mocne strony:**
- Jeden skan obejmuje **wiele ekosystemów naraz** w tym samym repo — sprawdzone na tym serwerze
  na `package-lock.json` (npm), `go.mod`+`go.sum` (Go) i `requirements.txt` (PyPI) osobno, ale w
  jednym przebiegu po katalogu obejmowałby wszystkie trzy jednocześnie. To wyróżnia go od
  `govulncheck` (tylko Go) i czyni pierwszym wyborem dla typowego projektu Danaco (backend
  Python + frontend npm, czasem komponent Go).
- Rozumie format **lockfile**, nie tylko manifest — dokładna wersja `4.17.15` z
  `package-lock.json`, a nie zakres `^4.17.0` z `package.json`, który mógłby wskazywać wiele
  różnych (część bezpiecznych) wersji.
- Formaty wyjścia gotowe do raportowania: `table` (człowiek), `json`, `sarif` (code scanning),
  `markdown` (przepis 9), `cyclonedx`/`spdx` (SBOM zgodności).
- Podkomenda `fix` potrafi **zaproponować** (a w trybie interaktywnym — wykonać) podniesienie
  wersji łatających podatność, z uwzględnieniem drzewa zależności przechodnich.
- Sprawdzenie licencji pakietów względem allowlisty (`--licenses`) — jedno polecenie robi oba:
  bezpieczeństwo i zgodność licencyjną.

**Kiedy NIE używać / czym zastąpić:**
- Projekt czysto w Go, gdzie liczy się **czy podatny kod jest wywoływany** (nie tylko
  obecny w drzewie zależności) — `govulncheck ./...` jest dokładniejszy (analiza dosięgalności
  na poziomie symboli, czego `osv-scanner` w trybie domyślnym nie robi dla wszystkich
  ekosystemów; ma `--call-analysis=go`, ale to eksperymentalne i uruchamia skrypty budowania).
- Obraz kontenera / pakiety systemowe dystrybucji (apt/apk/rpm) — `trivy`.
- Sekrety w kodzie — `gitleaks`.

## 2. Uruchamianie na serwerze Nexusa

### 2.1. Wersja

```
$ osv-scanner --version
osv-scanner version: 2.6.0
osv-scalibr version: 0.5.2
```

Polecenie `osv-scanner` w `PATH` przez `/danaco-nexus/danaco-programs/bin`. Wymaga sieci (baza OSV
pobierana/sprawdzana online przy każdym zapytaniu, chyba że wcześniej pobrano lokalną kopię —
patrz przepis 8) — w piaskownicy działa przez pośrednika bez dodatkowej konfiguracji, bo
`osv.dev`/`api.osv.dev` to adresy publiczne.

### 2.2. **Pułapka krytyczna sprawdzona na tym serwerze: skan katalogu nie znajduje plików**

To jest najważniejsza rzecz w tym skillu — testowano wielokrotnie, wariant za wariantem:

```
osv-scanner scan source .                    # → "No package sources found"
osv-scanner scan source -r .                 # → "No package sources found"
osv-scanner scan source /pełna/ścieżka       # → "No package sources found"
osv-scanner scan source -r /pełna/ścieżka    # → "No package sources found"
```

Za każdym razem log pokazuje `Starting filesystem walk for root: /` (nie ścieżkę podaną w
argumencie!) i `0 Extract calls` mimo że `package-lock.json` leży dokładnie w skanowanym
katalogu. To wygląda na problem środowiska piaskownicy (odwzorowanie ścieżek/przestrzeni nazw
plikowej), nie błąd użycia. **Obejście, które działa niezawodnie** (sprawdzone, działa za
każdym razem):

```
osv-scanner scan source -L package-lock.json   # wskazujesz PLIK wprost, nie katalog
osv-scanner scan source -L go.mod
osv-scanner scan source -L requirements.txt
```

**Zasada dla agenta Nexusa:** zawsze wywołuj `osv-scanner` z jawnym `-L <plik-blokady>` dla
każdego znalezionego lockfile w projekcie (znajdź je najpierw przez `fd` albo
`find . -name "*.lock" -o -name "package-lock.json" -o -name "go.sum" -o -name "requirements.txt"`),
zamiast polegać na skanie katalogu/rekurencyjnym — dopóki przyczyna tej usterki nie zostanie
zdiagnozowana i naprawiona w obrazie piaskownicy, tryb katalogowy jest niewiarygodny na tym
serwerze.

### 2.3. Wywołanie przez `run_program`

- `polecenie`: `"osv-scanner"`
- `argumenty`: np. `["scan", "source", "-L", "package-lock.json", "-f", "json", "--output-file", "wynik.json"]`
- `pliki`: pliki blokady projektu (jeśli nie są już w katalogu roboczym zadania)
- `zwroc`: `["wynik.json"]`
- Uwaga na flagę pliku wyjściowego: to **`--output-file`**, nie `-o` (błędne `-o` daje czytelny
  błąd `flag provided by -o` — sprawdzone).

## 3. Przegląd poleceń i opcji

Trzy komendy główne: `scan` (z podkomendami `source`/`image`), `fix`, `experimental-mcp`.

| Flaga `scan source` | Znaczenie |
|---|---|
| `-L, --lockfile plik` | skanuj konkretny plik blokady — **rekomendowane na tym serwerze** (patrz 2.2) |
| `-M, --manifest` (w `fix`) | manifest towarzyszący lockfile (np. `package.json`) — do proponowania poprawek |
| `-r, --recursive` | przeszukaj podkatalogi (razem z trybem katalogowym — na tym serwerze niewiarygodne, patrz wyżej) |
| `-f, --format` | `table` (domyślny), `json`, `sarif`, `markdown`, `html`, `vertical`, `cyclonedx-1-6`, `spdx-2-3`, `gh-annotations` |
| `--output-file` | plik wynikowy (NIE `-o` — `--output` jest przestarzałe, ale też inne niż `-o`) |
| `--offline`, `--offline-vulnerabilities`, `--download-offline-databases` | tryb bez sieci — wymaga NAJPIERW pobrania bazy (`--download-offline-databases`), inaczej błąd (przepis 8) |
| `--all-vulns` | pokaż też podatności uznane za "nieważne"/niewywoływane (domyślnie filtrowane w niektórych trybach) |
| `--licenses=LISTA` | zestawienie licencji pakietów, `--licenses=MIT,Apache-2.0` do allowlisty zgodności |
| `--call-analysis go` | eksperymentalna analiza dosięgalności dla Go (uruchamia skrypty budowy — ostrożnie w piaskownicy) |
| `--data-source deps.dev\|native` | źródło metadanych pakietów przy rozwiązywaniu drzewa |
| `--experimental-exclude` | wyklucz ścieżki (`g:wzorzec`, `r:regex`, albo nazwa katalogu) |

Podkomenda `fix` (osobna, "ryzykowna na niezaufanym kodzie" wg własnego opisu narzędzia — bo
może uruchamiać rozwiązywanie zależności): `--interactive` (tryb interaktywny wyboru poprawek)
albo nieinteraktywny z `-f json`/`-f text` zwracający listę proponowanych zmian bez ich
automatycznego zastosowania w pliku.

## 4. Przepisy

Przepisy niżej pochodzą z etapu przed przeprowadzką serwera (ścieżki i przykłady zaktualizowane 28.09.2026); w tej weryfikacji ponownie sprawdzono tylko, że polecenie się uruchamia (`--version`), nie każdy przepis od nowa, `osv-scanner 2.6.0`.

### Przepis 1 — npm, realna podatność (`lodash` 4.17.15)

```
osv-scanner scan source -L package-lock.json
```
Wynik: `Total 1 package affected by 4 known vulnerabilities (0 Critical, 2 High, 2 Medium)`,
tabela z 4 wpisami OSV/GHSA i wersjami naprawiającymi (4.17.19–4.17.21). Czas: rząd
pojedynczych `ms` + czas zapytania sieciowego do bazy OSV.

### Przepis 2 — JSON i odczyt programowy

```
osv-scanner scan source -L package-lock.json -f json --output-file wynik.json
```
Wynik: poprawny, pojedynczy dokument JSON (w przeciwieństwie do NDJSON `govulncheck`) z kluczami
`results` (lista źródeł skanu, każde z listą `packages`, każdy pakiet z listą `vulnerabilities`)
i `experimental_config`. Łatwy do sparsowania zwykłym `json.load()`.

### Przepis 3 — Go (`go.mod`/`go.sum`) i informacja o brakującej analizie wywołań

```
osv-scanner scan source -L go.mod
```
Wynik: 4 podatności `golang.org/x/text@0.3.0` (te same OSV co widziałby `govulncheck`, plus
jedna dodatkowa spoza jego bazy: `GHSA-...`), oraz ostrzeżenie:
```
Failed to run code analysis (govulncheck) on '.../go.mod' because govulncheck: no packages
matched the provided patterns (the Go toolchain is required)
```
**Wniosek:** `osv-scanner` *próbuje* wewnętrznie użyć `govulncheck` do analizy dosięgalności
dla Go, ale potrzebuje pełnego, budowalnego modułu (nie tylko `go.mod`/`go.sum` skopiowanych
osobno) — dla precyzyjnej analizy Go i tak lepiej uruchomić `govulncheck` bezpośrednio na
prawdziwym katalogu modułu.

### Przepis 4 — Python (`requirements.txt`)

```
osv-scanner scan source -L requirements.txt
```
Wynik (dla `django==2.2.0`, `requests==2.19.0`): kilkanaście trafień PyPI/PYSEC, głównie w
przechodniej zależności `urllib3` (9 wpisów CVE dla wersji 1.23.0!) i `idna`. Pokazuje, że
nawet prosty plik `requirements.txt` z dwiema liniami rozwija się w drzewo zależności z
realnym ryzykiem — `osv-scanner` samodzielnie rozwiązuje przechodnie zależności z metadanych
PyPI (`--data-source deps.dev`, domyślne).

### Przepis 5 — SARIF (code scanning)

```
osv-scanner scan source -L package-lock.json -f sarif --output-file wynik.sarif
```
Wynik: plik ~39 KB. Format zgodny z GitHub Code Scanning / narzędziami statycznej analizy.

### Przepis 6 — Markdown (czytelne podsumowanie do rozmowy/PR)

```
osv-scanner scan source -L package-lock.json -f markdown
```
Wynik: tabela Markdown gotowa do wklejenia w opis PR albo odpowiedź agenta — kolumny OSV
URL/CVSS/Ecosystem/Package/Version/Fixed Version, wielokrotne CVE dla jednego wiersza łączone
przez `<br/>`.

### Przepis 7 — sprawdzenie licencji (`--licenses`)

```
osv-scanner scan source -L package-lock.json --licenses=MIT
```
Wynik: dodatkowa tabela `LICENSE | NO. OF PACKAGE VERSIONS` — `lodash` poprawnie rozpoznany
jako MIT. Przydatne przy audycie zgodności licencyjnej komponentów open source używanych w
projektach klienckich Danaco.

### Przepis 8 — tryb offline wymaga wcześniejszego pobrania bazy

```
osv-scanner scan source -L package-lock.json --offline --offline-vulnerabilities
```
Wynik (bez wcześniejszego pobrania): `could not load db for npm ecosystem: ... no offline
version of the OSV database is available` — **`--offline` sam w sobie nie wystarcza**, trzeba
najpierw jednorazowo uruchomić z `--download-offline-databases` (bazę per ekosystem), dopiero
potem kolejne skany mogą iść w pełni offline. Nie testowano samego pobrania (duży download,
pominięty zgodnie z zasadą "nie pobieraj dużych plików" z tego zlecenia) — do zrobienia
świadomie, jednorazowo, poza sesją testową, jeśli Nexus zdecyduje się na pracę bez sieci.

### Przepis 9 — `--all-vulns`

```
osv-scanner scan source -L package-lock.json --all-vulns
```
Wynik: ta sama tabela 4 wpisów (dla tego prostego przykładu różnicy nie widać — `lodash` nie ma
podatności "nieważnych"), ale flaga jest ważna dla większych projektów, gdzie domyślnie część
wpisów może być odfiltrowana jako mniej istotna; do pełnego audytu bezpieczeństwa zawsze dodawaj
`--all-vulns`.

### Przepis 10 — `fix` w trybie nieinteraktywnym (JSON z propozycjami)

```
osv-scanner fix -M package.json -L package-lock.json -f json --data-source native
```
Wynik: dokument JSON z listą podatności i pakietami do naprania (struktura zbliżona do wyniku
`scan`, ale w kontekście "co zmienić"). Tryb nieinteraktywny **nie modyfikuje plików** — tylko
raportuje; modyfikacja wymaga `--interactive` (nie testowane tutaj — narzędzie samo ostrzega,
że `fix` jest ryzykowne na niezaufanym kodzie, więc dla repozytoriów klientów uruchamiaj `fix`
tylko do wglądu, a rzeczywiste podniesienie wersji rób świadomie, przez `npm update`/`pip
install -U` z osobną weryfikacją testów).

### Przepis 11 — wiele lockfile jednego projektu w jednym zadaniu

```
osv-scanner scan source -L package-lock.json -L requirements.txt -L go.mod
```
(flaga `-L` powtarzalna — potwierdzone w opisie `--lockfile string [ --lockfile string ]` w
`--help`) — jeden przebieg, jeden raport dla całego mieszanego projektu Danaco (frontend npm +
backend Python + ewentualny komponent Go), zamiast trzech osobnych wywołań i ręcznego składania
wyników.

### Przepis 12 — błąd przy złej fladze wyjścia (`-o` zamiast `--output-file`)

```
osv-scanner scan source -L package-lock.json -f json -o wynik.json
```
Wynik: `flag provided but not defined: -o` — udokumentowana pułapka nazewnictwa flag (inne
narzędzia bezpieczeństwa w tym zestawie, jak `gitleaks`, akurat używają `-o`/`-r` dla innych
celów — łatwo pomylić konwencję między programami tego samego działu).

### Przepis 13 — duży projekt: `yarn.lock` monorepo CRM Twenty (sprawdzone 01.10.2026)

```bash
osv-scanner scan source --lockfile /ścieżka/twenty/yarn.lock --format json > twenty.json   # 2,7 s, kod 1
jq '[.results[].packages[]] | length' twenty.json                       # 29 pakietów z podatnościami
jq '[.results[].packages[].vulnerabilities[]?] | length' twenty.json    # 117 wpisów podatności
jq -r '[.results[].packages[] | select(.vulnerabilities) | .package.name] | .[0:8] | join(", ")' twenty.json
# @ai-sdk/provider-utils, @cyntler/react-doc-viewer, @grpc/grpc-js, @xhmikosr/decompress, adm-zip, axios, …
```
Na stderr: `Scanned …/yarn.lock file and found 4875 packages`. Skan 4875 zależności trwa ok. 2,7 s (zapytania
do API OSV) – można go wpiąć w każdy build. Przy takiej liczbie trafień raport dla klienta grupuj po
pakiecie i najwyższej wersji naprawiającej (`fix`, przepis 10), a nie listuj 117 identyfikatorów.

### Przepis 14 — świadome wyjątki: `osv-scanner.toml` z powodem i datą ważności

```toml
# proj/osv-scanner.toml – obok lockfile
[[IgnoredVulns]]
id = "GHSA-29mw-wpgm-hmr9"
ignoreUntil = 2026-12-31
reason = "Brak ścieżki wywołania – lodash.template nieużywany (przegląd 01.10.2026)"
```
```bash
osv-scanner scan source proj
# GHSA-29mw-wpgm-hmr9 and 1 alias have been filtered out because: Brak ścieżki wywołania – lodash.template …
# Filtered 1 vulnerability from output
# Total 1 package affected by 3 known vulnerabilities (0 Critical, 2 High, 1 Medium, …)
```
Wyjątek z `ignoreUntil` wygasa sam – po dacie podatność wraca do raportu i wymusza ponowną ocenę.
Powód trafia do wyjścia, więc decyzja jest udokumentowana w repozytorium (przegląd w PR). Nigdy nie
wyłączaj całego pakietu – tylko konkretne identyfikatory po analizie.

### Przepis 15 — skan SBOM (CycloneDX) z innego narzędzia

```bash
trivy fs --quiet --format cyclonedx -o proj.cdx.json proj          # 0,04 s, SBOM 2 kB
osv-scanner scan source -L proj.cdx.json
# Scanned …/proj.cdx.json file and found 1 package
# Total 1 package affected by 4 known vulnerabilities (0 Critical, 2 High, 2 Medium, …)
```
SBOM (nazwa pliku musi kończyć się `.cdx.json`/`.spdx.json`, żeby osv-scanner rozpoznał format) pozwala
skanować zależności bez dostępu do źródeł – np. SBOM dostarczony przez dostawcę oprogramowania albo
wygenerowany z obrazu kontenera (`trivy image --format cyclonedx …`). Wyjątki z `osv-scanner.toml`
działają tylko, gdy plik konfiguracji leży obok skanowanego pliku lub podasz `--config` – stąd
4 podatności zamiast 3 z przepisu 14.

Sprawdzone także: po zmianie `ignoreUntil` na datę miniona (2026-09-01) wyjątek przestał działać –
raport znów pokazał 4 podatności bez „Filtered”. Z SBOM i `--config proj/osv-scanner.toml` wyjątek
zadziałał (`Filtered 1 vulnerability`).


## 5. Jakość, wydajność, limity i typowe błędy

- **Czas**: 4875 pakietów z `yarn.lock` – 2,7 s; mały lockfile – poniżej 1 s (oba z zapytaniami do API
  OSV przez sieć). SBOM z `trivy fs` – 0,04 s.
- **Liczba podatności zależy od widoku**: identyfikatory GHSA/CVE/PYSEC tej samej luki są aliasami – w JSON
  zobaczysz więcej ID niż w podsumowaniu („3 known vulnerabilities” przy 6 ID); w raportach podawaj liczbę
  z podsumowania.

- **Największa pułapka to skan katalogowy** — patrz sekcja 2.2. Zawsze `-L <plik>` per lockfile.
- **Wymaga sieci** przy każdym uruchomieniu bez wcześniej pobranej bazy offline — jeśli
  pośrednik piaskownicy ma przerwę, skan się nie wykona.
- **Duże drzewa zależności = duże raporty** — `requirements.txt` z dwiema liniami dał
  kilkanaście trafień z powodu przechodnich zależności; dla realnego projektu Danaco (setki
  pakietów npm) spodziewaj się dziesiątek-setek wpisów — grupuj po pakiecie przy prezentacji
  użytkownikowi, nie wypisuj surowej listy CVE.
- **`fix` nieinteraktywny nie zmienia plików** — nie polegaj na nim jako na automatycznej
  naprawie bez przeglądu.
- **Duplikaty w tabeli `table`/`markdown`:** ten sam wiersz PACKAGE/VERSION może się powtórzyć
  dla kilku CVE (widoczne w przepisie 1 i 4) — przy liczeniu "ile pakietów jest podatnych"
  licz unikalne `(PACKAGE, VERSION)`, nie liczbę wierszy tabeli.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Bramka pełnego audytu zależności:** znajdź lockfile (`fd -e lock -e json --glob
  "*lock*"`), dla każdego uruchom `osv-scanner scan source -L <plik> -f json`, zbierz wyniki;
  dla komponentu Go dodatkowo `govulncheck ./...` (dokładniejsza analiza dosięgalności); dla
  obrazu Dockera dodatkowo `trivy image <obraz>`.
- **Weryfikacja wyniku:** parsuj `-f json` (`results[].packages[].vulnerabilities[]`), licz
  unikalne pary pakiet+wersja, nie surowe wiersze tabeli tekstowej.
- **`pip-audit`** (przez `uvx`, skill `uvx` przepis 18) i **`npm audit`/`pnpm audit`** – audyty natywne
  ekosystemów; osv-scanner łączy wiele ekosystemów w jednym raporcie i jednym formacie.
- **`lefthook`/CI**: `osv-scanner scan source -r . --format sarif --output-file osv.sarif` w `pre-push`
  albo zadaniu nocnym (nowe podatności pojawiają się w bazie bez zmian w kodzie).
- **SBOM przy okazji:** formaty `cyclonedx-1-6`/`spdx-2-3` dają od razu wykaz komponentów —
  alternatywa dla osobnego wywołania `syft`, gdy i tak robisz skan bezpieczeństwa.

## Checklista

- [ ] Skan wskazuje pliki blokad jawnie (`--lockfile`, `-L`) albo katalog z rekurencją (`-r`) – patrz
      pułapka 2.2; liczba „found N packages” na stderr zgadza się z oczekiwaną.
- [ ] Wynik JSON zachowany jako artefakt; dla ludzi `--format markdown`/`table`, dla code scanning `sarif`.
- [ ] Kod wyjścia w bramce: 0 – brak podatności (po filtrach), 1 – są podatności, inne – błąd narzędzia.
- [ ] Wyjątki tylko w `osv-scanner.toml` z `reason` i `ignoreUntil`; przegląd przy każdym wygaśnięciu.
- [ ] Naprawa: `osv-scanner fix` (propozycje wersji) + testy projektu; aktualizacja lockfile w osobnym commicie.
- [ ] Praca bez sieci: wcześniej `--download-offline-databases`, potem `--offline-vulnerabilities`.
- [ ] Ten sam skan także dla SBOM obrazów kontenerów i paczek od dostawców (`trivy … --format cyclonedx`),
      nie tylko dla własnych lockfile.
- [ ] Raport dla klienta: liczby z podsumowania (bez aliasów), lista pakietów z wersją naprawiającą,
      plan aktualizacji i lista świadomych wyjątków z datami.

## Ścieżka nauki

1. Przepisy 1–2, 4, 6 – skan npm/Python, JSON i Markdown.
2. Przepisy 3, 5, 9, 11 – Go i analiza wywołań, SARIF, wszystkie podatności, wiele lockfile.
3. Przepisy 7–8, 10, 12 – licencje, tryb offline, naprawy, typowe błędy wywołania.
4. Przepisy 13–15 – duże monorepo, świadome wyjątki, SBOM z innych narzędzi.

Zasada: skaner pokazuje znane (opublikowane w bazie OSV) podatności w konkretnych wersjach – o ryzyku decyduje użycie (czy podatny kod jest
wywoływany), ekspozycja (sieć, dane wejściowe od użytkowników) i dostępność poprawki; każdą decyzję „nie naprawiamy” zapisz w `osv-scanner.toml` z datą przeglądu.

## 7. Licencja

`osv-scanner` jest projektem Google na licencji **Apache 2.0** — pełna swoboda użycia
komercyjnego. Baza OSV.dev jest publicznym zasobem (dane pod licencjami źródeł, głównie CC-BY
4.0/podobne, bez ograniczeń dla samego sprawdzania).
