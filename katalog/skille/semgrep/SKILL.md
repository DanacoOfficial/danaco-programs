---
name: semgrep
description: "Analiza bezpieczeństwa kodu przed oddaniem — Semgrep 1.177.0 offline: dobór zestawów reguł do języka i ryzyka (OWASP, sekrety, wstrzyknięcia SQL i poleceń, SSRF, XSS, deserializacja, ścieżki plików, kryptografia), własne reguły z testami (--test) i autopoprawką, pomiar prawdziwych i fałszywych trafień na próbce z adnotacjami, strojenie zestawu do precyzji 1,00, tryb diff przed scaleniem (--baseline-commit), SARIF do CI. Zmierzone na kodzie z celowymi podatnościami w Pythonie, TypeScript i Go. Używaj zawsze przed scaleniem lub wdrożeniem kodu własnego, cudzego albo wygenerowanego, przy audycie aplikacji klienta i gdy powtarzający się błąd ma zostać regułą. Masowa zmiana składni to ast-grep, kontrola jakości zmiany to danaco-quality-check, głębszy przepływ międzyproceduralny to codeql, sekrety w historii gitleaks, zależności i obrazy trivy, działająca aplikacja zap."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie semgrep (nakładka: dziennik w katalogu konta, bez metryk i sprawdzania wersji); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0086
  program: semgrep
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.177.0"
---

# semgrep — analiza bezpieczeństwa kodu przed oddaniem

Semgrep dopasowuje wzorce do drzewa składni, nie do tekstu, a w trybie taint śledzi dane od źródła
(`request.args`, `req.query`, `r.URL.Query()`) do ujścia (`execute`, `exec`, `http.Get`) w obrębie funkcji.
Wersja OSS, bez konta. Wartość paczki to nie obsługa polecenia, lecz **wynik**: kod oddany bez znanych luk,
zestaw reguł dobrany do języka i zmierzony na próbce, własne reguły tam, gdzie rejestr milczy.

## Jak myśleć o zadaniu

1. **Narzędzie widzi wszystkie pliki, Ty widzisz te, które otworzyłeś.** Skan wzorcem znajduje czternaste wywołanie
   `exec`, którego nikt nie czytał. Odwrotnie: autoryzacja, konfiguracja i logika są poza zasięgiem — zielony skan
   nie oznacza bezpiecznej aplikacji.
2. **Dobierz zestawy do języka i ryzyka.** Cały rejestr daje duplikaty i szum; sam `typescript/lang` daje zero
   trafień. Mapa języków i klas ryzyka (OWASP, sekrety, wstrzyknięcia, SSRF, deserializacja): `references/dobor-zestawow.md`.
3. **Liczysz miejsca, nie trafienia.** Na próbce 43 trafienia to 28 miejsc.
4. **Rejestr ma luki — wypełnij je regułą z testem.** Na próbce reguły własne podniosły czułość z 0,79 do 1,00
   (sekret jako zwykły napis, SSRF i przekierowanie w Express, ścieżka z żądania w Go).
5. **Szum wyłączaj po pomiarze, nie z przeczucia.** Cztery reguły audytowe dały wszystkie 6 fałszywych miejsc próbki;
   wyłączenie piątej (`missing-ssl-minversion`) kosztowałoby prawdziwą lukę TLS.
6. **Przed scaleniem tylko nowe miejsca** (`--baseline-commit`): 1 miejsce zamiast 28, 16 s zamiast 70 s.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `semgrep` → nakładka `/danaco-nexus/danaco-programs/bin/semgrep` (dziennik i ustawienia w `/danaco-nexus/danaco-cache/konta/<konto>/semgrep`, metryki wyłączone — nie włączaj) |
| alias | `pysemgrep` — to samo środowisko, wersja 1.177.0 |
| reguły offline | `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/<język>/<zestaw>` (np. `python/flask`, `javascript/express`, `go/lang`, `generic/secrets`, `dockerfile/security`) |
| reguły własne z testami | `$SKILL_DIR/assets/reguly-danaco/` — `python.yaml`, `javascript.yaml`, `typescript.yaml`, `go.yaml` |
| próbka z podatnościami | `$SKILL_DIR/assets/probka/` — Python (Flask), TypeScript (Express), Go (net/http) z adnotacjami `[V:]` i `[S:]` |
| kody wyjścia | `semgrep scan` bez `--error` zwraca **0 mimo trafień**; z `--error` 1 przy trafieniu; 2 i więcej — błąd |

## Zasady

- Zawsze lokalne reguły (`--config ŚCIEŻKA`); `--config auto` offline kończy się błędem.
- Kod nieśledzony przez git skanuj z `--no-git-ignore`, inaczej „Nothing to scan” wygląda jak czysty wynik.
- `--jobs 4` (domyślnie wszystkie rdzenie); `--timeout 30` chroni przed plikami zminifikowanymi.
- `check_id` reguł lokalnych ma prefiks ścieżki; w raportach, `nosemgrep` i pomiarach używaj sufiksu
  (`python.flask.security.open-redirect`).
