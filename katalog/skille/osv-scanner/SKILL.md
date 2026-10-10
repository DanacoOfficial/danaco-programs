---
name: osv-scanner
description: "Sprawdza podatności zależności z bazy OSV (GitHub Advisory, PyPA, RustSec, Go, npm i inne) na podstawie plików blokad i manifestów wielu ekosystemów naraz, także SBOM CycloneDX i SPDX (osv-scanner 2.6.0); raport tabela, JSON, SARIF, Markdown, wyjątki z datą ważności, tryb offline. Używaj zawsze po zmianie zależności i przed wydaniem, przy audycie bibliotek projektu albo monorepo (package-lock, yarn.lock, requirements.txt, poetry.lock, go.mod, Cargo.lock, pom.xml), w bramce CI i gdy pada pytanie, czy biblioteki projektu mają znane CVE. Obrazy kontenerów i pakiety systemowe to trivy, dosięgalność w Go to govulncheck, sekrety to gitleaks."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie osv-scanner (wymaga sieci albo pobranej bazy offline); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0082
  program: osv-scanner
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "2.6.0"
---

# osv-scanner — znane podatności zależności

Skaner Google czyta dokładne wersje pakietów z plików blokad (nie zakresy z manifestu), dla
`requirements.txt` sam rozwiązuje zależności przechodnie, i porównuje je z bazą OSV.dev. Jeden
przebieg obejmuje wszystkie ekosystemy w drzewie katalogów.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `osv-scanner` (binarka Go w `/danaco-nexus/danaco-programs/bin`) |
| wersja | 2.6.0 (osv-scalibr 0.5.2) |
| sieć | domyślnie pyta API `api.osv.dev`; bez sieci — baza offline w `$XDG_CACHE_HOME/osv-scalibr/<ekosystem>/all.zip` (PyPI: 35 MB) |
| kody wyjścia | 0 — brak podatności po filtrach; 1 — są podatności; 128 — nie znaleziono żadnych plików zależności; inne — błąd |
| czas | mały projekt 2–3 s, `yarn.lock` z 4875 pakietami 2,7 s |

Kiedy co innego: obraz kontenera, pakiety apt i apk, pliki IaC — `trivy`; projekt Go, gdy liczy się,
czy podatna funkcja jest wywoływana — `govulncheck`; tylko Python ze środowiska — `pip-audit`;
Rust z polityką licencji — `cargo-deny`; sekrety — `gitleaks`.

## Wywołanie

| Opcja `scan source` | Działanie |
|---|---|
| `-r KATALOG` | rekurencyjnie wszystkie rozpoznane pliki (działa; stara uwaga o „No package sources found” jest nieaktualna) |
| `-L PLIK` (powtarzalne) | konkretny plik blokady albo SBOM (`*.cdx.json`, `*.spdx.json`) |
| `--format table\|json\|sarif\|markdown\|html\|cyclonedx-1-6\|spdx-2-3\|gh-annotations` | format wyniku |
| `--output-file PLIK` | zapis do pliku (nie `-o`) |
| `--config PLIK` | wyjątki; domyślnie `osv-scanner.toml` obok skanowanego pliku |
| `--all-vulns`, `--all-packages` | bez filtrów, pełna lista |
| `--licenses=MIT,Apache-2.0` | dodatkowo kontrola licencji względem listy dozwolonych |
| `--experimental-exclude g:WZORZEC` | wykluczenie katalogów (np. `g:**/testdata/**`) |
| `--download-offline-databases`, `--offline-vulnerabilities`, `--offline` | baza lokalna i praca bez sieci |

## Przepisy

### Skan katalogu z policzeniem wyników w JSON

```bash przepis
echo 'django==2.2.0' > requirements.txt
osv-scanner scan source -r . --format json --output-file wynik.json 2>/dev/null || echo "kod=$?"
jq -r '.results[].packages[] | "\(.package.ecosystem) \(.package.name) \(.package.version) grup=\(.groups | length)"' wynik.json
# oczekiwane: kod=1
# oczekiwane: PyPI django 2.2.0 grup=
```

W JSON jest więcej identyfikatorów (`vulnerabilities`, z aliasami GHSA, CVE, PYSEC) niż podatności
w podsumowaniu. W raporcie podawaj liczbę grup (`groups`) albo liczbę z wiersza `Total …` —
to ta sama luka pod różnymi identyfikatorami.

### Wiele ekosystemów naraz, wynik do opisu PR

```bash przepis
mkdir -p api web
echo 'requests==2.19.0' > api/requirements.txt
cat > web/package-lock.json <<'EOF'
{"name":"x","version":"1.0.0","lockfileVersion":3,"requires":true,"packages":{"":{"name":"x","version":"1.0.0","dependencies":{"lodash":"4.17.15"}},"node_modules/lodash":{"version":"4.17.15","license":"MIT"}}}
EOF
osv-scanner scan source -r . --format markdown --output-file raport.md 2>/dev/null || true
grep -oE '\| (PyPI|npm) +\| (requests|urllib3|lodash)' raport.md | sort -u | tr -s ' ' | head -3
# oczekiwane: | PyPI | requests
# oczekiwane: | npm | lodash
```

