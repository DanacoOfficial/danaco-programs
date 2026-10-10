---
skill: dotnet
danaco-id: danaco-id-0695
program: dotnet
plik: references/aspnet-i-szablony.md
temat: "Szablony dotnet new, serwis ASP.NET Core na pętli zwrotnej, F# Interactive, Avalonia i MAUI"
---

# Szablony, ASP.NET Core i F#

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz szablon projektu, zakładasz serwis HTTP, uruchamiasz skrypt F# albo musisz ustalić, który program obsługuje Avalonię lub MAUI.

## Spis treści

1. Szablony
2. Serwis ASP.NET Core
3. F# Interactive
4. Avalonia i MAUI

## 1. Szablony

`dotnet new list` wypisuje szablony. Najczęściej używane krótkie nazwy: `console`, `classlib`, `web`
(minimalne API), `webapi`, `mvc`, `razor`, `blazor`, `xunit`, `nunit`, `mstest`, `sln`, `gitignore`,
`editorconfig`. Opcja `-lang "F#"` tworzy projekt F#, `-n nazwa` ustala nazwę, `-o katalog` katalog
docelowy. `dotnet new sln` plus `dotnet sln add projekt…` składa rozwiązanie.

## 2. Serwis ASP.NET Core

`dotnet new web -n serwis` tworzy minimalne API: jeden plik `Program.cs` z `app.MapGet("/", …)`.
Uruchomienie lokalne: `timeout 60 dotnet run --urls http://127.0.0.1:PORT`. Adres musi być
pętlą zwrotną — `http://0.0.0.0:PORT` i `http://*:PORT` wystawiają usługę na wszystkie interfejsy.
Port z zakresu przydzielonego zadaniu. Zatrzymaj serwer po numerze procesu, który uruchomiłeś (`kill $!`),
nie przez `pkill -f`. Test z poziomu skryptu: `python3 -I -c "import urllib.request; …"`.

## 3. F# Interactive

`dotnet fsi plik.fsx` wykonuje skrypt F# bez projektu; `#r "nuget: Nazwa"` w skrypcie pobiera pakiet
(wymaga sieci przy pierwszym użyciu). Szybkie obliczenia i prototypy bez tworzenia katalogu projektu.

## 4. Avalonia i MAUI

- Nowy projekt Avalonia: program `avalonia-nowy` (ma własne szablony i konfigurację); budowa
  i uruchomienie jak zwykły projekt `dotnet`.
- Aplikacje mobilne .NET MAUI na Androida: program `dotnet-maui` (ten sam SDK z obciążeniem
  `maui-android`); `dotnet` bez obciążenia ich nie zbuduje.
- Nawigacja po kodzie (definicja, odwołania, diagnostyka): `csharp-ls`; debugowanie uruchomionego
  programu: `netcoredbg`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotnet` · danaco-id-0695 · plik `references/aspnet-i-szablony.md`
