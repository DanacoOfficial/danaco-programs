---
name: semgrep
description: "Pakiet kompetencji: statyczna analiza bezpieczeństwa (SAST) Semgrep 1.177 na serwerze Danaco Nexus – w pełni offline z lokalnym lustrem 2191 reguł (Python, JS/TS, PHP, Go, Java, Ruby, Rust, C#, Dockerfile, Terraform, sekrety) i własnymi regułami Danaco. Uczy dobrać zestaw reguł do języków i frameworków (mniej duplikatów), czytać i scalać trafienia (SQL injection, command injection, SSTI/XSS, deserializacja, SSRF/TLS, open redirect, sekrety), naprawiać przyczyny zamiast objawów, poprawnie wyciszać (nosemgrep w linii początku dopasowania), pisać reguły ze wzorcami, trybem taint i autopoprawką oraz testować je (semgrep --test), uruchamiać tryb PR (baseline: tylko nowe trafienia), SARIF i bramkę CI. Zawiera bramkę z automatycznym doborem reguł i zestaw przetestowanych reguł Danaco. Użyj przed scaleniem lub wdrożeniem kodu (własnego, cudzego, wygenerowanego), przy audycie bezpieczeństwa aplikacji klienta, przy pisaniu reguły dla powtarzającego się błędu. Sekrety w historii gita – gitleaks; podatne zależności – osv-scanner/trivy; działająca aplikacja – zap."
---

# Semgrep – statyczna analiza bezpieczeństwa (SAST)

Semgrep dopasowuje wzorce do drzewa składni (nie tekstu) i śledzi przepływ danych od źródła (np.
`request.args`) do ujścia (np. `cursor.execute`). Na Nexusie: `semgrep` 1.177.0 (nakładka: dziennik
i ustawienia w `/danaco-nexus/danaco-cache/konta/<konto>/semgrep`, bez metryk i sprawdzania wersji), reguły
offline w `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly` (2191 plików), reguły Danaco w
`scripts/reguly-danaco/`.

## 1. Kiedy i po co

| Zadanie | Narzędzie |
|---|---|
| Podatności i niebezpieczne wzorce w kodzie źródłowym | **semgrep** (`scripts/bramka-sast.sh`) |
| Konwencja/zakaz specyficzny dla projektu, „ten błąd już nigdy więcej” | **semgrep** – własna reguła z testem |
| Bramka PR bez blokowania starym długiem | **semgrep** `--baseline` |
| Sekrety w historii commitów | `gitleaks`, `trufflehog` (semgrep widzi tylko bieżące pliki) |
| Znane CVE w zależnościach/obrazach | `osv-scanner`, `trivy`, `pip-audit`, `govulncheck` |
| Głębsza analiza międzyproceduralna (Java/C/Go) | `codeql`, `joern` |
| Styl i jakość kodu | `eslint`, `ruff`, `golangci-lint` (semgrep – tylko reguły bezpieczeństwa/konwencji) |
| Działająca aplikacja (DAST) | `zap`, `nuclei` |
| Refaktoryzacja strukturalna | `ast-grep` |

## 2. Model mentalny specjalisty

1. **Źródło → ujście → sanityzacja.** Każde trafienie bezpieczeństwa czytaj jako przepływ: skąd dane
   (żądanie, plik, env), dokąd (SQL, powłoka, HTML, deserializacja, przekierowanie, żądanie sieciowe),
   co je czyści po drodze. Bez źródła kontrolowanego przez atakującego to zwykle nie podatność.
2. **Miejsce, nie reguła.** Kilka reguł w jednej linii = jedna usterka; raportuj miejsca (14), nie
   trafienia (27).
3. **Naprawiaj przyczynę.** Parametry SQL zamiast „escape”, lista argumentów zamiast powłoki, lista
   dozwolonych wartości, `safe_load`, szablon z pliku. `shell=False` na sklejonym poleceniu to kosmetyka.
4. **Precyzja bramki > czułość.** W bramce blokującej (ERROR) reguły o wysokiej pewności; reguły
   audytowe jako WARNING do przeglądu. Fałszywe alarmy uczą ignorować narzędzie.
