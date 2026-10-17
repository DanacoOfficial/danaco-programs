---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/czytanie-sarif.md
temat: "Czytanie SARIF z CodeQL: ścieżka źródło-ujście, ocena trafień prawdziwych i fałszywych"
---

# Czytanie SARIF: ścieżka przepływu i triage

Kiedy czytać ten plik: gdy masz plik SARIF z analizy i musisz każdy alert uznać za prawdziwy albo fałszywy.

## Co jest w pliku

`runs[0].results[]`: `ruleId`, `message`, `locations[0]` (**ujście**, czyli miejsce alertu), `codeFlows[0].threadFlows[0].locations[]`
(kroki od źródła do ujścia). `runs[0].tool.driver.rules[]` niesie wagę (`properties.problem.severity`) i CWE w tagach.
Wynik zapytań typu `problem` (np. brak limitu żądań) nie ma `codeFlows`; zapytania `path-problem` mają.

Przegląd jednym poleceniem: `scripts/sarif-miejsca.py PLIK.sarif [--kroki] [--min-waga error]` (waga, reguła, ujście, źródło, liczba kroków).
Przykład z próbki Pythona:

```
error  py/sql-injection   ujscie sklep.py:23   zrodlo sklep.py:21   kroki 7
    sklep.py:21  ControlFlowNode for request
    sklep.py:21  ControlFlowNode for Attribute()      <- request.args.get("nazwa")
    sklep.py:21  ControlFlowNode for nazwa
    sklep.py:23  ControlFlowNode for Fstring           <- f"SELECT ... '{nazwa}'" trafia do execute
```

Pierwsze kroki Pythona leżą na linii importu (`from flask import request`); skrypt pomija je przy wskazywaniu źródła.

## Trzy pytania do każdego alertu

1. **Czy źródło jest kontrolowane przez atakującego?** Parametr żądania, nagłówek, treść: tak. Stała, konfiguracja
   wdrożenia, dane z własnej bazy zapisane przez zaufany proces: zwykle nie. Zapytaj, kto może wpisać tę wartość.
2. **Czy po drodze jest zabezpieczenie, którego CodeQL nie rozpoznał?** Własna funkcja walidująca (lista dozwolonych
   wartości, wyrażenie regularne, `int()`) bywa niewidoczna dla modelu. Czytaj kroki przepływu: jeśli wartość przechodzi
   przez Twoją funkcję oczyszczającą, oceń, czy naprawdę zamyka klasę ataku (np. dozwolone tylko cyfry: fałszywy alarm).
3. **Czy ujście jest naprawdę niebezpieczne w tym kontekście?** `str(wynik)` zwrócone z Flaska to HTML; `jsonify(...)` nie.

## Rozpoznane na próbce

| Alert | Ocena | Dlaczego |
|---|---|---|
| `py/sql-injection` sklep.py:23 | prawdziwy | f-string z parametrem trafia do `execute` |
| `js/path-injection` serwer.js:25 | prawdziwy | `path.join(KATALOG, req.query.nazwa)` przepuszcza `../` |
| `java/xss` SklepServlet.java:37 | prawdziwy | parametr w `getWriter().println` z tagiem HTML |
| `js/code-injection` serwer.js:44 | prawdziwy, inna nazwa klasy | `node-serialize` wykonuje funkcje z danych: ujście to wykonanie kodu, nie „deserializacja”; bez `codeFlows` w tym zapytaniu |
| `js/missing-rate-limiting` (4 miejsca) | szum jakościowy | brak limitu żądań to uwaga o odporności, nie podatność przepływu; wyłączone w `zestaw-bez-szumu.qls` |
| sobowtóry z `html.EscapeString`, `escape()`, `PreparedStatement`, `safe_join`, `path.basename`, `getCanonicalFile()` z `startsWith` | brak alertu | CodeQL rozpoznaje zabezpieczenia bibliotek standardowych i popularnych |

### Alarm, który wyglądał na fałszywy, a był prawdziwy

Pierwsza wersja próbki miała „bezpieczny” punkt końcowy `return str(request.get_json())`. CodeQL zgłosił `py/reflective-xss`.
Wydawało się, że to szum, bo to JSON. Flask odpowiada jednak napisem jako `text/html`, więc zawartość JSON wysłana przez
klienta jest wykonana w przeglądarce. Poprawka: `jsonify(...)`, które ustawia `application/json`. To typowy błąd oceny:
**fałszywym alarmem nazywasz to, czego nie zbadałeś**. Zanim uznasz alert za fałszywy, odtwórz atak albo wskaż konkretną linię,
która zamyka ścieżkę.

## Wiele ujść, jedna przyczyna

Alerty w jednej funkcji z tym samym źródłem naprawiasz zwykle jedną zmianą (np. wspólna funkcja budująca zapytanie).
Liczysz **miejsca** (ujście plik:linia), nie wiersze SARIF: jedno miejsce może mieć kilka reguł (pomiar: `pomiar-trafien.py`).

## Scalanie z innymi narzędziami

SARIF kilku narzędzi łączysz w jedną listę: `jq -s '{version:"2.1.0", runs: map(.runs[]) }' a.sarif b.sarif`.
Pomiar na próbce z adnotacjami: `scripts/pomiar-trafien.py KORPUS a.sarif semgrep.json` (TP, FP, FN, precyzja, czułość).
Plik SARIF istnieje także przy zerze wyników: w kontroli licz `results`, nie sprawdzaj samego pliku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/czytanie-sarif.md`
