---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/common-agent-mistakes.md
temat: "Czego model zwykle nie robi albo robi źle przy diagnozie ze stanu serwerów: wzory złe i dobre z prawdziwego odczytu"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Zanim napiszesz pierwsze polecenie diagnozy i gdy wynik wygląda zbyt prosto.

## 1. Wypisanie całego JSON

Złe: `curl -s http://127.0.0.1:9180/api/stan`. 888 KB w kontekście, setki tysięcy znaków procesów i pakietów.
Dobre: do pliku, potem `podsumuj-stan.py` albo `jq` na jedną sekcję (`jq -c '.serwery["danaco-nexus"].procesor.psi'`).

## 2. Poziom alarmu jako ocena

Złe: „5 krytycznych alarmów, serwer w awarii”. Z pięciu: dwa o procesorze (jedno zjawisko), trzy o zajętości katalogów
i dysku z kontroli sprzed 40 minut.
Dobre: grupuj alarmy według zjawiska, a dla każdego podaj pole źródłowe i wiek (`false-alarms.md`).

## 3. Load average bez liczby wątków

Złe: „obciążenie 211, serwer martwy”. Na 32 wątkach to 6,6 na wątek; na serwerze z 256 wątkami byłoby 0,8.
Dobre: obciążenie na wątek i PSI procesora; jeśli obciążenie wysokie, a PSI niskie, szukaj zadań czekających na dysk.

## 4. `uzycie_proc` 99% jako przeciążenie

Złe: „procesor wykorzystany w 99%, więc przeciążony”. Użycie mówi, ile pracy; przeciążenie mówi, ile czeka.
Dobre: `psi.cpu_some10` ponad 25% i obciążenie na wątek ponad 1. Praca 99% przy PSI 5% to pełne, zdrowe wykorzystanie.

## 5. `krytyczny: true` procesu jako poziom awarii

Złe: „proces `sd-cpp` jest krytyczny, ma zły stan”. To pole mówi, że proces należy do usługi chronionej
(`blokada_rodzaj: usluga-chroniona`), a nie że jest w złym stanie.
Dobre: czytaj `blokada`, `ryzyko`, `rola` razem; chroniony proces opisz w zaleceniu, nie rekomenduj jego zabicia.

## 6. Alarm zadania „blad” jako awaria

Złe: „timer padł, zrestartować usługę”. `wynik_systemd: "exec-condition"` znaczy: warunek nie spełniony, pominięto.
Dobre: najpierw `wynik_systemd`, potem dziennik (`false-alarms.md`).

## 7. Ekstrapolacja z dwóch punktów

Złe: „dysk traci 0,7 GB/min, pełny za 2 godziny”. Z trzeciego pomiaru wolne miejsce wzrosło.
Dobre: trzy odczyty w odstępie minut, oddzielenie wzrostu zapisów od sprzątania; podaj przedział, nie jedną liczbę.

## 8. Liczba skumulowana jako stan bieżący

Złe: „62 procesy zamknięte z braku pamięci, serwer się dusi teraz”. To suma od rozruchu (08.10).
Dobre: czas ostatniego zdarzenia z dziennika jądra i `constraint=` (cgroup czy cały serwer).

## 9. Czytanie sprzed 40 minut jako stanu teraz

Złe: „wolne 128,9 GB” z alarmu kontroli, gdy `dyski[]` mówi 100 GB.
Dobre: bieżące liczby z pola `dyski[]` i `df`; alarm `kontrola:` jako dowód „kto zajmuje”, z datą `zmierzono`.

## 10. Kod zakończenia 1 jako awaria programu

Złe: „`danaco-write-check` padł”. Program kończy się 1, gdy znajdzie naruszenia; dziennik mówi „naruszenia: 2422”.
Dobre: przeczytać komunikat przed kodem.

## 11. Zatrzymanie procesu po nazwie

Złe: `pkill sd-cpp`, `killall python3`. Trafia w procesy cudzych sesji i usług produkcyjnych.
Dobre: diagnoza kończy się zaleceniem z PID, startem (`start`) i grupą; zatrzymanie to polecenie właściciela, po PID.

## 12. Usuwanie plików z diagnozy

Złe: wykonać radę `czysc` z alarmu albo skasować katalog prób, bo „zwolni dysk”. Diagnoza jest odczytem; `rm`
przenosi do kosza i miejsce wraca dopiero po opróżnieniu o 21:45 UTC.
Dobre: opisz, co zajmuje (`du`), ile i czyje, a decyzję zostaw właścicielowi.

## 13. Pusty plik po `danaco-diagnostic stan`

Złe: `danaco-diagnostic stan > stan.json` jako `danaco-official` i dalej `jq` na pustym pliku („parse error”).
Dobre: `test -s`, albo API (dostępne dla każdego konta). Powód: brak dostępu do pliku ustawień usługi.

## 14. Jeden serwer za całą flotę

Złe: „wszystkie serwery przeciążone”, bo nexus ma alarm. danaco-kvm-gra2 (odczyt przez SSH) miał PSI 0,08 i obciążenie 0,01 na wątek.
Dobre: zestawienie wskaźników z `server-comparison.md` (API dla danaco-nexus, SSH dla danaco-kvm-gra2).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/common-agent-mistakes.md`
