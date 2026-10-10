---
name: dotnet-maui
description: "dotnet-maui to .NET SDK 10.0.401 z obciążeniem maui-android: zakłada projekt .NET MAUI (XAML, C#) i buduje go do podpisanego APK lub AAB na Androida, z własnym kluczem i numerem wersji. Używaj zawsze, gdy aplikacja mobilna ma być napisana w .NET MAUI, gdy trzeba zbudować APK lub AAB z projektu MAUI, nadać mu pakiet, wersję i podpis, albo zdiagnozować błąd budowy (NETSDK1178, cele iOS i Windows). Zwykłe projekty .NET buduje dotnet, a cele iOS, macOS i Windows nie zbudują się na tym serwerze."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0937
  program: dotnet-maui
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "10.0.401"
---

# dotnet-maui

Polecenie `dotnet-maui` to osobna kopia SDK .NET 10 z zainstalowanym obciążeniem `maui-android`. Ten
plik uczy, jak dojść od szablonu do podpisanego pakietu Androida i jak odróżnić błąd projektu od
ograniczenia serwera (brak obciążeń iOS, macOS i Windows).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `dotnet-maui` → `/danaco-nexus/danaco-programs/bin/dotnet-maui`, SDK 10.0.401 |
| obciążenia | tylko `maui-android` (10.0.20); iOS, macOS i Windows nie są dostępne |
| Android SDK i JDK | nakładka ustawia `AndroidSdkDirectory` i `JavaSdkDirectory` (JDK 21) |
| pakiety NuGet | `/danaco-nexus/danaco-cache/konta/<konto>/nuget`; pierwszy `restore` wymaga sieci |
| czas | szablon + restore ok. 15 s, pierwsza budowa Release 85 s, kolejna 75 s (4 s bez zmian) |
| wynik | `bin/Release/net10.0-android/`: `*.apk`, `*-Signed.apk`, `*-Signed.aab` |
| szablon na Linuksie | `TargetFrameworks` zawiera tylko `net10.0-android`, więc `-f` jest zabezpieczeniem |

## Droga od szablonu do pakietu

1. `dotnet-maui new maui -n NazwaApki` zakłada projekt (XAML, `MauiProgram.cs`, zasoby, `Platforms/`).
2. W `NazwaApki.csproj` ustaw `ApplicationId` (np. `pl.firma.aplikacja`), `ApplicationTitle`,
   `ApplicationDisplayVersion` i `ApplicationVersion` (`references/projekt-i-csproj.md`).
3. `dotnet-maui build NazwaApki -f net10.0-android -c Release` buduje pakiet.
4. Podpis własnym kluczem i format pakietu: `references/podpis-i-pakiety.md`.
5. `scripts/buduj-android.sh` wykonuje kroki 3–4 i drukuje raport z pakietu.

## Przepisy

### Wersja SDK i obciążenia

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
dotnet-maui --version
dotnet-maui workload list | grep -o 'maui-android'
# oczekiwane: 10.0.401
# oczekiwane: maui-android
```

### Szablon projektu i pola identyfikujące aplikację

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
dotnet-maui new maui -n App > nowy.txt 2>&1
grep -o '<ApplicationId>[^<]*' App/App.csproj
grep -o '<TargetFrameworks>net10.0-android' App/App.csproj
ls App/Platforms
# oczekiwane: <ApplicationId>com.companyname.app
# oczekiwane: <TargetFrameworks>net10.0-android
# oczekiwane: Android
```

### Cel iOS na tym serwerze kończy się błędem obciążeń

```bash przepis
export DOTNET_CLI_UI_LANGUAGE=en
dotnet-maui new maui -n App > /dev/null 2>&1
dotnet-maui build App -f net10.0-ios -c Release -nologo -v q > ios.txt 2>&1 || echo "kod=$?"
grep -m1 -o 'NETSDK1178' ios.txt
# oczekiwane: kod=1
# oczekiwane: NETSDK1178
```

### Podpisany APK z własnym kluczem, wersją i pakietem

```bash przepis
# limit: 900
export DOTNET_CLI_UI_LANGUAGE=en
export HASLO=$(head -c 12 /dev/urandom | od -An -tx1 | tr -d ' \n')
keytool -genkeypair -keystore klucz.keystore -alias klucz -keyalg RSA -keysize 2048 -validity 10000 \
  -storepass:env HASLO -keypass:env HASLO -dname "CN=Proba, O=Danaco, C=PL" > /dev/null 2>&1
dotnet-maui new maui -n App > /dev/null 2>&1
bash "$SKILL_DIR/scripts/buduj-android.sh" App --keystore "$PWD/klucz.keystore" --alias klucz \
  --application-id pl.danaco.maui --version 1.2.3 --version-code 7
# oczekiwane: pakiet: pl.danaco.maui
# oczekiwane: wersja: 1.2.3 (kod 7)
# oczekiwane: podpis: zgodny
```

Pierwsze trzy przepisy trwają kilkanaście sekund, ostatni około dwóch minut.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `NETSDK1178` / brak pakietów obciążeń | cel iOS, macOS lub Windows | tylko `net10.0-android`; reszta wymaga innego systemu |
| `NU1101`, `Unable to load the service index` | brak sieci przy pierwszym `restore` | sieć przy pierwszej budowie; potem pamięć konta |
| APK podpisany kluczem debug | brak właściwości `AndroidKeyStore` | `references/podpis-i-pakiety.md` |
| `ApplicationVersion` ignorowane | wartość musi być liczbą całkowitą rosnącą | `-p:ApplicationVersion=7` |
| `Permission denied` w `~` | SDK uruchomione z pominięciem nakładki | wołaj `dotnet-maui` po nazwie |
| komunikaty po polsku psują parsowanie | locale serwera | `DOTNET_CLI_UI_LANGUAGE=en` |
| budowa trwa i zajmuje procesor | kompilacja Android + Mono | `nice -n 10`, `-m:2`, jedna budowa naraz |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/projekt-i-csproj.md` | struktura szablonu, pola csproj, wersje, ikona, ekran startowy, zależności |
| `references/podpis-i-pakiety.md` | podpis kluczem, APK czy AAB, weryfikacja `apksigner`, wysyłka do sklepu |
| `references/diagnoza-budowy.md` | błędy `NETSDK`, `XA`, `NU`, `CS`; czas i zasoby; budowa w CI |
| `scripts/buduj-android.sh` | budowa Release z podpisem i raport z pakietu jednym poleceniem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotnet-maui` · danaco-id-0937 · plik `SKILL.md`
