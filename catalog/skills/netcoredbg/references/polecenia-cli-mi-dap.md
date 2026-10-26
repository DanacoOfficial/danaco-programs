---
skill: netcoredbg
danaco-id: danaco-id-0793
program: netcoredbg
plik: references/polecenia-cli-mi-dap.md
temat: "Polecenia cli, GDB/MI i DAP w netcoredbg: kolejność, odpowiedzi i różnice"
---

# Polecenia cli, MI i DAP

## Kiedy czytać ten plik

Czytaj go, gdy piszesz własny sterownik protokołu, układasz plik poleceń dla trybu cli albo diagnozujesz błąd zwrócony przez netcoredbg.

## Spis treści

1. Tryb cli
2. Protokół MI
3. Protokół DAP
4. Który tryb wybrać

## 1. Tryb cli

Plik poleceń podajesz opcją `--command=plik` (jedno polecenie w wierszu) albo pojedynczo `-ex "polecenie"`.
Program po `--`: `netcoredbg --interpreter=cli --command=p.txt -- dotnet bin/Debug/net10.0/App.dll arg1`.

| Polecenie | Działanie |
|---|---|
| `break Plik.cs:WIERSZ` | pułapka w wierszu; też `break nazwa_funkcji` i `break … if warunek` |
| `run` | start programu |
| `continue`, `next`, `step`, `finish` | wznowienie, krok przez, krok do wnętrza, wyjście z metody |
| `print wyrażenie` | wartość zmiennej lub wyrażenia |
| `bt` | stos wywołań |
| `info breakpoints` | lista pułapek |
| `delete NUMER`, `disable N`, `enable N` | usunięcie, wyłączenie, włączenie pułapki |
| `list`, `frame N`, `interrupt`, `detach` | źródło wokół wiersza, wybór ramki, przerwanie, odłączenie |
| `quit` | zakończenie sesji i programu |

Zatrzymanie raportuje wiersz `stopped, reason: breakpoint 1 hit … frame={Klasa.Metoda() at plik:wiersz}`.
Koniec programu: `stopped, reason: exited, exit-code: 0`. Wiersze `library loaded` to szum — filtruj `grep`.

## 2. Protokół MI

Linia tekstu to jedno polecenie albo odpowiedź. Odpowiedzi: `^done`, `^running`, `^error,msg="…"`;
zdarzenia: `*stopped,reason="…"`; znak zachęty `(gdb)`.

| Krok | Polecenie |
|---|---|
| cel | `-file-exec-and-symbols /pełna/ścieżka/apphost` |
| pułapka | `-break-insert Program.cs:10` |
| start | `-exec-run` (pierwsze zatrzymanie to `entry-point-hit`) |
| wznowienie | `-exec-continue` |
| stos | `-stack-list-frames` |
| zmienne ramki | `-stack-list-variables 1` (liczba: 0 nazwy, 1 nazwy i wartości, 2 także typy) |
| koniec | `-gdb-exit` |

Nie istnieją `-stack-list-locals` ani `-stack-list-arguments`; flagi `--thread` i `--frame` w
`-stack-list-variables` dają `Error: 0x80070057`.

## 3. Protokół DAP

Ramki `Content-Length` jak w LSP, ale wiadomości mają pola `seq`, `type` (`request`, `response`,
`event`), `command`, `arguments`; odpowiedź ma `request_seq`, `success`, `body`. Kolejność:

1. `initialize` (z `linesStartAt1`, `pathFormat: "path"`).
2. `launch` z `program` (apphost) i `stopAtEntry: false`; w odpowiedzi przychodzi zdarzenie `initialized`.
3. `setBreakpoints` (`source.path` bezwzględna, `breakpoints[].line`).
4. `configurationDone`.
5. zdarzenie `stopped` z `threadId` (przy `stopAtEntry: false` od razu `reason: "breakpoint"`).
6. `stackTrace` → `scopes` (`frameId`) → `variables` (`variablesReference`).
7. `disconnect`.

Kolejność kroków 2–4 jest sztywna; `launch` nie odpowiada, dopóki nie przyjdzie `configurationDone`.

## 4. Który tryb wybrać

| Potrzeba | Tryb |
|---|---|
| szybkie sprawdzenie wartości w jednym miejscu | cli z plikiem poleceń |
| automatyczny test „zmienna X ma wartość Y w punkcie Z” | MI lub DAP ze skryptu |
| integracja z biblioteką kliencką DAP | DAP |
| kilka pułapek i kroki `next` | cli |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `netcoredbg` · danaco-id-0793 · plik `references/polecenia-cli-mi-dap.md`
