---
name: codeql
description: "Buduje bazę kodu i szuka podatności zapytaniami QL o przepływ danych od źródła do ujścia (CodeQL 2.27.1): Python, JavaScript/TypeScript, Java/Kotlin, C#, Go, C/C++, Ruby, Rust, Swift, GitHub Actions; gotowe pakiety zapytań bezpieczeństwa z numerami CWE (wstrzyknięcie poleceń i SQL, XSS, deserializacja, ścieżki plików, twarde hasła), modele zagrożeń, własne zapytania, wynik SARIF z pełną ścieżką przepływu albo CSV. Używaj przy głębokim audycie bezpieczeństwa kodu, gdy trzeba prześledzić, czy dane od użytkownika docierają do niebezpiecznej funkcji przez wiele funkcji i plików, przy analizie narzędzi wiersza poleceń (sys.argv, zmienne środowiskowe) i przy raporcie SARIF dla code scanning. Szybki skan wzorcami bez budowy bazy to semgrep i opengrep, graf kodu do własnych zapytań joern."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie codeql (nakładka: pamięć pakietów i planów zapytań w katalogu konta); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0059
  program: codeql
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "2.27.1"
---

# codeql — przepływ danych i podatności w kodzie

CodeQL zamienia kod w bazę danych (drzewo składni, graf wywołań, przepływ danych) i odpytuje ją
zapytaniami QL. W odróżnieniu od dopasowania wzorców śledzi wartość od źródła (parametr żądania HTTP)
do ujścia (`os.system`) przez wiele funkcji i plików — mniej fałszywych alarmów, za cenę czasu budowy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `codeql` → nakładka `/danaco-nexus/danaco-programs/bin/codeql` → `bezpieczenstwo/codeql/program/codeql/codeql` |
| wersja | 2.27.1; pakiety zapytań na dysku (`codeql/python-queries` 1.8.11 i pozostałe języki), bez pobierania |
| pamięć | nakładka ustawia `CODEQL_CONFIG_FILE` z `--common-caches /danaco-nexus/danaco-cache/konta/<konto>/codeql/pamiec` — bez tego `query run` kończy się `AccessDeniedException` na `~/.codeql` |
| języki | `codeql resolve languages`: python, javascript, java, csharp, go, cpp, ruby, rust, swift, actions i formaty pomocnicze |
| czas (obciążony serwer) | baza Pythona z jednego pliku 27 s, zapytanie 15–25 s, pełny pakiet zapytań minuty |
| kody wyjścia | 0 — analiza wykonana (także z wynikami); 2 — błąd (`A fatal error occurred`) |

Ogranicz wątki (`--threads=4`) i uruchamiaj z `nice`: ekstrakcja i ewaluator zajmują wszystkie rdzenie.
Bazę buduj w katalogu tymczasowym — dla realnego projektu ma setki MB i tysiące plików.

Kiedy co innego: szybki skan wzorcami, własne reguły YAML, tryb PR — `semgrep`, `opengrep`; graf
kodu i interaktywne zapytania Scala — `joern`; podatności zależności — `osv-scanner`, `trivy`;
sekrety — `gitleaks`; workflow GitHub Actions — `zizmor`.

## Cykl pracy

1. `codeql database create BAZA --language=JĘZYK --source-root=KATALOG --threads=4 --overwrite`.
   Języki interpretowane (Python, JavaScript, Ruby) nie wymagają budowy; Java, C#, C++, Go i Rust
   wymagają działającej kompilacji (`--command='mvn -q package'`) albo `--build-mode=none`, gdzie
   ekstraktor go obsługuje.
2. `codeql database analyze BAZA ZAPYTANIA --format=sarif-latest|csv --output=PLIK --threads=4`.
   ZAPYTANIA to pakiet (`codeql/python-queries` — domyślny zestaw), zestaw `.qls`, plik `.ql` albo
   zapytanie z pakietu (`codeql/python-queries:Security/CWE-078/CommandInjection.ql`).
3. Interpretacja: w SARIF `runs[0].results[]` z `ruleId`, miejscem i `codeFlows` (cała ścieżka od
   źródła do ujścia); w CSV jeden wiersz na wynik, bez ścieżki.

## Modele zagrożeń — najważniejsza decyzja

Domyślnie za niezaufane uchodzą tylko źródła zdalne (żądania HTTP we Flasku, Django, Express).
`sys.argv`, zmienne środowiskowe, pliki i standardowe wejście wymagają `--threat-model=all` (albo
nazwanej kategorii, np. `local`). Brak wyników dla narzędzia wiersza poleceń bez tej opcji nie
oznacza braku podatności. Przy zmianie modelu na tej samej bazie dodaj `--rerun` — inaczej CodeQL
odda zapamiętany wynik poprzedniego przebiegu.

## Przepisy

### Wstrzyknięcie polecenia: model domyślny i model all

