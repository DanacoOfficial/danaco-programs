---
name: cargo-audit
description: "Sprawdza Cargo.lock projektu Rust pod kątem podatności i porzuconych paczek z bazy RustSec (cargo-audit 0.22.2): identyfikator RUSTSEC, waga CVSS, wersja naprawcza, ostrzeżenia unmaintained, unsound i yanked, wynik tekstowy, JSON albo SARIF, wyjątki w .cargo/audit.toml. Używaj zawsze, gdy trzeba sprawdzić zależności Rust przed wydaniem, przygotować kontrolę bezpieczeństwa CI projektu Rust, ocenić zgłoszenie RUSTSEC albo wyjaśnić, skąd pochodzi podatna paczka, także gdy użytkownik mówi tylko „audyt bezpieczeństwa projektu w Ruście”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (cargo audit albo cargo-audit audit); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0055
  program: cargo-audit
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.22.2"
---

# cargo-audit

`cargo audit` porównuje wersje z `Cargo.lock` z bazą porad RustSec. Nie analizuje kodu: zgłasza
paczkę w wersji objętej poradą, nawet gdy podatna funkcja nie jest wywoływana. Decyzja, co z tym
zrobić, należy do audytującego.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cargo audit …` albo `cargo-audit audit …` (nakładka `/danaco-nexus/danaco-programs/bin/cargo-audit`) |
| wersja | 0.22.2 (`cargo-audit --version`; `cargo audit --version` wypisuje `cargo-audit-audit 0.22.2`) |
| baza porad | `$CARGO_HOME/advisory-db` = `/danaco-nexus/danaco-cache/konta/<konto>/cargo/advisory-db`, 1296 porad; pierwsze uruchomienie na koncie klonuje ją z GitHub |
| kody wyjścia | 0 brak podatności (ostrzeżenia nie blokują), 1 znaleziono podatność albo ostrzeżenie podniesione `-D` |

## Kiedy cargo-audit, a kiedy inny program

| Pytanie | Program |
|---|---|
| podatności i porzucone paczki w zależnościach Rust | `cargo-audit` |
| zakazane crate'y, duplikaty wersji, dozwolone źródła (+ te same porady) | `cargo-deny` |
| wiele ekosystemów naraz w monorepo (npm, PyPI, Go, Cargo) | `osv-scanner` |
| obraz kontenera, pakiety systemowe | `trivy` |
| nieużywane zależności | `cargo-machete` |

## Opcje, których potrzebujesz

| Opcja | Znaczenie |
|---|---|
| `-n`, `--no-fetch` | bez pobierania bazy (działa, gdy baza już jest na koncie) |
| `--stale` | dopuść przestarzałą bazę przy `-n` |
| `-D warnings` (też `unmaintained`, `unsound`, `yanked`) | ostrzeżenia kończą się kodem 1 |
| `--ignore RUSTSEC-…` | jednorazowy wyjątek; trwały — `.cargo/audit.toml` |
| `--json`, `--format sarif` | raport maszynowy; SARIF do GitHub Code Scanning |
| `-f PLIK` | inny plik `Cargo.lock` |
| `--target-os`, `--target-arch` | pomija porady dotyczące innych platform |
| `-q` | bez komunikatów o pobieraniu i skanowaniu |

`cargo audit bin ŚCIEŻKA` skanuje skompilowane binarki; pełną listę zależności widzi tylko w
binarkach zbudowanych `cargo auditable`, w zwykłych zgaduje z danych panik.

## Przepisy

Przepisy działają pod `set -e`, dlatego kod wyjścia czytają przez `|| kod=$?`; tak samo rób w skryptach CI.
`scripts/projekt-z-zaleznoscia.sh` zakłada crate z podanymi zależnościami i tworzy `Cargo.lock`
(pierwszy raz pobiera indeks crates.io do pamięci konta).

### Podatność z wersją naprawczą

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'time = "=0.1.45"' > /dev/null
cd proj
kod=0; cargo audit -q > raport.txt 2>&1 || kod=$?
grep -E '^(ID|Solution):' raport.txt; echo "kod=$kod"
# oczekiwane: RUSTSEC-2020-0071
# oczekiwane: Solution:  Upgrade to >=0.2.23
# oczekiwane: kod=1
# limit: 300
```

