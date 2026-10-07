---
skill: kill
danaco-id: danaco-id-0290
program: kill
plik: references/sygnaly-i-kody-wyjscia.md
temat: "Sygnały wysyłane poleceniem kill, kody wyjścia zabitych procesów, różnice między wbudowanym kill a /usr/bin/kill"
---

# Sygnały i kody wyjścia

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz sygnał, interpretujesz kod wyjścia procesu zakończonego sygnałem (na przykład 143), gdy
`kill -l` wypisuje coś innego niż oczekujesz albo gdy skrypt zachowuje się inaczej w powłoce i w `/usr/bin/kill`.
Procedurę zatrzymywania procesu opisuje `references/zatrzymywanie-na-wspolnym-serwerze.md`.

## Sygnały używane w praktyce

| Sygnał | Numer | Zastosowanie | Uwagi |
|---|---|---|---|
| `TERM` | 15 | uprzejme zakończenie; domyślny sygnał `kill` | proces może posprzątać (blokady, gniazda, bufory) |
| `HUP` | 1 | przeładowanie konfiguracji usługi, która to obsługuje | proces bez obsługi sygnału kończy się |
| `INT` | 2 | odpowiednik Ctrl+C | przerywa pracę procesu na pierwszym planie |
| `KILL` | 9 | natychmiastowe zakończenie | proces nie może go przechwycić ani posprzątać |
| `0` | 0 | sprawdzenie, czy proces istnieje i czy wolno do niego wysyłać sygnały | niczego nie wysyła |

Numery wynikają z `kill -l`: pomiar `/usr/bin/kill -l TERM` zwraca `15`. W skryptach podawaj sygnał nazwą
(`-TERM`), bo nazwy są czytelniejsze i niezależne od architektury.

## Kody wyjścia procesu zabitego sygnałem

Powłoka zgłasza zakończenie sygnałem jako kod 128 plus numer sygnału. Odczytuje się go poleceniem `wait`:

| Sygnał | Kod z `wait` | Pomiar |
|---|---|---|
| `TERM` (15) | 143 | `sleep 100 & kill -TERM $!; wait $!` zwrócił 143 dla kont admin i agent |
| `KILL` (9) | 137 | 128 plus 9 |
| `HUP` (1) | 129 | 128 plus 1 |
| `INT` (2) | 130 | 128 plus 2 |

Kod 143 oznacza więc, że proces został zakończony przez `TERM`, a nie że sam zakończył się błędem. Skrypt, który
oczekuje kodu 0 od zatrzymanego w tle procesu, powinien akceptować 143 jako poprawne zatrzymanie.

## Kod wyjścia polecenia timeout

`timeout 3 sleep 10; echo $?` zwraca `124`, co odróżnia przekroczenie czasu od błędu programu. Opcja `-k` dodaje
drugi etap: `timeout -k 5 300 program` wysyła po 300 s sygnał TERM, a po kolejnych 5 s KILL. Opcja `-k` jest
konieczna dla programów ignorujących TERM (na przykład `soffice`).

## Wbudowane kill a /usr/bin/kill

W powłoce bash `kill` jest poleceniem wbudowanym. Plik `/usr/bin/kill` z pakietu procps-ng (wersja 4.0.4) działa
podobnie, ale inaczej wypisuje listę sygnałów (`-l`). Skutki:

1. W skryptach nie polegaj na formacie wyjścia `kill -l`; podawaj sygnał nazwą.
2. Wbudowane `kill` działa także przy wyczerpanej tablicy procesów i nie uruchamia nowego procesu.
3. `/usr/bin/kill` wywołuj wprost, gdy skrypt ma działać tak samo w powłokach, które nie mają polecenia wbudowanego.

## Sprawdzanie istnienia procesu

`kill -0 PID` zwraca kod 0, gdy proces istnieje i wolno do niego wysyłać sygnały. Dla nieistniejącego procesu
komunikat brzmi `No such process`. Dla cudzego procesu zwykłe konto dostaje odmowę (`Operation not permitted`).
Zombie (stan `Z`) nadal przechodzi test `kill -0`, dopóki rodzic go nie zbierze; dlatego `scripts/zatrzymaj-proces.sh`
sprawdza stan procesu poleceniem `ps -o stat=`.

## Kto może wysyłać sygnały

Zwykłe konto wysyła sygnały tylko do własnych procesów. Konto `admin` ma pełne `sudo`, ale zgodnie z zasadami
serwera sygnały do własnych procesów wysyła się bez `sudo`, a do cudzych tylko na wyraźne polecenie właściciela.
Procesy usług produkcyjnych zatrzymuje wyłącznie Operator, nie wykonawca zlecenia.

## Zachowanie po KILL

`kill -9` nie daje procesowi szansy na zapisanie danych. Baza danych po KILL wykonuje odtwarzanie przy starcie, pliki
blokad i gniazda zostają na dysku, a pliki tymczasowe nie są sprzątane. Dlatego najpierw TERM i chwila oczekiwania, a
KILL dopiero wtedy, gdy proces nie reaguje.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kill` · danaco-id-0290 · plik `references/sygnaly-i-kody-wyjscia.md`
