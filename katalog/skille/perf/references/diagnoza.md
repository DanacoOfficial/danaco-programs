---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa przy samym perf: odmowy, puste i nieczytelne raporty, mylące liczby"
---

# Diagnoza problemów z `perf`

## Kiedy czytać ten plik

Gdy `perf` zwraca błąd, pusty wynik albo raport, którego nie da się czytać.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No supported events found. Access to performance monitoring … is limited` | `perf_event_paranoid=4` | `sudo perf …`; bez sudo działają tylko `perf list`, `perf bench`, `perf --version` |
| `Failure to open any events for recording` (flamegraph) | j.w. | nagranie przez `sudo`, wykres z gotowego pliku bez sudo |
| `File perf.data not owned by current user or root` | właściciel pliku niezgodny z kontem czytającym | root czyta plik roota; po `sudo chown "$USER:" perf.data` czytaj bez sudo |
| raport pusty, mimo że plik jest | błąd ukryty przez `2>/dev/null` | uruchom bez przekierowania; `perf-record.txt` |
| `WARNING: Kernel address maps are restricted` | `kptr_restrict=2` | oczekiwane; ramki `[k]` bez nazw |
| w raporcie wszystko `[unknown]` | binarka przebudowana po nagraniu, bez symboli albo `strip` | nagraj na tej samej binarce, buduj z `-g` |
| `failed to sample program` (flamegraph) | program zakończył się sygnałem | profiluj poprawny przebieg |
| `perf stat` liczby z przecinkiem | ustawienia regionalne | `LC_ALL=C` |
| `<not supported>` | zdarzenie niedostępne w tej wirtualizacji | zdarzenia programowe i `task-clock` |
| liczono 74% czasu | multipleksowanie | najwyżej 4 zdarzenia, grupy `{a,b}` |
| `perf.data` ma setki MB | DWARF lub wysoka częstotliwość | `-g` zamiast DWARF, `-F 999`, krótsze nagranie |
| wykres bez nazw Pythona | generator gubi `py::` | `perf report --children`, `py-spy` |
| `py::` zastąpione `[perf-PID.map]` | mapa 0600 roota | `sudo perf report` przed `chown` |
| `python3` pod `sudo` to inna wersja | `secure_path` | `"$(command -v python3)"` |
| wynik dwóch uruchomień różni się 2x | obciążenie serwera 100+ | `uptime`, `-r 5`, czas procesora |

## Gdy nic nie pomaga

Nagraj najprostszą próbę (`assets/obciazenia/macierz.c` zbudowane `scripts/zbuduj-obciazenia.sh`),
sprawdź, że profil ją czyta, i dopiero wtedy wracaj do właściwego programu: odróżnia to błąd
środowiska od błędu programu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/diagnoza.md`
