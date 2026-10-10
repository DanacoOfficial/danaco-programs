---
name: dotnet
description: "Polecenie dotnet (.NET SDK 10.0.401) do projektów C# i F#: tworzenie z szablonów (konsola, biblioteka, ASP.NET Core, xUnit), restore z NuGet, build, run, test, publish, format, F# Interactive. Sięgaj po ten skill przy zleceniach: załóż projekt C#, zbuduj i uruchom aplikację .NET, dodaj pakiet NuGet, uruchom testy xUnit, opublikuj aplikację, napraw błąd CS lub NU z dotnet build, serwis ASP.NET Core na localhost. Na tym serwerze nakładka kieruje dane SDK i NuGet do pamięci konta, a komunikaty są po polsku, więc do parsowania ustaw DOTNET_CLI_UI_LANGUAGE=en. Aplikacje MAUI buduje dotnet-maui, projekty Avalonia zakłada avalonia-nowy, nawigację w kodzie daje csharp-ls, a debugowanie netcoredbg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0695
  program: dotnet
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "10.0.401"
---

# dotnet — SDK .NET 10 dla C# i F#

Polecenie `dotnet` buduje, uruchamia, testuje i publikuje projekty .NET. Ten plik podaje to, czego
nie wiesz bez sprawdzenia na tym serwerze: gdzie SDK zapisuje dane, które komunikaty parsować, jak
wygląda offline i jak jednym skryptem dostać werdykt „buduje się i testy przechodzą”. Szersze tematy
są w `references/`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `dotnet` → `/danaco-nexus/danaco-programs/bin/dotnet` (nakładka), SDK 10.0.401 |
| środowisko uruchomieniowe | Microsoft.NETCore.App 10.0.12, Microsoft.AspNetCore.App 10.0.12 |
| instalacja | `/danaco-nexus/danaco-programs/kod/dotnet-maui/program` (to ten sam SDK, który dostaje `dotnet-maui`) |
| dane SDK | `DOTNET_CLI_HOME` w pamięci konta (`…/danaco-cache/konta/<konto>/dotnet`) |
| pakiety NuGet | `NUGET_PACKAGES=…/konta/<konto>/nuget/packages`, pamięć HTTP w `nuget/http-cache` |
| język komunikatów | polski (locale serwera); do parsowania `DOTNET_CLI_UI_LANGUAGE=en` |
| telemetria | wyłączona nakładką (`DOTNET_CLI_TELEMETRY_OPTOUT=1`) |

Nakładka jest istotna: bezpośrednie uruchomienie `…/program/dotnet` pomija ją i SDK próbuje pisać do
`~/.dotnet` oraz `~/.nuget`, a katalog domowy konta jest zamknięty do zapisu (Permission denied).
Zawsze wołaj `dotnet` po nazwie.

## Który program do czego

| Zadanie | Program |
|---|---|
| projekt konsolowy, biblioteka, ASP.NET Core, testy xUnit | `dotnet` |
| aplikacja mobilna .NET MAUI na Androida | `dotnet-maui` |
| nowy projekt Avalonia | `avalonia-nowy` |
| definicja, odwołania, diagnostyka Roslyn przez LSP | `csharp-ls` |
| pułapki i zmienne w uruchomionym programie .NET | `netcoredbg` |
| podatności pakietów | `trivy`, `osv-scanner` |

## Zasady pracy

1. **Ustaw `DOTNET_CLI_UI_LANGUAGE=en`**, gdy parsujesz wynik. Kody błędów (`CS0029`, `NU1101`) są te
   same, ale treść komunikatów po polsku zmienia się między wersjami i psuje wyrażenia regularne.
2. **Jeden werdykt jednym poleceniem:** `bash $SKILL_DIR/scripts/sprawdz-projekt.sh KATALOG` buduje
   Release, liczy błędy i ostrzeżenia oraz uruchamia testy; kod 1 oznacza błąd budowy lub testu.
3. **Wspólne ustawienia w `Directory.Build.props`** (wzór w `assets/`): `Nullable`,
   `TreatWarningsAsErrors`, `AnalysisLevel`. Ostrzeżenia traktowane jako błędy łapią zmarnowane zmienne
   i brak `sealed` zanim trafią do przeglądu.
4. **Pierwszy `restore` potrzebuje sieci** (`api.nuget.org`), kolejne korzystają z pamięci konta. Bez
   sieci wskaż lokalne źródło: `dotnet restore --source /ścieżka/do/paczek` (`references/nuget-i-siec.md`).
5. **Serwisy HTTP uruchamiaj na pętli zwrotnej i z `timeout`:** `dotnet run --urls http://127.0.0.1:PORT`,
   port z zakresu przydzielonego zadaniu. Proces zatrzymaj po numerze, który uruchomiłeś.
6. **Wyniki budowy trzymaj poza repozytorium** albo w `.gitignore` (`bin/`, `obj/`); po próbach usuń je
   przez `rm`.

## Przepisy

### Przepis 1: wersja i środowisko

```bash przepis
dotnet --version > wersja.txt
dotnet --list-sdks > sdk.txt
cat wersja.txt
grep -c '^10\.0\.' sdk.txt
# oczekiwane: 10.0.401
# oczekiwane: 1
```

