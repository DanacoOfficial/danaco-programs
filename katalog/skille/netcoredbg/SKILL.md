---
name: netcoredbg
description: "netcoredbg 3.2.0 to debugger zarządzanego kodu .NET (C#, F#) z trzema interfejsami: wiersz poleceń (cli), protokół GDB/MI i Debug Adapter Protocol (vscode). Ustawia pułapki w skompilowanej aplikacji, zatrzymuje ją, pokazuje stos wywołań i wartości zmiennych bez dopisywania Console.WriteLine do cudzego projektu. Sięgaj po ten skill przy zleceniach: zdebuguj aplikację .NET, sprawdź wartość zmiennej w punkcie kodu C#, ustaw pułapkę i pokaż stos, dołącz debugger do procesu dotnet, zbuduj test sprawdzający wartość w programie. Wymaga budowy Debug z plikiem pdb, a cel MI i DAP to apphost, nie plik dll. Kod natywny debuguje gdb lub lldb, a budowa i testy to dotnet."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0793
  program: netcoredbg
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.2.0"
---

# netcoredbg — debugger aplikacji .NET

netcoredbg uruchamia aplikację .NET pod kontrolą, zatrzymuje ją na pułapce w kodzie C# i pozwala
odczytać stos oraz wartości zmiennych. Dzięki temu sprawdzasz, co naprawdę dzieje się w cudzym
programie, bez wstawiania wypisywania do jego kodu. Dla agenta najwygodniejszy jest skrypt
`scripts/zatrzymaj-i-pokaz.py`, który prowadzi całą sesję i oddaje stos z zmiennymi jako proste wiersze.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `netcoredbg` → `/danaco-nexus/danaco-programs/bin/netcoredbg`, wersja 3.2.0-1 |
| interfejsy | `--interpreter=cli` (polecenia jak w gdb), `mi` (linie GDB/MI), `vscode` (DAP z ramkami `Content-Length`) |
| SDK uruchamiający | SDK 10.0.401 (nakładka `dotnet`); `dotnet app.dll` w trybie cli |
| `--server[=PORT]` | nasłuch TCP zamiast stdio; tylko port z zakresu zadania i `127.0.0.1` |
| `--attach PID` | dołączenie do procesu; przy `ptrace_scope=1` wymaga uprawnień jak gdb |

## Zasady pracy

1. **Buduj Debug z plikiem `.pdb`:** `dotnet build -c Debug`. W Release pułapki w kodzie często nie
   zatrzymują, a zmienne są zoptymalizowane.
2. **Cel MI i DAP to apphost** — plik wykonywalny bez rozszerzenia obok `.dll` (np.
   `bin/Debug/net10.0/Kalk`). Wskazanie samego `.dll` kończy się `^error,msg="Error: 0x80070002"`
   przy `-exec-run` (przepis 6). W trybie cli uruchamiasz `-- dotnet bin/Debug/net10.0/Kalk.dll`.
3. **Pierwsze zatrzymanie w MI to `entry-point-hit`**, nie Twoja pułapka. Wysyłaj `-exec-continue`,
   aż `reason="breakpoint-hit"`; skrypt paczki robi to sam.
4. **Pułapka zatrzymuje przed wykonaniem wiersza.** Zmienna przypisana w tym wierszu ma jeszcze starą
   wartość (w próbie `netto = 0`); ustaw pułapkę na następnym wierszu (przepis 3).
5. **Bez terminala nie używaj trybu interaktywnego.** Daj polecenia z pliku (`--command=plik`) albo
   steruj MI i DAP przez skrypt; zawsze `timeout`.
6. **W MI zmienne ramki odczytuje `-stack-list-variables 1`** (liczba, nie flagi). Zapisy
   `--thread 1 --frame 0` dają `^error,msg="Error: 0x80070057"`, a `-stack-list-locals` nie istnieje.
