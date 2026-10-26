---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa"
---

# Diagnoza

Kiedy czytać ten plik: gdy plan kończy się błędem, raport jest pusty albo skan nie robi tego, czego oczekujesz.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces wisi, brak wyjścia | `--version` lub `--help` uruchomiły GUI | zakończ po PID; tylko `-cmd`, `-daemon` |
| `directory … is not writable` | ścieżka względna | bezwzględne `reportDir`, `-autorun`, `-quickout` |
| kod 1, raport istnieje | alert o ryzyku od `errorLevel` | `scripts/alerty.py raport --min-ryzyko 3` |
| kod 1, brak raportu | błąd planu: zły parametr, cel niedostępny | koniec `zap.log`, sekcja `Automation plan failures` |
| `Unknown parameter` lub `unrecognised` | literówka w nazwie parametru | porównaj z `zap -cmd -port P -autogenmax plik.yaml` |
| raport JSON ma 0 alertów, a HTML ma | SARIF nadpisał JSON (to samo `reportFile`) | osobne nazwy plików raportów |
| pająk znalazł 1 adres | aplikacja JS albo wymaga logowania | `spiderAjax`, uwierzytelnianie, import API |
| po logowaniu nadal widzi stronę logowania | zła nazwa pól w `loginRequestBody` lub `loggedInRegex` nie występuje | `curl -i` logowania; popraw pola i znaczniki |
| sesja znika w połowie skanu | pająk wszedł na wylogowanie | `excludePaths`, `logoutAvoidance: true`, sprawdzenie sesji |
| `Address already in use` | zajęty `-port` | wolny port (`bind(("127.0.0.1", 0))`), zakończ **własny** poprzedni proces |
| `Couldn't create user preferences directory` | preferencje Javy w zamkniętym `~` | nieszkodliwe |
| pierwszy start trwa minuty | pusty `-dir` pobiera dodatki | używaj nakładki `zap` (katalog konta) |
| `spiderAjax` kończy się natychmiast | brak Firefoksa lub sterownika | ścieżka przeglądarki w `selenium`, albo zamiast tego HAR/proxy |
| skan aktywny nie znajduje znanej luki | reguła wyłączona w polityce lub parametr nie dotarł do drzewa | `ascan/view/scanners/`; sprawdź, czy adres jest w kontekście i w drzewie |
| skan aktywny trwa godzinami | domyślna polityka na dużej aplikacji | polityka z listą reguł, `maxRuleDurationInMins`, `maxScanDurationInMins` |
| alerty pobrane z demona niepełne | pobranie przed `recordsToScan = 0` | czekaj na koniec skanu pasywnego |
| `401` na całym API | brak nagłówka `Authorization` | zadanie `replacer`, zmienna `TOKEN_API` ustawiona w procesie ZAP |
| import OpenAPI bez operacji | opis nieosiągalny lub zły `targetUrl` | `curl` na `apiUrl`; `apiFile` zamiast adresu |
| alert, którego nie ma w przeglądarce | ZAP widzi odpowiedź inną niż przeglądarka (nagłówki dodaje proxy lub ZAP nie wysłał ciasteczka) | powtórz `curl` z `attack` z instancji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/diagnoza.md`
