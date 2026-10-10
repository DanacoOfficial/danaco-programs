---
name: eas
description: "Buduje i publikuje aplikacje Expo i React Native przez EAS (Expo Application Services) z wiersza poleceń eas-cli 24: budowa Android i iOS na serwerach Expo (jedyna droga do pliku IPA z Linuksa), profile w eas.json, poświadczenia i podpis, wysyłka do Google Play i App Store (eas submit), aktualizacje OTA (eas update), diagnostyka projektu. Używaj zawsze, gdy zadanie brzmi: zbuduj aplikację na iPhone'a, wyślij aplikację do App Store albo TestFlight, zbuduj AAB lub APK w chmurze Expo, opublikuj poprawkę bez nowej wersji w sklepie, skonfiguruj eas.json, także gdy użytkownik nie wymienia EAS."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom. Budowa, wysyłka i aktualizacje wymagają konta Expo (EXPO_TOKEN) i sieci."
metadata:
  danaco-id: danaco-id-1249
  program: eas
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "24.12.1"
---

# eas — budowa i publikacja aplikacji Expo w chmurze

`eas` jest klientem usług Expo: pakuje projekt, wysyła go na serwery budowy Expo (Linux dla
Androida, macOS dla iOS), zarządza kluczami podpisu i wysyła gotowe pliki do sklepów. Sam serwer
danaco-nexus nie zbuduje aplikacji iOS — `eas build -p ios` jest do tego jedyną drogą.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `eas` → `/danaco-nexus/danaco-programs/bin/eas` (eas-cli 24.12.1, Node 26) |
| instalacja | `/danaco-nexus/danaco-programs/kod/expo/eas` |
| sesja logowania | `~/.expo/state.json`; dom konta jest tylko do odczytu, więc nakładka przestawia `HOME` na `$DANACO_KONTO/expo-dom` |
| konto Expo | brak `EXPO_TOKEN` na serwerze — polecenia budowy, `config`, `submit`, `update` kończą się „An Expo user account is required” |
| projekt | nowy projekt daje `expo-nowy` (Expo SDK 57, React Native 0.86) |

Token tworzy właściciel konta Expo (expo.dev → Access tokens); podawaj go zmienną `EXPO_TOKEN`
w poleceniu, nie zapisuj w `eas.json` ani w repozytorium.

## Kiedy eas, a kiedy inny program

- **eas** — aplikacja Expo lub React Native: budowa iOS, budowa w chmurze bez lokalnego SDK, wysyłka
  do sklepów, aktualizacje OTA.
- **expo-nowy** — założenie projektu i lokalne polecenia `expo` (eksport web, `prebuild` Androida).
- **capacitor** — aplikacja web opakowana w WebView, budowa APK lokalnie przez Gradle.
- **fastlane** — wysyłka i metadane sklepów dla projektów spoza Expo (natywne, Flutter).
- **rcodesign** — podpis i notaryzacja plików Apple z Linuksa, bez usług Expo.

## Przepisy

### Wersja i stan logowania

```bash przepis
# opcja-spoza-pomocy: --version — flaga wspólna poleceń oclif, wynik sprawdzony 10.10.2026
eas --version
if eas whoami > who.txt 2>&1; then echo zalogowany; else echo "kod $?"; fi
cat who.txt
# oczekiwane: eas-cli/24.12.1
# oczekiwane: kod 1
# oczekiwane: Not logged in
```

W skryptach sprawdzaj `eas whoami` przed budową — bez konta każde polecenie chmurowe kończy się
błędem dopiero po zebraniu danych projektu.

### Diagnostyka projektu (bez konta)

```bash przepis
# limit: 180
export __UNSAFE_EXPO_HOME_DIRECTORY="$PWD/.expo-dom" EXPO_NO_TELEMETRY=1
expo-nowy aplikacja >/dev/null
cd aplikacja && git init -q
eas diagnostics 2>&1 | grep -E 'EAS CLI|expo:|workflow'
# oczekiwane: EAS CLI 24.12.1
# oczekiwane: expo: ~57.0.27
# oczekiwane: Project workflow: managed
```

Bez repozytorium git `diagnostics` urywa się błędem `git rev-parse`; EAS pakuje projekt według
gita (`.gitignore`, `.easignore`), więc przed `eas build` zrób `git init` i commit.

### Profile budowy w eas.json

```bash przepis
cat > eas.json <<'EOF'
{
  "cli": { "version": ">= 24.0.0", "appVersionSource": "remote" },
  "build": {
    "podglad": { "distribution": "internal", "android": { "buildType": "apk" } },
    "produkcja": { "autoIncrement": true }
  },
  "submit": { "produkcja": {} }
}
EOF
node -e 'const e=require("./eas.json"); console.log(Object.keys(e.build).join(","), e.build.podglad.android.buildType)'
# opcja-spoza-pomocy: --help — flaga wspólna poleceń oclif
eas build --help | grep -oE -- '--(local|profile|non-interactive)' | sort -u | tr '\n' ' '
# oczekiwane: podglad,produkcja apk
# oczekiwane: --local --non-interactive --profile
```

`buildType: apk` daje plik do instalacji z pominięciem sklepu; profil bez niego buduje AAB dla
Google Play. `appVersionSource: remote` zostawia numerację wersji serwerom Expo — z `autoIncrement`
nie trzeba ręcznie podbijać `versionCode` i `buildNumber`.

## Praca z kontem Expo

```bash przepis-bez-uruchomienia
# powód: wymaga tokenu konta Expo (EXPO_TOKEN) i sieci
EXPO_TOKEN=... eas build -p android --profile podglad --non-interactive --json
EXPO_TOKEN=... eas build -p ios --profile produkcja --non-interactive
```

```bash przepis-bez-uruchomienia
# powód: wymaga konta Expo, konta Google Play (klucz usługi JSON) albo Apple (klucz App Store Connect API)
EXPO_TOKEN=... eas submit -p android --latest --profile produkcja --non-interactive
EXPO_TOKEN=... eas submit -p ios --latest --non-interactive
```

```bash przepis-bez-uruchomienia
# powód: wymaga konta Expo i paczki expo-updates w projekcie
EXPO_TOKEN=... eas update --branch produkcja --message "Poprawka koszyka" --non-interactive
```

- Pierwsza budowa iOS wymaga poświadczeń Apple (certyfikat dystrybucyjny, profil) — w trybie
  `--non-interactive` muszą już istnieć na koncie Expo albo w `credentials.json`; inaczej budowa
  przerywa się z prośbą o tryb interaktywny.
- `--local` buduje na tej maszynie: Android wymaga SDK i dużo czasu CPU, iOS jest niemożliwy (macOS).
  Do lokalnego APK lepiej `expo prebuild` i Gradle (skill `expo-nowy`).
- `eas update` zmienia tylko JavaScript i zasoby; zmiana kodu natywnego lub wtyczki wymaga nowej budowy.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `An Expo user account is required` | brak logowania i `EXPO_TOKEN` | token od właściciela konta w zmiennej |
| `git rev-parse … exited with non-zero code: 128` | projekt poza repozytorium git | `git init` i commit |
| `EACCES … /.expo` przy `npx expo` | dom konta tylko do odczytu | `__UNSAFE_EXPO_HOME_DIRECTORY` na katalog zapisywalny |
| budowa czeka w kolejce dziesiątki minut | darmowy plan Expo | plan płatny albo `--local` dla Androida |
| sklep odrzuca numer wersji | ręczne `versionCode` w app.json | `appVersionSource: remote` i `autoIncrement` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `eas` · danaco-id-1249 · plik `SKILL.md`
