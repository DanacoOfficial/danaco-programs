---
name: trivy
description: "Skanuje obrazy kontenerów, katalogi, repozytoria i SBOM pod kątem podatności CVE pakietów systemowych (apt, apk, rpm) i bibliotek (pip, npm, Go, Maven), błędnych konfiguracji (Dockerfile, Kubernetes, Terraform, Helm), sekretów i licencji; tworzy SBOM CycloneDX i SPDX (Trivy 0.74.0). Używaj zawsze przed wdrożeniem obrazu Docker, w bramce bezpieczeństwa CI, przy przeglądzie Dockerfile i manifestów Kubernetes, przy pytaniu, czy obraz albo zależności mają CVE, oraz gdy potrzebny jest SBOM lub plan aktualizacji pakietów. Same zależności wielu ekosystemów szybciej sprawdzi osv-scanner, dosięgalność w Go govulncheck, sekrety w historii git gitleaks."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie trivy (baza CVE w pamięci konta, aktualizacja z sieci raz na dobę); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0089
  program: trivy
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.74.0"
---

# trivy — podatności, konfiguracje i sekrety w obrazach i kodzie

Trivy (Aqua Security) porównuje wersje zainstalowanych pakietów z bazą podatności (NVD, GitHub
Advisory, bazy dystrybucji) i sprawdza pliki konfiguracyjne regułami Rego. Cele: `image`, `fs`,
`repository`, `sbom`, `config`; skanery: `vuln`, `misconfig`, `secret`, `license`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `trivy` → `/danaco-nexus/danaco-programs/bezpieczenstwo/trivy` |
| baza CVE | `$XDG_CACHE_HOME/trivy/db` konta (1,4 GB), aktualizowana z `mirror.gcr.io`, gdy minie `NextUpdate`; stan: `trivy --version` (`UpdatedAt`) |
| wspólna kopia | `/danaco-nexus/danaco-cache/packages/trivy` — tylko do odczytu i nieaktualna (30.09.2026); używaj jej wyłącznie bez sieci: `--cache-dir /danaco-nexus/danaco-cache/packages/trivy --skip-db-update`, przy `image` także `--cache-backend memory` |
| czas | `fs` 0,2 s, `config` 1,9 s, obraz Debiana 1,2 s (baza już pobrana) |
| kody wyjścia | domyślnie **zawsze 0**; `--exit-code 1` daje 1, gdy po filtrach coś zostało |

Kiedy co innego: zależności wielu ekosystemów z rozwiązaniem zależności przechodnich z
`requirements.txt` — `osv-scanner` (trivy czyta tylko wypisane wiersze); Go, czy podatna funkcja
jest wywoływana — `govulncheck`; sekrety w historii git — `gitleaks`; styl Dockerfile — `hadolint`;
błędy w kodzie — `semgrep`, `opengrep`; działająca aplikacja WWW — `zap`.

## Opcje istotne w praktyce

| Opcja | Znaczenie |
|---|---|
| `--scanners vuln,misconfig,secret,license` | domyślnie `fs` i `image` mają `vuln,secret`; `misconfig` dopisz albo użyj `trivy config` |
| `-s HIGH,CRITICAL`, `--ignore-unfixed` | filtr wag i tylko podatności z poprawką (działa też na kod wyjścia) |
| `--ignorefile PLIK` | wyjątki; domyślnie `.trivyignore` z **bieżącego katalogu**, nie z celu skanu |
| `-f json\|sarif\|table\|cyclonedx\|spdx-json\|github`, `--output PLIK` | format i plik |
| `--dependency-tree` | która zależność bezpośrednia wciąga podatną (lockfile z drzewem) |
| `--pkg-types os,library`, `--skip-dirs`, `--skip-files` | zawężenie |
| `--skip-db-update` (vuln), `--skip-check-update` (`config`) | bez sieci, z istniejącą bazą lub regułami |
| `trivy convert --format table wynik.json` | tabela z zapisanego JSON bez ponownego skanu |

