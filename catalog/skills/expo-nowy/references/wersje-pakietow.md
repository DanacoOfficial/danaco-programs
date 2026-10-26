---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/wersje-pakietow.md
temat: "Wersje pakietów: expo install --check i --fix, typowe błędy wersji"
---

# Wersje pakietów: typowe błędy i `expo install --check`

## Kiedy czytać ten plik

Przed dodaniem pakietu, po błędzie „Invalid hook call”, `TurboModuleRegistry` albo `ERESOLVE`, oraz przed budową: `expo install --check`.

Expo SDK ma ściśle dobrane wersje swoich pakietów i bibliotek natywnych (`react-native-screens`,
`react-native-safe-area-context`, `expo-*`). Zła wersja kończy się czerwonym ekranem na urządzeniu,
błędem kompilacji natywnej albo cichym zachowaniem „nie działa”. Model Claude instaluje pakiety `npm install`
i zna wersje z czasów starszego SDK. Reguła jest jedna: **pakiety dokładasz przez `expo install`**.

## Polecenia

| Polecenie | Co robi | Kod wyjścia |
|---|---|---|
| `npx expo install pakiet …` | instaluje wersję zgodną z SDK projektu (sieć npm) | 0 / błąd npm |
| `npx expo install --check` | porównuje **zainstalowane** wersje z oczekiwanymi dla SDK, nic nie zmienia | 0 gdy zgodne, **1** gdy są niezgodne |
| `npx expo install --fix` | instaluje oczekiwane wersje dla niezgodnych | 0 |
| `npx expo config --type public --json` | konfiguracja po scaleniu `app.json` | 0 |

`--check` czyta `node_modules`, nie `package.json`: po ręcznej zmianie numeru w `package.json` bez
instalacji zgłosi „up to date”. Dowód z serwera (10.10.2026): po `npm install expo-status-bar@2.0.0`
`--check` wypisał `expo-status-bar@2.0.0 - expected version: ~57.0.1` i zwrócił kod 1; `--fix`
przywrócił `~57.0.1`.

## Błędy, które wystąpiły przy budowie tej paczki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ERESOLVE … peer react@"^19.3.0" from react-test-renderer@19.3.0` | `react-test-renderer` bez wersji bierze najnowszą, a projekt ma react 19.2.3 | `react-test-renderer@19.2.3` (wersja reacta z projektu) |
| `You are passing an array of styles to a child of <Slot>` | `Link asChild` z tablicą stylów | `StyleSheet.flatten([...])` |
| ostrzeżenie „userInterfaceStyle: Install expo-system-ui” przy prebuild | `"userInterfaceStyle": "automatic"` na Androidzie bez pakietu | `npx expo install expo-system-ui` |
| `EACCES … mkdir '…/.expo'` | dom konta tylko do odczytu | `__UNSAFE_EXPO_HOME_DIRECTORY` na katalog zapisywalny |
| ostrzeżenie o `sharp-cli ^5.2.0` | globalny `sharp-cli` 6 | nieszkodliwe; `EXPO_IMAGE_UTILS_NO_SHARP=1` |
| `Cannot find module 'expo-router/entry'` | `expo-router` niezainstalowany, a `main` ustawione | `npx expo install expo-router` |

## Typowe błędy wersji w ogóle

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dwa `react` w `npm ls react` → „Invalid hook call” | pakiet z własnym `react` | `npm ls react`; ujednolić; w `package.json` `overrides` |
| `RNCSafeAreaProvider` / „Tried to register two views with the same name” | dwie wersje `react-native-safe-area-context` | `npx expo install --fix`, `npm dedupe` |
| `TurboModuleRegistry.getEnforcing(...): 'X' could not be found` | moduł natywny bez nowej budowy (w Expo Go lub starym APK) | zbuduj aplikację od nowa (`prebuild`, APK) |
| `Unable to resolve module` po dodaniu pakietu | brak restartu Metro albo pakiet tylko dla jednej platformy | `expo start --clear`; sprawdź `.web.js`/`.native.js` |
| `npm audit` zgłasza 28 podatności po instalacji | zależności deweloperskie narzędzi Expo | nie wykonuj `npm audit fix --force` — zepsuje wersje SDK |
| `jest` nie przekształca pakietu | pakiet w ESM/Flow poza listą presetu | `transformIgnorePatterns` w konfiguracji jest |

## Aktualizacja SDK

Nowy SDK to osobny, planowany krok: `npx expo install expo@^58.0.0 --fix`, potem `expo install --check`,
`prebuild --clean` i pełna budowa. Nie aktualizuj SDK w trakcie zadania, które go nie dotyczy. Czytaj
informacje o wydaniu na `docs.expo.dev` (przy dostępie do sieci); `AGENTS.md` w szablonie wprost
ostrzega, że API Expo zmieniają się w każdym SDK, więc nie ufaj pamięci.

## Wersje w szablonie `expo-nowy` (10.10.2026)

expo 57.0.27, react-native 0.86.3, react 19.2.3, react-native-web ^0.21.2, TypeScript ~6.0.3.
Po `szkielet-aplikacji.sh`: expo-router ~57.0.25, react-native-screens ~4.26.0,
react-native-safe-area-context ~5.7.0, jest-expo ~57.0.5, `@testing-library/react-native` ^14.1.0.
Odczytaj aktualne wartości z `package.json` projektu zamiast ufać tej tabeli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/wersje-pakietow.md`
