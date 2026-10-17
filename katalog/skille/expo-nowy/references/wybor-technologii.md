---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/wybor-technologii.md
temat: "Wybór: expo-nowy, flutter, capacitor, eas i odesłania do innych programów"
---

# Kiedy expo-nowy, a kiedy inny program

## Kiedy czytać ten plik

Na początku projektu, gdy zlecenie nie przesądza technologii, i gdy trzeba odesłać do `flutter`, `capacitor`, `eas`, `playwright`, `lighthouse` albo narzędzi APK.

Wybór robisz raz, na początku. Zmiana technologii w połowie to przepisanie interfejsu.

| Potrzeba | Wybór | Dlaczego |
|---|---|---|
| nowa aplikacja z natywnym wyglądem i zachowaniem (listy, gesty, nawigacja systemowa), zespół zna TypeScript/React | **expo-nowy** | komponenty natywne, jeden kod na Android, iOS i web, szybki podgląd web |
| aplikacja z własnym, w pełni rysowanym interfejsem (animacje, niestandardowe kontrolki), język Dart | `flutter` (paczka wiodąca dziedziny `mobilne`) | silnik rysuje każdy piksel, identyczny wygląd na platformach, złote zrzuty |
| istniejąca strona lub aplikacja web ma stać się aplikacją sklepową | `capacitor` | opakowanie WebView, kod webowy bez przepisywania |
| PWA pod publicznym adresem HTTPS do Google Play | `bubblewrap` | TWA, najlżejsza droga |
| budowa iOS, wysyłka do sklepów, aktualizacje OTA | `eas` | konto Expo i chmura; iOS nie zbuduje się na tym serwerze |
| strona treściowa lub sklep z SEO | `hugo`, `zola`, `vite` | wersja web Expo to aplikacja jednostronicowa (1,1 MB JS), nie strona |
| aplikacja z formularzami i listami, tylko web | `vite` + React | bez narzutu React Native |

## expo-nowy vs flutter w praktyce

| Kryterium | expo-nowy | flutter |
|---|---|---|
| język | TypeScript | Dart |
| wygląd | komponenty platformy; styl własny przez tokeny | własny, identyczny wszędzie |
| podgląd bez urządzenia | wersja web w przeglądarce, zrzuty `playwright` | złote zrzuty w teście, `-d web-server` |
| testy | `jest`, RNTL (role, etykiety) | `flutter test`, `meetsGuideline` |
| APK release, jedna architektura | ok. 6 min, patrz `android-apk.md` | `flutter build apk`, patrz skill `flutter` |
| iOS | `eas build` | maszyna z macOS lub chmura |
| ekosystem pakietów | npm (ogromny, jakość różna) | pub.dev |

Reguła decyzyjna: istnieje kod webowy lub zespół React → Expo; interfejs ma być rysowany po swojemu
i identyczny wszędzie, albo Dart jest wymogiem → Flutter. Gdy zlecenie tego nie przesądza, a ma być Android
+ iOS + web z jednym kodem i natywnym zachowaniem — Expo.

## Co jest gdzie (nie dubluj, odsyłaj)

| Zadanie | Gdzie |
|---|---|
| zrzuty i ocena wizualna wersji web | skill `playwright` (`ocena-wizualna.mjs`, `references/petla-wzroku.md`) |
| wydajność i Core Web Vitals wersji web | `lighthouse`, `lhci` |
| kontrola jakości kodu przed oddaniem | `danaco-quality-check` (tsc, lint, formatowanie) |
| kontrola, podpis i instalacja APK | `adb` (`aapt2`, `apksigner`), `bundletool` dla AAB |
| emulator Androida | `android-emulator` |
| ikony i zrzuty do sklepu, fastlane | skill `flutter` `references/sklep-i-integracje.md` (te same narzędzia), `fastlane` |
| wymagany podpis własnym kluczem i wydanie | `android-apk.md` i skill `adb` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/wybor-technologii.md`