## Jak czytać wynik

Każda podatność ma `VulnerabilityID`, `PkgName`, `InstalledVersion`, `FixedVersion`, `Status`,
`Severity`. `Status`: `fixed` — jest poprawka, aktualizuj; `affected`, `fix_deferred` — poprawki brak,
oceń ekspozycję albo zmień obraz bazowy; `will_not_fix` — dystrybucja nie naprawi, zaakceptuj
z uzasadnieniem albo usuń pakiet. Obraz `debian:bookworm-slim` miał 230 CVE, z czego tylko 1
z poprawką — bramka bez `--ignore-unfixed` na takim obrazie jest zawsze czerwona. Największą
dźwignią jest obraz bazowy (Alpine, distroless, `-slim`). Waga to nie ryzyko: CRITICAL w pakiecie,
którego aplikacja nie ładuje, jest mniej pilny niż HIGH w parserze danych od użytkownika.

Dobry raport podaje datę bazy, cel z digestem obrazu, liczby według wagi i statusu, akcje „pakiet →
wersja docelowa”, zaakceptowane ryzyka z terminem i właścicielem oraz błędne konfiguracje z ID reguł.

## Przepisy

### Skan katalogu, liczby według wagi i plan naprawy

```bash przepis
mkdir projekt && printf 'django==2.2.0\nrequests==2.19.0\n' > projekt/requirements.txt
trivy fs -q --scanners vuln -f json --output wynik.json projekt
jq -r '.Results[] | "\(.Target): " + ([.Vulnerabilities[]?.Severity] | group_by(.) | map("\(.[0])=\(length)") | join(" "))' wynik.json
python3 "$SKILL_DIR/scripts/plan-naprawy.py" wynik.json --min CRITICAL
# oczekiwane: requirements.txt: CRITICAL=
# oczekiwane: CRITICAL requirements.txt: django 2.2.0 -> 4.2.
# limit: 600
```

`scripts/plan-naprawy.py` wybiera dla każdej CVE najmniejszą wersję naprawiającą z tej samej gałęzi
głównej, a dla pakietu najwyższą z nich. Bez `--min` obejmuje wszystkie wagi i pokazuje wtedy skok
django 2 → 5 — oznacz go w raporcie jako migrację wymagającą testów, nie „podbicie wersji”.
Pierwsze uruchomienie na koncie bez bazy pobiera ją (stąd limit).

### Bramka CI

```bash przepis
mkdir projekt && echo 'django==2.2.0' > projekt/requirements.txt
trivy fs -q --scanners vuln --severity HIGH,CRITICAL --exit-code 1 projekt >/dev/null || echo "bez-ignore-unfixed kod=$?"
trivy fs -q --scanners vuln --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 -f sarif --output trivy.sarif projekt || echo "brama kod=$?"
# oczekiwane: brama kod=1
```

Bramka „brak naprawialnych HIGH i CRITICAL” jest wykonalna; pełną listę bez filtrów dołącz do raportu
ryzyka osobno. SARIF trafia do code scanning.

### Wyjątki z terminem ważności

```bash przepis
mkdir projekt && echo 'django==2.2.0' > projekt/requirements.txt
printf '# django: podatna funkcja nieużywana; przegląd do 2099-12-31 (J. Kowalski)\nCVE-2019-14234 exp:2099-12-31\n' > projekt/.trivyignore
A=$(trivy fs -q --scanners vuln -f json projekt | jq '[.Results[].Vulnerabilities[]?] | length')
B=$(trivy fs -q --scanners vuln -f json --ignorefile projekt/.trivyignore projekt | jq '[.Results[].Vulnerabilities[]?] | length')
echo "roznica=$((A - B))"
# oczekiwane: roznica=1
```

Plik `.trivyignore` w katalogu celu nie działa, gdy uruchamiasz trivy z innego katalogu — podaj
`--ignorefile`. Wpis z datą w przeszłości przestaje działać i podatność wraca. Każdy wpis: CVE,
powód, termin, właściciel.

