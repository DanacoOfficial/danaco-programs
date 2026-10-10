---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/sklep-i-integracje.md
temat: "Ikony, zrzuty do sklepu, emulator, adb, fastlane, bubblewrap: kiedy które i jak z nimi współpracować"
---

# Sklep i integracje z innymi programami

## Kiedy czytać ten plik

Gdy aplikacja jest gotowa i trzeba: sprawdzić ją na urządzeniu, przygotować ikony i zrzuty do sklepu,
wysłać wydanie lub zdecydować, czy Flutter w ogóle jest właściwym narzędziem. Nazwy programów to
polecenia katalogu; przed pierwszym użyciem w sesji przeczytaj ich `opis` (MCP `danaco-programy`).

## Mapa

| Potrzeba | Program | Uwaga |
|---|---|---|
| instalacja APK, logcat, zrzut ekranu telefonu, `apksigner`, `aapt2`, `zipalign` | `adb` | kontrola gotowego pliku: `scripts/kontrola-apk.sh` z paczki `adb` |
| uruchomienie aplikacji bez telefonu, zrzuty z emulatora, drzewo interfejsu, dotyk | `android-emulator` | strefa środowisk; sesja znika po `stop` — zrzuty pobierz wcześniej |
| AAB: walidacja, uniwersalny APK, rozmiar pobrania na urządzenie | `bundletool` | liczy realny rozmiar, który zobaczy użytkownik |
| podgląd i nagranie ekranu prawdziwego telefonu | `scrcpy` | tylko z urządzeniem |
| ikony aplikacji i znak | `danaco-ikona`, paczka `budowanie-marki` | ikona to znak, nie widżet; test czytelności 48 i 16 px |
| zrzuty do Google Play i App Store (ekran w ramce, napis, rozmiar sklepu) | `open-screenshot-generator` | wejściem są zrzuty z emulatora lub złote zrzuty |
| wydanie wielokrokowe i powtarzalne (wersja, budowa, wysyłka do Play) | `fastlane` | jednorazowa budowa to `flutter build` |
| PWA bez kodu natywnego | `bubblewrap` | gdy aplikacja jest stroną, Flutter nie jest potrzebny |
| aplikacja z istniejącej strony w WebView | `capacitor` (`capacitor-assets` robi ikony) | |
| Dart wołający Rust | `flutter_rust_bridge_codegen` | |
| React Native / iOS w chmurze | `expo-nowy`, `eas` | iOS z tego serwera tylko przez `eas` |
| maszynowa ocena zrzutu | `python-ocena` (`ocena-ekranu.py --rodzaj aplikacja`) | patrz `zlote-zrzuty.md` |
| testy z urządzeniem (YAML) | `maestro` (dział testy) | wymaga emulatora z `android-emulator` |
| wzorce wyglądu | `wzorce-przegladaj` (kategoria `interfejsy-aplikacji`, 46 wzorców, 2 arkusze) | przed pracą wizualną |
| standard jakości wyglądu | `brief` wzorców jakości: marka Nexusa, Nexus Home, e-kancelaria | rozpracuj metodę, nie kopiuj układu |

## Ikony aplikacji

Ikona adaptacyjna Androida to warstwa pierwszego planu (108×108 dp, znak mieści się w środkowych
66×66 dp) i warstwa tła; system przycina do koła, kwadratu lub „squircle”. Znak projektujesz tak, by
znosił każde przycięcie i czytał się w 48 px. W projekcie Flutter pliki leżą w
`android/app/src/main/res/mipmap-*` i `drawable`; pakiet `flutter_launcher_icons` robi komplet z jednego
PNG 1024 px, ale wymaga pobrania z sieci (sprawdź `flutter pub add --offline`). Bez pakietu skorzystaj
z `capacitor-assets` (generuje te same gęstości z jednego logo) i skopiuj katalogi `mipmap-*`.

## Zrzuty do sklepu

1. Zrób zrzuty z emulatora (`android-emulator`) albo użyj złotych zrzutów w rozdzielczości fizycznej
   (gęstość 2,625–3,0), nie miniatur.
2. Wejście do `open-screenshot-generator`: ekran, napis (jedno zdanie korzyści, nie nazwa funkcji),
   rozmiar sklepu. Pięć–osiem zrzutów: pierwszy pokazuje rdzeń produktu, reszta po jednej korzyści.
3. Napisy po polsku z polskimi znakami; kolor tła zrzutu z koncepcji, nie losowy gradient.

## Przepływ: od wydania do urządzenia

```text
flutter --no-version-check build appbundle --release            # do sklepu
bundletool …                                                     # walidacja i rozmiar na urządzenie
flutter --no-version-check build apk --release --split-per-abi  # poza sklepem
apksigner verify --print-certs build/app/outputs/flutter-apk/app-arm64-v8a-release.apk
```

Szczegóły podpisu: `android-wydanie.md`; rozmiar i próg: `budowa-i-rozmiar.md`.

## Kiedy NIE flutter

- Strona z treścią i SEO: `hugo`, `zola`, `vite` (Flutter web nie jest indeksowalnym HTML).
- Aplikacja, która jest stroną: `bubblewrap` (TWA, kilkanaście sekund) albo `capacitor`.
- Zespół zna React i potrzebuje iOS z chmury: `expo-nowy` + `eas`.
- Prosta aplikacja bez wymagań natywnych i bez własnego interfejsu: PWA wystarczy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/sklep-i-integracje.md`
