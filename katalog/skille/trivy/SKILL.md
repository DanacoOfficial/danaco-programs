---
name: trivy
description: "trivy 0.74 — skaner podatności (CVE) obrazów kontenerów, katalogów, repozytoriów i SBOM: pakiety systemowe (apt/apk/rpm) i zależności językowe (pip, npm, go, maven…) w jednym przebiegu, plus błędne konfiguracje (Dockerfile, Kubernetes, Terraform, Helm), sekrety i licencje. Użyj, gdy pada „audyt obrazu Dockera przed wdrożeniem”, „czy zależności mają CVE”, „bramka bezpieczeństwa w CI”, „sprawdź Dockerfile/manifest Kubernetes”, „SBOM”. Uczy triażu (status poprawki, ignore-unfixed, minimalna wersja docelowa — skrypt plan-naprawy.py), bramki --exit-code, polityki .trivyignore z datą wygaśnięcia, pracy ze wspólną bazą tylko do odczytu (--skip-db-update, --cache-backend memory), pułapek (config nie zna --skip-db-update, .trivyignore czytany z bieżącego katalogu, obraz Debiana: 229 z 230 CVE bez poprawki). Same zależności bez obrazu: osv-scanner; Go z dosięgalnością: govulncheck; sekrety w historii git: gitleaks."
---

# trivy — podatności, konfiguracje i sekrety w obrazach i kodzie

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Trivy (Aqua Security) porównuje wersje zainstalowanych pakietów z bazą podatności (NVD, GitHub
Advisory, bazy dystrybucji) i sprawdza pliki konfiguracyjne regułami (Rego). Cele: `image` (obraz
lokalny, z rejestru albo `--input plik.tar`), `fs` (katalog), `repository`, `sbom`, `config`.
Skanery: `vuln` (CVE), `misconfig`, `secret`, `license`.

Kiedy sięgać:
- obraz kontenera przed wdrożeniem — jedyne narzędzie w zestawie widzące jednocześnie pakiety systemu
  w warstwach obrazu i zależności aplikacji;
- bramka CI: „brak CRITICAL/HIGH z dostępną poprawką”;
- przegląd Dockerfile i manifestów Kubernetes/Terraform;
- SBOM (CycloneDX/SPDX) do archiwum lub dla klienta.

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| zależności projektu bez obrazu, szybko | `osv-scanner` | lżejszy, ta sama klasa wyników |
| Go: czy podatna funkcja jest wywoływana | `govulncheck` | analiza dosięgalności; trivy zgłasza samą obecność wersji |
| sekrety w historii git | `gitleaks` | trivy patrzy na stan plików, nie na historię commitów |
| styl i dobre praktyki Dockerfile | `hadolint` | więcej reguł dla samego Dockerfile |
| błędy w kodzie aplikacji | `opengrep`, `joern` | trivy nie analizuje kodu, tylko wersje i konfiguracje |
| działająca aplikacja WWW | `zap` | skan dynamiczny |

## 2. Uruchamianie na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `trivy` → `/danaco-nexus/danaco-programs/bezpieczenstwo/trivy` |
| Wersja | `trivy version` → `Version: 0.74.0` + data bazy (`UpdatedAt`, `NextUpdate`) |
| Cache konta | `--cache-dir` domyślnie `$XDG_CACHE_HOME/trivy` (dla admina `/danaco-nexus/danaco-cache/konta/admin/xdg/trivy`): baza 1,4 GB + reguły `policy/` 3 MB |
| Wspólna baza | `/danaco-nexus/danaco-cache/trivy/db/trivy.db` (1,4 GB, właściciel root, tylko do odczytu; stan bazy z 30.09.2026) |
| Sieć | aktualizacja bazy (raz na dobę) z `mirror.gcr.io`; reguły `config` z `mirror.gcr.io/aquasec/trivy-checks` |

**Nie pobieraj własnej kopii bazy (1,4 GB) do katalogu zadania.** Użyj istniejącej:

```bash
# baza wspólna, bez zapisu: fs i sbom
trivy fs --cache-dir /danaco-nexus/danaco-cache/trivy --skip-db-update --scanners vuln -q projekt
# obraz: dodatkowo cache warstw w pamięci (wspólny katalog nie ma prawa zapisu do fanal.db)
trivy image --cache-dir /danaco-nexus/danaco-cache/trivy --cache-backend memory --skip-db-update --scanners vuln -q obraz:tag
```

Bez `--cache-backend memory` skan obrazu ze wspólną bazą kończy się `unable to open cache DB:
open /danaco-nexus/danaco-cache/trivy/fanal/fanal.db: permission denied`. Sprawdź świeżość bazy przed raportem
(`cat /danaco-nexus/danaco-cache/trivy/db/metadata.json` → `UpdatedAt`) i podaj ją w raporcie — baza sprzed kilku
dni nie zna najnowszych CVE.