### Raport JSON do skryptu

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'time = "=0.1.45"' > /dev/null
cd proj
{ cargo audit -q --json 2>/dev/null || true; } | python3 -I -c '
import json, sys
d = json.load(sys.stdin)["vulnerabilities"]
print("znaleziono", d["count"], [v["advisory"]["id"] for v in d["list"]])'
# oczekiwane: znaleziono 1 ['RUSTSEC-2020-0071']
# limit: 300
```

Do raportu potrzebne są: `advisory.id`, `advisory.title`, `package.name`, `package.version`,
`versions.patched`; ostrzeżenia leżą osobno w `warnings`.

### Paczka porzucona: ostrzeżenie, które nie blokuje

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'ansi_term = "=0.12.1"' > /dev/null
cd proj
kod=0; cargo audit -q > raport.txt 2>&1 || kod=$?; echo "bez -D: kod=$kod"
kod=0; cargo audit -q -D warnings > /dev/null 2>&1 || kod=$?; echo "z -D warnings: kod=$kod"
grep -o 'RUSTSEC-2021-0139' raport.txt | head -1
# oczekiwane: bez -D: kod=0
# oczekiwane: z -D warnings: kod=1
# oczekiwane: RUSTSEC-2021-0139
# limit: 300
```

### Wyjątek z uzasadnieniem w .cargo/audit.toml

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'time = "=0.1.45"' > /dev/null
cd proj && mkdir -p .cargo
cat > .cargo/audit.toml <<'TOML'
[advisories]
# time 0.1: localtime_r nieużywane w projekcie; przegląd do 2026-12-31
ignore = ["RUSTSEC-2020-0071"]
TOML
kod=0; cargo audit -q > /dev/null 2>&1 || kod=$?; echo "kod=$kod"
# oczekiwane: kod=0
# limit: 300
```

### Skąd przychodzi podatna paczka

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'time = "=0.1.45"' > /dev/null
cd proj && cargo tree -i time | head -2
# oczekiwane: time v0.1.45
# oczekiwane: └── proj v0.1.0
# limit: 300
```

Zależność bezpośrednia naprawia się `cargo update -p time --precise …` albo zmianą wersji w
`Cargo.toml`; przechodnia — aktualizacją paczki nadrzędnej.

### SARIF dla GitHub Code Scanning

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'time = "=0.1.45"' > /dev/null
cd proj && cargo audit -q --format sarif > audit.sarif 2>/dev/null || true
python3 -I -c 'import json; d=json.load(open("audit.sarif")); print(d["version"], d["runs"][0]["tool"]["driver"]["name"])'
# oczekiwane: 2.1.0 cargo-audit
# limit: 300
```

## Decyzja przy każdym zgłoszeniu

1. Jest wersja naprawcza zgodna z semver → `cargo update -p PACZKA`, ponowny audyt, testy.
2. Paczka przechodnia (`cargo tree -i`) → aktualizacja paczki nadrzędnej; gdy niemożliwa —
   `[patch.crates-io]` albo zgłoszenie u autora.
3. Brak poprawki, a podatny kod nie jest używany → wyjątek w `.cargo/audit.toml` z komentarzem
   „dlaczego” i datą przeglądu; nigdy wyjątków hurtem.
4. `unmaintained`, `unsound`, `yanked` → plan wymiany; w nowych projektach `-D warnings` w CI.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| zgłoszenie paczki usuniętej z `Cargo.toml` | audyt czyta `Cargo.lock` | `cargo generate-lockfile` albo build |
| kod 0 mimo `unmaintained` | ostrzeżenia nie blokują | `-D warnings` |
| `couldn't fetch advisory database` | brak sieci przy pierwszym uruchomieniu | ponów z siecią; dalej `-n` |
| biblioteka bez `Cargo.lock` | lockfile nie jest w repozytorium | wygeneruj na potrzeby audytu |
| porada dotyczy tylko Windows | pełna baza porad | `--target-os linux` |
| zgłoszenie, a funkcja nieużywana | audyt nie analizuje kodu | decyzja i wyjątek z uzasadnieniem |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/projekt-z-zaleznoscia.sh](scripts/projekt-z-zaleznoscia.sh) | gdy potrzebujesz próbnego crate z konkretną wersją zależności, żeby sprawdzić audyt, wyjątek albo kontrolę w CI |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-audit` · danaco-id-0055 · plik `SKILL.md`
