---
skill: dotnet
danaco-id: danaco-id-0695
program: dotnet
plik: references/nuget-i-siec.md
temat: "NuGet na serwerze: pamięć konta, restore bez sieci, lokalne źródła, nuget.config"
---

# NuGet i sieć

## Kiedy czytać ten plik

Czytaj go, gdy `dotnet restore` kończy się błędem `NU1101` lub `NU1301`, gdy pracujesz bez dostępu do sieci albo gdy trzeba dodać własne źródło pakietów.

## Spis treści

1. Gdzie leżą pakiety
2. Pierwszy restore
3. Praca bez sieci
4. nuget.config
5. Dodawanie pakietów

## 1. Gdzie leżą pakiety

Nakładka ustawia `NUGET_PACKAGES` na `…/danaco-cache/konta/<konto>/nuget/packages` i
`NUGET_HTTP_CACHE_PATH` na `…/nuget/http-cache`. Pakiety pobrane raz są dostępne dla każdego projektu
tego konta, więc kolejne `restore` nie wymagają sieci dla tych samych wersji.

## 2. Pierwszy restore

`dotnet new` i `dotnet build` wykonują `restore` samoczynnie. Nowy pakiet lub nowa wersja jest
pobierana z `api.nuget.org` (sieć jest bezpośrednia, bez pośrednika). Szablon `console` i `web` nie
wymagają pobrań, bo korzystają z pakietów rozpakowanych w SDK; `xunit` pobiera pakiety testowe za
pierwszym razem.

## 3. Praca bez sieci

- Wskaż katalog z plikami `.nupkg`: `dotnet restore --source /ścieżka/do/paczek`.
- Zostaw w pamięci konta wcześniej pobrane pakiety i dodaj `--no-dependencies` tylko, jeśli to konieczne.
- Przy `NU1301` (brak sieci) sprawdź, czy wersja pakietu jest już w `…/nuget/packages/<nazwa>/<wersja>`;
  jeśli tak, użyj dokładnie tej wersji w `.csproj`.

## 4. nuget.config

Plik `nuget.config` w katalogu rozwiązania nadpisuje źródła:

```xml
<configuration>
  <packageSources>
    <clear />
    <add key="lokalne" value="/ścieżka/do/paczek" />
  </packageSources>
</configuration>
```

`<clear />` usuwa domyślne źródło z sieci, więc restore nie próbuje go odpytywać. Do pliku nie
wpisuj danych logowania — używaj zmiennych środowiskowych.

## 5. Dodawanie pakietów

`dotnet add package Nazwa --version 1.2.3` dopisuje `PackageReference` do `.csproj` i wykonuje restore.
Bez `--version` bierze najnowszą stabilną. Wersje przypinaj, gdy projekt ma się budować
powtarzalnie; listę nieaktualnych pakietów da `dotnet list package --outdated` (potrzebuje sieci), a
podatne `dotnet list package --vulnerable`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotnet` · danaco-id-0695 · plik `references/nuget-i-siec.md`
