---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/diagnoza.md
temat: "Diagnoza: objaw, przyczyna, naprawa dla Expo, Metro, Gradle, testów"
---

# Diagnoza: objaw, przyczyna, naprawa

## Kiedy czytać ten plik

Gdy coś nie działa: eksport web, Metro, test, `tsc`, Gradle, ciemny motyw lub zakładki zachowują się inaczej, niż oczekujesz.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EACCES: permission denied, mkdir '…/.expo'` | dom konta tylko do odczytu | `export __UNSAFE_EXPO_HOME_DIRECTORY="$TMPDIR/expo-dom"` |
| biała strona web po wdrożeniu pod podkatalogiem | ścieżki zasobów absolutne | `experiments.baseUrl` w `app.json` (np. `"/aplikacja"`) |
| ciemny motyw nie działa | `userInterfaceStyle: "light"` albo brak `expo-system-ui` na Androidzie | `"automatic"`, `npx expo install expo-system-ui`, nowy prebuild |
| tytuł nagłówka niewidoczny w ciemnym motywie | brak `headerTitleStyle.color` | ustaw w `screenOptions` |
| zakładki mają 32 px wysokości | ukryte ikony, brak minimalnej wysokości | `tabBarItemStyle: { minHeight: 48 }`, etykieta z `paddingVertical` |
| `You are passing an array of styles to a child of <Slot>` | `Link asChild` + tablica stylów | `StyleSheet.flatten` |
| test „Unable to find … label” na stanie ładowania | `await render` opróżnił obietnice | źródło, które nie odpowiada |
| `ERESOLVE` przy instalacji dev-zależności | `react-test-renderer` w wersji niezgodnej z reactem | dokładna wersja reacta z projektu |
| `Cannot find name 'describe'` w `tsc` | brak `types: ["jest"]` | dopisz w `tsconfig.json` |
| `expo install --check` kod 1 | niezgodne wersje | `expo install --fix` |
| `expo install pakiet` wisi lub pada | brak dostępu do sieci npm | sprawdź sieć (`npm view expo version`); offline instaluj tylko z pamięci podręcznej |
| Gradle: `Failed to install … ndk;27.1.12297006` | RN 0.86 wymaga NDK 27.1, na serwerze 28.2, SDK tylko do odczytu | `ndkVersion=28.2.13676358` w `android/gradle.properties` (robi `expo-apk.sh`) |
| Gradle: `The SDK directory is not writable` | próba doinstalowania komponentu | wersje z SDK serwera; nie instaluj nowych |
| Gradle: `Process 'command 'node'' finished with non-zero exit value 1` | uszkodzony `gradle.properties` (linia bez znaku nowej linii) | każdy wpis w osobnym wierszu |
| `Task :app:createBundleReleaseJsAndAssets` pada, w logu `Unable to resolve module` | brak pakietu w `node_modules` albo zła ścieżka importu | `npx expo export --platform android` pokaże ten sam błąd w kilka sekund |
| `assembleRelease` trwa ponad 10 minut i zjada rdzenie | cztery architektury, kompilacja C++ | `-PreactNativeArchitectures=arm64-v8a`, `ciezka-proba.sh` |
| APK 80 MB | cztery architektury w jednym pliku | jedna architektura (APK) albo AAB do sklepu |
| ostrzeżenie `userInterfaceStyle: Install expo-system-ui` | j.w. | j.w. |
| po `prebuild` zmiany ręczne w `android/` zniknęły | `prebuild --clean` je nadpisuje | wtyczka konfiguracji w `app.json` |
| `npm audit` pokazuje dziesiątki podatności | zależności narzędzi deweloperskich | nie uruchamiaj `audit fix --force` |
| port Metro zajęty (`8081`) | cudzy serwer | `expo start --port <inny>`; własny serwer zatrzymuj po PID |
| zrzut web ma wąski pasek zamiast pełnej szerokości | viewport playwright bez `width: 390` | użyj `scripts/zrzuty-ekranow.cjs` |

## Szybkie ustalenie, gdzie jest błąd

1. Logika i walidacja → `jest` (2 s).
2. Typy → `tsc --noEmit`.
3. Pakiet JS się buduje → `expo export --platform android` (bez Gradle, sekundy) — błędy bundlowania
   widać bez 6 minut budowy natywnej.
4. Układ i wygląd → zrzuty web.
5. Błąd natywny (kompilacja, Gradle) → log `android/build-expo-apk.log`, szukaj pierwszego `FAILED` i
   `What went wrong`. Ostrzeżenia `w:` w Kotlinie ignoruj.
6. Błąd dopiero na urządzeniu → emulator (`android-emulator`) i `adb logcat` (skill `adb`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/diagnoza.md`
