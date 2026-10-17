---
name: flutter
description: "Prowadzi aplikację mobilną we Flutterze 3.47.5 (Dart 3.13.4) od koncepcji ekranu do podpisanego APK i AAB tak, by nie wyglądała jak szablon: koncepcja przed kodem, motyw Material 3 z tokenami i kolorem marki, tryb ciemny, komponenty i stany (ładowanie, pusty, błąd), dostępność (semantyka, cele dotyku 48 dp, kontrast, skala tekstu 200%), testy widżetów i złote zrzuty matchesGoldenFile z prawdziwym krojem jako ocena wyglądu (zrzuty się ogląda), kontrola kodu interfejsu, flutter build apk i appbundle z pomiarem rozmiaru (--analyze-size) i podpisem kluczem przesyłania, wersja web z --base-href, ikony i zrzuty do sklepu. Używaj zawsze, gdy zadanie brzmi: zrób aplikację mobilną we Flutterze, zaprojektuj ekran aplikacji, motyw i tryb ciemny Fluttera, testy widżetów albo złote zrzuty, zbuduj APK lub AAB, ile waży aplikacja, podpisz wydanie Androida, wersja web aplikacji Flutter, także gdy użytkownik nie wymienia Fluttera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0940
  program: flutter
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "3.47.5"
---

# flutter — aplikacje mobilne, które nie wyglądają jak szablon

Flutter rysuje cały interfejs własnym silnikiem, więc aplikacja wygląda tak samo wszędzie, a o tym, jak
wygląda, decydujesz Ty, nie biblioteka. Model Claude pisze z głowy poprawny kod: `fromSeed(Colors.blue)`,
lista kart, kółko ładowania, `flutter build`. Taka aplikacja się kompiluje i nie ma charakteru, a jej wady
(przepełnienia przy powiększonym piśmie, ściśnięte przyciski, słaby kontrast w trybie ciemnym, 44 MB
w jednym APK) wychodzą dopiero u użytkownika. Ta paczka uczy pętli z pomiarem: **koncepcja → tokeny →
komponenty i stany → złote zrzuty obejrzane → dostępność w teście → budowa z liczbami**.

Ogólną wiedzę o wyglądzie (typografia, siatka, kolor APCA, ruch) ma `tailwindcss`, o wzorcach jakości
`wzorce-przegladaj`, o ocenie maszynowej zrzutu `python-ocena` — odsyłam, nie powtarzam.

## Jak myśleć o zadaniu

1. **Przegląd wzorców, potem koncepcja.** `wzorce-przegladaj arkusz -k interfejsy-aplikacji --arkuszy 3`,
   Read na każdy PNG, trzy cechy i trzy banały na piśmie. Rdzeń produktu w jednym zdaniu, jedna akcja
   główna, trzy kierunki różniące się ideą (`references/koncepcja-ekranu.md`).
2. **Wygląd żyje w tokenach.** Kolor, krój, odstępy w `lib/motyw/`; ekrany ich nie powtarzają. Tryb
   ciemny to osobna para kolorów z tego samego odcienia, nie odwrócenie (`references/motyw-i-tokeny.md`).
3. **Ekran to czysta funkcja stanu.** `sealed class` z czterema stanami (dane, ładowanie, pusty, błąd);
   każdy dostaje własny zrzut (`references/komponenty-i-stany.md`).
4. **Zrzut jest dowodem, test z prostokątami nim nie jest.** `flutter test` domyślnie rysuje każdy krój
   prostokątami; krój ładujesz w `test/flutter_test_config.dart`. Potem 4 warianty (jasny, ciemny,
   skala 200%, 320 px) i **oglądanie PNG narzędziem Read** (`references/zlote-zrzuty.md`).
5. **Dostępność mierzysz w teście**: `meetsGuideline` dla celów dotyku, nazw i kontrastu w obu trybach
   (`references/dostepnosc.md`).
