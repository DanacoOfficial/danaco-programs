---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/codeql-czy-semgrep.md
temat: "Wybór między CodeQL a semgrepem: pomiar czasu i trafień na tym samym projekcie"
---

# CodeQL czy semgrep: pomiar na tym samym projekcie

Kiedy czytać ten plik: gdy nie wiesz, którym narzędziem zacząć audyt, albo gdy trzeba uzasadnić wybór w raporcie.

## Pomiar (11.10.2026, `scripts/porownanie-semgrep.sh assets/probka wyniki`)

Projekt próbny `assets/probka`: sklep w Pythonie (Flask), JavaScript (Express), Go (net/http), Java (serwlet), 19 miejsc
z adnotacjami: 15 podatności (`[V:]`: SQL injection, path traversal, XSS, deserializacja) i bezpieczne sobowtóry (`[S:]`).
Czas na obciążonym serwerze (średnia obciążenia ok. 30), 4 wątki, `nice`.

| | CodeQL `security-extended` | semgrep (zestawy dobrane przez `kontrola-sast.sh`, bez strojenia) |
|---|---|---|
| czas: budowa baz 4 języków | 4–14 s na język, razem ok. 20 s | brak budowy |
| czas: analiza | 10–25 s na język, razem ok. 70 s | 21 s w jednym przebiegu, 199 s w drugim (obciążenie) |
| rozmiar baz | 5, 12, 6, 6 MB zaraz po budowie | brak |
| prawdziwe (TP) | 15 z 15 | 12 z 15 |
| fałszywe miejsca (FP) | 4 (cztery razy `missing-rate-limiting`, szum jakościowy) | 13 |
| pominięte (FN) | 0 | 3 (path traversal w Pythonie i Javie, deserializacja w Javie) |
| precyzja / czułość | 0,79 / 1,00 | 0,48 / 0,80 |

Po wyłączeniu jednego zapytania jakościowego (`zestaw-bez-szumu.qls`) CodeQL ma precyzję 1,00. Semgrep po strojeniu
(wyłączenie reguł audytowych po pomiarze, reguły własne) osiąga na innej próbce 1,00 / 1,00 — szczegóły w paczce `semgrep`;
tu liczy się surowy punkt startu: **CodeQL jest dokładniejszy bez strojenia, semgrep szybszy do pierwszego wyniku**.

Czas semgrepa zależy od obciążenia serwera mocniej niż czas CodeQL. Powtórz pomiar, zanim wpiszesz liczbę do raportu.

## Co pokazało porównanie

- **Sanitizer.** `str(escape(imie))` w Pythonie i `html.EscapeString` w Go: CodeQL wie, że wartość jest już kodowana, i milczy.
  Semgrep wzorcem „sklejanie napisu HTML” oznaczył bezpieczny sobowtór w Pythonie (`raw-html-format`), w Go `use-tls`
  i trzy reguły audytowe `no-*-responsewriter`. To różnica między wzorcem a przepływem.
- **Ścieżki.** `send_file(os.path.join(KATALOG, nazwa))` i `new File(KATALOG, nazwa)` CodeQL zgłosił, semgrep w Pythonie i Javie nie.
- **Biblioteki stron trzecich.** `node-serialize` CodeQL zgłasza jako `js/code-injection` (nazwa klasy inna niż „deserializacja”,
  ujście to wykonanie kodu); semgrep jako `express-third-party-object-deserialization`.
- **Szum.** CodeQL w `security-extended` dokłada zapytania jakościowe (`js/missing-rate-limiting`), które nie są podatnościami w próbce.

## Reguła wyboru

| Sytuacja | Narzędzie |
|---|---|
| tryb PR, czas odpowiedzi poniżej minuty, reguła pisana w YAML w kwadrans | `semgrep` (`--baseline-commit`) |
| audyt przed wydaniem, dane przechodzą przez wiele funkcji i plików | `codeql` |
| język poza zasięgiem semgrepa OSS w trybie taint (Java, C#, Go między funkcjami) | `codeql` |
| powtarzalny błąd firmy: „nigdy `os.system` z tym argumentem” | `semgrep` (reguła), `codeql` gdy potrzeba przepływu |
| skrypt wiersza poleceń (`sys.argv`, zmienne środowiskowe) | `codeql --threat-model=all` albo reguła `semgrep` |
| oba | CodeQL w nocy i przed wydaniem, semgrep na każdym PR; wyniki scal w SARIF (`jq -s`) i licz miejsca, nie alerty |

Odsyłacze: wzorce, reguły własne, tryb diff — paczka `semgrep`; zależności — `trivy`, `osv-scanner`; działająca aplikacja — `zap`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/codeql-czy-semgrep.md`
