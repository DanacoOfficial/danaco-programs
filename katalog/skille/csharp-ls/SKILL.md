---
name: csharp-ls
description: "csharp-ls 0.28 to serwer języka C# oparty na Roslyn (LSP przez stdio): definicja symbolu, wszystkie odwołania, podpowiedź z sygnaturą, diagnostyka kompilatora (CS*) bez pełnego dotnet build, zmiana nazwy i akcje kodu w projektach .csproj i rozwiązaniach .sln na .NET 10. Sięgaj po ten skill przy zleceniach: znajdź definicję lub użycia metody w kodzie C#, pokaż sygnaturę symbolu, sprawdź błędy kompilatora w pliku, nawiguj po cudzym projekcie .NET, uruchom serwer LSP dla edytora, zdiagnozuj dlaczego projekt się nie ładuje. Projekt wczytuje się asynchronicznie, więc pierwsze odpowiedzi bywają puste i trzeba pytać ponownie. Budowa i testy to dotnet, debugowanie to netcoredbg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0677
  program: csharp-ls
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.28.0"
---

# csharp-ls — nawigacja i diagnostyka kodu C# przez LSP

csharp-ls to serwer języka (Language Server Protocol) dla C#, zbudowany na tym samym kompilatorze
Roslyn co `dotnet build`. Daje odpowiedzi na pytania o kod bez budowania i bez czytania pliku po pliku:
gdzie symbol jest zdefiniowany, kto go używa, jaką ma sygnaturę i jakie błędy zgłasza kompilator.
Dla agenta bez edytora najwygodniejszy jest skrypt `scripts/lsp-zapytanie.py`, który prowadzi całą
rozmowę z serwerem jednym poleceniem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `csharp-ls` → `/danaco-nexus/danaco-programs/bin/csharp-ls`, wersja 0.28.0 |
| SDK | nakładka ustawia `DOTNET_ROOT` na SDK 10.0.401 z katalogu programów; inny `dotnet` w PATH daje niezgodne wersje MSBuild |
| transport | LSP po stdio (ramki `Content-Length`), brak portu sieciowego |
| odkrywanie projektu | `.sln` / `.slnx` w katalogu, a bez niego jedyny `.csproj`; `--solution PLIK` wymusza wybór |
| restore | serwer sam wykonuje przywrócenie pakietów przy ładowaniu projektu (sprawdzone po usunięciu `obj/`) |
| język komunikatów | zależy od locale; `--locale en` daje stabilne angielskie komunikaty |

## Zasady pracy

1. **Projekt ładuje się asynchronicznie.** Zapytanie wysłane zaraz po `didOpen` może wrócić z pustą
   odpowiedzią, nie błędem. Pytaj w pętli co kilka sekund do pierwszego wyniku — tak robi skrypt paczki
   (w małym projekcie około 2 s, w dużym kilkanaście sekund).
2. **Uruchamiaj w katalogu projektu** (`cwd` = katalog z `.csproj` lub `.sln`). Bez pliku projektu w
   `rootUri` serwer nie ma czego załadować i nie da diagnostyki.
3. **Odpowiadaj na żądania serwera.** Serwer sam pyta klienta (`workspace/configuration`); bez
   odpowiedzi sesja potrafi zawisnąć. Skrypt paczki odsyła `null`.
4. **Pozycje są liczone od zera** (wiersz i znak), a znak ma wskazywać wnętrze symbolu, nie spację przed nim.
5. **Diagnostyka kompilatora to nie linter stylu.** Reguły stylu i analizatory zespołu sprawdza
   `dotnet build` z `Directory.Build.props` (skill `dotnet`).
6. **Najpierw `--diagnose`.** Gdy nic nie działa, `csharp-ls --diagnose` ładuje projekt, wypisuje
   konfigurację i znalezione SDK, po czym kończy się (przepis 3).

## Procedura

1. W katalogu projektu uruchom `csharp-ls --diagnose > diagnoza.txt 2>&1` i sprawdź, że SDK ma wersję
   10.0.401 oraz że pojawił się wiersz `loading project`.
2. Zapytaj o symbol:
   `python3 -I $SKILL_DIR/scripts/lsp-zapytanie.py . Program.cs 'Netto(brutto, stawka)'`.
   Skrypt wypisuje diagnostykę pliku, miejsce definicji, podpowiedź i listę odwołań.
3. Przy błędzie ładowania uruchom z `--rpclog log.txt` i czytaj ruch JSON-RPC oraz komunikaty
   `window/logMessage` (kody `READ`, `WRITE`, `ERROR`).
4. Zmianę nazwy lub akcję kodu wykonaj własnym klientem według `references/protokol-lsp.md`.

## Przepisy

### Przepis 1: wersja i opcje

```bash przepis
csharp-ls --version > wersja.txt
csharp-ls --help > pomoc.txt 2>&1
head -c 20 wersja.txt
for o in --solution --rpclog --features --locale --diagnose; do grep -q -e "$o" pomoc.txt && echo "opcja $o"; done
# oczekiwane: csharp-ls, 0.28.0
# oczekiwane: opcja --solution
# oczekiwane: opcja --rpclog
# oczekiwane: opcja --diagnose
```