7. **Punkt przerwania przeskakuje na najbliższy kod:** pułapka w wierszu bez instrukcji (np. wiersz 3
   w próbie) ląduje w następnym wierszu z kodem — sprawdź raportowany wiersz.

## Procedura

1. `dotnet build -c Debug` w projekcie (skill `dotnet`).
2. Ustal wiersz pułapki: `grep -n 'fragment kodu' Program.cs`.
3. `python3 -I $SKILL_DIR/scripts/zatrzymaj-i-pokaz.py bin/Debug/net10.0/App Program.cs:WIERSZ`
   (opcjonalnie `--protokol dap`). Wynik: wiersze `ramka:` i `zmienna:`; kod 1, gdy pułapka nie
   została osiągnięta w limicie.
4. Do ręcznej sesji z kilkoma pułapkami użyj pliku poleceń cli (przepis 3).
5. W raporcie podaj: pułapkę, wartości zmiennych i wniosek (np. „`brutto` było 123,00 przy stawce 0,23,
   więc netto 100”).

## Przepisy

Program próbny `assets/Program.cs` liczy kwotę netto z brutto i stawki VAT.

### Przepis 1: wersja i opcje

```bash przepis
netcoredbg --version > wersja.txt
netcoredbg --help > pomoc.txt 2>&1
head -n 1 wersja.txt
for o in --interpreter=mi --interpreter=vscode --command --attach --server; do grep -q -e "$o" pomoc.txt && echo "opcja $o"; done
# oczekiwane: NET Core debugger 3.2.0
# oczekiwane: opcja --interpreter=vscode
# oczekiwane: opcja --attach
```

### Przepis 2: budowa Debug z plikiem pdb

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
mkdir Kalk && cd Kalk
dotnet new console -n Kalk -o . > /dev/null 2>&1
cp "$SKILL_DIR/assets/Program.cs" Program.cs
dotnet build -c Debug -nologo -v q > ../budowa.txt 2>&1
ls bin/Debug/net10.0 | grep -c -e 'Kalk.pdb' -e 'Kalk.dll'
test -x bin/Debug/net10.0/Kalk && echo apphost-jest
# oczekiwane: 2
# oczekiwane: apphost-jest
```

### Przepis 3: tryb cli z plikiem poleceń

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
mkdir Kalk && cd Kalk
dotnet new console -n Kalk -o . > /dev/null 2>&1
cp "$SKILL_DIR/assets/Program.cs" Program.cs
dotnet build -c Debug -nologo -v q > ../budowa.txt 2>&1
wiersz=$(grep -n 'return Math.Round' Program.cs | cut -d: -f1)
printf 'break Program.cs:%s\nrun\nprint netto\nprint brutto\nprint stawkaVat\ncontinue\nquit\n' "$wiersz" > polecenia.txt
timeout 60 netcoredbg --interpreter=cli --command=polecenia.txt -- dotnet bin/Debug/net10.0/Kalk.dll > ../wynik.txt 2>&1
grep -m1 -o 'breakpoint 1 hit' ../wynik.txt
grep -m1 '^netto = ' ../wynik.txt
grep -m1 '^brutto = ' ../wynik.txt
# oczekiwane: breakpoint 1 hit
# oczekiwane: netto = 100
# oczekiwane: brutto = 123.00
```

