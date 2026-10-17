---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi albo robi źle przy CodeQL, z przykładami złe-dobre"
---

# Błędy typowe agenta

Kiedy czytać ten plik: przed uruchomieniem analizy i przed napisaniem wniosków z wyniku.

| # | Błąd | Skutek | Dobrze |
|---|---|---|---|
| 1 | Skan skryptu CLI bez `--threat-model=all` | zero wyników, „brak podatności” | dobierz model do aplikacji (`references/zestawy-i-modele.md`) |
| 2 | Zmiana opcji na tej samej bazie bez `--rerun` | ten sam wynik z pamięci | `--rerun` |
| 3 | Pusta baza uznana za czysty audyt | fałszywe bezpieczeństwo | sprawdź dziennik i `print-baseline` |
| 4 | `go build` bez `-buildvcs=false` w projekcie w repozytorium git | budowa bazy kończy się błędem | `--command='go build -buildvcs=false -o /dev/null ./...'` |
| 5 | Java/C# bez kompilacji | baza pusta albo uboga | `--build-mode=none` (Java, C#) albo `--command` |
| 6 | Alert uznany za fałszywy bez sprawdzenia (`str(request.get_json())` w Flasku) | prawdziwy XSS pominięty | odtwórz atak albo wskaż linię zamykającą ścieżkę |
| 7 | Alert uznany za prawdziwy bez czytania kroków | poprawka w złym miejscu | `sarif-miejsca.py --kroki`, trzy pytania z `references/czytanie-sarif.md` |
| 8 | Wyłączenie zapytania, żeby alert zniknął | luka | wyłączaj tylko szum zmierzony na próbce |
| 9 | Własny framework bez modelu: „CodeQL nic nie znalazł” | ślepy punkt | model źródeł i ujść, pomiar zero → jeden |
| 10 | Poprawka kosmetyczna (`shell=False` przy sklejanym poleceniu, `replace("../", "")`) | alert znika, luka zostaje | poprawka z tabeli w `references/poprawka-i-reanaliza.md` |
| 11 | Ponowna analiza na starej bazie | stary wynik | nowa baza w nowym katalogu |
| 12 | Liczenie wierszy SARIF | zawyżony wynik | liczba miejsc (ujście plik:linia) |
| 13 | Baza w `~` albo w repozytorium | odmowa zapisu, śmieci w projekcie | `$TMPDIR` albo katalog poza kodem |
| 14 | Baza większego projektu na 32 wątkach pod `nice` bez zapowiedzi | zajęcie serwera | `--threads=4`; powyżej 4 przez `ciezka-proba.sh` w tle |
| 15 | Zabicie analizy `pkill codeql` | trafia w cudze procesy | zapisany PID i `kill PID` |
| 16 | Wniosek „bezpieczne” z pustego wyniku | zbyt mocny | „zapytania zestawu nie znalazły przepływu”; wymień ślepe punkty |
| 17 | Powtarzanie zadania semgrepa w CodeQL | strata czasu | tryb PR i wzorce: `semgrep` |
| 18 | `security-and-quality` jako kontrola | szum blokuje zespół | `code-scanning` albo `security-extended` z filtrem |

## Przykład: złe → dobre

Zlecenie: „sprawdź skrypt `import_klientow.py`, który czyta ścieżkę z argumentu i uruchamia `os.system`”.

Złe: `codeql database analyze baza codeql/python-queries` → 0 wyników → „skrypt jest bezpieczny”.

Dobre: `codeql database analyze baza codeql/python-queries:Security/CWE-078/CommandInjection.ql --threat-model=all --rerun`
→ alert ze źródłem `sys.argv[1]`; zapis w raporcie, że domyślny model nie obejmuje argumentów, i dlaczego wynik się różni.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/bledy-typowe-agenta.md`