5. **Wyciszenie to decyzja z uzasadnieniem**, w linii początku dopasowania, z identyfikatorem reguły.
6. **Zielony SAST ≠ bezpieczna aplikacja.** Semgrep nie widzi logiki autoryzacji, konfiguracji
   serwera ani zależności – to część większego łańcucha (§7).

## 3. Środowisko Nexusa (sprawdzone 02.10.2026)

- Zawsze lokalne reguły (`--config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/<język>/…`);
  `--config auto` nie działa offline (`Cannot create auto config when metrics are off`).
- `--no-git-ignore` przy kodzie nieśledzonym przez git – inaczej „Nothing to scan” (najczęstszy fałszywy zero).
- `semgrep scan` bez `--error` kończy się kodem **0** mimo trafień – bramkę buduj na `--error` albo JSON.
- Domyślnie wszystkie rdzenie (user 1 min 43 s przy 10 s ściennego) – na Nexusie `--jobs 4` (bramka ustawia).
- `--experimental` (osemgrep) 25× szybszy, ale pominął 2 z 24 trafień – nie do bramek
  (`references/srodowisko-opcje-przepisy.md` §4).
- `check_id` reguł lokalnych ma prefiks ścieżki (`danaco.programy.bezpieczenstwo.semgrep.reguly.python.flask…`).

## 4. Przepisy

### A. Audyt bezpieczeństwa kodu (aplikacja klienta, kod wygenerowany)
1. `scripts/bramka-sast.sh KATALOG --pokaz` – sprawdź dobrane zestawy (język, frameworki, sekrety,
   reguły Danaco). Brakujący framework dodaj ręcznie `--config`.
2. `scripts/bramka-sast.sh KATALOG` → lista miejsc z wagą, CWE, regułami i komunikatem.
3. Triage każdego miejsca (`references/triage-i-ci.md` §2): przepływ, kontekst, prawdziwe/fałszywe.
4. Poprawki przyczyn (tabela §4D), ponowny skan; wyjątki – `nosemgrep` z uzasadnieniem.
5. Raport: miejsca przed/po, CWE, co poprawiono, co świadomie zostawiono i dlaczego.
   Wzorzec: `examples/01-audyt-aplikacji` (14 miejsc → 0).

### B. Bramka w PR / CI
`scripts/bramka-sast.sh . --baseline origin/main --blokuj ERROR --sarif $PWD/semgrep.sarif`
– tylko nowe trafienia (przykład 02: 1 nowe z 15), SARIF do platformy, kod 1 przy ERROR. Pełny skan
cyklicznie (np. nocą) na dług techniczny.

### C. Własna reguła dla powtarzającego się błędu
1. Szkic wzorca: `semgrep scan --metrics off --no-git-ignore -e 'requests.$M(...)' --lang python kod/`.
2. Reguła YAML w `reguly-<projekt>/` (wzorce lub `mode: taint`), komunikat naprawczy po polsku,
   `metadata.cwe`, ewentualnie `fix`.
3. Plik testowy z `# ruleid:` / `# ok:` (+ `.fixed.<ext>` dla poprawki) → `semgrep scan --test reguly-<projekt>/`.
4. Dołącz katalog do bramki (`--wlasne`). Szczegóły i pułapki: `references/pisanie-regul.md`.

### D. Typowe poprawki (z przykładu 01)
| Problem (CWE) | Poprawka |
|---|---|
| SQL z f-stringa/konkatenacji (89) | parametry `execute("… = ?", (x,))`; ORM; `int()` dla liczb |
| `os.system`, `shell=True` (78) | `subprocess.run([...])` bez powłoki + lista dozwolonych wartości |
| `render_template_string` z danymi (96/79) | `render_template("plik.html", zmienne)` (autoescape) |
| `yaml.load`, `pickle.loads` z danych (502) | `yaml.safe_load`, JSON; nigdy pickle z sieci |
| `verify=False` (295) | weryfikacja domyślna, `cacert` dla wewnętrznego CA; `timeout` |
| `redirect(param)` (601) | tylko ścieżki lokalne (`urlparse().netloc` puste) albo lista dozwolonych |
| `debug=True`, `0.0.0.0` (489) | z konfiguracji środowiska; produkcja za serwerem WSGI |
| sekrety w kodzie (798) | `os.environ`/menedżer sekretów + unieważnienie wycieku (`gitleaks` na historię) |
| `innerHTML = dane` (79) | `textContent`, sanityzacja `DOMPurify` |
| `eval` (95) | parser/`Number()`/mapa dozwolonych operacji |
| `exec` z szablonem (78) | `execFile` z tablicą argumentów + walidacja |