Z formatem `markdown` i `table` dziennik skanu („Scanning dir…”) trafia na standardowe wyjście
razem z tabelą — zapisuj raport przez `--output-file`, nie przekierowaniem `>`.

### Świadomy wyjątek z powodem i datą ważności

```bash przepis
echo 'django==2.2.0' > requirements.txt
cat > osv-scanner.toml <<'EOF'
[[IgnoredVulns]]
id = "GHSA-frmv-pr5f-9mcr"
ignoreUntil = 2099-12-31
reason = "Przegląd 10.10.2026: podatna funkcja nieużywana"
EOF
osv-scanner scan source -r . 2>&1 | grep -E 'filtered out|Filtered' || true
# oczekiwane: Przegląd 10.10.2026: podatna funkcja nieużywana
# oczekiwane: Filtered 1 vulnerability from output
```

Wyjątki wpisuj po identyfikatorze, z `reason` i `ignoreUntil` — po dacie podatność wraca do raportu
i wymusza ponowną ocenę. Nie wyłączaj całego pakietu. Plik konfiguracji działa, gdy leży obok
skanowanego pliku blokady albo podasz `--config`.

### SBOM z innego narzędzia

```bash przepis
cat > dostawca.cdx.json <<'EOF'
{"bomFormat":"CycloneDX","specVersion":"1.5","version":1,"components":[{"type":"library","name":"lodash","version":"4.17.15","purl":"pkg:npm/lodash@4.17.15"}]}
EOF
osv-scanner scan source -L dostawca.cdx.json 2>&1 | grep -E 'Total' || true
# oczekiwane: Total 1 package affected by 4 known vulnerabilities
# limit: 120
```

Nazwa musi kończyć się `.cdx.json` albo `.spdx.json`, inaczej plik nie zostanie rozpoznany. Tak
skanujesz oprogramowanie dostawcy bez źródeł albo SBOM obrazu z `trivy image --format cyclonedx`.

### Praca bez sieci

```bash przepis
echo 'django==2.2.0' > requirements.txt
osv-scanner scan source -r . --offline-vulnerabilities --download-offline-databases >/dev/null 2>&1 || true
osv-scanner scan source -r . --offline 2>&1 | grep -E '^Total' || true
# oczekiwane: affected by
# limit: 300
```

Pierwsze wywołanie pobiera bazę ekosystemów obecnych w projekcie do
`$XDG_CACHE_HOME/osv-scalibr/`; kolejne z `--offline` nie łączą się z siecią. Samo `--offline` bez
pobranej bazy kończy się błędem „no offline version of the OSV database is available”. Bazę
odświeżaj przed audytem, bo nowe podatności pojawiają się bez zmian w kodzie.

## Bramka i naprawa

- CI: `osv-scanner scan source -r . --format sarif --output-file osv.sarif` — kod 1 zatrzymuje potok;
  w repozytorium bez plików zależności dodaj `--allow-no-lockfiles`, inaczej kod 128.
- Zadanie nocne: ten sam skan bez zmian w kodzie wykrywa nowo opublikowane podatności.
- Naprawa: wersja naprawiająca jest w kolumnie `FIXED VERSION` (`affected[].ranges` w JSON).
  `osv-scanner fix -M package.json -L package-lock.json` proponuje podniesienia wersji dla npm
  i Maven, ale może uruchamiać skrypty menedżera pakietów — tylko na zaufanym kodzie. Zwykle
  aktualizuj ręcznie (`npm install pakiet@wersja`, `uv lock --upgrade-package`) i uruchom testy.
- Raport dla klienta: grupuj po pakiecie z najwyższą potrzebną wersją naprawiającą; nie wypisuj
  setek identyfikatorów.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `flag provided but not defined: -o` | plik wyniku to `--output-file` | `--output-file wynik.json` |
| `requirements.txt` z dwoma wierszami daje dziesiątki trafień | rozwiązane zależności przechodnie (urllib3, idna) | to prawdziwe ryzyko; naprawiaj przez przypięcie wersji |
| zakres `^4.17.0` z `package.json` nie jest skanowany dokładnie | brak pliku blokady | skanuj `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml` |
| ostrzeżenie o govulncheck przy `go.mod` | analiza wywołań wymaga budowalnego modułu i Go | uruchom `govulncheck ./...` w katalogu modułu |
| raport JSON zawiera log | przekierowanie `>` zamiast `--output-file` | `--output-file` |
| kod 128 w pustym repozytorium | brak rozpoznanych plików | `--allow-no-lockfiles` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `osv-scanner` · danaco-id-0082 · plik `SKILL.md`
