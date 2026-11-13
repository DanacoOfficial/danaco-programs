---
skill: csharp-ls
danaco-id: danaco-id-0677
program: csharp-ls
plik: references/project-loading-and-options.md
temat: "Ładowanie projektu przez csharp-ls: wybór rozwiązania, opcje serwera, diagnoza, ograniczenia"
---

# Ładowanie projektu i opcje serwera

## Kiedy czytać ten plik

Czytaj go, gdy csharp-ls nie widzi projektu, ładuje go bardzo długo, wybiera niewłaściwe rozwiązanie albo potrzebujesz opcji spoza podstawowych.

## Spis treści

1. Odkrywanie projektu
2. Opcje
3. Diagnoza
4. Dobre praktyki dla dużych rozwiązań
5. Ograniczenia

## 1. Odkrywanie projektu

Serwer szuka w katalogu roboczym plików `.sln` i `.slnx`. Gdy ich nie ma, zbiera pliki `.csproj` i
`.fsproj` i ładuje je jako luźne projekty (log: „0 solution(s) found”, „looking for .csproj/fsproj
files”). W katalogu z kilkoma rozwiązaniami wskaż jedno: `csharp-ls --solution App.sln` (ścieżka
względem katalogu roboczego). Wymagane jest SDK .NET 10; nakładka ustawia je sama.

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `--solution`, `-s PLIK` | rozwiązanie do wczytania |
| `--loglevel`, `-l POZIOM` | `trace`, `debug`, `info` (domyślnie), `warning`, `error` |
| `--locale`, `-L KOD` | język komunikatów, np. `en` lub `en-US`; nadpisuje `DOTNET_CLI_UI_LANGUAGE` |
| `--features`, `-f LISTA` | `metadata-uris` (podgląd kodu bibliotek jako pseudo-pliki), `razor-support` |
| `--rpclog PLIK` | pełny zapis ruchu JSON-RPC (READ, WRITE, ERROR) |
| `--diagnose` | załaduj projekt, wypisz konfigurację i SDK, zakończ |
| `--debug` | tryb debugowania serwera |

## 3. Diagnoza

`csharp-ls --diagnose > diagnoza.txt 2>&1` w katalogu projektu zwykle trwa około sekundy. W wyniku
szukaj: `Version=10.0.401` (znalezione SDK), `loading project "…csproj"` (który projekt),
`diagnose: done` (koniec bez awarii). Błędy MSBuild pojawiają się w tym samym strumieniu jako
`fail:` albo `error`. Jeśli brakuje wiersza `loading project`, w katalogu nie ma pliku projektu.

## 4. Dobre praktyki dla dużych rozwiązań

- Uruchom `dotnet restore` raz przed sesją (`skill dotnet`), by serwer nie robił go przy każdym starcie.
- Pytaj o definicje w pętli z odstępem 2–3 s i limitem czasu 60 s.
- Ograniczaj liczbę otwartych dokumentów: serwer analizuje całe rozwiązanie niezależnie od tego,
  które pliki otwarto, ale diagnostykę przysyła dla otwartych.
- `--rpclog` włączaj tylko do diagnozy; plik rośnie z każdym zapytaniem.

## 5. Ograniczenia

- To nawigacja i diagnostyka kompilatora; reguł stylu i analizatorów zespołu serwer nie wymusza tak jak
  `dotnet build` z `Directory.Build.props`.
- Projektów MAUI i Avalonia nie sprawdzono w tej paczce; do ich budowy służą `dotnet-maui` i `dotnet`.
- Debugowania serwer nie obsługuje — do tego służy `netcoredbg`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csharp-ls` · danaco-id-0677 · plik `references/project-loading-and-options.md`