### Przepis 2: projekt konsolowy — utwórz, uruchom

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
dotnet new console -n konsola > nowy.txt 2>&1
cd konsola
dotnet run > wynik.txt 2>&1
tail -n 1 wynik.txt
# oczekiwane: Hello, World!
```

### Przepis 3: błąd kompilatora w formacie do parsowania

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
dotnet new console -n zly > /dev/null 2>&1
cd zly
printf 'int x = "tekst";\nConsole.WriteLine(x);\n' > Program.cs
dotnet build -nologo -v q > budowa.txt 2>&1 || echo "kod=$?"
grep -m1 -o 'error CS0029' budowa.txt
# oczekiwane: kod=1
# oczekiwane: error CS0029
```

### Przepis 4: testy xUnit

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
dotnet new xunit -n testy > /dev/null 2>&1
cd testy
dotnet test > test.txt 2>&1
grep -m1 -o 'Passed!' test.txt
# oczekiwane: Passed!
```

### Przepis 5: skrypt paczki — werdykt dla rozwiązania

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
dotnet new sln -n rozw > /dev/null 2>&1
dotnet new console -n app > /dev/null 2>&1
dotnet new xunit -n testy > /dev/null 2>&1
dotnet sln add app testy > /dev/null 2>&1
bash "$SKILL_DIR/scripts/sprawdz-projekt.sh" . > raport.txt || echo "kod=$?"
head -n 1 raport.txt
grep -m1 -o 'Passed!' raport.txt
# oczekiwane: budowa: błędów 0, ostrzeżeń 0
# oczekiwane: Passed!
```

### Przepis 6: ostrzeżenia jako błędy ze wzoru z assets

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
cp "$SKILL_DIR/assets/Directory.Build.props" .
dotnet new console -n app > /dev/null 2>&1
printf 'class A { void F() { int nieuzywana = 1; } }\n' > app/Zle.cs
bash "$SKILL_DIR/scripts/sprawdz-projekt.sh" app > raport.txt || echo "kod=$?"
grep -m1 -o 'error CS0219' raport.txt
# oczekiwane: kod=1
# oczekiwane: error CS0219
```

### Przepis 7: publikacja do katalogu

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
dotnet new console -n pub > /dev/null 2>&1
cd pub
dotnet publish -c Release -o wyjscie > publikacja.txt 2>&1
ls wyjscie | grep -c 'pub.dll'
# oczekiwane: 1
```

### Przepis 8: serwis ASP.NET Core na pętli zwrotnej

```bash przepis
dotnet new web -n serwis > /dev/null 2>&1
cd serwis
port=$(python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
# opcja-spoza-pomocy: --urls — źródło: argument hosta ASP.NET Core przekazywany przez dotnet run (references/aspnet-i-szablony.md)
timeout 60 dotnet run --urls "http://127.0.0.1:$port" > serwer.log 2>&1 &
serwer=$!
for _ in $(seq 1 30); do
  python3 -I -c "import urllib.request, sys; sys.stdout.write(urllib.request.urlopen('http://127.0.0.1:$port/').read().decode())" > odpowiedz.txt 2> /dev/null && break
  sleep 1
done
kill "$serwer" 2> /dev/null || true
cat odpowiedz.txt
# oczekiwane: Hello World!
```

### Przepis 9: F# Interactive

```bash przepis
echo 'printfn "%d" (1 + 2)' > t.fsx
dotnet fsi t.fsx > wynik.txt 2>&1
tail -n 1 wynik.txt
# oczekiwane: 3
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Permission denied` na `~/.dotnet` lub `~/.nuget` | wywołano binarkę SDK z pominięciem nakładki | wołaj `dotnet` po nazwie |
| `NU1101` / `Unable to load the service index` | brak sieci przy pierwszym restore | `--source` z lokalnym katalogiem paczek |
| wzorce regex na komunikatach nie działają | komunikaty po polsku | `DOTNET_CLI_UI_LANGUAGE=en` |
| `dotnet run` wisi na serwisie | serwer nasłuchuje bez końca | `timeout`, `--urls` na `127.0.0.1` |
| błąd `MSB1003` | katalog bez projektu lub kilka projektów | podaj plik `.csproj` albo `.sln` |
| zbyt wiele ostrzeżeń niejawnie ignorowanych | domyślny poziom analizy | `Directory.Build.props` z `TreatWarningsAsErrors` |
| budowa MAUI nie przechodzi | to `dotnet-maui`, osobny skill | użyj `dotnet-maui` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/budowa-testy-publikacja.md](references/budowa-testy-publikacja.md) | gdy dobierasz opcje build, test, publish, format albo diagnozujesz błąd kompilatora |
| [references/nuget-i-siec.md](references/nuget-i-siec.md) | gdy restore nie działa, brakuje sieci albo trzeba dodać lokalne źródło paczek |
| [references/aspnet-i-szablony.md](references/aspnet-i-szablony.md) | gdy zakładasz serwis ASP.NET Core, wybierasz szablon albo uruchamiasz skrypt F# |
| [scripts/sprawdz-projekt.sh](scripts/sprawdz-projekt.sh) | gdy potrzebny jest jeden werdykt: budowa Release plus testy |
| [assets/Directory.Build.props](assets/Directory.Build.props) | gdy ustawiasz wspólne reguły kompilatora w drzewie projektów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotnet` · danaco-id-0695 · plik `SKILL.md`