- `--experimental` jest szybszy, ale pomija część trafień — tylko do iteracji nad regułą, nigdy w kontroli.
- Nie ma `--exclude-rule` po sufiksie: w `kontrola-sast.sh` użyj `--wyklucz-reguly`, który filtruje JSON, SARIF i kod wyjścia.

## Przepływ pracy (skrót)

| Krok | Co | Plik |
|---|---|---|
| 1 | zakres, język, frameworki | `references/przeplyw-pracy.md` |
| 2 | zestawy reguł: `scripts/kontrola-sast.sh KAT --pokaz` | `references/dobor-zestawow.md` |
| 3 | skan, scalenie w miejsca, kod wyjścia | `scripts/kontrola-sast.sh` |
| 4 | triage każdego miejsca, poprawka przyczyny | `references/falszywe-trafienia.md` |
| 5 | luka w pokryciu → reguła z testem `--test` | `references/pisanie-regul.md` |
| 6 | pomiar TP/FP/FN, strojenie | `scripts/pomiar-trafien.py` |
| 7 | tryb diff i SARIF w CI | `references/triage-i-ci.md` |
| 8 | raport i lista kontrolna | `references/kryteria-jakosci.md` |

## Przepisy

Przepisy używają aplikacji próbnej z `assets/aplikacja-probna.py` (Flask: SQL z f-stringa, `subprocess`
z `shell=True`, `requests` bez `timeout`) oraz próbki wielojęzycznej `assets/probka/`.

### Skan zestawem reguł frameworka z kodem wyjścia kontroli

```bash przepis
mkdir app && cp "$SKILL_DIR/assets/aplikacja-probna.py" app/app.py
R=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly
semgrep scan --metrics off --no-git-ignore --jobs 4 -q --config $R/python/flask --error --json -o wynik.json app || echo "kod=$?"
jq -r '.results[] | "\(.start.line) \(.check_id | split(".") | .[-1]) \(.extra.severity)"' wynik.json
# oczekiwane: kod=1
# oczekiwane: 10 tainted-sql-string ERROR
# oczekiwane: 11 subprocess-injection ERROR
```

### Kontrola z automatycznym doborem reguł i scalaniem miejsc

```bash przepis
mkdir app && cp "$SKILL_DIR/assets/aplikacja-probna.py" app/app.py
"$SKILL_DIR/scripts/kontrola-sast.sh" app --wyniki wyniki || echo "kod=$?"
# oczekiwane: miejsca=3 (ERROR 2, WARNING 1
# oczekiwane: danaco-sql-z-danych-zadania
# oczekiwane: kod=1
# limit: 600
```

`kontrola-sast.sh KATALOG [--blokuj ERROR|WARNING|INFO] [--wlasne KATALOG|--bez-wlasnych]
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

### Test własnych reguł (Python, JavaScript, TypeScript, Go)

```bash przepis
cp -r "$SKILL_DIR/assets/reguly-danaco" reguly
semgrep scan --test --metrics off reguly 2>&1 | tail -3
# oczekiwane: 10/10
# oczekiwane: 1/1
# limit: 600
```

`--test` łączy plik reguły z plikiem testowym o tej samej nazwie bazowej (`go.yaml` z `go.go`). Reguła, która
nie ma `# ruleid:` i `# ok:`, nie wchodzi do kontroli.

### Pomiar prawdziwych i fałszywych trafień na próbce z podatnościami

```bash przepis
cp -r "$SKILL_DIR/assets/probka" probka
N=direct-response-write,no-fprintf-to-responsewriter,use-tls,use-raise-for-status,code-after-unconditional-return,danaco-requests-bez-timeout
"$SKILL_DIR/scripts/kontrola-sast.sh" probka --wyklucz-reguly $N --wyniki w --sarif "$PWD/probka.sarif" > kontrola.txt || echo "kod=$?"
python3 "$SKILL_DIR/scripts/pomiar-trafien.py" probka w/semgrep.json | tr -s ' '
jq -r '.version' probka.sarif
# oczekiwane: kod=1
# oczekiwane: razem 28 0 0 1.00 1.00
# oczekiwane: 2.1.0
# limit: 600
```

Kolumny: TP (podatności złapane), FP (fałszywe miejsca), FN (pominięte), precyzja, czułość. Wynik bez
`--wyklucz-reguly` to 28/6/0 (precyzja 0,82). Opis i interpretacja: `references/falszywe-trafienia.md`.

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

