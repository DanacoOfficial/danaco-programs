---
skill: bpftrace
danaco-id: danaco-id-0252
program: bpftrace
plik: references/skladnia-i-opcje.md
temat: "Składnia bpftrace: opcje wiersza poleceń, mapy i funkcje agregujące, wbudowane zmienne, pułapki składni w wersji 0.25"
---

# Składnia i opcje bpftrace

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz własny skrypt `.bt`, gdy dobierasz opcje wiersza poleceń
(`-c`, `-p`, `-f json`, `--dry-run`) albo gdy kompilator zgłasza ostrzeżenie o wartości zwracanej, znakach
typów lub składni.

## Spis treści

1. Postać programu
2. Opcje wiersza poleceń
3. Zmienne i mapy
4. Funkcje agregujące
5. Wbudowane
6. Pułapki wersji 0.25
7. Wynik JSON
8. Typowe błędy

## 1. Postać programu

Program składa się z bloków `sonda /filtr/ { akcje }`. Filtr jest opcjonalny:

```
tracepoint:syscalls:sys_enter_openat /pid == $1/ {
  printf("%s(%d) otwiera: %s\n", comm, pid, str(args.filename));
}
```

Bloki `BEGIN` i `END` wykonują się na początku i na końcu przebiegu. `interval:s:N` wykonuje się co N sekund.

## 2. Opcje wiersza poleceń

| Opcja | Znaczenie |
|---|---|
| `-e 'program'` | program w wierszu poleceń |
| `plik.bt` | program z pliku; skrypty dla innych osób zawsze jako plik z komentarzem |
| `-c 'polecenie'` | uruchamia polecenie; `cpid` to jego PID; wyjście polecenia miesza się z wynikiem, więc przekieruj je w poleceniu |
| `-p PID` | włącza sondy USDT dla procesu; nie ustawia `$1` |
| `-f json` | wynik jako JSON, wiersz na zdarzenie; do `jq` |
| `-o plik`, `-q` | wyjście do pliku, bez komunikatów |
| `-l 'wzorzec'` | lista sond (jeden wzorzec naraz) |
| `-lv sonda` | lista sond z argumentami |
| `--dry-run` | kompiluje i wpina sondy, kończy; kod 0 oznacza poprawność |
| `--info` | informacje o jądrze i możliwościach (np. BTF, `kprobe_multi`) |
| `--unsafe` | pozwala na `system()` i inne akcje zmieniające system; nigdy w skrypcie diagnostycznym |
| `--version` | wersja programu (`bpftrace v0.25.0`) |

PID do filtra podaj jako argument skryptu: `bpftrace plik.bt 1234` ustawia `$1`.

## 3. Zmienne i mapy

| Zapis | Znaczenie |
|---|---|
| `$x = wartość;` | zmienna lokalna bloku |
| `@mapa = count();` | mapa globalna (jedna wartość) |
| `@mapa[klucz] = wartość;` | mapa z kluczem; klucz może być złożony (`@m[args.dev, args.sector]`) |
| `$u = delete(@mapa, klucz);` | usunięcie klucza z przypisaniem wyniku |
| `clear(@mapa);` | wyczyszczenie mapy |
| `print(@mapa, N);` | wypisanie N największych wpisów |

Mapy pomocnicze (np. `@start[tid]`) czyść po użyciu i w `END { clear(@start); }`. Inaczej na wyjściu
wypisują się tysiące nieistotnych wpisów, a przy długiej sesji mapa dochodzi do limitu
`BPFTRACE_MAX_MAP_KEYS` (4096).

## 4. Funkcje agregujące

| Funkcja | Wynik |
|---|---|
| `count()` | liczba zdarzeń |
| `sum(x)`, `avg(x)` | suma, średnia |
| `hist(x)` | histogram o przedziałach potęgowych |
| `lhist(x, min, max, krok)` | histogram liniowy |

Agreguj w jądrze, a `printf` na każde zdarzenie stosuj tylko przy zdarzeniach rzadkich (exec, sygnały,
retransmisje).

## 5. Wbudowane

`comm` (nazwa procesu, do 15 znaków), `pid`, `tid`, `nsecs` (czas w ns), `cpid` (z `-c`), `args`
(argumenty tracepointu), `str(wskaźnik)` (tekst), `ntop(adres)` (adres sieciowy), `kstack`, `ustack`
(stosy).

## 6. Pułapki wersji 0.25

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `WARNING: Return value discarded` | `delete(@m[k]);` zwraca wartość | `$u = delete(@m, klucz);` |
| `WARNING: comparison of integers of different signs` | porównanie z nazwą typu `TCP_SYN_SENT` | użyj liczby i komentarza |
| `0.0.0.0` jako adres | połączenie IPv6 | `ntop(args.daddr_v6)` gdy `args.family == 10` |
| na końcu tysiące wierszy `@start[...]` | mapa pomocnicza nie wyczyszczona | `END { clear(@start); }` |

## 7. Wynik JSON

```
sudo timeout -s INT 5 bpftrace -f json -e 'tracepoint:syscalls:sys_enter_openat { @[comm] = count(); }
  END { print(@, 5); clear(@); }' | jq -c 'select(.type == "map") | .data["@"]'
```

Wiersz mapy ma postać `{"type": "map", "data": {"@": {"python3": 373}}}`. Pierwsze wiersze to
`attached_probes`, więc filtruj po polu `.type`.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `$1` puste mimo `-p PID` | `-p` nie ustawia argumentów | PID po nazwie skryptu |
| wynik `-c` zmieszany z wyjściem polecenia | polecenie pisze na stdout | `-c 'polecenie > /dev/null'` |
| `Permission denied` | brak roota | `sudo` |
| program nie kończy się | brak `timeout` lub `exit()` | `sudo timeout -s INT N` |
| mapy nie wypisane po przerwaniu | zabicie sygnałem KILL | sygnał INT (`-s INT`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bpftrace` · danaco-id-0252 · plik `references/skladnia-i-opcje.md`
