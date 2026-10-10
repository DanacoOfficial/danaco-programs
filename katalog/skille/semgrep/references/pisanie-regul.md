---
skill: semgrep
danaco-id: danaco-id-0086
program: semgrep
plik: references/pisanie-regul.md
temat: "Własne reguły: wzorce, taint, autopoprawki, testy --test"
---

# Pisanie własnych reguł – wzorce, taint, testy, autopoprawki

Kiedy czytać ten plik: gdy piszesz albo poprawiasz własną regułę semgrep (konwencja projektu, regresja jako reguła, przepływ danych od źródła do ujścia) i chcesz ją przetestować przed dołączeniem do bramki.

Wszystkie konstrukcje sprawdzone 02.10.2026 i 10.10.2026 (semgrep 1.177.0) w `assets/reguly-danaco/` (`python.yaml`, `javascript.yaml`)
(`semgrep scan --test assets/reguly-danaco/` → „4/4 All tests passed”, „1/1 All fix tests passed”).

## 1. Kiedy pisać własną regułę

- Konwencja projektu klienta (np. „zapytania tylko przez `repo.query()`”, „żadnych `print` w API”).
- Błąd, który już raz wystąpił – reguła zapobiega powtórce (regresja jako reguła).
- Luka w gotowych regułach: `python/lang/security` nie łapie sekretu w `app.secret_key = "..."`;
  własna `danaco-sekret-w-kodzie` łapie.
- Biblioteka/ramy aplikacji niepokryte przez rejestr.

## 2. Składnia – najważniejsze klocki

```yaml
rules:
  - id: danaco-requests-bez-timeout
    languages: [python]
    severity: WARNING            # ERROR | WARNING | INFO
    message: >-                  # co jest źle i JAK naprawić; metazmienne ($M) w treści są podstawiane
      Wywołanie requests.$M bez timeout …
    metadata: {category: reliability, cwe: ["CWE-400"]}
    patterns:                    # AND
      - pattern: requests.$M($...ARGS)
      - pattern-not: requests.$M(..., timeout=$T, ...)
      - metavariable-regex:
          metavariable: $M
          regex: ^(get|post|put|patch|delete|head|request)$
    fix: requests.$M($...ARGS, timeout=30)
```
| Klocek | Znaczenie |
|---|---|
| `pattern` | dopasuj kod; `...` = dowolne argumenty/instrukcje, `$X` = metazmienna, `$...ARGS` = lista argumentów, `"..."` = dowolny literał napisu |
| `patterns` | wszystkie warunki naraz (AND) |
| `pattern-either` | którykolwiek (OR); **`metavariable-regex` nie może stać bezpośrednio w `pattern-either`** – opakuj w `patterns` (błąd: `Must occur directly under a patterns:`) |
| `pattern-not` | wyklucz (np. wersję z `timeout=`) |
| `pattern-inside` / `pattern-not-inside` | tylko wewnątrz / poza kontekstem (funkcja z dekoratorem `@app.route`, blok `try`) |
| `metavariable-regex` / `metavariable-comparison` | warunek na wartości metazmiennej (nazwa, długość literału, liczba) |
| `focus-metavariable` | zawęź raportowany fragment do metazmiennej |
| `fix` | autopoprawka; użyte metazmienne MUSZĄ być związane we wzorcu (`$...ARGS` w `pattern`, inaczej poprawka wstawia dosłownie `$...ARGS` – wykazał to test poprawki) |

YAML: wyrażenia regularne zapisuj w stylu blokowym (`regex: …` w osobnej linii). Forma
`{metavariable: $X, regex: (?i).*(a|api_?key).*}` kończy się błędem parsera YAML (`did not find expected ','`).

## 3. Tryb taint – przepływ danych od źródła do ujścia

```yaml
  - id: danaco-sql-z-danych-zadania
    mode: taint
    languages: [python]
    severity: ERROR
    message: Dane z żądania HTTP trafiają do SQL bez parametryzacji …
    pattern-sources:
      - pattern-either:
          - pattern: flask.request.args.get(...)
          - pattern: flask.request.form[...]
    pattern-sanitizers:
      - pattern-either:
          - pattern: int(...)
    pattern-sinks:
      - patterns:
          - pattern-either:
              - pattern: $C.execute($Q, ...)
          - focus-metavariable: $Q      # ujściem jest TREŚĆ zapytania, nie parametry
```
Sprawdzone: wykrywa f-string i konkatenację przez zmienną pośrednią (`q = "..." + n; cur.execute(q)`),
nie zgłasza zapytania z parametrami (`execute("… = ?", (numer,))`) ani wartości po `int(...)`.
`focus-metavariable: $Q` jest kluczowe – bez niego parametry `(numer,)` też byłyby „ujściem”.
Taint w wersji OSS działa w obrębie funkcji (bez przepływu między plikami/funkcjami – to wersja Pro).

## 4. Testy reguł (obowiązkowo)

Obok `reguła.yaml` plik `reguła.py` (`.js`, …) z adnotacjami nad liniami:
```python
# ruleid: danaco-requests-bez-timeout
requests.get("https://api.example.pl/status")
# ok: danaco-requests-bez-timeout
requests.get("https://api.example.pl/status", timeout=5)
```
oraz – dla reguł z `fix` – `reguła.fixed.py` z oczekiwanym kodem po poprawce.
```bash
semgrep scan --test assets/reguly-danaco/          # 4/4 testy reguł, 1/1 testy poprawek, kod 0/1
semgrep scan --validate --config assets/reguly-danaco/ --metrics off   # składnia i schemat
```
Test łapie dwa rodzaje błędów: regułę za szeroką (trafienie w linii `ok`) i za wąską (brak w `ruleid`).
Każdy znaleziony fałszywy alarm z produkcji → nowy przypadek `ok` w pliku testowym.

## 5. Dobre reguły – kryteria

- **Komunikat naprawczy**: co jest źle, dlaczego, jak poprawić (przykład kodu), po polsku dla zespołu.
- **Precyzja > czułość** w bramce blokującej (ERROR): fałszywe alarmy uczą wyciszać. Reguły „audytowe”
  (szerokie) jako WARNING/INFO.
- `metadata.cwe`, `category`, `owasp` – raporty i SARIF grupują po nich.
- Identyfikator z prefiksem organizacji (`danaco-…`) – łatwe filtrowanie i `nosemgrep`.
- Testy `ruleid`/`ok` + `fixed` dla autopoprawek; reguła bez testu nie trafia do bramki.

## 6. Szybka pętla pisania

```bash
semgrep scan --metrics off --no-git-ignore -e 'requests.$M(...)' --lang python kod/   # wzorzec ad hoc z wiersza poleceń
semgrep scan --metrics off --no-git-ignore --config reguła.yaml kod/                   # pełna reguła
semgrep scan --experimental --metrics off --config reguła.yaml kod/ > wynik.json        # szybciej (0,08 s), tylko do iteracji
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `semgrep` · danaco-id-0086 · plik `references/pisanie-regul.md`
