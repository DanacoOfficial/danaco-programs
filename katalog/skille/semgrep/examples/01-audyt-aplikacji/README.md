# Przykład 01: audyt SAST aplikacji Flask + JS – od 14 miejsc problemów do zera

**Zadanie.** `przed/app.py` (panel zamówień we Flasku) i `przed/panel.js` (front + skrypt Node) przed
oddaniem klientowi. Znaleźć podatności, poprawić przyczyny, zostawić tylko świadome wyjątki.

**Polecenia (sprawdzone 02.10.2026, semgrep 1.177.0, reguły lokalne offline).**
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/semgrep/scripts; E=/danaco-nexus/danaco-programs/katalog/skille/semgrep/examples/01-audyt-aplikacji
$S/bramka-sast.sh $E/przed --wyniki $TMPDIR/sast-przed      # dobór reguł: python/lang,requests,jwt,cryptography,flask,jinja2 + js/lang,browser + secrets + reguły Danaco
$S/bramka-sast.sh $E/po --wyniki $TMPDIR/sast-po
```

**Wynik `przed` (kod 1, 7,2 s):** 27 trafień w **14 miejscach** – ERROR 10, WARNING 3, INFO 1:
| Linia | CWE | Problem | Reguły |
|---|---|---|---|
| app.py:7 | 798 | `app.secret_key = "…"` | `danaco-sekret-w-kodzie` (gotowe reguły tego nie łapią) |
| app.py:14 | 89 | SQL z f-stringa z `request.args` | `formatted-sql-query`, `tainted-sql-string`, `danaco-sql-z-danych-zadania` |
| app.py:15 | 79/96 | `render_template_string` sklejany z danymi (SSTI/XSS) | `render-template-string`, `raw-html-format` |
| app.py:21, 44 | 78 | `os.system(... + plik)`, `check_output(f"...", shell=True)` | `os-system-injection`, `subprocess-shell-true`… |
| app.py:27, 28 | 502 | `yaml.load(..., Loader=yaml.Loader)`, `pickle.loads` z żądania | `avoid-pyyaml-load`, `insecure-deserialization`, `avoid-pickle` |
| app.py:34 | 295 | `verify=False` | `disabled-cert-validation` |
| app.py:40 | 601 | `redirect(request.args.get("dalej"))` | `open-redirect` |
| app.py:48 | 489/668 | `debug=True`, `host="0.0.0.0"` | `debug-enabled`, `avoid_app_run_with_bad_host` |
| panel.js:3 | 79 | `innerHTML =` parametr z adresu | `insecure-innerhtml`, `danaco-innerhtml-zmienna` |
| panel.js:6 | 95 | `eval(wyrazenie)` | `eval-detected` |
| panel.js:11 | 78 | `exec(\`zip … ${nazwa}\`)` | `detect-child-process` |
| panel.js:13 | 798 | token GitHub w kodzie | `github-pat` (gitleaks) |

**Poprawki (`po/`)** – przyczyny, nie objawy: sekret z `os.environ`; zapytania z parametrami;
`render_template` z pliku (`po/templates/zamowienie.html`); lista dozwolonych nazw + `subprocess.run([...])`
bez powłoki; `yaml.safe_load` i JSON zamiast pickle; weryfikacja certyfikatu + `raise_for_status`;
przekierowanie tylko na ścieżki lokalne (`urlparse(...).netloc`) z udokumentowanym `nosemgrep`;
`debug` z env, `127.0.0.1`; `textContent`; `Number()` zamiast `eval`; `execFile` z tablicą argumentów
i walidacją nazwy; token z `process.env`.

**Wynik `po` (kod 0):** `trafienia=0 miejsca=0` (11 zestawów reguł – doszło `html/security` dla szablonu).
Pierwsza wersja poprawek miała jeszcze 2 miejsca: `render_template_string` ze stałym szablonem
(reguła audytowa – zmiana na `render_template` zamiast wyciszania) i `open-redirect`, którego
`nosemgrep` przy `redirect()` nie działał – dopasowanie zaczyna się w linii odczytu parametru
(`references/triage-i-ci.md` §3).

**Dla porównania** pełne katalogi `python` + `javascript`: 29 trafień w 10,4 s, w tym reguły Django
i SQLAlchemy na kodzie Flask; tryb `--experimental`: 0,3 s, ale 22 trafienia (pominął `eval` i `verify=False`).
