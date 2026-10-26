---
skill: netcoredbg
danaco-id: danaco-id-0793
program: netcoredbg
plik: references/uruchamianie-i-dolaczanie.md
temat: "Przygotowanie programu do debugowania w netcoredbg, argumenty, środowisko, dołączanie do procesu"
---

# Uruchamianie i dołączanie

## Kiedy czytać ten plik

Czytaj go, gdy pułapka nie działa mimo poprawnej składni, gdy program potrzebuje argumentów lub zmiennych środowiska albo gdy trzeba dołączyć się do działającego procesu.

## Spis treści

1. Przygotowanie programu
2. Argumenty i środowisko
3. Dołączanie do procesu
4. Serwer TCP
5. Najczęstsze przyczyny niedziałającej pułapki

## 1. Przygotowanie programu

- `dotnet build -c Debug` tworzy `Aplikacja.dll`, `Aplikacja.pdb` i apphost `Aplikacja` w `bin/Debug/net10.0/`.
- Plik `.pdb` musi leżeć obok `.dll`; bez niego netcoredbg nie zna wierszy źródła.
- Release z optymalizacją wchłania zmienne i przesuwa wiersze; do diagnozy zbuduj Debug.
- Ścieżki źródeł w `.pdb` są bezwzględne z chwili budowy; po przeniesieniu katalogu przebuduj.

## 2. Argumenty i środowisko

- cli: argumenty po nazwie biblioteki: `-- dotnet bin/Debug/net10.0/App.dll arg1 arg2` (albo `set args …` przed `run`).
- MI: ustaw `-exec-arguments arg1 arg2` przed `-exec-run`.
- DAP: pole `args` (lista) i `env` (obiekt) w żądaniu `launch`, `cwd` katalog roboczy.
- Zmienne środowiska dla cli ustaw przed wywołaniem: `ZMIENNA=wartość netcoredbg …`.

## 3. Dołączanie do procesu

`netcoredbg --interpreter=cli --attach PID` dołącza do procesu .NET. Przy `kernel.yama.ptrace_scope=1`
dołączenie do cudzego lub niepotomnego procesu wymaga uprawnień administratora; nie zmieniaj
ustawienia jądra. Dołączenie zatrzymuje proces — uprzedź Właściciela przy usłudze produkcyjnej.
Usług, których nie wolno zatrzymać, diagnozuj dziennikiem (`journalctl`), a nie dołączeniem debuggera.

## 4. Serwer TCP

`netcoredbg --interpreter=vscode --server=PORT` nasłuchuje na TCP zamiast stdio. Używaj portu z
zakresu przydzielonego zadaniu i ruchu tylko lokalnego; sterowanie przez stdio (jak w skrypcie paczki) nie
wymaga portu i jest bezpieczniejsze.

## 5. Najczęstsze przyczyny niedziałającej pułapki

| Objaw | Co sprawdzić |
|---|---|
| `--pending, No executable code` | czy plik `.pdb` jest obok `.dll`, czy budowa to Debug |
| pułapka raportuje inny wiersz | wiersz bez instrukcji — debugger przesuwa do następnego z kodem |
| program kończy się bez zatrzymania | pułapka w kodzie, który się nie wykonuje; sprawdź ścieżkę wykonania |
| `Error: 0x80070002` | cel to `.dll`, nie apphost |
| nic się nie dzieje po `run` | czekanie na `entry-point-hit` w MI — wyślij `-exec-continue` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `netcoredbg` · danaco-id-0793 · plik `references/uruchamianie-i-dolaczanie.md`
