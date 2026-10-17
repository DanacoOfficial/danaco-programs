---
skill: semgrep
danaco-id: danaco-id-0086
program: semgrep
plik: references/triage-i-ci.md
temat: "Dobór reguł, triage trafień, nosemgrep, tryb PR, CI i wydajność"
---

# Triage trafień, wyciszanie, tryb PR, CI

Kiedy czytać ten plik: gdy masz wynik skanu do oceny (scalanie miejsc, prawdziwe i fałszywe trafienia, wyciszanie), wdrażasz kontrolę w PR lub CI albo skan dużego repozytorium trwa za długo.

Sprawdzone 02.10.2026 (semgrep 1.177.0, `scripts/kontrola-sast.sh`, aplikacja próbna Flask + JS).

## 1. Dobór reguł – mniej szumu, te same znaleziska

| Zestaw | Aplikacja próbna Flask + JS | Czas |
|---|---|---|
| cały `python` + cały `javascript` + `generic/secrets` | 29 trafień; m.in. reguły **Django i SQLAlchemy** na kodzie Flask (duplikaty) | 10,4 s |
| `python/lang,flask,requests` + `javascript/lang,browser` + `generic/secrets` | 24 trafienia w 13 miejscach, te same podatności | 7,2 s |
| `kontrola-sast.sh` (wykrywa języki/frameworki + reguły Danaco) | 27 trafień w **14 miejscach** (+ sekret `app.secret_key` z reguły własnej) | 7,2 s |

Zasada: język (`<język>/lang`) + wykryte frameworki + `generic/secrets` + reguły własne. Nie cały
rejestr – reguły innych frameworków dublują i mylą.

## 2. Triage – jak czytać i porządkować

1. **Scal miejsca.** Kilka reguł w tej samej linii to jedna usterka (SQL: `formatted-sql-query`,
   `tainted-sql-string`, `danaco-sql-z-danych-zadania`) – `kontrola-sast.sh` scala je w jeden wiersz.
2. **Waga i pewność.** `severity` + `metadata.confidence/likelihood/impact`; reguły `audit` (szerokie,
   np. `dangerous-subprocess-use-audit`) wymagają oceny kontekstu, reguły `vuln`/taint – zwykle
   prawdziwe.
3. **Sprawdź przepływ:** skąd dane (żądanie? konfiguracja? stała?), dokąd (SQL, powłoka, HTML, plik,
   deserializacja), czy po drodze jest walidacja.
4. **Klasyfikuj:** prawdziwe → poprawka; fałszywe → `nosemgrep` z uzasadnieniem albo poprawka reguły
   własnej (+ przypadek `ok` w teście); „akceptowane ryzyko” → decyzja z datą przeglądu.
5. **Poprawka usuwa przyczynę, nie objaw:** `shell=False` przy wciąż sklejanym poleceniu to nadal błąd;
   docelowo lista argumentów + lista dozwolonych wartości.

## 3. Wyciszanie `nosemgrep`

```python
dalej = request.args.get("dalej", "")  # nosemgrep: python.flask.security.open-redirect
```
- Komentarz musi być w linii, w której **zaczyna się dopasowanie** (`start.line` w JSON), nie w linii
  „winnej” wizualnie: reguła open-redirect zaczyna się przy odczycie parametru (linia 49), a nie przy
  `redirect()` (linia 53) – komentarz przy `redirect()` nie działa (sprawdzone).
- Identyfikator: działa pełny (`danaco.programy.bezpieczenstwo.semgrep.reguly.python.flask.security.open-redirect`),
  sufiks (`python.flask.security.open-redirect`) i krótki (`open-redirect`); używaj sufiksu – czytelny
  i jednoznaczny. Goły `# nosemgrep` wycisza wszystkie reguły w linii.
- Uzasadnienie: w linii powyżej albo po identyfikatorze (`# nosemgrep: python.flask.security.open-redirect -- tylko ścieżki lokalne` – działa, sprawdzone).
- Nie wyciszaj reguły, którą da się spełnić prostą zmianą (np. `render_template` z pliku zamiast
  `render_template_string` usunął ostrzeżenie SSTI bez wyciszania).

## 4. Tryb PR – tylko nowe trafienia

```bash
scripts/kontrola-sast.sh . --baseline origin/main      # semgrep scan --baseline-commit origin/main …
```
Sprawdzone: stary kod z 15 miejscami problemów + nowy endpoint z SQL injection → `--baseline HEAD~1`
zgłosił **tylko 1 miejsce** (nowe), pełny skan – 15. Wymaga repozytorium git i zatwierdzonej bazy.
Dług w starym kodzie prowadź osobno (pełny skan cykliczny, zadania naprawcze), żeby nie blokował PR.

## 5. CI i raporty

```bash
scripts/kontrola-sast.sh . --blokuj ERROR --sarif "$PWD/semgrep.sarif"   # kod 1 przy ERROR; SARIF 2.1.0 (27 wyników w próbie)
semgrep scan … --error            # semgrep sam zwraca 1 przy dowolnym trafieniu (bez --error kod 0 mimo trafień!)
semgrep scan … --severity ERROR   # tylko reguły o wadze ERROR
```
- Bez `--error` `semgrep scan` kończy się kodem **0** nawet przy 29 trafieniach (sprawdzone) – kontrolę
  buduj na `--error` albo na analizie JSON (jak `kontrola-sast.sh`).
- SARIF – do zakładki „Security” GitHub/GitLab; JSON – do własnych raportów (`results[].check_id`,
  `.start.line`, `.extra.severity`, `.extra.metadata.cwe`).
- Kolejność kontroli bezpieczeństwa: `gitleaks` (historia) → **semgrep** (kod) → `osv-scanner`/`trivy`
  (zależności, obrazy) → `zap` (działająca aplikacja).

## 5a. Tryb diff i SARIF: pomiar na próbce wielojęzycznej

Próbka `assets/probka` skopiowana do repozytorium git, po commicie bazowym dopisana jedna funkcja Go z
`os.Open("/srv/eksport/" + r.URL.Query().Get("plik"))`:

| Skan | Plików | Miejsca | Czas |
|---|---|---|---|
| pełny (`kontrola-sast.sh assets/probka --wyklucz-reguly …`) | 3 | 28 (21 ERROR, 7 WARNING) | ok. 70 s |
| diff (`--baseline HEAD~1`) | 1 | 1: `danaco-go-sciezka-z-danych-zadania` | ok. 16 s |

Diff skanuje tylko zmienione pliki, więc jest też wielokrotnie szybszy. Stary dług (27 miejsc) nie blokuje PR.

SARIF sprawdź, zanim wpniesz w CI: `jq '.version, (.runs[0].results|length)' semgrep.sarif` → `"2.1.0"` i liczba
miejsc-trafień. Gdy kontrola ma `--wyklucz-reguly`, usuwa je także z SARIF; przy gołym `semgrep scan` użyj
`--exclude-rule` z **pełnym** identyfikatorem (z prefiksem ścieżki) — sam sufiks nie działa w `--exclude-rule`.

## 6. Wydajność na dużym repo

- `--jobs 4` na Nexusie (domyślnie wszystkie rdzenie: user 1 min 43 s przy 10 s czasu ściennego).
- `--exclude node_modules --exclude .venv --exclude dist --exclude vendor` (kontrola robi to sama).
- `--timeout 30` na regułę/plik – chroni przed patologicznymi plikami (wygenerowane, zminifikowane).
- Tryb PR (`--baseline`) skraca czas o tyle, ile plików się nie zmieniło.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `semgrep` · danaco-id-0086 · plik `references/triage-i-ci.md`