Czasy z bazą w cache: `fs` 0,1–0,2 s, obraz alpine 0,7 s, obraz Debian 1,2 s, `config` 1,1 s;
RAM 100–160 MB.

## 3. Wiedza dziedzinowa: jak czytać wynik i decydować

Każde ustalenie `vuln` ma: `VulnerabilityID`, `PkgName`, `InstalledVersion`, `FixedVersion`,
`Status`, `Severity` (z CVSS dostawcy), `PkgPath`/`Target` (gdzie leży). Decyzje:

| Status | Znaczenie | Co robić |
|---|---|---|
| `fixed` | jest wersja z poprawką | aktualizuj do `FixedVersion` (przepis 4) |
| `affected` | podatne, poprawki brak | oceń ekspozycję; zmień obraz bazowy albo zaakceptuj z terminem |
| `fix_deferred` | dystrybucja odłożyła poprawkę | jak `affected` |
| `will_not_fix` | dystrybucja nie naprawi (zwykle niskie ryzyko w jej ocenie) | zaakceptuj z uzasadnieniem albo usuń pakiet |

Zmierzone na obrazach bazowych dostępnych lokalnie:

| Obraz | Wszystkie CVE | CRITICAL | z poprawką |
|---|---|---|---|
| `debian:bookworm-slim` (Debian 12.15) | 230 (4 CRITICAL, 52 HIGH) | 4 (`perl-base`, `zlib1g`) | **1** (176 `affected`, 39 `fix_deferred`, 14 `will_not_fix`) |
| `valkey/valkey:9-alpine` (Alpine 3.24.2) | 0 | 0 | — |

Wnioski:
- **Bramka bez `--ignore-unfixed` na obrazie Debiana zawsze będzie czerwona** — nic nie da się
  zrobić aktualizacją. Bramka „CRITICAL/HIGH z poprawką” (przepis 3) jest wykonalna; pełna lista
  idzie do raportu ryzyka.
- **Wybór obrazu bazowego to największa dźwignia**: Alpine/distroless/`-slim` mają mniej pakietów i
  mniej CVE. Zmiana bazy z Debiana na Alpine usuwa setki pozycji naraz.
- **Waga to nie ryzyko.** CRITICAL w bibliotece, której aplikacja nie ładuje (np. `perl-base` w
  obrazie z aplikacją Node), jest mniej pilny niż HIGH w bibliotece parsującej dane od użytkownika.
  Opisz w raporcie, czy pakiet jest używany w ścieżce wejścia.
- **Gałąź bez wsparcia**: `django==2.2.0` — poprawki dla gałęzi 2.2 kończą się na 2.2.28, nowsze CVE
  naprawia dopiero 4.2/5.x; plan naprawy (przepis 4) pokazuje wtedy skok o wersję główną —
  to praca programistyczna, nie „bump”.

**Dobry raport z trivy** zawiera: datę bazy, cel i wersję obrazu (digest), liczby wg wagi i statusu,
listę akcji „pakiet → wersja docelowa”, ryzyka zaakceptowane (z terminem i właścicielem), błędne
konfiguracje z numerami reguł.

## 4. Opcje istotne w praktyce

| Opcja | Znaczenie |
|---|---|
| `--scanners vuln,misconfig,secret,license` | domyślnie `fs`/`image`: `vuln,secret`; `misconfig` trzeba dopisać |
| `-s/--severity HIGH,CRITICAL` | filtr wag (działa też na kod wyjścia) |
| `--ignore-unfixed` | tylko podatności z poprawką |
| `--exit-code 1` | kod 1, gdy po filtrach coś zostało (domyślnie 0 zawsze) |
| `--ignorefile plik` | polityka wyjątków; domyślnie `.trivyignore` **w bieżącym katalogu** |
| `--dependency-tree` | w tabeli pokazuje, która zależność bezpośrednia wciąga podatną (npm, i in.) |
| `-f json\|sarif\|cyclonedx\|spdx-json\|table\|github` + `--output` | format i plik |
| `--pkg-types os,library` | tylko pakiety systemowe albo tylko biblioteki |
| `--skip-dirs`, `--skip-files` | wykluczenia (np. `node_modules` testów, `vendor`) |
| `--skip-db-update` (vuln), `--skip-check-update` (config) | bez sieci, z istniejącą bazą/regułami |
| `--cache-backend memory` | cache warstw obrazu w pamięci (wspólna baza tylko do odczytu) |

## 5. Przepisy krok po kroku (sprawdzone 02.10.2026)

Projekt próbny: `requirements.txt` (`django==2.2.0`, `requests==2.19.0`, `flask==2.0.0`) i
`package-lock.json` (`lodash 4.17.15`, `minimist 1.2.5`). Zmienna `T="trivy fs --cache-dir
/danaco-nexus/danaco-cache/trivy --skip-db-update --scanners vuln -q"`.

