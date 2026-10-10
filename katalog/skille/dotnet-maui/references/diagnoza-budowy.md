---
skill: dotnet-maui
danaco-id: danaco-id-0937
program: dotnet-maui
plik: references/diagnoza-budowy.md
temat: "Diagnoza błędów budowy MAUI: NETSDK, NU, XA, CS; czas, zasoby i budowa w CI"
---
# Diagnoza budowy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `dotnet-maui build` kończy się błędem lub trwa zbyt długo.

## Błędy według przedrostka

| Kod | Znaczenie | Działanie |
|---|---|---|
| `NETSDK1178`, brak pakietów obciążeń | cel iOS, macOS lub Windows | zbuduj tylko `-f net10.0-android` |
| `NETSDK1147` | brakujące obciążenie | `dotnet-maui workload list`; instalacja obciążeń należy do administratora |
| `NU1101`, `NU1301` | brak pakietu lub sieci przy restore | sieć przy pierwszym użyciu; potem pamięć konta |
| `XA…` | błędy narzędzi Androida (SDK, JDK, zasoby) | czytaj pełny komunikat; sprawdź `AndroidSdkDirectory` |
| `CS…` | błędy kompilatora C# | jak w zwykłym projekcie .NET |
| `MSB1003` | katalog bez projektu | podaj plik `.csproj` |

Do parsowania ustaw `DOTNET_CLI_UI_LANGUAGE=en`; komunikaty po polsku zmieniają się między wersjami.

## Czas i zasoby

Szablon: restore ok. 15 s, pierwsza budowa Release 85 s, kolejna 75 s, bez zmian 4 s (zmierzone 10.10.2026
przy obciążonym serwerze). Budowa wykorzystuje kilka rdzeni; dodaj `nice -n 10` i `-m:2`, a dla długich
zadań `timeout 900`. Dwie budowy MAUI naraz spowalniają się wzajemnie, więc uruchamiaj je kolejno.

## Czyszczenie

`obj/` i `bin/` mają setki MB. Po próbach usuń je `rm -r` (kosz serwera). Pamięć NuGet konta zostaw: kolejne
budowy z niej korzystają.

## CI i powtarzalność

- Zapisz wersję SDK (`dotnet-maui --version`) i przypnij ją w `global.json`, jeśli projekt klienta tego wymaga.
- Hasła podpisu przekazuj zmiennymi środowiskowymi (`env:HASLO`), nigdy w pliku csproj.
- Wynik budowy kontroluj `aapt2` i `apksigner` (`scripts/buduj-android.sh`), a nie samym kodem wyjścia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotnet-maui` · danaco-id-0937 · plik `references/diagnoza-budowy.md`
