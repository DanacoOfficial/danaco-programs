---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/bledy-typowe-agenta.md
temat: "Czego model zwykle nie robi albo robi źle przy dzienniku systemd: wzory złe i dobre, sprawdzone na danaco-nexus"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Zanim napiszesz pierwsze polecenie diagnozy i gdy wynik wygląda zbyt prosto.

## 1. Czytanie końca zamiast okna wokół początku

Złe: `sudo journalctl -u usluga -n 100`. Pokazuje ostatnie wiersze: powtórzone próby i skutki.

Dobre: ustal czas pierwszego objawu, weź okno od 10 minut przed nim, bez filtra usługi, `-p warning`:

```bash
sudo journalctl -q --no-pager --since "2026-10-10 21:03" --until "2026-10-10 21:20" -p warning -o short-iso
```

## 2. Pierwszy z rankingu jako sprawca

Złe: „najwięcej błędów ma `austin`, więc to on psuje serwer". W rozruchu od 08.10 to 61 514 z 67 774
wpisów `err`, wszystkie w ciągu 15 minut (10.10, 03:08 do 03:23), a źródłem była pętla błędu odczytu pamięci procesu (`Permission error: Remote memory read access denied`, ślad `py_proc.c` narzędzia do podglądu procesów Pythona). Żadna usługa nie padła.

Dobre: policz w czasie (`statystyka-bledow.sh`), zamień liczby w komunikatach na `N` i zgrupuj
(`references/json-i-analiza.md`), sprawdź skutki w innych jednostkach. Szum opisz jednym zdaniem i odłóż.

## 3. Pierwszy wiersz rozruchu jako przyczyna

Złe: „pierwszy błąd po restarcie to `[Firmware Bug]: Failed to parse event in TPM Final Events Log`, więc to ten".
Taki wiersz pojawia się w każdym rozruchu i nie ma związku z awarią usługi.

Dobre: porównaj z poprzednim rozruchem (`-b -1`); jeśli wiersz jest tam też, to tło, nie przyczyna.

## 4. Filtr priorytetu, który gubi dowód

Złe: `-p err` przy szukaniu OOM. Ślady stosu i wiersze `invoked oom-killer` mają priorytet 4 (`warning`).

Dobre: `-p warning` albo `-k -g 'invoked oom-killer|Out of memory: Killed|oom-kill:constraint'`
(`scripts/oom-jadro.sh`).

## 5. Proces, który „invoked oom-killer", jako sprawca

Złe: „`runc invoked oom-killer`, więc runc zjadł pamięć". Wiersz mówi tylko, kto prosił o stronę, gdy pamięci zabrakło.

Dobre: czytaj trzy wiersze razem: `invoked oom-killer` (kto wywołał), `oom-kill:constraint=` (czy limit grupy
`CONSTRAINT_MEMCG`, czy brak pamięci w całym serwerze `CONSTRAINT_NONE`, z `task=` i `cpuset=`) oraz
`Out of memory: Killed process ... (nazwa) ... anon-rss:` (ofiara i jej zużycie). Przykład z 10.10.2026
21:13:07 w `references/przyklady-rozpracowane.md`.

## 6. `-u` zamiast `_SYSTEMD_UNIT`

`-u X` zwraca wpisy procesów jednostki i wiersze `systemd` o jednostce (`UNIT=X`).
`_SYSTEMD_UNIT=X` zwraca tylko to, co proces sam napisał. Do pytania „co usługa mówiła" użyj drugiego, do
„co się z nią działo" pierwszego. Wzorzec w `-u` z `*` bez dopasowania kończy się
`Failed to add filter for units` i kodem 1 (komunikat po polsku: `Brak danych`), a `-u` z nazwą bez dopasowania
daje pusty wynik i kod 0.

## 7. Polskie litery w `-g`

Złe: `-g 'POŁĄCZENIE'` (0 trafień mimo wpisów „Połączenie"). Dopasowanie bez rozróżniania wielkości działa
tylko dla ASCII, a wzorzec z wielką literą jest czuły na wielkość.

Dobre: `-g 'po(ł|Ł)(ą|Ą)czenie'`. Szczegóły: `references/grep-i-polskie-znaki.md`.

## 8. Daty słowami po polsku

`--since wczoraj` kończy się `Failed to parse timestamp: wczoraj`. Dobre: `yesterday`, `today`, `-1h`,
`"2026-10-10 21:00"`. `--since` późniejsze niż `--until` kończy się `--since= must be before --until=` i kodem 1.

## 9. Domyślny format w raporcie

Format z nazwą miesiąca zależy od `LANG` (`paź 10`). Do raportu `-o short-iso` albo `--utc -o short-iso-precise`,
do analizy `-o json`. Znacznik czasu w JSON to mikrosekundy od 1970 w polu `__REALTIME_TIMESTAMP` jako tekst.

## 10. Wklejone sekrety

Dziennik zawiera wiersze poleceń (`sudo ... COMMAND=...`), adresy URL z hasłem, nagłówki `Authorization`,
zmienne środowiska zrzucane przez narzędzia. Wszystko, co trafia do raportu, przechodzi przez
`scripts/maskuj-sekrety.sh`. Maska jest siatką bezpieczeństwa, nie wyrocznią: po niej przeczytaj wynik.

## 11. Restart i zatrzymanie usługi „żeby zobaczyć"

Diagnoza z dziennika nie wymaga zmiany usługi. Awarię odtwarzasz na własnej jednostce
(`scripts/jednostka-probna.sh`), nie na produkcyjnej. Czyszczenie dziennika (`--vacuum-*`) to decyzja
właściciela.

## 12. `-f` bez limitu czasu

`journalctl -f` nie kończy się sam i zawiesza wywołanie. Zawsze `timeout 60 journalctl -f -n 0 ...`;
kod 124 oznacza upłynięcie limitu, nie błąd.

## 13. Wniosek z braku wpisów

Pusty wynik ma cztery przyczyny: brak uprawnień, zły filtr, wpisy wyparte przez rotację, zdarzenie nigdy nie
trafiło do dziennika (aplikacja pisze do pliku). Sprawdź po kolei: `sudo`, `-F _SYSTEMD_UNIT | grep nazwa`,
pierwszy wiersz `--list-boots` i `--disk-usage`, plik logu aplikacji.

## 14. Brak potwierdzenia naprawy

Złe: „zmieniłem limit, powinno działać". Dobre: to samo zapytanie przed i po, w oknie ciągłym; liczba
wpisów sprawcy 0 przez co najmniej 3 cykle pracy usługi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/bledy-typowe-agenta.md`
