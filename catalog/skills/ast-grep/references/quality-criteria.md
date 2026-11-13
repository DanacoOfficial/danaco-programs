---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/quality-criteria.md
temat: "Po czym poznać dobrą zmianę masową i dobrą regułę: progi liczbowe, lista kontrolna przed oddaniem, kody wyjścia"
---

# Kryteria jakości: zmiana masowa i reguła

Kiedy czytać ten plik: przed oddaniem zmiany wykonanej ast-grep i przed dodaniem reguły do zestawu
projektu.

## Zmiana masowa: progi

| Miara | Próg | Skąd |
|---|---|---|
| trafienia reguły po zmianie | 0 (ponowny skan niczego nie znajduje) | idempotencja; skrypt pętli do zera |
| przebiegi zapisu | najwyżej 5, zwykle 1 do 3 | zagnieżdżenia; więcej oznacza regułę, która sama się dopasowuje |
| trafienia na jeden krok | do 200 (`MAKS`) | większą zmianę dziel po katalogach i po rodzaju |
| kompilacja lub sprawdzenie typów | czysto albo ta sama lista błędów co przed zmianą | `go build`, `tsc --noEmit`, `cargo check`, `python -m compileall` |
| testy | ten sam wynik co przed zmianą (liczby, nie „zielone”) | porównanie list nazw testów nieudanych przed i po |
| miejsca zostawione do ręki | każde z powodem w raporcie | kompilator i `rg` jako druga kontrola |
| pliki spoza zamiaru | 0 | `git diff --stat` przeglądnięty |
| format | formater projektu uruchomiony na zmienionych plikach | ast-grep nie formatuje |

Rozliczenie w raporcie: `trafienia przed → zmiany → trafienia po (0)`, wynik kontroli, lista
wyjątków. Zdanie „zmieniłem wszystkie” bez liczby nie jest raportem.

## Reguła: progi

| Cecha | Dobra | Słaba |
|---|---|---|
| test | co najmniej 2 przypadki `valid` (w tym komentarz lub napis) i 1 `invalid`; więcej `valid` niż `invalid` | tylko przypadki `invalid` |
| komunikat | co jest źle, skutek, co zrobić; 30 do 200 znaków | „Nie używaj X” |
| waga | `error` tylko dla poprawności i bezpieczeństwa | `error` dla stylu blokuje CI bez uzasadnienia |
| `fix` | tylko gdy zamiana jest zawsze poprawna i idempotentna | `fix` wymagający decyzji autora kodu |
| relacje | `stopBy: end` albo jawna granica | brak `stopBy`, reguła milcząca |
| zakres | `ignores` dla plików testowych przy regułach stylu | styl i bezpieczeństwo w jednym zakresie |
| fałszywe trafienia | przegląd 10 losowych z prawdziwego kodu; 0 do 1 fałszywego | „reguła jest zbyt szeroka, ale zostawmy” |
| nazwa | `jezyk-co-wykrywa`, rzeczowa (`go-defer-w-petli`) | skrót lub numer |

## Lista kontrolna przed oddaniem

- [ ] Mapa przed zmianą: liczba trafień składniowych i tekstowych (`raport-wzorca.sh -t`).
- [ ] Wzorzec sprawdzony na drzewie (`--debug-query`); w Go jednoargumentowe wywołania z kontekstem.
- [ ] Reguła z testem; `scripts/kontrola-zestawu.py` zwraca 0.
- [ ] `fix` ograniczony `constraints` i idempotentny.
- [ ] Zapis w pętli do zera trafień; formater i narzędzie importów uruchomione.
- [ ] Kompilator, typy i testy porównane z wynikiem sprzed zmiany; miejsca do ręki wypisane.
- [ ] Zakres: bez `vendor/`, kodu generowanego i zależności; w Ruście sprawdzone makra przez `rg`.
- [ ] `--inspect summary` potwierdza, że skan objął właściwe rozszerzenia (Tsx osobno).
- [ ] Commit z poleceniem ast-grep w opisie; w skryptach `ast-grep`, nie `sg`; bez `-i`.
- [ ] Próby i klony w `$TMPDIR`, po pracy usunięte.

## Kody wyjścia

`run`: 0 są trafienia, 1 brak. `scan`: 0 bez diagnostyki `error` (także gdy są ostrzeżenia), 1 jest
diagnostyka `error`. `test`: 4 nieudany test. 3 błąd użycia (np. `--stdin` bez `--lang`, brak
`sgconfig.yml`). Skrypty paczki: `refaktor-bezpieczny.sh` 2 brudne drzewo lub brak gita, 3 za dużo
trafień, 4 kontrola nieudana (pliki cofnięte); `kontrola-zestawu.py` 1 błędy zestawu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/quality-criteria.md`