6. **Rozmiar mierzysz, nie zgadujesz**: AAB do sklepu, `--split-per-abi` poza sklepem, `--analyze-size`
   (`references/budowa-i-rozmiar.md`), podpis kluczem przesyłania (`references/android-wydanie.md`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `flutter` → nakładka na SDK `/danaco-nexus/danaco-programs/kod/flutter` (stable 3.47.5, Dart 3.13.4) |
| Android | SDK `kod/android/sdk` (build-tools 35/36, android-36, NDK 28.2), JDK 21 |
| zapis | SDK tylko do odczytu; nakładka zakłada warstwę zapisu konta (`references/android-wydanie.md`) |
| pamięć pub | `PUB_CACHE=/danaco-nexus/danaco-cache/packages/pub`; `create --offline`, nowe pakiety wymagają sieci |
| kroje | `/danaco-nexus/danaco-programs/zasoby/kroje` (np. `Figtree[wght].ttf`, 62 KB, polskie znaki) |
| urządzenia | brak; zrzuty ekranu aplikacji: złote zrzuty, emulator przez `android-emulator`; web: `-d web-server` |
| czasy szablonu | `create` 4 s, `analyze` 5–30 s, 14 testów ze zrzutami 4 s |

Ciężkie operacje (budowa APK i AAB) puszczaj przez `ciezka-proba.sh` albo z `nice -n 10` i `timeout`,
jedna naraz. Dodaj `--no-version-check`.

## Kiedy flutter, a kiedy inny program

| Potrzeba | Wybór |
|---|---|
| jedna aplikacja interaktywna z własnym interfejsem na Androida i web | **flutter** |
| nowa aplikacja w React Native, iOS przez chmurę | `expo-nowy`, `eas` |
| istniejąca strona jako aplikacja | `capacitor`; PWA do Google Play: `bubblewrap` |
| strona treściowa lub sklep (SEO) | `hugo`, `zola`, `vite` |
| sam Dart bez interfejsu | `dart` |
| kontrola i podpis gotowego APK | `adb` (aapt2, apksigner), `bundletool` dla AAB |
| ikony i zrzuty do sklepu, emulator, wydania | `references/sklep-i-integracje.md` |

## Przepływ w skrócie

| # | Krok | Plik |
|---|---|---|
| 0 | przegląd wzorców, 3 cechy i 3 banały | `references/koncepcja-ekranu.md` |
| 1 | karta koncepcji (rdzeń, akcja, kolor, krój, ton) | `references/koncepcja-ekranu.md` |
| 2 | `scripts/szkielet-ekranu.sh KATALOG` | `references/przeplyw-pracy.md` |
| 3 | tokeny i motyw, kontrast liczony | `references/motyw-i-tokeny.md` |
| 4 | komponenty, cztery stany, układ odporny na skalę tekstu | `references/komponenty-i-stany.md` |
| 5 | `scripts/zrzuty-zlote.sh`, arkusz, oglądanie, osiem pytań | `references/zlote-zrzuty.md` |
| 6 | testy dostępności | `references/dostepnosc.md` |
| 7 | `scripts/kontrola-kodu-ui.py`, `analyze`, lista przed oddaniem | `references/bledy-typowe-agenta.md` |
| 8 | budowa, `scripts/rozmiar-apk.sh`, podpis | `references/budowa-i-rozmiar.md`, `references/android-wydanie.md` |
| 9 | ikony, zrzuty sklepu, emulator | `references/sklep-i-integracje.md` |

## Przepisy

### Szkielet z testami zrzutów i dostępności

```bash przepis
# limit: 600
# opcja-spoza-pomocy: --no-version-check — opcja globalna flutter (flutter -h -v), sprawdzona 10.10.2026
D=$(mktemp -d); trap 'rm -rf "$D"' EXIT
$SKILL_DIR/scripts/szkielet-ekranu.sh "$D/rachunki" 2>&1 | tail -1 | grep -o 'gotowe'
cd "$D/rachunki"
nice -n 10 flutter --no-version-check analyze 2>&1 | grep -o 'No issues found!'
python3 -I $SKILL_DIR/scripts/kontrola-kodu-ui.py . 2>&1 | grep -o 'uwag: 0'
$SKILL_DIR/scripts/zrzuty-zlote.sh . | grep -c 'pulpit_.*\.png'
nice -n 10 flutter --no-version-check test 2>&1 | grep -o 'All tests passed!'
# oczekiwane: gotowe
# oczekiwane: No issues found!
# oczekiwane: uwag: 0
# oczekiwane: 11
# oczekiwane: All tests passed!
```

Szablon ma trzy pliki motywu i komponentów, ekran w czterech stanach, 11 złotych zrzutów i testy
dostępności w obu trybach; `--empty` zostawia projekt bez licznika kliknięć.

### Kontrola kodu interfejsu łapie typowe wady agenta

```bash przepis
# limit: 120
D=$(mktemp -d); trap 'rm -rf "$D"' EXIT; mkdir -p "$D/lib"
printf '%s\n' "import 'package:flutter/material.dart';" \
  "Widget zly(BuildContext c) {" "  final kwotaZł = 5;" \
  "  return GestureDetector(onTap: () {}, child: Container(" \
  "    color: const Color(0xFF123456), padding: const EdgeInsets.all(13)," \
  "    child: Text('Tekst tutaj \$kwotaZł', style: const TextStyle(fontSize: 17))));" "}" > "$D/lib/zly.dart"
kod=0; python3 -I $SKILL_DIR/scripts/kontrola-kodu-ui.py "$D" > "$D/w.tsv" 2>/dev/null || kod=$?
cut -f2 "$D/w.tsv" | sort -u | tr '\n' ' '; echo
echo "kod $kod"
# oczekiwane: dotyk-bez-semantyki identyfikator-nie-ascii kolor-poza-tokenami odstep-nie-z-siatki rozmiar-pisma-wprost tekst-zastepczy
# oczekiwane: kod 1
```

### Kontrola jakości: uwagi `info` a ostrzeżenia

```bash przepis
# limit: 300
# opcja-spoza-pomocy: --no-version-check — opcja globalna flutter (flutter -h -v), sprawdzona 10.10.2026
nice -n 10 flutter --no-version-check create --offline --platforms=web --empty proj >/dev/null && cd proj
printf "import 'dart:math';\nvoid f() { print('x'); }\n" > lib/pomoc.dart
# opcja-spoza-pomocy: --no-fatal-infos — flutter analyze --help: --[no-]fatal-infos
# opcja-spoza-pomocy: --no-fatal-warnings — flutter analyze --help: --[no-]fatal-warnings
if flutter --no-version-check analyze > a.txt 2>&1; then echo "kod 0"; else echo "kod $?"; fi
grep -oE "warning • Unused import|info • Don't invoke 'print'" a.txt | sort -u
flutter --no-version-check analyze --no-fatal-infos --no-fatal-warnings >/dev/null 2>&1 && echo "bez fatalnych: kod 0"
# oczekiwane: kod 1
# oczekiwane: warning • Unused import
# oczekiwane: info • Don't invoke 'print'
# oczekiwane: bez fatalnych: kod 0
```

Warunek oddania: błędy i ostrzeżenia = 0 (`flutter analyze --no-fatal-infos` z kodem 0). Formatowanie:
`dart format --output=none --set-exit-if-changed .`; poprawki: `dart fix --apply`.

### Budowa web pod podkatalog

```bash przepis
# limit: 600
# opcja-spoza-pomocy: --no-version-check — opcja globalna flutter (flutter -h -v), sprawdzona 10.10.2026
nice -n 10 flutter --no-version-check create --offline --platforms=web web_app >/dev/null && cd web_app
nice -n 10 flutter --no-version-check build web --release --base-href /aplikacja/ 2>&1 | grep -o 'Built build/web'
grep -o '<base href="/aplikacja/"' build/web/index.html
gzip -9c build/web/main.dart.js | wc -c | awk '{printf "main.dart.js po gzip: %.1f MB\n", $1/1048576}'
# oczekiwane: Built build/web
# oczekiwane: <base href="/aplikacja/"
# oczekiwane: main.dart.js po gzip:
```

`--base-href` jest obowiązkowe poza katalogiem głównym domeny — bez niego biała strona. Wersja web
pobiera silnik graficzny (realnie 2,1–3,5 MB po gzip przy pierwszym wejściu; serwer musi kompresować
`.wasm` i `.js`), dlatego dla stron z treścią wybieraj `hugo`, `zola`, `vite`.

## Zrzuty ekranu: co jest dowodem

Sama udana kompilacja nie dowodzi, że ekran się rysuje. Dowodem są: złoty zrzut z załadowanym krojem
(`flutter_test_config.dart`), obejrzany Read-em; zrzut z emulatora (`android-emulator`) dla
rzeczywistego renderowania na Androidzie; zrzut wersji web przez `chrome` lub `playwright`. Zrzut
nieoglądnięty nie istnieje.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zrzut ma prostokąty zamiast liter | test nie ładuje kroju | `references/zlote-zrzuty.md` |
| `Illegal character` w kodzie | polska litera w identyfikatorze | nazwa ASCII |
| `flutter analyze` kod 1 przy samych `info` | każda uwaga fatalna | `--no-fatal-infos` |
| `RenderFlex overflowed` przy 320 px lub skali 200% | układ bez planu na wąski ekran | `references/komponenty-i-stany.md` |
| biała strona po wdrożeniu web | brak `--base-href` | `--base-href /ścieżka/` |
| `Cannot find Chrome executable` | inna nazwa przeglądarki | `CHROME_EXECUTABLE=/danaco-nexus/danaco-programs/bin/chrome` |
| błędy Gradle, NDK, uprawnień przy APK | zapis w SDK, pamięć Gradle | `references/android-wydanie.md` |
| APK 44 MB | trzy architektury w jednym pliku | AAB lub `--split-per-abi` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przeplyw-pracy.md` | na początku zadania: kolejność kroków, decyzje, pętla zrzut–pomiar–poprawa |
| `references/koncepcja-ekranu.md` | przed kodem: rdzeń, kierunki, karta, wnioski z przeglądu wzorców |
| `references/motyw-i-tokeny.md` | motyw, kolor marki, tryb ciemny, krój zmienny, zmierzone kontrasty |
| `references/komponenty-i-stany.md` | ekran w czterech stanach, układ odporny na skalę tekstu, zasady komponentów |
| `references/zlote-zrzuty.md` | testy złotych zrzutów, ładowanie kroju, osiem pytań do zrzutu, pomiar maszynowy |
| `references/dostepnosc.md` | semantyka, `meetsGuideline`, cele dotyku, skala tekstu |
| `references/budowa-i-rozmiar.md` | APK i AAB, `--analyze-size`, progi rozmiaru, odchudzanie |
| `references/android-wydanie.md` | podpis kluczem przesyłania, pamięć Gradle, warstwa zapisu SDK |
| `references/sklep-i-integracje.md` | ikony, zrzuty sklepu, adb, emulator, fastlane, bubblewrap, kiedy nie flutter |
| `references/bledy-typowe-agenta.md` | po pierwszej wersji ekranu: 25 błędów i lista przed oddaniem |
| `references/diagnoza.md` | objaw, przyczyna, naprawa |
| `references/przyklad-pulpit-rachunkow.md` | pełna pętla na jednym ekranie z obrotami |
| `scripts/szkielet-ekranu.sh` | założenie projektu z szablonu |
| `scripts/zrzuty-zlote.sh` | odświeżenie zrzutów i lista PNG |
| `scripts/arkusz-zrzutow.py` | jeden arkusz z podpisami do obejrzenia (przez `python-ocena`) |
| `scripts/kontrola-kodu-ui.py` | kontrola kodu: kolor, pismo, odstępy, semantyka, identyfikatory |
| `scripts/rozmiar-apk.sh` | rozmiary APK i AAB i rozbicie wagi z `--analyze-size` |
| `assets/szablon-ekranu/lib/motyw/tokeny.dart` | wzorzec tokenów: odstępy, promienie, kolory marki, kolory stanu (`ThemeExtension`) |
| `assets/szablon-ekranu/lib/motyw/motyw.dart` | wzorzec motywu jasnego i ciemnego, pismo z krojem zmiennym |
| `assets/szablon-ekranu/lib/komponenty/stany_ekranu.dart` | szkielet ładowania, stan pusty, stan błędu |
| `assets/szablon-ekranu/lib/komponenty/wiersz_rachunku.dart` | wiersz listy odporny na skalę tekstu, semantyka wiersza i akcji |
| `assets/szablon-ekranu/lib/ekrany/pulpit.dart` | ekran jako czysta funkcja stanu (`sealed class`, `switch`) |
| `assets/szablon-ekranu/lib/main.dart` | punkt wejścia z motywem jasnym i ciemnym |
| `assets/szablon-ekranu/test/flutter_test_config.dart` | ładowanie kroju przed testami: bez niego zrzuty są prostokątami |
| `assets/szablon-ekranu/test/pomoc/zrzut.dart` | warianty zrzutów (jasny, ciemny, skala 200%, 320 px, tablet) i kontrola przepełnień |
| `assets/szablon-ekranu/test/pulpit_zlote_test.dart` | złote zrzuty ekranu we wszystkich stanach |
| `assets/szablon-ekranu/test/dostepnosc_test.dart` | `meetsGuideline` w obu trybach i test akcji po nazwie semantycznej |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `SKILL.md`
