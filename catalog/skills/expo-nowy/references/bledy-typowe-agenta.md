---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/bledy-typowe-agenta.md
temat: "Błędy typowe agenta przy aplikacjach Expo i lista przed oddaniem"
---

# Błędy typowe agenta przy aplikacjach Expo

## Kiedy czytać ten plik

Po pierwszej wersji aplikacji, jako lista kontrolna przed oddaniem: 25 błędów, które model robi przy aplikacjach Expo.

Co model zwykle robi źle albo pomija, z naprawą. Przejrzyj po pierwszej wersji ekranu.

| # | Błąd | Dlaczego szkodzi | Naprawa |
|---|---|---|---|
| 1 | zostawia `App.tsx` i dodaje własną nawigację stanem (`useState('ekran')`) | brak adresów, przycisku „wstecz”, deep linków | `expo-router`, `src/app/` |
| 2 | `npm install pakiet` | wersja niezgodna z SDK, czerwony ekran | `npx expo install pakiet` |
| 3 | pisze API Expo z pamięci (`expo-app-loading`, `AppLoading`, `Constants.manifest`) | wycofane w nowych SDK | `AGENTS.md` szablonu: sprawdź `docs.expo.dev/versions/v57.0.0` albo kod w `node_modules` |
| 4 | kolory `#fff`, `#007AFF`, `#999` wprost w stylach | brak ciemnego motywu, kontrast 2,8:1 | tokeny i `useKolory()` |
| 5 | `userInterfaceStyle: "light"` zostaje z szablonu | ciemny motyw nigdy się nie włącza | `"automatic"` + `expo-system-ui` |
| 6 | emoji jako ikony i w tekstach interfejsu | różne na platformach, bez kontroli koloru | wektorowe ikony (`expo install @expo/vector-icons`) albo sam tekst |
| 7 | `TouchableOpacity` bez roli i etykiety | czytnik ekranu nie wie, co to jest | `Pressable` z `accessibilityRole` i `accessibilityLabel` |
| 8 | wysokość przycisku 36 | cel dotyku poniżej 48 | `minHeight: dotyk.minimum` |
| 9 | tylko stan „dane”; kółko ładowania bez opisu | użytkownik nie wie, co się dzieje | cztery stany, `komponenty-i-stany.md` |
| 10 | błąd jako `Alert.alert('Błąd')` | znika, nie wskazuje pola | komunikat przy polu z rolą `alert` |
| 11 | pusty `catch {}` albo `catch (e) { console.log(e) }` | błąd połknięty, użytkownik bez informacji | stan błędu w interfejsie |
| 12 | `ScrollView` + `map` dla długiej listy | cała lista w pamięci, zacina się | `FlatList` z `keyExtractor` |
| 13 | `style={[a, b]}` na dziecku `Link asChild` | błąd Slot, zepsuty styl | `StyleSheet.flatten` |
| 14 | plik pomocniczy w `src/app/` | staje się trasą | komponenty poza `src/app/` |
| 15 | liczby jako `useState<number>` dla `TextInput` | `NaN`, kasowanie pola | tekst w stanie, konwersja przy wysyłaniu |
| 16 | nie sprawdza wersji web „bo to aplikacja mobilna” | nie widzi, jak wygląda; oddaje nieobejrzane | `expo export --platform web` + zrzuty + Read |
| 17 | ogłasza „działa” po `tsc` | typy nie dowodzą wyglądu ani zachowania | jest + zrzuty obejrzane |
| 18 | `package` Androida zostaje `com.anonymous.*` | po publikacji nie do zmiany | `android.package` w `app.json` przed pierwszą budową |
| 19 | modyfikuje `android/` ręcznie | `prebuild` nadpisze | wtyczka konfiguracji w `app.json` |
| 20 | stała `height` paska zakładek | zjada margines systemowy | bez stałej wysokości, `minHeight` w elemencie |
| 21 | `console.log` w kodzie, hasła i klucze w `app.json` | wyciek, śmietnik w logach | `expo-constants` i zmienne `EXPO_PUBLIC_*` tylko dla wartości publicznych |
| 22 | `expo start` w tle bez zapisania PID, potem `pkill node` | zabija cudze procesy | `SERWER=$!`, `kill "$SERWER"`; do zrzutów statyczny eksport |
| 23 | buduje APK na pierwszym planie | ponad 10 minut, blokada sesji, 8+ wątków | `ciezka-proba.sh` w tle, `android-apk.md` |
| 24 | APK z kluczem debug wysyła do sklepu | sklep odrzuci | AAB przez `eas` albo własny keystore |
| 25 | „aplikacja z kursu”: niebieski, biała lista kart, „Witaj” | brak koncepcji | `koncepcja-aplikacji.md` przed kodem |

## Lista przed oddaniem

- [ ] przegląd wzorców zrobiony, karta koncepcji w notatce
- [ ] `tsc --noEmit` kod 0, `jest` kod 0
- [ ] `kontrast-tokenow.py` — par poniżej progu: 0
- [ ] `kontrola-kodu-ui.py` — uwag: 0
- [ ] zrzuty w obu motywach obejrzane Read-em, osiem pytań z `podglad-web-i-zrzuty.md` odpowiedziane
- [ ] `zrzuty-ekranow.cjs` — usterek: 0; stany błąd i pusty obejrzane
- [ ] `expo install --check` — „Dependencies are up to date”
- [ ] `android.package`, `name`, `slug`, `scheme`, ikony w `app.json` ustawione świadomie
- [ ] APK zbudowany, rozmiar i podpis zmierzone, klucz debug wskazany w raporcie

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/bledy-typowe-agenta.md`
