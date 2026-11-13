---
skill: lldb
danaco-id: danaco-id-0775
program: lldb
plik: references/gdb-equivalents-and-expressions.md
temat: "Składnia lldb: odpowiedniki poleceń gdb, wyrażenia, pułapki, ramki, zmienne i tryb wsadowy"
---

# Składnia lldb dla użytkownika gdb

## Kiedy czytać ten plik

Czytaj go, gdy znasz zapis polecenia gdb i szukasz odpowiednika w lldb, albo gdy budujesz pułapki
i wyrażenia, a skrócona tabela w `SKILL.md` nie wystarcza.

## Spis treści

1. Struktura poleceń
2. Pułapki
3. Ramki i zmienne
4. Wątki
5. Punkty obserwacji
6. Pliki poleceń
7. Tryb wsadowy

## 1. Struktura poleceń

LLDB buduje polecenia z rzeczownika i czasownika: `breakpoint set`, `breakpoint list`, `process attach`,
`thread backtrace`, `frame select`, `watchpoint set`. Większość ma skróty (`b`, `bt`, `p`, `c`, `n`, `s`).
`help polecenie` opisuje składnię; `apropos słowo` szuka polecenia.

## 2. Pułapki

| Cel | Polecenie |
|---|---|
| funkcja | `breakpoint set -n poziom` (skrót `b poziom`) |
| wiersz | `breakpoint set -f awaria.c -l 11` (skrót `b awaria.c:11`) |
| z warunkiem | `breakpoint set -n poziom -c "n == 1"` |
| jednorazowa | `breakpoint set -n poziom -o true` |
| pominięcie N trafień | `breakpoint modify -i 500 1` |
| lista, usunięcie | `breakpoint list`, `breakpoint delete 1` |
| wyrażenie regularne | `breakpoint set -r '^__asan_report_'` |
| akcja zamiast zatrzymania | `breakpoint command add 1` w pliku poleceń, z `continue` |

## 3. Ramki i zmienne

- `frame variable` — argumenty i zmienne lokalne bieżącej ramki; `frame variable n p` wybrane.
- `expression p->pole`, `p *wskaznik`; zapisu `tablica[0]@5` z gdb nie ma — pięć elementów odczytasz przez `memory read -c 5 -f d tablica`.
- `frame select N`, `up`, `down` — zmiana ramki; `frame info` — opis bieżącej.
- `image lookup -a ADRES` — nazwa funkcji i wiersz dla adresu; `image list` — załadowane moduły.
- `register read` — rejestry; `disassemble -f` — rozkład bieżącej funkcji.

## 4. Wątki

`thread list`, `thread select N`, `thread backtrace all` (stosy wszystkich wątków), `thread info`.
Wszystkie wątki w oczekiwaniu na blokadę (`__lll_lock_wait`, `pthread_mutex_lock`) to zakleszczenie.

## 5. Punkty obserwacji

`watchpoint set variable licznik` obserwuje zmienną globalną lub lokalną w zasięgu, `watchpoint set
expression -- &pole` adres, a `watchpoint modify -c "licznik < 0"` dodaje warunek. Zatrzymanie następuje
po instrukcji, która zapisała wartość, więc ramka 0 leży tuż za nią. Zmienna lokalna znika razem z
ramką — ustaw punkt po wejściu do funkcji.

## 6. Pliki poleceń

Dłuższe sesje zapisz w pliku i wczytaj opcją `-s plik.lldb` (albo `command source plik.lldb`). Plik to
zwykłe polecenia, po jednym w wierszu; linie `#` są komentarzami. Pozwala to uniknąć wielu `-o`.

## 7. Tryb wsadowy

- `-b` kończy po wykonaniu poleceń; `-o` dodaje polecenie po załadowaniu celu; `-k` dodaje polecenie
  wykonywane po awarii lub błędzie; `-s` wczytuje plik poleceń; `-O` wykonuje przed załadowaniem celu.
- Po zatrzymaniu przez sygnał pozostałe `-o` są pomijane; przenieś je do `-k`.
- Argumenty programu stoją po `--`: `lldb -b -o run -- ./prog arg1 arg2`.
- `settings set target.run-args …` ustawia argumenty w pliku poleceń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lldb` · danaco-id-0775 · plik `references/gdb-equivalents-and-expressions.md`
