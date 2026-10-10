---
name: semgrep
description: "Statyczna analiza bezpieczeństwa kodu (SAST) Semgrep 1.177.0 w pełni offline: wzorce składni i przepływ danych od źródła do ujścia w ponad 30 językach (Python, JS/TS, PHP, Go, Java, Ruby, Rust, C#, Dockerfile, Terraform), lokalne lustro reguł, własne reguły YAML z testami i autopoprawką, tryb PR (tylko nowe trafienia), SARIF i bramka CI. Używaj zawsze przed scaleniem lub wdrożeniem kodu własnego, cudzego albo wygenerowanego, przy audycie bezpieczeństwa aplikacji klienta (SQL injection, wstrzyknięcie poleceń, SSTI, XSS, deserializacja, SSRF, open redirect, sekrety w kodzie) oraz gdy powtarzający się błąd ma zamienić się w regułę. Sekrety w historii git to gitleaks, podatne zależności osv-scanner i trivy, działająca aplikacja zap."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie semgrep (nakładka: dziennik w katalogu konta, bez metryk i sprawdzania wersji); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0086
  program: semgrep
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.177.0"
---

# semgrep — statyczna analiza bezpieczeństwa kodu

Semgrep dopasowuje wzorce do drzewa składni, nie do tekstu, a w trybie taint śledzi dane od źródła
(`request.args`) do ujścia (`cursor.execute`) w obrębie funkcji. Wersja OSS, bez konta i funkcji Pro.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `semgrep` → nakładka `/danaco-nexus/danaco-programs/bin/semgrep` (dziennik i ustawienia w `/danaco-nexus/danaco-cache/konta/<konto>/semgrep`, metryki wyłączone) |
| alias | `pysemgrep` — to samo środowisko, wersja 1.177.0 |
| reguły offline | `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/<język>/<zestaw>` (np. `python/lang`, `python/flask`, `javascript/browser`, `generic/secrets`, `dockerfile/security`) |
| reguły własne z testami | `$SKILL_DIR/assets/reguly-danaco/` (sekrety w kodzie, SQL z danych żądania w trybie taint, `requests` bez `timeout` z autopoprawką, `innerHTML`) |
| kody wyjścia | `semgrep scan` bez `--error` zwraca **0 mimo trafień**; z `--error` 1 przy trafieniu; 2 i więcej — błąd |

Kiedy co innego: sekrety w historii commitów — `gitleaks`, `trufflehog`; CVE zależności i obrazów —
`osv-scanner`, `trivy`; analiza międzyproceduralna Java, C, Go — `codeql`, `joern`; ten sam format
reguł w otwartym forku — `opengrep`; styl i jakość — `ruff`, `eslint`; działająca aplikacja — `zap`;
masowa refaktoryzacja wzorcem — `ast-grep`.

## Zasady

- Zawsze lokalne reguły (`--config ŚCIEŻKA`); `--config auto` offline kończy się błędem `Cannot create
  auto config when metrics are off`.
- Kod nieśledzony przez git skanuj z `--no-git-ignore`, inaczej wynik „Nothing to scan” wygląda jak czysty.
- Dobieraj zestawy do języka i frameworka (`<język>/lang` + wykryte frameworki + `generic/secrets` +
  reguły własne). Cały `python` na aplikacji Flask dokłada reguły Django i SQLAlchemy — duplikaty.
- `--jobs 4` (domyślnie wszystkie rdzenie); `--timeout 30` chroni przed plikami zminifikowanymi.
- `check_id` reguł lokalnych ma prefiks ścieżki (`danaco.programy.bezpieczenstwo.semgrep.reguly.python.flask…`);
  w raportach i `nosemgrep` używaj sufiksu (`python.flask.security.open-redirect`).
- Raportuj miejsca, nie trafienia: kilka reguł w jednej linii to jedna usterka.
- `--experimental` (osemgrep) jest wielokrotnie szybszy, ale pomija część trafień — tylko do iteracji
  nad regułą, nigdy w bramce.

## Przepisy