### Dockerfile i manifesty

```bash przepis
mkdir k && printf 'FROM debian:12\nUSER root\nRUN apt-get update && apt-get install -y curl\nCMD ["bash"]\n' > k/Dockerfile
trivy config -q -f json --output konf.json k
jq -r '.Results[] | .Target as $t | .Misconfigurations[]? | "\($t) \(.ID) \(.Severity)"' konf.json | sort
# oczekiwane: Dockerfile DS-0002 HIGH
# oczekiwane: Dockerfile DS-0029 HIGH
```

DS-0002 — praca jako root, DS-0029 — `apt-get` bez `--no-install-recommends`, DS-0026 — brak
HEALTHCHECK. Na manifestach Kubernetes reguły `KSV-*` (privileged, brak limitów, tag `latest`).
`config` nie zna `--skip-db-update` (`unknown flag`) — tu jest `--skip-check-update`.

### Sekrety i SBOM

```bash przepis
mkdir s && echo "GITHUB_TOKEN=ghp_$(head -c 300 /dev/urandom | tr -dc 'A-Za-z0-9' | head -c 36)" > s/app.env
trivy fs -q --scanners secret -f json --output sek.json s
jq -r '.Results[] | .Target as $t | .Secrets[]? | "\($t):\(.StartLine) \(.RuleID) \(.Severity)"' sek.json
mkdir p && echo 'requests==2.19.0' > p/requirements.txt
trivy fs -q --format cyclonedx --output sbom.cdx.json p
trivy sbom -q -f json sbom.cdx.json | jq -r '.Results[0].Vulnerabilities[0].PkgName'
# oczekiwane: app.env:1 github-pat CRITICAL
# oczekiwane: requests
```

Wartości sekretów w wyniku są zamaskowane. Przykładowe klucze z dokumentacji dostawców bywają
pomijane — testuj losowymi ciągami o realnym formacie. SBOM krąży między etapami potoku bez kodu
źródłowego; skan SBOM daje te same CVE.

## Obraz kontenera

```bash
trivy image -q --scanners vuln -f json --output obraz.json obraz:tag
jq -r '[.Results[].Vulnerabilities[]?.Status] | group_by(.) | map("\(.[0])=\(length)") | join(" ")' obraz.json
trivy image --input obraz.tar …            # obraz zapisany przez docker save
```

Obraz musi być lokalnie (`docker images`), inaczej trivy pobierze go z rejestru. Ze wspólną kopią
bazy dodaj `--cache-backend memory` — bez tego `fanal.db: permission denied`. Potok obrazu:
`hadolint Dockerfile` → `trivy config .` → budowa → `trivy image` → SBOM `--format cyclonedx`.

## Pliki paczki

- `scripts/plan-naprawy.py` — z raportu JSON wylicza jedną minimalną wersję docelową na pakiet;
  użyj, gdy raport ma dziesiątki CVE i trzeba z niego zrobić listę aktualizacji.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| bramka przepuszcza CRITICAL | domyślny kod 0 | `--exit-code 1` |
| `.trivyignore` nie działa | czytany z bieżącego katalogu | `--ignorefile ścieżka` |
| `unknown flag: --skip-db-update` | `config` ma `--skip-check-update` | zmień opcję |
| brak wyników `misconfig` w `fs` | skaner nie jest domyślny | `--scanners vuln,misconfig` |
| raport bez najnowszych CVE | stara baza (wspólna kopia, `--skip-db-update`) | podaj datę bazy w raporcie, skanuj bazą konta |
| `requirements.txt` daje mniej CVE niż osv-scanner | trivy nie rozwiązuje zależności przechodnich bez lockfile | skanuj lockfile albo dodatkowo `osv-scanner` |
| setki pozycji w tabeli | duży obraz | agreguj `jq` albo `plan-naprawy.py`, nie wklejaj tabeli |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `trivy` · danaco-id-0089 · plik `SKILL.md`
