---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi albo robi źle przy profilowaniu wydajności: złe i dobre wzory"
---

# Błędy typowe agenta przy profilowaniu

## Kiedy czytać ten plik

Zanim napiszesz pierwsze polecenie profilowania i zanim wyślesz raport. Każdy wiersz to błąd, który
model popełnia powtarzalnie, z naprawą potwierdzoną próbą.

## Błędy

| # | Zły wzór | Dlaczego zły | Dobry wzór |
|---|---|---|---|
| 1 | czyta kod, wybiera „podejrzaną” pętlę i przepisuje | trafia w pozór (GC, wbudowany `includes`, memmove w libc) | pomiar, profil, dopiero poprawka |
| 2 | `perf record` bez `perf stat` | profil CPU programu, który czeka, nic nie mówi | najpierw `pomiar.py`: wykorzystanie, IPC, chybienia |
| 3 | jedno uruchomienie „przed” i jedno „po” | błąd czasu zegarowego 10–28% na tym serwerze | `-r 5`, istotność, liczniki obok zegara |
| 4 | zysk mierzony tylko czasem zegarowym | serwer ma obciążenie 100+; zegar zawyżony | czas procesora, cykle, instrukcje; przy czekaniu zegar z opisem obciążenia |
| 5 | raport z adresami `0x0000…` uznany za wynik | brak symboli lub urwany stos | sortuj `dso,sym`, nagraj `-d`, buduj z `-g` |
| 6 | funkcja-liść w libc, wniosek „memmove jest wolny” | winna jest pętla wołająca (`Vec::remove`) | `-d`, zejście do wołającego |
| 7 | profil Pythona bez `-X perf` | widać tylko `_PyEval_EvalFrameDefault` | `-X perf` + `sudo perf report` + pełna ścieżka interpretera |
| 8 | `sudo perf record -- python3` | `sudo` uruchamia inny interpreter (3.14, nie 3.13) | `"$(command -v python3)"` |
| 9 | liczby z przecinkiem w CSV, błąd parsera | ustawienia regionalne | `LC_ALL=C` |
| 10 | 8 zdarzeń w jednym `perf stat` | multipleksowanie: liczono 74% czasu | najwyżej 4 zdarzenia sprzętowe, grupa `{cycles,instructions}` |
| 11 | profiluje szybki program przy 999 Hz | 50 próbek to szum | `-F 4999` lub dłuższe obciążenie; minimum 300 próbek |
| 12 | „IPC spadło, więc gorzej” | po usunięciu ciasnej pętli IPC naturalnie spada (3,74 → 1,63 przy 53x szybciej) | oceniaj cykle i instrukcje |
| 13 | profil CPU wolnego programu bez wykorzystania procesora | `sleep`, sieć i I/O nie są próbkowane | `offcputime-bpfcc` |
| 14 | zysk z usunięcia czekania mierzony `task-clock` | praca procesora ta sama (34 → 30 ms), zysk w zegarze (1112 → 175 ms) | czas zegarowy, powtórzenia, uptime |
| 15 | profiluje usługę produkcyjną `perf record -p` | obciąża i spowalnia serwer wspólny | własny program próbny; na systemie tylko `perf stat -a` do 10 s |
| 16 | `sudo` dla `rm`, `chown` cudzych plików „bo perf.data jest roota” | poza zakresem sudo | `sudo chown "$USER:" plik` tylko dla własnego pliku perf, `rm` zwykłym |
| 17 | `perf.data` w katalogu domowym lub projekcie | rośnie do setek MB (DWARF) | `$TMPDIR`, usunięcie po pracy |
| 18 | zakłada, że `austin` „tylko profiluje” | potrafi zalać dziennik systemd (61 tys. wpisów) | `references/integracje.md`, sekcja austin |
| 19 | zmiana kodu bez sprawdzenia, że wynik jest ten sam | szybszy i błędny | porównaj wyjście programu przed i po |
| 20 | raport „zoptymalizowano 10x” bez metody | nie do sprawdzenia | `assets/szablon-raportu-wydajnosci.md` |

## Wzór: złe i dobre zdanie w raporcie

Złe: „Przyspieszyłem pętlę, program jest teraz szybszy.”

Dobre: „Objaw: 1,45 s procesora na 60 tys. zamówień. Pomiar: IPC 3,7, chybień 0,1/1000 — procesor,
nie pamięć. Profil (4999 Hz, 7197 próbek): `py::unikalne_klienci` 98,5% łącznie,
`PyUnicode_RichCompare` 48,7% własnego — liniowe `in` na liście. Poprawka: `dict.fromkeys`. Po: 27 ms
procesora (53x, istotna wobec błędu 1%), instrukcji 125 razy mniej, wynik ten sam (6000 unikalnych).”

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/bledy-typowe-agenta.md`