### Przepis 2: projekt próbny

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
mkdir Kalk && cd Kalk
dotnet new console -n Kalk -o . > /dev/null 2>&1
cp "$SKILL_DIR/assets/Program.cs" Program.cs
dotnet build -nologo -v q > ../budowa.txt 2>&1 || echo "kod=$?"
tail -n 1 ../budowa.txt
# oczekiwane: Time Elapsed
```

### Przepis 3: diagnoza ładowania projektu

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
mkdir Kalk && cd Kalk
dotnet new console -n Kalk -o . > /dev/null 2>&1
cp "$SKILL_DIR/assets/Program.cs" Program.cs
timeout 60 csharp-ls --diagnose > ../diagnoza.txt 2>&1
grep -m1 -o 'Version=10.0.401' ../diagnoza.txt
grep -m1 -o 'loading project' ../diagnoza.txt
grep -m1 -o 'diagnose: done' ../diagnoza.txt
# oczekiwane: Version=10.0.401
# oczekiwane: loading project
# oczekiwane: diagnose: done
```

### Przepis 4: definicja, podpowiedź i odwołania

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
mkdir Kalk && cd Kalk
dotnet new console -n Kalk -o . > /dev/null 2>&1
cp "$SKILL_DIR/assets/Program.cs" Program.cs
python3 -I "$SKILL_DIR/scripts/lsp-zapytanie.py" . Program.cs 'Netto(brutto, stawka)' > ../wynik.txt
cat ../wynik.txt
# oczekiwane: definicja: Program.cs:11
# oczekiwane: podpowiedź: decimal Program.Netto(decimal brutto, decimal stawkaVat)
# oczekiwane: odwołań: 2 Program.cs:11 Program.cs:21
```

### Przepis 5: diagnostyka kompilatora bez budowania

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
mkdir Kalk && cd Kalk
dotnet new console -n Kalk -o . > /dev/null 2>&1
cp "$SKILL_DIR/assets/Program.cs" Program.cs
sed -i 's/decimal stawka = 0.23m;/decimal stawka = "tekst";/' Program.cs
python3 -I "$SKILL_DIR/scripts/lsp-zapytanie.py" . Program.cs 'Netto(brutto, stawka)' > ../wynik.txt
grep -m1 'CS0029' ../wynik.txt
# oczekiwane: diagnostyka: CS0029 Cannot implicitly convert type 'string' to 'decimal'
```

### Przepis 6: symbol, którego nie ma

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
mkdir Kalk && cd Kalk
dotnet new console -n Kalk -o . > /dev/null 2>&1
cp "$SKILL_DIR/assets/Program.cs" Program.cs
python3 -I "$SKILL_DIR/scripts/lsp-zapytanie.py" . Program.cs 'NieMaTakiegoSymbolu' > ../wynik.txt 2> ../blad.txt || echo "kod=$?"
cat ../blad.txt
# oczekiwane: kod=2
# oczekiwane: nie występuje w Program.cs
```

### Przepis 7: dziennik ruchu JSON-RPC

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
mkdir Kalk && cd Kalk
dotnet new console -n Kalk -o . > /dev/null 2>&1
cp "$SKILL_DIR/assets/Program.cs" Program.cs
python3 -I "$SKILL_DIR/scripts/lsp-zapytanie.py" . Program.cs 'Netto(brutto, stawka)' --rpclog ../rpc.log > /dev/null
grep -c 'textDocument/definition' ../rpc.log | awk '{print ($1 > 0) ? "definition-w-logu" : "brak"}'
grep -c 'textDocument/references' ../rpc.log | awk '{print ($1 > 0) ? "references-w-logu" : "brak"}'
# oczekiwane: definition-w-logu
# oczekiwane: references-w-logu
```

### Przepis 8: serwer dla edytora z konkretnym rozwiązaniem

```bash przepis-bez-uruchomienia
# powód: serwer czeka na klienta LSP na stdio; interaktywny klient edytora nie jest dostępny w piaskownicy
cd projekt && csharp-ls --solution App.sln --loglevel info
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| definicja pusta zaraz po `didOpen` | projekt jeszcze się ładuje | pytaj w pętli co 2–3 s (skrypt paczki to robi) |
| brak diagnostyki | w `rootUri` nie ma `.csproj` ani `.sln` | uruchom w katalogu projektu albo podaj `--solution` |
| zawieszona sesja | klient nie odpowiada na żądania serwera | odeślij `null` na `workspace/configuration` |
| polskie komunikaty psują wyrażenia | locale systemu | `--locale en` |
| niezgodne wersje MSBuild | inny `dotnet` w PATH | użyj nakładki `csharp-ls`, nie zmieniaj `DOTNET_ROOT` |
| błędne miejsce definicji | pozycja na spacji lub początku wiersza | wskaż znak wewnątrz symbolu, liczone od zera |
| duży projekt ładuje się długo | analiza wielu plików | `--loglevel info`, `--rpclog`, cierpliwość do kilkunastu sekund |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/protokol-lsp.md](references/protokol-lsp.md) | gdy piszesz własnego klienta LSP: ramki, kolejność wiadomości, zapytania i odpowiedzi |
| [references/ladowanie-projektu-i-opcje.md](references/ladowanie-projektu-i-opcje.md) | gdy projekt się nie ładuje, trzeba wybrać rozwiązanie albo dobrać opcje serwera |
| [scripts/lsp-zapytanie.py](scripts/lsp-zapytanie.py) | gdy chcesz jednym poleceniem zapytać o definicję, podpowiedź, odwołania i diagnostykę |
| [assets/Program.cs](assets/Program.cs) | gdy ćwiczysz zapytania na małym programie z metodą i jednym wywołaniem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csharp-ls` · danaco-id-0677 · plik `SKILL.md`
