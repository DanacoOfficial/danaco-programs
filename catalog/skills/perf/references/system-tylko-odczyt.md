---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/system-tylko-odczyt.md
temat: "Granice profilowania na serwerze: sudo tylko do perf, brak profilowania usług produkcyjnych, krótki odczyt całego systemu"
---

# Granice na serwerze danaco-nexus

## Kiedy czytać ten plik

Zawsze przed pierwszym `sudo perf`. Zasady ruchu na wspólnym serwerze produkcyjnym.

## Zasady

1. **`sudo` tylko dla `perf`.** Profilowanie wymaga roota (`perf_event_paranoid=4`), ale `sudo` nie służy
   do niczego innego: nie do `rm`, `chmod`, instalacji ani edycji konfiguracji.
2. **Własny program próbny w `$TMPDIR`.** Zbuduj go z `scripts/zbuduj-obciazenia.sh` lub własny.
   Nie profiluj usług produkcyjnych (Valkey, PostgreSQL, serwisy Nexusa, Caddy): `perf record` na nich
   spowalnia ruch klientów.
3. **Odczyt całego systemu: do 10 s.** `sudo perf stat -a -e task-clock,context-switches -- sleep 5`
   albo `sudo timeout 10 perf top` w terminalu. Próba: 99 236 ms `task-clock` w 3,97 s,
   czyli około 25 rdzeni zajętych z 32, 102 325 przełączeń.
4. **Mało zasobów.** Próby z `nice -n 10`, najwyżej 8 wątków, krótkie (kilka sekund). Serwer ma w
   godzinach pracy obciążenie 100+; mierz i opisuj to w raporcie.
5. **Dane i sekrety.** `perf.data` zawiera nazwy funkcji i ścieżki, a stosy mogą zawierać fragmenty
   pamięci; trzymaj w `$TMPDIR` i usuwaj po pracy. Nie wklejaj do raportu ścieżek spoza projektu.
6. **Pliki.** `perf.data` i `.folded` w `$TMPDIR` (nie w `~`, nie w katalogu projektu), usuwane na koniec.
   Plik mapy interpretera `/tmp/perf-PID.map` leży w pamięci (tmpfs), jest mały i sprząta go system.
7. **Czyj proces.** Zatrzymuj procesy wyłącznie po własnym PID zapisanym przy starcie, nigdy `pkill`.

## Co robić, gdy zlecenie dotyczy usługi produkcyjnej

Zmierz jej koszt z zewnątrz w trybie odczytu (`top`, `sar`, `perf stat -a` do 10 s), a
przyczynę odtwórz na kopii programu lub próbie w `$TMPDIR` z tym samym kodem i danymi. Jeżeli to
niemożliwe, opisz w raporcie, że profil produkcyjny wymaga decyzji właściciela, i podaj polecenie do
jego wykonania w oknie serwisowym (`sudo perf record -g -p PID -- sleep 30`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/system-tylko-odczyt.md`