```bash przepis
mkdir src && cat > src/app.py <<'EOF'
import os
import sys
from flask import Flask, request

app = Flask(__name__)


@app.route("/uruchom")
def uruchom():
    os.system("cat " + request.args.get("plik"))


def glowna():
    os.system("cat " + sys.argv[1])
EOF
codeql database create baza --language=python --source-root=src --threads=4 --overwrite >/dev/null 2>&1
Q=codeql/python-queries:Security/CWE-078/CommandInjection.ql
codeql database analyze baza "$Q" --threads=4 --format=csv --output=domyslny.csv >/dev/null 2>&1
codeql database analyze baza "$Q" --threads=4 --threat-model=all --rerun --format=csv --output=all.csv >/dev/null 2>&1
echo "domyslny: $(cut -d, -f6 domyslny.csv | tr -d '"' | tr '\n' ' ')"
echo "all: $(cut -d, -f6 all.csv | tr -d '"' | sort -n | tr '\n' ' ')"
# oczekiwane: domyslny: 10
# oczekiwane: all: 10 14
# limit: 600
```

Linia 10 (parametr żądania Flask) jest wykryta domyślnie, linia 14 (`sys.argv`) dopiero z
`--threat-model=all`.

### SARIF ze ścieżką przepływu danych

```bash przepis
mkdir src && cat > src/app.js <<'EOF'
const express = require('express');
const { exec } = require('child_process');
const app = express();
app.get('/uruchom', (req, res) => {
  const nazwa = req.query.plik;
  exec('cat ' + nazwa, (err, out) => res.send(out));
});
EOF
codeql database create baza --language=javascript --source-root=src --threads=4 --overwrite >/dev/null 2>&1
codeql database analyze baza codeql/javascript-queries:Security/CWE-078/CommandInjection.ql --threads=4 --format=sarif-latest --output=w.sarif >/dev/null 2>&1
jq -r '.runs[0].results[] | "\(.ruleId) linia \(.locations[0].physicalLocation.region.startLine) kroki \(.codeFlows[0].threadFlows[0].locations | length)"' w.sarif
# oczekiwane: js/command-line-injection linia 6 kroki
# limit: 600
```

`codeFlows` prowadzi od `req.query` przez zmienną `nazwa` do `exec`. Plik SARIF istnieje i jest
poprawny także przy zerowych wynikach — w bramce licz `results`, nie sprawdzaj samego pliku.
Wyniki wielu narzędzi scalisz, łącząc tablice `runs[]` kilku plików SARIF (`jq -s`).

### Własne zapytanie

```bash przepis
mkdir src zapytania
printf 'import os\nos.system("ls")\nos.system("pwd")\n' > src/a.py
printf 'name: firma/zapytania\nversion: 0.0.1\ndependencies:\n  codeql/python-all: "*"\n' > zapytania/qlpack.yml
cat > zapytania/os-system.ql <<'EOF'
/**
 * @name Wywołanie os.system
 * @kind problem
 * @problem.severity warning
 * @id firma/os-system
 */
import python
import semmle.python.ApiGraphs
from API::CallNode c
where c = API::moduleImport("os").getMember("system").getACall()
select c, "Wywołanie os.system — użyj subprocess.run z listą argumentów"
EOF
codeql database create baza --language=python --source-root=src --threads=4 --overwrite >/dev/null 2>&1
codeql database analyze baza zapytania/os-system.ql --threads=4 --format=csv --output=w.csv >/dev/null 2>&1
cut -d, -f5,6 w.csv | tr -d '"'
# oczekiwane: /a.py,2
# oczekiwane: /a.py,3
# limit: 600
```

Zapytanie potrzebuje `qlpack.yml` z zależnością od biblioteki języka (`codeql/python-all`, `codeql/javascript-all`…);
metadane `@kind problem` i `@id` są wymagane przez `database analyze`. Do jednorazowego podglądu bez
metadanych: `codeql query run --database=baza --output=w.bqrs plik.ql` i `codeql bqrs decode --format=csv w.bqrs`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zero wyników na skrypcie CLI | domyślny model zagrożeń tylko zdalny | `--threat-model=all` |
| po zmianie opcji ten sam wynik | zapamiętany wynik `.bqrs` w bazie | `--rerun` |
| `Could not create cache dir …/.codeql` | wywołanie z pominięciem nakładki | używaj `codeql` z `bin/` albo `--common-caches KATALOG` |
| `codeql resolve qlpacks` ostrzega o niejednoznaczności | wspólne biblioteki w wielu pakietach | `codeql resolve packs`, odwołuj się do pakietu językowego |
| baza Java lub C++ pusta | kod nie został skompilowany | `--command` z poleceniem budowy |
| wiele ostrzeżeń `Failed to find dynload path` | sondowanie modułów binarnych Pythona | nieszkodliwe, gdy kończy się `Successfully created database` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `SKILL.md`