### Przepis 4: skrypt paczki, protokół MI

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
mkdir Kalk && cd Kalk
dotnet new console -n Kalk -o . > /dev/null 2>&1
cp "$SKILL_DIR/assets/Program.cs" Program.cs
dotnet build -c Debug -nologo -v q > ../budowa.txt 2>&1
wiersz=$(grep -n 'return Math.Round' Program.cs | cut -d: -f1)
timeout 90 python3 -I "$SKILL_DIR/scripts/zatrzymaj-i-pokaz.py" bin/Debug/net10.0/Kalk "Program.cs:$wiersz" > ../mi.txt
cat ../mi.txt
# oczekiwane: ramka: Kalkulator.Program.Netto() wiersz
# oczekiwane: zmienna: brutto = 123.00
# oczekiwane: zmienna: netto = 100
```

### Przepis 5: skrypt paczki, protokół DAP

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
mkdir Kalk && cd Kalk
dotnet new console -n Kalk -o . > /dev/null 2>&1
cp "$SKILL_DIR/assets/Program.cs" Program.cs
dotnet build -c Debug -nologo -v q > ../budowa.txt 2>&1
wiersz=$(grep -n 'return Math.Round' Program.cs | cut -d: -f1)
timeout 90 python3 -I "$SKILL_DIR/scripts/zatrzymaj-i-pokaz.py" bin/Debug/net10.0/Kalk "Program.cs:$wiersz" --protokol dap > ../dap.txt
cat ../dap.txt
# oczekiwane: zmienna: stawkaVat = 0.23
# oczekiwane: zmienna: netto = 100
```

### Przepis 6: plik dll zamiast apphostu

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
mkdir Kalk && cd Kalk
dotnet new console -n Kalk -o . > /dev/null 2>&1
cp "$SKILL_DIR/assets/Program.cs" Program.cs
dotnet build -c Debug -nologo -v q > ../budowa.txt 2>&1
printf -- '-file-exec-and-symbols %s\n-exec-run\n-gdb-exit\n' "$PWD/bin/Debug/net10.0/Kalk.dll" | timeout 30 netcoredbg --interpreter=mi > ../mi-dll.txt 2>&1
grep -m1 '^\^error' ../mi-dll.txt
# oczekiwane: ^error,msg="Error: 0x80070002"
```

### Przepis 7: dołączenie do procesu

```bash przepis-bez-uruchomienia
# powód: wymaga działającego procesu .NET innego konta lub usługi i uprawnień ptrace (ptrace_scope=1)
netcoredbg --interpreter=cli --attach "$PID"
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pułapka „--pending, No executable code” | plik `.pdb` nie załadowany jeszcze albo Release | `dotnet build -c Debug`; komunikat znika po załadowaniu `Kalk.dll` |
| `^error,msg="Error: 0x80070002"` | cel to `.dll` | wskaż apphost (plik bez rozszerzenia) |
| `^error,msg="Error: 0x80070057"` | `--thread`/`--frame` w `-stack-list-variables` | `-stack-list-variables 1` |
| `Unknown command: stack-list-locals` | polecenia nie ma w netcoredbg | `-stack-list-variables 1` |
| zmienna ma starą wartość | pułapka przed wykonaniem wiersza | ustaw pułapkę wiersz niżej |
| pierwsze zatrzymanie nie jest pułapką | `entry-point-hit` w MI | `-exec-continue` do `breakpoint-hit` |
| sesja wisi | tryb interaktywny czeka na stdin | `--command`, MI lub DAP ze skryptu, `timeout` |
| zmienne `<optimized out>` | budowa Release | zbuduj Debug |

Szczegóły protokołów i poleceń: `references/polecenia-cli-mi-dap.md`; przygotowanie programu,
uruchamianie z argumentami, dołączanie: `references/uruchamianie-i-dolaczanie.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/polecenia-cli-mi-dap.md](references/polecenia-cli-mi-dap.md) | gdy piszesz własny sterownik MI lub DAP albo potrzebujesz poleceń cli |
| [references/uruchamianie-i-dolaczanie.md](references/uruchamianie-i-dolaczanie.md) | gdy program ma argumenty, wymaga zmiennych środowiska albo trzeba dołączyć się do procesu |
| [scripts/zatrzymaj-i-pokaz.py](scripts/zatrzymaj-i-pokaz.py) | gdy chcesz jednym poleceniem zatrzymać program na pułapce i dostać stos oraz zmienne |
| [assets/Program.cs](assets/Program.cs) | gdy ćwiczysz debugowanie na małym programie z metodą Netto |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `netcoredbg` · danaco-id-0793 · plik `SKILL.md`