Przepisy używają aplikacji próbnej z `assets/aplikacja-probna.py` (Flask: SQL z f-stringa, `subprocess`
z `shell=True`, `requests` bez `timeout`).

### Skan zestawem reguł frameworka z kodem wyjścia bramki

```bash przepis
mkdir app && cp "$SKILL_DIR/assets/aplikacja-probna.py" app/app.py
R=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly
semgrep scan --metrics off --no-git-ignore --jobs 4 -q --config $R/python/flask --error --json -o wynik.json app || echo "kod=$?"
jq -r '.results[] | "\(.start.line) \(.check_id | split(".") | .[-1]) \(.extra.severity)"' wynik.json
# oczekiwane: kod=1
# oczekiwane: 10 tainted-sql-string ERROR
# oczekiwane: 11 subprocess-injection ERROR
```

### Bramka z automatycznym doborem reguł i scalaniem miejsc

```bash przepis
mkdir app && cp "$SKILL_DIR/assets/aplikacja-probna.py" app/app.py
"$SKILL_DIR/scripts/bramka-sast.sh" app --wyniki wyniki || echo "kod=$?"
# oczekiwane: miejsca=3 (ERROR 2, WARNING 1
# oczekiwane: danaco-sql-z-danych-zadania
# oczekiwane: kod=1
# limit: 600
```

`bramka-sast.sh KATALOG [--blokuj ERROR|WARNING|INFO] [--wlasne KATALOG|--bez-wlasnych]
[--baseline REF] [--sarif PLIK] [--wyniki KATALOG] [--pokaz]` wykrywa języki i frameworki (Flask,
Django, FastAPI, Express, Laravel, Spring…), dokłada `generic/secrets` i reguły z
`assets/reguly-danaco/`, skanuje pliki nieśledzone, scala trafienia w miejsca z wagą i CWE. Kody:
0 — brak miejsc o wadze ≥ `--blokuj`, 1 — są, 3 — błąd uruchomienia. `--pokaz` wypisuje tylko
dobrane zestawy.

### Tryb PR: tylko nowe trafienia względem gałęzi bazowej

```bash przepis
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
git init -q r && cd r && cp "$SKILL_DIR/assets/aplikacja-probna.py" app.py && git add . && git commit -qm baza
printf '\ndef sprzatanie(x):\n    import os\n    os.system("rm " + x)\n' >> app.py && git commit -qam zmiana
semgrep scan --metrics off -q --jobs 4 --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/python/lang/security --baseline-commit HEAD~1 --json -o pr.json .
jq -r '.results[] | "\(.start.line) \(.check_id | split(".") | .[-1])"' pr.json
# oczekiwane: 20 dangerous-system-call-audit
```

Stary `shell=True` z linii 11 nie jest zgłoszony — PR blokują tylko nowe problemy, dług prowadź
pełnym skanem cyklicznym. `--baseline-commit` wymaga repozytorium git z zatwierdzoną bazą.

### Wyciszenie z identyfikatorem i uzasadnieniem

```bash przepis
mkdir app && cp "$SKILL_DIR/assets/aplikacja-probna.py" app/app.py
sed -i 's|    subprocess.run("ping " + n, shell=True)|    subprocess.run("ping " + n, shell=True)  # nosemgrep: python.flask.security.injection.subprocess-injection -- n walidowane wyżej|' app/app.py
semgrep scan --metrics off --no-git-ignore -q --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/python/flask --json -o w.json app
jq -r '[.results[].check_id | split(".") | .[-1]] | join(" ")' w.json
# oczekiwane: tainted-sql-string
```

Komentarz `nosemgrep` musi stać w linii, w której **zaczyna się dopasowanie** (`start.line` w JSON),
nie w linii wizualnie winnej. Goły `# nosemgrep` wycisza wszystkie reguły w linii — zawsze podawaj
identyfikator i powód. Nie wyciszaj tego, co da się poprawić prostą zmianą.

### Wzorzec ad hoc z wiersza poleceń

```bash przepis
mkdir app && cp "$SKILL_DIR/assets/aplikacja-probna.py" app/app.py
semgrep scan --metrics off --no-git-ignore -q --json -e 'requests.$M(...)' --lang python app | jq -r '.results[] | "\(.path):\(.start.line)"'
# oczekiwane: app/app.py:12
```