## 5. Kryteria jakości efektu

- Zestaw reguł dopasowany do języków i frameworków (lista podana); skan na tym serwerze, offline.
- Wynik w miejscach z wagą i CWE; każde miejsce sklasyfikowane (poprawione / wyjątek z uzasadnieniem).
- Poprawki usuwają przyczynę; ponowny skan potwierdza 0 miejsc ERROR (liczby z bieżącego przebiegu).
- Wyciszenia z identyfikatorem i uzasadnieniem; brak gołego `# nosemgrep`.
- Reguły własne mają testy `ruleid/ok` (+ `fixed`) i przechodzą `semgrep scan --test`.

## 6. Lista kontrolna przed oddaniem pracy

- [ ] `--no-git-ignore` (lub baseline w repo), lokalne reguły, `--metrics off`.
- [ ] Kod wyjścia bramki sprawdzony (nie samo `semgrep scan` bez `--error`).
- [ ] Wyniki przed/po wklejone (miejsca, wagi, czas); SARIF/JSON zachowany przy CI.
- [ ] Sekrety znalezione w kodzie – zgłoszone do unieważnienia + `gitleaks` na historii.
- [ ] Zależności sprawdzone osobno (`osv-scanner`/`trivy`).
- [ ] Pliki prób usunięte (`rm -r`), żadnych sekretów w raportach.

## 7. Łańcuchy z innymi programami katalogu

- **Bezpieczeństwo kodu:** `gitleaks`/`trufflehog` (historia) → **semgrep** (kod) → `osv-scanner`,
  `trivy`, `pip-audit`, `cargo-audyt-zaleznosci` (zależności) → `zap`, `nuclei` (działająca aplikacja) →
  `testssl-sh` (TLS).
- **Jakość:** `eslint` (+ `eslint-plugin-security`), `ruff` (reguły `S` = bandit) – szybkie, w edytorze;
  **semgrep** – głębsze reguły i taint w CI.
- **Głębiej:** `codeql`, `joern` – analizy międzyproceduralne; `opengrep` – otwarty fork z tym samym
  formatem reguł (reguły Danaco są przenośne).
- **Refaktoryzacja po audycie:** `ast-grep` (masowe zmiany wzorców), `debugowanie`.
- **Raport:** SARIF → platforma Git; JSON → `jq`/`duckdb`.

## 8. Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| Uruchamianie, katalogi reguł, opcje, 8 sprawdzonych przepisów (auto offline, git-ignore, łączenie zestawów, nosemgrep, JSON, autofix), tryb experimental, pysemgrep | `references/srodowisko-opcje-przepisy.md` |
| Pisanie reguł: klocki, taint, `fix`, testy `--test`, pułapki YAML, kryteria dobrej reguły | `references/pisanie-regul.md` |
| Dobór reguł, triage, `nosemgrep` (gdzie i jak), tryb PR, CI/SARIF/kody, wydajność | `references/triage-i-ci.md` |
| Bramka z automatycznym doborem reguł | `scripts/bramka-sast.sh KATALOG [--blokuj ERROR] [--wlasne DIR | --bez-wlasnych] [--baseline REF] [--sarif PLIK] [--wyniki W] [--pokaz]` |
| Reguły Danaco z testami (sekrety, SQL taint, requests bez timeout + fix, innerHTML) | `scripts/reguly-danaco/` (`semgrep scan --test scripts/reguly-danaco/`) |
| Audyt aplikacji Flask + JS: 14 miejsc → 0 | `examples/01-audyt-aplikacji/` |
| Tryb PR: tylko nowe problemy | `examples/02-tryb-pr/` |

Licencje: semgrep OSS LGPL-2.1 (tryb lokalny, bez funkcji Pro i konta), reguły `semgrep-rules`
LGPL-2.1 / Semgrep Rules License (użycie wewnętrzne do audytu bez ograniczeń).