Pełna tabela „zła poprawka, dobra poprawka” z przykładami dla Pythona, Node i Go: `references/falszywe-trafienia.md`.
Najczęstsze: SQL z f-stringa → parametry; `shell=True` → lista argumentów; `yaml.load`/`pickle.loads` → `safe_load`/JSON;
`redirect(param)` → tylko ścieżki lokalne; sekret w kodzie → zmienna środowiska i unieważnienie klucza.
`shell=False` przy wciąż sklejanym poleceniu to kosmetyka, nie poprawka.

## Granice — odsyłaj, nie dubluj

`ast-grep` — masowa zmiana składni; `danaco-quality-check` — testy, lint, typy i mutanty zmiany przed scaleniem; `codeql` — przepływ
między funkcjami; `gitleaks` — sekrety w historii; `trivy`, `osv-scanner` — zależności i obrazy; `zap` — działająca
aplikacja. Szczegóły i kolejność w potoku: `references/integracje.md`.

## Pliki paczki

- `scripts/kontrola-sast.sh` — kontrola: dobór zestawów, skan, scalenie miejsc, tryb diff, SARIF, wykluczanie reguł; użyj w audycie i CI.
- `scripts/pomiar-trafien.py` — liczy TP/FP/FN, precyzję i czułość na próbce z adnotacjami; użyj przed wyłączeniem reguły i po dodaniu własnej.
- `assets/reguly-danaco/python.yaml`, `assets/reguly-danaco/javascript.yaml`, `assets/reguly-danaco/typescript.yaml`, `assets/reguly-danaco/go.yaml` — reguły własne (sekret w kodzie, SQL z danych żądania, SSRF, przekierowanie, ścieżka z żądania, `requests` bez `timeout` z autopoprawką, `innerHTML`); dołącza je danaco-quality-check, sięgnij po nie jako wzór nowej reguły.
- `assets/reguly-danaco/python.py`, `assets/reguly-danaco/python.fixed.py`, `assets/reguly-danaco/javascript.js`, `assets/reguly-danaco/typescript.ts`, `assets/reguly-danaco/go.go` — przypadki testowe `ruleid`/`ok` i oczekiwany wynik autopoprawki; uruchom `semgrep scan --test assets/reguly-danaco` po każdej zmianie reguł.
- `assets/probka/python/sklep.py`, `assets/probka/typescript/serwer.ts`, `assets/probka/go/main.go` — kod z celowymi podatnościami i bezpiecznymi sobowtórami; sprawdzian zestawów i reguł (`pomiar-trafien.py`), nie edytuj bez przeliczenia liczb w `falszywe-trafienia.md`.
- `assets/aplikacja-probna.py` — mała podatna aplikacja Flask do przepisów.
- `references/przeplyw-pracy.md` — czytaj na początku zlecenia: kroki od zakresu do raportu.
- `references/dobor-zestawow.md` — czytaj przy wyborze `--config`: język, framework, klasa ryzyka OWASP.
- `references/falszywe-trafienia.md` — czytaj przy ocenie wyniku: pomiar, strojenie, poprawki przyczyn.
- `references/pisanie-regul.md` — czytaj, gdy piszesz regułę: klocki, taint (Python, TS, Go), `fix`, testy.
- `references/triage-i-ci.md` — czytaj przy wyciszaniu, trybie diff, SARIF, CI i wydajności.
- `references/bledy-typowe-agenta.md` — czytaj przed pierwszym skanem: 20 błędów i ich naprawa.
- `references/kryteria-jakosci.md` — czytaj przed oddaniem: progi skanu, reguły i raportu, lista kontrolna.
- `references/integracje.md` — czytaj, gdy zadanie wykracza poza wzorce w kodzie: ast-grep, danaco-quality-check, codeql, gitleaks, trivy, zap.
- `references/diagnoza.md` — czytaj przy błędzie lub pustym wyniku: objaw, przyczyna, naprawa.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Nothing to scan” | pliki nieśledzone przez git | `--no-git-ignore` |
| kontrola zawsze zielona | brak `--error` | `--error` albo analiza JSON (`kontrola-sast.sh`) |
| zero trafień w TypeScript | tylko `typescript/lang` | zestawy `javascript/*` (danaco-quality-check dokłada sama) |
| `Cannot create auto config when metrics are off` | `--config auto` offline | lokalna ścieżka reguł |
| `nosemgrep` nie działa | komentarz w złej linii | linia `start.line` dopasowania |
| autopoprawka wstawia dosłownie `$...ARGS` | metazmienna niezwiązana we wzorcu | zwiąż ją w `pattern` |
| `Must occur directly under a patterns:` | `metavariable-regex` w `pattern-either` | opakuj w `patterns` |
| skan zajmuje wszystkie rdzenie | domyślne `--jobs` | `--jobs 4` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `semgrep` · danaco-id-0086 · plik `SKILL.md`