### Przepis 1. Skan katalogu do JSON i liczby wg wagi

```bash
$T -f json --output wynik.json projekt
jq -r '.Results[] | "\(.Target) \(.Type): " + ([.Vulnerabilities[]?.Severity] | group_by(.) | map("\(.[0])=\(length)") | join(" "))' wynik.json
# package-lock.json npm: CRITICAL=1 HIGH=4 MEDIUM=3
# requirements.txt pip: CRITICAL=6 HIGH=17 LOW=5 MEDIUM=20
```

Zawsze zapisuj JSON; tabelę dla człowieka zrobisz później bez ponownego skanu:
`trivy convert --format table wynik.json`.

### Przepis 2. Lista krytycznych z wersją naprawiającą

```bash
jq -r '.Results[].Vulnerabilities[]? | select(.Severity=="CRITICAL") | "\(.VulnerabilityID) \(.PkgName) \(.InstalledVersion) -> \(.FixedVersion) [\(.Status)]"' wynik.json
# CVE-2021-44906 minimist 1.2.5 -> 1.2.6, 0.2.4 [fixed]
# CVE-2019-14234 django 2.2.0 -> 1.11.23, 2.1.11, 2.2.4 [fixed] …
```

`FixedVersion` bywa listą gałęzi (`1.11.23, 2.1.11, 2.2.4`) — wybierz wersję z gałęzi, której
używasz (przepis 4 robi to automatycznie).

### Przepis 3. Bramka CI

```bash
$T --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 projekt -f json --output brama.json
echo "kod=$?"     # 1 = są naprawialne HIGH/CRITICAL → zatrzymaj wydanie
```

Na projekcie próbnym: kod 1 (28 naprawialnych HIGH/CRITICAL). Na obrazie `debian:bookworm-slim` ta
sama bramka: kod 0 (jedyna naprawialna podatność nie była HIGH/CRITICAL), mimo 56 HIGH/CRITICAL
bez poprawki. Pełny raport (bez `--ignore-unfixed`) dołącz osobno.

### Przepis 4. Plan naprawy — minimalna wersja docelowa na pakiet

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/trivy/references/plan-naprawy.py wynik.json
# CRITICAL package-lock.json: minimist 1.2.5 -> 1.2.6  (1 CVE)
# CRITICAL requirements.txt: django 2.2.0 -> 5.2.16  (41 CVE)
# HIGH     package-lock.json: lodash 4.17.15 -> 4.18.0  (7 CVE)
# HIGH     requirements.txt: flask 2.0.0 -> 3.1.3  (2 CVE)
# HIGH     requirements.txt: requests 2.19.0 -> 2.33.0  (5 CVE)
python3 …/plan-naprawy.py wynik.json --min CRITICAL     # django 2.2.0 -> 4.2.26 (6 CVE)
```

Skrypt bierze dla każdej CVE najmniejszą wersję ≥ zainstalowanej (najpierw z tej samej gałęzi
głównej), a dla pakietu — najwyższą z nich. Skok wersji głównej (django 2 → 5) oznacz w raporcie jako
migrację wymagającą testów. Po aktualizacji: ponowny skan i porównanie liczby CVE.

### Przepis 5. Wyjątki z uzasadnieniem i terminem (`.trivyignore`)

```text
# .trivyignore — w katalogu, z którego uruchamiasz trivy (albo --ignorefile)
# minimist: tylko w narzędziach budowania, nie w produkcji; przegląd do 2026-12-31 (J. Kowalski)
CVE-2021-44906 exp:2026-12-31
```

Sprawdzone: plik w katalogu skanowanego projektu **nie jest czytany**, gdy uruchamiasz trivy z
innego katalogu — działa z bieżącego katalogu albo przez `--ignorefile projekt/.trivyignore`.
Wpis z datą w przeszłości (`exp:2020-01-01`) przestaje działać i podatność wraca do raportu — tak
wyjątki same wygasają. Każdy wpis: CVE, powód, termin, właściciel.

### Przepis 6. Obraz kontenera

```bash
trivy image --cache-dir /danaco-nexus/danaco-cache/trivy --cache-backend memory --skip-db-update \
  --scanners vuln -q -f json --output obraz.json debian:bookworm-slim
