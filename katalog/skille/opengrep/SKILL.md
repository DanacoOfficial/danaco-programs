---
name: opengrep
description: "Skanuje kod regułami wzorców składni i przepływu danych zgodnymi z Semgrep (Opengrep 1.30.0, otwarta odmiana Semgrep, pojedyncza binarka bez telemetrii): reguły YAML z pattern, pattern-not, metavariable-regex, trybem taint i pattern-regex, testy reguł opengrep test, kontrola w CI (--error, --baseline-commit), JSON i SARIF. Używaj, gdy trzeba napisać i przetestować własną regułę wykrywającą wzorzec błędu albo naruszenie konwencji, przeskanować kod regułami Semgrep bez konta i środowiska Pythona, albo gdy reguła ma działać w kilku językach naraz. Pełny audyt bezpieczeństwa z kontrolą doboru reguł prowadzi semgrep, analizę międzyproceduralną codeql i joern, masową zamianę kodu ast-grep."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie opengrep (nakładka: dziennik i ustawienia w katalogu konta); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0080
  program: opengrep
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.30.0"
---

# opengrep — reguły wzorców w kodzie

Opengrep to społecznościowa kontynuacja silnika Semgrep: ta sama składnia reguł YAML, dopasowanie do
drzewa składni (nie tekstu) i tryb taint, bez konta, funkcji Pro i telemetrii (brak opcji `--metrics`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `opengrep` → nakładka `/danaco-nexus/danaco-programs/bin/opengrep` → binarka `bezpieczenstwo/opengrep/program/opengrep` |
| wersja | 1.30.0 |
| podkomendy | `scan`, `test`, `validate`, `show`, `lsp` |
| reguły offline | lustro reguł Semgrep: `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/<język>/<zestaw>` |
| `--config auto` | **pobiera reguły z `https://semgrep.dev/c/auto`** (sieć, 12 s na jednym pliku) — na kodzie klienta używaj lokalnych reguł |
| kody wyjścia | bez `--error` 0 mimo trafień; z `--error` 1; `opengrep test` 0 — testy przeszły, 1 — nie |

Kiedy co innego: audyt aplikacji z automatycznym doborem zestawów, scalaniem miejsc i gotowymi
regułami własnymi — `semgrep` (skill `semgrep`, kontrola `kontrola-sast.sh`); przepływ danych między
funkcjami i plikami — `codeql`, `joern`; przepisywanie kodu wzorcem — `ast-grep`; Python w samym
edytorze — `ruff` (reguły `S`), `bandit`; sekrety w historii — `gitleaks`.

## Składnia reguły w skrócie

| Klocek | Znaczenie |
|---|---|
| `pattern` | wzorzec kodu; `...` dowolne argumenty lub instrukcje, `$X` metazmienna, `"..."` dowolny literał |
| `patterns` | wszystkie warunki naraz (AND); `pattern-not` i `pattern-inside` stawiaj **wewnątrz** `patterns` |
| `pattern-either` | którykolwiek wzorzec (OR) |
| `metavariable-regex`, `metavariable-pattern` | warunek na wartości metazmiennej (nazwa, f-string) |
| `mode: taint` + `pattern-sources`, `pattern-sinks`, `pattern-sanitizers` | przepływ danych od źródła do ujścia w obrębie funkcji |
| `pattern-regex` | dopasowanie tekstowe, także komentarzy; działa w każdym języku |
| `fix` | autopoprawka (test w pliku `.fixed.<ext>`) |

## Przepisy

### Skan lokalnym zestawem reguł z kodem kontroli

```bash przepis
cat > app.py <<'EOF'
import subprocess

def uruchom(cmd):
    subprocess.call(cmd, shell=True)
EOF
opengrep scan --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/python/lang/security -q --error --json -o wynik.json app.py || echo "kod=$?"
jq -r '.results[] | "\(.start.line) \(.check_id | split(".") | .[-1])"' wynik.json | sort -u
# oczekiwane: kod=1
# oczekiwane: 4 subprocess-shell-true
```

`--config` przyjmuje plik, katalog (wszystkie reguły rekurencyjnie) i może wystąpić wiele razy —
źródła się sumują. Sam `--config moje.yml` zastępuje inne zestawy, nie dodaje się do nich.

### Własna reguła z wyjątkiem i testem

```bash przepis
mkdir reguly
cat > reguly/md5.yml <<'EOF'
rules:
  - id: md5-bez-wyjatku
    languages: [python]
    severity: WARNING
    message: MD5 do celów bezpieczeństwa — użyj hashlib.sha256 albo oznacz usedforsecurity=False
    metadata: {cwe: ["CWE-327"]}
    patterns:
      - pattern: hashlib.md5(...)
      - pattern-not: hashlib.md5(..., usedforsecurity=False, ...)
EOF
printf 'import hashlib\n# ruleid: md5-bez-wyjatku\nhashlib.md5(b"haslo")\n# ok: md5-bez-wyjatku\nhashlib.md5(b"plik", usedforsecurity=False)\n' > reguly/md5.py
opengrep test reguly >/dev/null 2>&1 && echo "testy reguł: zaliczone"
# oczekiwane: testy reguł: zaliczone
```

Plik testowy ma tę samą nazwę bazową co reguła; `# ruleid:` nad linią, która ma trafić, `# ok:` nad
linią, która nie może. Test łapie regułę za szeroką i za wąską. `pattern-not` obok `pattern` na
najwyższym poziomie reguły (bez `patterns`) jest błędną strukturą — stąd dawne „wyjątek nie działa”.

### Tryb taint: dane od użytkownika do eval

```bash przepis
cat > taint.yml <<'EOF'
rules:
  - id: wejscie-do-eval
    languages: [python]
    severity: ERROR
    message: Dane z input() trafiają do eval()
    mode: taint
    pattern-sources:
      - pattern: input(...)
    pattern-sanitizers:
      - pattern: int(...)
    pattern-sinks:
      - pattern: eval(...)
EOF
printf 'def a():\n    dane = input("Podaj:")\n    x = dane.strip()\n    eval(x)\n\ndef b():\n    n = int(input())\n    eval(n)\n' > t.py
opengrep scan --config taint.yml -q --json t.py | jq -r '.results[].start.line'
# oczekiwane: 4
```

Wartość przechodzi przez zmienne pośrednie (`dane` → `x`) i nadal jest śledzona; po `int()` przestaje
być skażona (funkcja `b` bez trafienia). Taint w wersji otwartej działa w obrębie jednej funkcji.

### Reguła tekstowa dla wielu języków

```bash przepis
cat > http.yml <<'EOF'
rules:
  - id: adres-bez-tls
    languages: [generic]
    severity: WARNING
    message: Adres http:// bez szyfrowania — użyj https://
    pattern-regex: http://(?!localhost|127\.0\.0\.1)[a-z0-9.-]+\.[a-z]{2,}
EOF
printf 'API = "http://api.example.com/v1"\nLOK = "http://localhost:8000"\n' > a.py
printf 'fetch("http://cdn.example.org/x.js");\n' > b.js
opengrep scan --config http.yml -q --json a.py b.js | jq -r '.results[] | "\(.path):\(.start.line)"' | sort
# oczekiwane: a.py:1
# oczekiwane: b.js:1
```

`languages: [generic]` z `pattern-regex` dopasowuje tekst w każdym pliku, także w komentarzach
i konfiguracjach; wyrażenia mają składnię PCRE (lookahead działa).

### Tryb PR: tylko nowe trafienia

```bash przepis
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
git init -q r && cd r
printf 'import subprocess\ndef a(c):\n    subprocess.call(c, shell=True)\n' > a.py && git add . && git commit -qm baza
printf 'def b(d):\n    subprocess.call(d, shell=True)\n' >> a.py && git commit -qam zmiana
opengrep scan --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/python/lang/security -q --baseline-commit HEAD~1 --json . | jq -r '.results[].start.line' | sort -u
# oczekiwane: 5
```

Stare trafienie z linii 3 nie blokuje zmiany (reguła `subprocess-shell-true` pomija stały napis, stąd zmienna w przykładzie); dług spłacaj pełnym skanem cyklicznym.

## Wyniki i wyciszenia

- `--json -o PLIK` do automatyzacji (`results[].check_id`, `path`, `start.line`, `extra.severity`);
  tekst z ramkami nie jest stabilnym formatem.
- `--sarif -o PLIK` zawiera definicje wszystkich uruchomionych reguł — przy zestawie `auto` około 2 MB
  dla jednego trafienia; generuj go tylko dla code scanning.
- `--severity ERROR` — tylko reguły o tej wadze; `--exclude 'katalog/*'` — wykluczenia.
- `# nosemgrep: ID_REGUŁY` w linii początku dopasowania wycisza jedną regułę; goły `# nosemgrep`
  wycisza wszystkie — zawsze podawaj identyfikator i powód.
- Brak trafień zestawu ogólnego to nie dowód bezpieczeństwa: reguły społeczności omijają proste
  przypadki (np. `hashlib.md5`, hasło w stałej) — uzupełniaj je regułami własnymi z testami.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skan wysyła zapytanie do semgrep.dev | `--config auto` | lokalne ścieżki reguł |
| kontrola zawsze zielona | brak `--error` | `--error` albo `jq '.results \| length'` |
| `pattern-not` nie wyklucza | stoi obok `pattern`, nie w `patterns` | przenieś do `patterns`, dodaj test `# ok:` |
| zginęło pokrycie zestawu ogólnego | pojedynczy `--config moje.yml` | kilka `--config` naraz |
| `--metrics` nieznana opcja | opengrep nie ma telemetrii | usuń opcję (dotyczy skryptów z semgrep) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opengrep` · danaco-id-0080 · plik `SKILL.md`
