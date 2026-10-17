---
name: cargo-llvm-cov
description: "Mierzy pokrycie kodu Rust testami metodą LLVM source-based (cargo-llvm-cov 0.9.1): regiony, funkcje i linie w tabeli, raport tekstowy z miejscami niepokrytymi (^0), HTML, lcov, Cobertura XML i JSON, progi --fail-under-regions i --fail-under-lines jako kontrola w CI, także dla cargo nextest. Używaj zawsze, gdy pytanie brzmi: ile kodu Rust pokrywają testy, których gałęzi testy nie dotykają, przygotuj lcov.info albo Cobertura dla CI, Codecov lub diff-cover, ustaw próg pokrycia w projekcie Rust, także gdy użytkownik nie wymienia cargo-llvm-cov."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (cargo llvm-cov albo cargo-llvm-cov llvm-cov); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1007
  program: cargo-llvm-cov
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.9.1"
---

# cargo-llvm-cov

`cargo llvm-cov` buduje projekt z `-C instrument-coverage`, uruchamia testy i składa raport z
narzędzi LLVM pasujących do rustc. Jednostką prawdy są **regiony** (fragmenty kodu z osobnym
licznikiem) — kilka gałęzi w jednym wierszu ma osobne regiony, a pokrycie linii tego nie widzi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cargo llvm-cov …` (nakładka `/danaco-nexus/danaco-programs/bin/cargo-llvm-cov`) |
| wersja | 0.9.1; rustc stable 1.98.1 |
| narzędzia LLVM | `LLVM_COV`, `LLVM_PROFDATA` z `/danaco-nexus/danaco-programs/kod/cargo-narzedzia/program/llvm-tools` (ustawia nakładka) — systemowy `llvm-cov` 21 nie pasuje do rustc |
| wynik | `target/llvm-cov-target` (budowa), `target/llvm-cov/html` (HTML) |
| kody | 0; 1 gdy próg niespełniony albo test nie przeszedł |

`--branch` (pokrycie gałęzi) wymaga nightly — na serwerze go nie ma; regiony wystarczają.

## Polecenia i opcje

| Zapis | Znaczenie |
|---|---|
| `cargo llvm-cov --summary-only` | tabela: regiony, funkcje, linie na plik i `TOTAL` |
| `cargo llvm-cov --text` | kod z licznikami; `^0` pod niepokrytym regionem |
| `--show-missing-lines` | lista niepokrytych wierszy pod tabelą |
| `--lcov --output-path lcov.info` | lcov dla CI, Codecov, `diff-cover` |
| `--cobertura --output-path cov.xml`, `--codecov`, `--json` | inne formaty |
| `--html` | raport w `target/llvm-cov/html/index.html` |
| `--fail-under-regions N`, `--fail-under-lines N`, `--fail-under-functions N` | próg procentowy, kod 1 poniżej |
| `--fail-uncovered-regions N` | najwyżej N niepokrytych regionów |
| `--ignore-filename-regex WZORZEC` | pomija pliki (np. wygenerowane) |
| `cargo llvm-cov nextest` | ten sam pomiar z `cargo nextest` |
| `--no-report` + `cargo llvm-cov report` | kilka przebiegów, jeden raport |
| `cargo llvm-cov clean --workspace` | czyści dane profilu przed czystym pomiarem |

## Przepisy

`scripts/zaloz-crate.sh` zakłada crate `klas`: funkcja ma trzy gałęzie w jednym wierszu, a test
sprawdza tylko dwie.

### Linie kłamią, regiony nie

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-crate.sh" klas > /dev/null && cd klas
CARGO_BUILD_JOBS=4 nice -n 10 cargo llvm-cov --summary-only 2>/dev/null | grep '^TOTAL' | tr -s ' '
# oczekiwane: TOTAL 13 1 92.31% 2 0 100.00% 7 0 100.00%
# limit: 300
```

Kolejno: regiony (13, 1 niepokryty, 92,31%), funkcje (100%), linie (100%).

### Próg na liniach przepuszcza lukę, próg na regionach ją łapie

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-crate.sh" klas > /dev/null && cd klas
kod=0; cargo llvm-cov --summary-only --fail-under-lines 95 > /dev/null 2>&1 || kod=$?; echo "linie: kod=$kod"
kod=0; cargo llvm-cov --summary-only --fail-under-regions 95 > /dev/null 2>&1 || kod=$?; echo "regiony: kod=$kod"
# oczekiwane: linie: kod=0
# oczekiwane: regiony: kod=1
# limit: 300
```

### Gdzie dokładnie jest luka

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-crate.sh" klas > /dev/null && cd klas
cargo llvm-cov --text 2>/dev/null | grep -B1 '\^0' | head -2 | tr -s ' '
# oczekiwane: if x < 0 { "ujemna" }
# oczekiwane: ^0
# limit: 300
```

`^0` stoi pod `"ujemna"` — test nie sprawdza liczby ujemnej.

### lcov i Cobertura dla CI

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-crate.sh" klas > /dev/null && cd klas
cargo llvm-cov --lcov --output-path lcov.info > /dev/null 2>&1
cargo llvm-cov report --cobertura --output-path cov.xml > /dev/null 2>&1
grep -c '^SF:' lcov.info; grep -o '<coverage [a-z-]*="[0-9.]*"' cov.xml | head -1
# oczekiwane: 1
# oczekiwane: <coverage branch-rate="0"
# limit: 300
```

`report` składa raport z danych poprzedniego przebiegu, bez ponownego uruchamiania testów.

### Liczby z JSON do skryptu

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-crate.sh" klas > /dev/null && cd klas
cargo llvm-cov --json --summary-only 2>/dev/null | python3 -I -c '
import json, sys
r = json.load(sys.stdin)["data"][0]["totals"]["regions"]
print("regiony %d/%d = %.2f%%" % (r["covered"], r["count"], r["percent"]))'
# oczekiwane: regiony 12/13 = 92.31%
# limit: 300
```

## Jak ustalać próg

- Nowy projekt: regiony ≥ 90% (`--fail-under-regions 90`).
- Istniejący: zmierz, ustaw próg równy obecnemu (w dół) i podnoś; ważniejsze jest pokrycie
  **zmienionych** wierszy — `lcov.info` + `diff-cover`.
- 100% regionów nie znaczy „dobrze przetestowane”: test bez asercji też pokrywa kod. Jakość asercji
  sprawdza `cargo mutants`.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| linie 100%, a gałąź niesprawdzona | kilka gałęzi w jednym wierszu | progi na regionach |
| błędy narzędzi LLVM przy składaniu raportu | binarka wywołana z pominięciem nakładki, bez `LLVM_COV` i `LLVM_PROFDATA` | `cargo llvm-cov` z `/danaco-nexus/danaco-programs/bin` w `PATH` |
| `--branch` kończy się błędem | wymaga nightly | regiony |
| ścieżki w lcov bezwzględne | tak raportuje LLVM | `diff-cover` i Codecov to rozumieją; do porównań `sed` |
| stare liczby po zmianie testów | dane profilu z poprzedniego przebiegu przy `--no-clean` | `cargo llvm-cov clean --workspace` |
| serwer zwalnia | budowa na wszystkich rdzeniach | `CARGO_BUILD_JOBS=4`, `nice -n 10` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/zaloz-crate.sh](scripts/zaloz-crate.sh) | gdy chcesz pokazać różnicę między pokryciem linii a regionów albo sprawdzić środowisko pomiaru |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-llvm-cov` · danaco-id-1007 · plik `SKILL.md`
