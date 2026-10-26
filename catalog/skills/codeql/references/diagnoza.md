---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa przy budowie bazy, analizie i odczycie wyniku CodeQL"
---

# Diagnoza

Kiedy czytać ten plik: gdy `codeql` kończy się błędem, wynik jest pusty albo inny niż oczekiwany.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 2, `A fatal error occurred` | błąd budowy lub analizy | koniec dziennika (`tail -15 BAZA.log`); kontrola-codeql.sh wypisuje go sama |
| `Could not create cache dir …/.codeql` | wywołanie z pominięciem nakładki | `codeql` z `bin/` albo `--common-caches KATALOG` |
| `error obtaining VCS status` | Go w repozytorium git | `-buildvcs=false` |
| wynik pusty, baza zbudowana | brak źródeł zdalnych w modelu, własny framework, zero plików | `--threat-model=all`, model frameworka, `print-baseline` |
| po zmianie opcji ten sam wynik | zapamiętany wynik | `--rerun` |
| `--model-packs` nie daje efektu | nazwa pakietu lub rodzaj ujścia błędny | `--additional-packs` ze ścieżką, `resolve packs`, pomiar zero → jeden |
| `qlpack.yml` nie znaleziony przy teście | brak `codeql-workspace.yml` | plik z `provide` w korzeniu pakietów |
| test własnego zapytania „FAILED(RESULT)” | `Test.expected` pusty albo inny niż wynik | przeczytaj `Test.actual`, zaakceptuj tylko zamierzony wynik |
| `database analyze` mówi o niejednoznaczności pakietów | wspólne biblioteki w wielu pakietach | `codeql resolve packs`, odwołaj się do pakietu języka |
| baza rośnie do setek MB | `BAZA/log/` dopisuje ok. 90 MB na przebieg (Java) | świeża baza w nowym katalogu; log przed archiwizacją usuń |
| zapytania o serwlet milczą | brak typów `javax.servlet` w bazie | `--build-mode=none` z zależnościami albo dołącz źródła typów |
| analiza trwa wielokrotnie dłużej niż w pomiarze | obciążenie serwera | porównuj w tym samym obciążeniu, `uptime` |
| SARIF jest, ale pusty | zero wyników albo zero plików | liczba `results` i dziennik budowy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/diagnoza.md`
