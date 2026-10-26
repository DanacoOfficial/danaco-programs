---
skill: semgrep
danaco-id: danaco-id-0086
program: semgrep
plik: references/integracje.md
temat: "Granice semgrepa i współpraca z ast-grep, danaco-quality-check, codeql, gitleaks, trivy, zap, opengrep"
---

# Integracje i granice: kiedy semgrep, kiedy inny program

Kiedy czytać ten plik: gdy zlecenie dotyka więcej niż „wzorzec w kodzie” albo gdy nie wiesz, czy semgrep jest właściwym narzędziem.

| Pytanie | Program | Dlaczego nie semgrep |
|---|---|---|
| Zmień składniowo setki miejsc (migracja API, zakaz wywołania) | `ast-grep` | semgrep ma `fix`, ale jest zbudowany do wykrywania; masową zmianę z podglądem i testem prowadzi `ast-grep` |
| Czy zmiana przechodzi testy, lint, typy, pokrycie, mutanty przed scaleniem | `danaco-quality-check` | semgrep jest jednym z jej wejść (bezpieczeństwo), nie kontrolą jakości |
| Przepływ danych między funkcjami i plikami (Java, C, Go) | `codeql`, `joern` | taint semgrepa OSS działa w obrębie jednej funkcji |
| Sekret w historii gita | `gitleaks`, `trufflehog` | semgrep widzi bieżące pliki |
| Podatne wersje bibliotek, obraz kontenera | `osv-scanner`, `trivy` | to dane o wersjach, nie wzorce kodu |
| Działająca aplikacja, nagłówki, sesje, IDOR | `zap`, `nuclei` | semgrep nie uruchamia aplikacji |
| Ten sam format reguł w otwartym forku | `opengrep` | tylko gdy reguła wymaga jego funkcji |
| Styl, jakość | `ruff`, `eslint`, `golangci-lint` | inny cel |

## Kolejność w potoku przed scaleniem

1. `gitleaks` na zmianie i historii — sekret raz ujawniony jest już ujawniony, poprawka kodu nie wystarczy;
2. `semgrep` na zmianie — `scripts/kontrola-sast.sh KAT --baseline origin/main --blokuj ERROR`;
3. `osv-scanner` lub `trivy` na plikach zależności i obrazie;
4. `danaco-quality-check --przed-scaleniem` — testy dotknięte zmianą, lint, typy;
5. po wdrożeniu na środowisko testowe: `zap`.

Semgrep i `danaco-quality-check` nie wołają się nawzajem: `danaco-quality-check` uruchamia ast-grep tylko do wykrywania testów-wydmuszek,
a własnych poleceń nie przyjmuje. Wpinasz oba obok siebie w haku gita albo CI.

## ast-grep a semgrep: wspólna reguła, dwa narzędzia

Gdy semgrep znajdzie wzorzec, który występuje w 40 miejscach i ma jednoznaczną poprawkę, naprawa przez `fix` semgrepa
działa dla jednej reguły i jednego pliku testowego, ale nie ma podglądu zbiorczego ani kontroli kompilatorem.
Wtedy: semgrep wskazuje klasę błędu, `ast-grep` robi zmianę (`scripts/refaktor-bezpieczny.sh` w jego paczce),
semgrep potwierdza zero trafień. Dla pojedynczych poprawek `semgrep scan --autofix --dryrun` pokazuje różnicę bez zapisu.

## Format reguł dla CI

SARIF 2.1.0 (`--sarif-output`) trafia do zakładki bezpieczeństwa platformy kodu; JSON do własnych raportów.
Oba są zapisywane lokalnie — semgrep nie wysyła niczego na zewnątrz, nakładka wyłącza metryki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `semgrep` · danaco-id-0086 · plik `references/integracje.md`