W JSON wersji OSS pole `extra.lines` ma wartość „requires login” — treść linii czytaj z pliku po `path` i `start.line`.
Szybka pętla przy pisaniu reguły: wzorzec z `-e`, potem plik YAML z `patterns`, `pattern-not`,
`metavariable-regex` albo `mode: taint`, testy `# ruleid:` i `# ok:` i `semgrep scan --test KATALOG`
(pod obciążeniem serwera trwa minuty). Szczegóły w `references/pisanie-regul.md`.

## Typowe poprawki

| Problem (CWE) | Poprawka przyczyny |
|---|---|
| SQL z f-stringa lub konkatenacji (89) | parametry `execute("… = ?", (x,))`, ORM, `int()` dla liczb |
| `os.system`, `shell=True` (78) | `subprocess.run([...])` bez powłoki i lista dozwolonych wartości |
| `render_template_string` z danymi (96, 79) | `render_template("plik.html", …)` z autoescape |
| `yaml.load`, `pickle.loads` z danych (502) | `yaml.safe_load`, JSON |
| `verify=False` (295) | weryfikacja domyślna, `cacert` dla wewnętrznego CA, `timeout` |
| `redirect(param)` (601) | tylko ścieżki lokalne (`urlparse().netloc` puste) albo lista dozwolonych |
| sekret w kodzie (798) | zmienna środowiskowa lub menedżer sekretów i unieważnienie klucza (`gitleaks` na historii) |
| `innerHTML = dane` (79) | `textContent`, sanityzacja DOMPurify |
| `eval` (95) | parser, `Number()`, mapa dozwolonych operacji |

`shell=False` przy wciąż sklejanym poleceniu to kosmetyka, nie poprawka. Zielony SAST nie oznacza
bezpiecznej aplikacji: semgrep nie widzi logiki autoryzacji, konfiguracji serwera ani zależności.

## Pliki paczki

- `scripts/bramka-sast.sh` — bramka z doborem reguł, scalaniem miejsc, trybem PR i SARIF; użyj w audycie i CI.
- `assets/reguly-danaco/python.yaml`, `assets/reguly-danaco/javascript.yaml` — reguły własne (sekret w kodzie, SQL z danych żądania w trybie taint, `requests` bez `timeout` z autopoprawką, `innerHTML`); dołącza je bramka, sięgnij po nie jako wzór nowej reguły.
- `assets/reguly-danaco/python.py`, `assets/reguly-danaco/python.fixed.py`, `assets/reguly-danaco/javascript.js` — przypadki testowe `# ruleid:`/`# ok:` i oczekiwany wynik autopoprawki; uruchom `semgrep scan --test assets/reguly-danaco` po każdej zmianie reguł.
- `assets/aplikacja-probna.py` — mała podatna aplikacja Flask do przepisów i sprawdzania reguł.
- `references/pisanie-regul.md` — czytaj, gdy piszesz regułę: klocki wzorców, taint, `fix`, testy, pułapki YAML.
- `references/triage-i-ci.md` — czytaj przy ocenie wyników, wyciszaniu, wdrażaniu trybu PR i CI, wydajności.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Nothing to scan” | pliki nieśledzone przez git | `--no-git-ignore` |
| bramka zawsze zielona | brak `--error` | `--error` albo analiza JSON (`bramka-sast.sh`) |
| `Cannot create auto config when metrics are off` | `--config auto` offline | lokalna ścieżka reguł |
| `nosemgrep` nie działa | komentarz w złej linii | linia `start.line` dopasowania |
| autopoprawka wstawia dosłownie `$...ARGS` | metazmienna niezwiązana we wzorcu | zwiąż ją w `pattern` |
| `Must occur directly under a patterns:` | `metavariable-regex` w `pattern-either` | opakuj w `patterns` |
| skan zajmuje wszystkie rdzenie | domyślne `--jobs` | `--jobs 4` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `semgrep` · danaco-id-0086 · plik `SKILL.md`