jq -r '[.Results[].Vulnerabilities[]?.Status] | group_by(.) | map("\(.[0])=\(length)") | join(" ")' obraz.json
# affected=176 fix_deferred=39 fixed=1 will_not_fix=14
```

Obraz musi być lokalnie (`docker images`) — inaczej trivy pobierze go z rejestru. Obraz z pliku:
`docker save obraz:tag -o obraz.tar && trivy image --input obraz.tar …`. Testuj wyłącznie obrazy
własne albo publiczne obrazy bazowe.

### Przepis 7. Dockerfile i Kubernetes (`config`)

```bash
trivy config --skip-check-update -q -f json --output konf.json katalog
jq -r '.Results[] | .Target as $t | .Misconfigurations[]? | "\($t) \(.ID) \(.Severity) \(.Title)"' konf.json
```

Na Dockerfile z `USER root` i `apt-get install` bez `--no-install-recommends`: `DS-0002` (HIGH,
użytkownik root), `DS-0029` (HIGH), `DS-0026` (LOW, brak HEALTHCHECK). Na Deployment z
`privileged: true` i `nginx:latest`: 18 ustaleń, m.in. `KSV-0017` Privileged (HIGH), `KSV-0014`
system plików nie tylko do odczytu (HIGH), `KSV-0013` tag `latest`, `KSV-0011/0018` brak limitów CPU i
pamięci. `ADD https://…` w Dockerfile nie został zgłoszony — `hadolint` uzupełnia.
`config` używa reguł z cache konta (`policy/`); z `--cache-dir /danaco-nexus/danaco-cache/trivy` też zadziałało.
`config` **nie zna `--skip-db-update`** (`unknown flag`) — tu jest `--skip-check-update`.

### Przepis 8. Sekrety w plikach

```bash
trivy fs --cache-dir /danaco-nexus/danaco-cache/trivy --skip-db-update --scanners secret -q -f json --output sek.json katalog
jq -r '.Results[] | .Target as $t | .Secrets[]? | "\($t):\(.StartLine) \(.RuleID) \(.Severity)"' sek.json
# app.env:1 github-pat CRITICAL
# app.env:2 stripe-secret-token CRITICAL
```

Losowe tokeny o realnym formacie (`ghp_` + 36 znaków, `sk_live_` + 24) wykryte; wartości w wyniku
są zamaskowane (`*****`). Przykładowe klucze z dokumentacji dostawców (np. `AKIAIOSFODNN7EXAMPLE`)
bywają pomijane — do testu skuteczności używaj losowych ciągów o realnym formacie. Historia git —
`gitleaks`.

### Przepis 9. SBOM i skan SBOM

```bash
trivy fs --cache-dir /danaco-nexus/danaco-cache/trivy --skip-db-update -q --format cyclonedx --output sbom.json projekt
trivy sbom --cache-dir /danaco-nexus/danaco-cache/trivy --skip-db-update -q sbom.json
```

SBOM krąży między etapami potoku bez kodu źródłowego; skan SBOM daje te same CVE.

### Przepis 10. Która zależność wciąga podatną

```bash
$T --severity HIGH,CRITICAL --dependency-tree projekt
```

Tabela pokaże pakiet, CVE, wersję naprawiającą i (dla zależności przechodnich w lockfile z drzewem)
ścieżkę od zależności bezpośredniej — aktualizujesz wtedy rodzica, nie wpisujesz wersji wnuka ręcznie.

## 6. Pułapki

- **Kod wyjścia domyślnie 0** nawet przy CRITICAL — bramka tylko z `--exit-code 1`.
- **`.trivyignore` z bieżącego katalogu**, nie z celu skanu — `--ignorefile`.
- **`config` nie przyjmuje `--skip-db-update`**; `image` ze wspólną bazą wymaga `--cache-backend memory`.
- **`misconfig` nie jest domyślny w `fs`/`image`** — dopisz do `--scanners` albo użyj `config`.
- **Stara baza** — `--skip-db-update` używa bazy, jaka jest; podaj jej datę w raporcie.
- **Obraz spoza dysku jest pobierany** z rejestru (czas, dysk) — sprawdź `docker images`.
- **Duże raporty** (setki pozycji) — agreguj `jq`/skryptem, nie wklejaj tabeli do rozmowy.
- **Sekrety**: wynik maskuje wartości, ale plik z sekretem trzeba i tak usunąć z repozytorium i
  unieważnić klucz — znalezienie to dopiero początek.

## 7. Łączenie z innymi programami

- Potok obrazu: `hadolint Dockerfile` → `trivy config .` → budowa → `trivy image` (vuln) →
  `trivy … --format cyclonedx` (SBOM) → archiwum.
- Kod: `osv-scanner`/`govulncheck` wcześnie w CI, `trivy image` na gotowym obrazie.
- `gitleaks` (historia git), `opengrep` (wzorce w kodzie), `zap` (aplikacja działająca lokalnie).
- `jq` — agregacje JSON; SARIF (`-f sarif`) do narzędzi przeglądu kodu.

## 8. Licencja

Trivy — Apache 2.0. Baza podatności agregowana z publicznych źródeł (NVD, GitHub Advisory, bazy
dystrybucji), udostępniana do użytku w narzędziach otwartych i komercyjnych.
