---
name: expo-nowy
description: "Prowadzi aplikację mobilną Expo SDK 57 (React Native 0.86, TypeScript, expo-router) od koncepcji do zmierzonego APK tak, by nie wyglądała jak szablon: przegląd wzorców i karta koncepcji przed kodem, ekrany i nawigacja plikowa, motyw jasny i ciemny z tokenów z liczonym kontrastem, formularze z walidacją, stany ładowania, pusty i błędu, dostępność (role, etykiety, cele dotyku 48), testy jest i @testing-library/react-native z kodem wyjścia, podgląd przez expo export web i zrzuty playwright w 390 px oglądane Read-em, prebuild Android i lokalna budowa APK z pomiarem czasu i rozmiaru, typowe błędy wersji pakietów (expo install --check). Używaj zawsze, gdy zadanie brzmi: zrób aplikację mobilną w React Native lub Expo, ekran aplikacji, formularz w aplikacji, ciemny motyw, testy aplikacji Expo, zbuduj APK, ile waży aplikacja, błąd wersji pakietu Expo, także gdy użytkownik nie wymienia Expo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1250
  program: expo-nowy
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "Expo SDK 57.0.27"
---

# expo-nowy — aplikacje Expo, które nie wyglądają jak szablon

`expo-nowy <katalog>` kopiuje szablon z zainstalowanymi zależnościami (expo 57.0.27, react-native 0.86.3,
react 19.2.3, react-native-web, TypeScript 6) i ustawia nazwę oraz `slug`. To pusty ekran z jednym
`Text`. Model Claude buduje na nim poprawną aplikację bez charakteru: niebieski przycisk, białe karty,
emoji zamiast ikon, jeden stan ekranu (dane), błąd jako `Alert`. Taka aplikacja się kompiluje, a jej
wady — ciemny motyw, który nie działa, cele dotyku 32 px, szary tekst 2,8:1, brak stanu pustego, pakiet
w złej wersji — wychodzą u użytkownika. Ta paczka uczy pętli z pomiarem:
**koncepcja → szkielet → tokeny → ekrany i stany → testy → zrzuty obejrzane → wersje → APK z liczbami**.

Ogólną wiedzę o wyglądzie (typografia, siatka, kolor) ma `tailwindcss` i `wzorce-przegladaj`, o ocenie
zrzutu strony `playwright`, o aplikacji we Flutterze `flutter` — odsyłam, nie powtarzam.

## Jak myśleć o zadaniu

1. **Przegląd wzorców, potem koncepcja.** `wzorce-przegladaj arkusz -k interfejsy-aplikacji --arkuszy 3`
   i Read na każdy PNG; trzy cechy dobrych wzorców, trzy banały na piśmie. Rdzeń produktu w jednym zdaniu,
   jedna akcja główna, trzy kierunki różniące się ideą (`references/koncepcja-aplikacji.md`).
2. **Szkielet z szablonu, nie od zera.** `scripts/szkielet-aplikacji.sh` zakłada projekt z `expo-router`,
   motywem, czterema komponentami, trzema trasami i 16 testami (14 s, sieć npm). Zmieniasz treść i
   koncepcję, nie architekturę (`references/nawigacja-expo-router.md`).
3. **Wygląd żyje w tokenach.** Kolor, odstępy, pismo w `src/motyw/tokeny.ts`; ciemny motyw to osobna
   para kolorów, kontrast liczony (`references/motyw-i-tokeny.md`).
4. **Ekran to funkcja stanu**: ładowanie, dane, pusty, błąd — wszystkie cztery od początku
   (`references/komponenty-i-stany.md`); formularz z walidacją przy polu
   (`references/formularze-i-walidacja.md`); role, etykiety, cele 48 (`references/dostepnosc.md`).
5. **Testy tanie, zrzuty obejrzane.** `jest` i `tsc` w 4 s (`references/testy.md`); `expo export
   --platform web` i `scripts/zrzuty-ekranow.cjs` w 390 px, **Read na każdy PNG**
   (`references/podglad-web-i-zrzuty.md`). Zrzut nieobejrzany nie istnieje.
6. **Wersje pakietów kontrolujesz, nie zgadujesz**: `expo install`, `expo install --check`
   (`references/wersje-pakietow.md`).
7. **APK mierzysz**: czas, rozmiar, podpis; budowa to ciężka próba w tle
   (`references/android-apk.md`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10–11.10.2026) |
|---|---|
| szablon | `/danaco-nexus/danaco-programs/kod/expo/szablon`; `AGENTS.md` szablonu: nie ufaj pamięci o API Expo, sprawdzaj docs.expo.dev lub kod w `node_modules` |
| sieć npm | działa: `expo install` dokłada pakiety w wersjach SDK (14 s dla expo-router, jest, RNTL) |
| stan Expo | `expo` zapisuje `~/.expo`, dom konta tylko do odczytu: `export __UNSAFE_EXPO_HOME_DIRECTORY="$TMPDIR/expo-dom"` |
| TypeScript | w projekcie 6 (`./node_modules/.bin/tsc`); globalne `tsc` to 7 i może zgłaszać co innego |
| przeglądarka do zrzutów | `playwright` z modułu globalnego: `NODE_PATH=/danaco-nexus/danaco-programs/kod/node/lib/node_modules` |
| Android | SDK `kod/android/sdk` z NDK 28.2, JDK 21; `expo-apk.sh` ustawia `ndkVersion` |
| iOS | nie na tym serwerze — `eas build -p ios` |
| zapis | wyniki w katalogu projektu; próby i zrzuty w `$TMPDIR`; nigdy w `~` |

## Kiedy expo-nowy, a kiedy inny program

| Potrzeba | Wybór |
|---|---|
| nowa aplikacja natywna w TypeScript, Android + iOS + web | **expo-nowy** |
| interfejs rysowany w całości po swojemu, Dart | `flutter` (`references/wybor-technologii.md` porównuje) |
| istniejąca strona jako aplikacja | `capacitor`; PWA do Google Play `bubblewrap` |
| iOS, sklepy, aktualizacje OTA | `eas` |
| strona treściowa z SEO | `hugo`, `zola`, `vite` |
| wydajność wersji web, audyt dostępności witryny | `lighthouse`, `pa11y` |
| kontrola i podpis gotowego APK, emulator | `adb`, `bundletool`, `android-emulator` |

## Przepisy

### Szkielet aplikacji z testami (sieć npm)

```bash przepis
# limit: 300
export __UNSAFE_EXPO_HOME_DIRECTORY="$PWD/.expo-dom" EXPO_NO_TELEMETRY=1 CI=1
$SKILL_DIR/scripts/szkielet-aplikacji.sh "$PWD/ziarno" pl.danaco.ziarno 2>&1 | tail -1 | grep -o 'gotowe'
cd ziarno
./node_modules/.bin/tsc --noEmit && echo "typy: kod 0"
./node_modules/.bin/jest > jest.txt 2>&1; echo "jest: kod $?"
grep -o 'Tests:.*16 passed' jest.txt
python3 -I $SKILL_DIR/scripts/kontrola-kodu-ui.py . | tail -1
python3 -I $SKILL_DIR/scripts/kontrast-tokenow.py src/motyw/tokeny.ts | tail -1
# oczekiwane: gotowe
# oczekiwane: typy: kod 0
# oczekiwane: jest: kod 0
# oczekiwane: 16 passed
# oczekiwane: uwag: 0
# oczekiwane: par poniżej progu: 0
```

Wersje pakietów dobiera `expo install`; `react-test-renderer` dostaje dokładnie wersję reacta, bo
najnowszy wymaga `react@^19.3` (`ERESOLVE`).

### Podgląd web i pomiar zrzutów w szerokości telefonu

```bash przepis
# limit: 400
export __UNSAFE_EXPO_HOME_DIRECTORY="$PWD/.expo-dom" EXPO_NO_TELEMETRY=1 CI=1
$SKILL_DIR/scripts/szkielet-aplikacji.sh "$PWD/ziarno" >/dev/null 2>&1
cd ziarno
./node_modules/.bin/expo export --platform web 2>&1 | grep -o 'Exported: dist'
NODE_PATH=/danaco-nexus/danaco-programs/kod/node/lib/node_modules \
  node $SKILL_DIR/scripts/zrzuty-ekranow.cjs dist zrzuty | tail -3
ls zrzuty | wc -l
# oczekiwane: Exported: dist
# oczekiwane: szczegoly dark: przepełnienie 0px, małe cele 0, słaby kontrast 0
# oczekiwane: usterek: 0
# oczekiwane: 6
```

Skrypt kończy się kodem 1, gdy cokolwiek wychodzi poza ekran, ma cel dotyku poniżej 44 px albo kontrast
poniżej progu. Zrzuty w `zrzuty/` obejrzyj Read-em (osiem pytań w `references/podglad-web-i-zrzuty.md`).

### Kontrola kodu interfejsu łapie typowe wady agenta

```bash przepis
# limit: 120
mkdir -p zly/src
cat > zly/src/zly.tsx <<'TSX'
import { Image, Pressable, Text, TextInput, View } from 'react-native';
export function Zly() {
  console.log('x');
  return (
    <View style={{ padding: 13, backgroundColor: '#123456' }}>
      <Pressable onPress={() => {}} style={{ minHeight: 30 }}>
        <Text style={{ fontSize: 17 }}>Tekst tutaj</Text>
      </Pressable>
      <TextInput placeholder="e-mail" />
      <Image source={{ uri: 'a' }} />
    </View>
  );
}
TSX
printf 'export const kawa = "%b";\n' '\xe2\x98\x95' >> zly/src/zly.tsx
kod=0; python3 -I $SKILL_DIR/scripts/kontrola-kodu-ui.py zly > w.tsv || kod=$?
cut -f2 w.tsv | sort -u | tr '\n' ' '; echo
echo "kod $kod"
# oczekiwane: cel-dotyku-ponizej-44 console-log dotyk-bez-roli emoji-w-interfejsie kolor-poza-tokenami obraz-bez-opisu odstep-nie-z-siatki pole-bez-etykiety rozmiar-pisma-wprost tekst-zastepczy
# oczekiwane: kod 1
```

### Błąd wersji pakietu: `expo install --check` i `--fix` (sieć npm)

```bash przepis
# limit: 300
export __UNSAFE_EXPO_HOME_DIRECTORY="$PWD/.expo-dom" EXPO_NO_TELEMETRY=1 CI=1
expo-nowy wersje >/dev/null && cd wersje
npm install expo-status-bar@2.0.0 --legacy-peer-deps >/dev/null 2>&1
kod=0; ./node_modules/.bin/expo install --check > check.txt 2>&1 || kod=$?
grep -o 'expo-status-bar@2.0.0 - expected version: ~57.0.1' check.txt
echo "check: kod $kod"
./node_modules/.bin/expo install --fix >/dev/null 2>&1
./node_modules/.bin/expo install --check 2>&1 | grep -o 'Dependencies are up to date'
# oczekiwane: expo-status-bar@2.0.0 - expected version: ~57.0.1
# oczekiwane: check: kod 1
# oczekiwane: Dependencies are up to date
```

`--check` czyta zainstalowane pakiety, nie `package.json`, i zwraca 1 przy niezgodności — tak łapiesz
błędy wersji w skryptach i przed budową.

### Prebuild Android z identyfikatorem pakietu

```bash przepis
# limit: 400
export __UNSAFE_EXPO_HOME_DIRECTORY="$PWD/.expo-dom" EXPO_NO_TELEMETRY=1 CI=1
$SKILL_DIR/scripts/szkielet-aplikacji.sh "$PWD/ziarno" pl.danaco.ziarno >/dev/null 2>&1
cd ziarno
./node_modules/.bin/expo prebuild --platform android --no-install 2>&1 | grep -o 'Finished prebuild'
grep -o "applicationId 'pl.danaco.ziarno'" android/app/build.gradle
test -x android/gradlew && echo "gradlew jest"
# oczekiwane: Finished prebuild
# oczekiwane: applicationId 'pl.danaco.ziarno'
# oczekiwane: gradlew jest
```

`android.package` ustaw w `app.json` przed pierwszym wydaniem (szkielet robi to z drugiego argumentu);
bez niego `prebuild` nadaje `com.anonymous.<slug>`, a po publikacji zmiana oznacza nową aplikację.

## Budowa APK (ciężka próba, w tle)

```bash
D=/danaco-nexus/danaco-projects/przebudowa-katalogu-programow/docs/wznowienie-2026-10-10   # na serwerze agentów domknięcia
$D/ciezka-proba.sh $SKILL_DIR/scripts/pomiar-apk.sh "$PWD/ziarno" arm64-v8a > apk.log 2>&1   # w tle
```

`pomiar-apk.sh` buduje przez `expo-apk.sh` i wypisuje czas, rozmiar, najcięższe pliki i podpis. Wynik jest
podpisany **kluczem debug** szablonu — do sklepu AAB przez `eas` albo własny keystore. Liczby, pułapki
Gradle i odchudzanie: `references/android-apk.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EACCES … mkdir '…/.expo'` | dom konta tylko do odczytu | `__UNSAFE_EXPO_HOME_DIRECTORY` |
| `ERESOLVE … react@"^19.3.0"` przy `react-test-renderer` | najnowsza wersja niezgodna z reactem 19.2.3 | `react-test-renderer@19.2.3` |
| `array of styles to a child of <Slot>` | `Link asChild` z tablicą stylów | `StyleSheet.flatten` |
| ciemny motyw nie działa | `userInterfaceStyle: "light"` albo brak `expo-system-ui` | `"automatic"` + pakiet |
| stan ładowania niewidoczny w teście | `await render` opróżnia obietnice | źródło bez odpowiedzi |
| `Cannot find name 'describe'` | brak typów | `"types": ["jest"]` |
| `Failed to install … ndk;27.1` w Gradle | RN chce NDK 27.1, serwer ma 28.2 | `ndkVersion` (robi `expo-apk.sh`) |
| plik w `src/app/` ostrzega o eksporcie | każdy plik tam jest trasą | przenieś do `src/komponenty/` |
| `pkill node` po zrzutach | zabija cudze procesy | statyczny eksport; własny serwer po PID |

Więcej: `references/diagnoza.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przeplyw-pracy.md` | na początku zadania: kolejność, decyzje, czasy, pętla poprawek |
| `references/koncepcja-aplikacji.md` | przed kodem: wnioski z przeglądu wzorców, rdzeń, kierunki, karta, tabela ekranów |
| `references/nawigacja-expo-router.md` | struktura `src/app/`, zakładki, stos, parametry, motyw nagłówka, pułapki tras |
| `references/motyw-i-tokeny.md` | tokeny, ciemny motyw, kontrast liczony, krój, skala tekstu |
| `references/komponenty-i-stany.md` | cztery stany, komponenty bazowe, układ odporny na skalę, źródło danych |
| `references/formularze-i-walidacja.md` | walidacja jako czysta funkcja, błędy przy polach, wysyłanie |
| `references/dostepnosc.md` | role, etykiety, cele dotyku, kontrast, ruch, test przez `getByRole` |
| `references/testy.md` | jest-expo, RNTL 14 (async), `renderRouter`, typowe błędy testów |
| `references/podglad-web-i-zrzuty.md` | eksport web, zrzuty, osiem pytań, granice podglądu |
| `references/android-apk.md` | prebuild, budowa, pomiar czasu i rozmiaru, odchudzanie, podpis |
| `references/wersje-pakietow.md` | `expo install --check/--fix`, typowe błędy wersji |
| `references/wybor-technologii.md` | expo-nowy czy flutter, capacitor, eas; odesłania do innych programów |
| `references/bledy-typowe-agenta.md` | po pierwszej wersji ekranu: 25 błędów i lista przed oddaniem |
| `references/diagnoza.md` | objaw, przyczyna, naprawa |
| `references/przyklad-aplikacja-zamowien.md` | pełna pętla na jednej aplikacji z wykrytymi usterkami |
| `scripts/szkielet-aplikacji.sh` | założenie projektu z trasami, motywem, testami |
| `scripts/zrzuty-ekranow.cjs` | zrzuty 390 px w obu motywach z pomiarem przepełnień, celów dotyku, kontrastu |
| `scripts/kontrast-tokenow.py` | kontrast par kolorów z tokenów w obu motywach |
| `scripts/kontrola-kodu-ui.py` | kontrola kodu: kolory, pismo, odstępy, role, etykiety, emoji |
| `scripts/expo-apk.sh` | budowa APK release ze zmiennymi serwera i NDK |
| `scripts/pomiar-apk.sh` | budowa z pomiarem czasu, rozmiaru, zawartości i podpisu |
| `assets/szablon-aplikacji/src/motyw/tokeny.ts` | wzorzec tokenów: odstępy, promienie, pismo, kolory jasny i ciemny jako role |
| `assets/szablon-aplikacji/src/motyw/uzyj-motywu.ts` | wybór kolorów wg `useColorScheme` |
| `assets/szablon-aplikacji/src/komponenty/Przycisk.tsx` | przycisk główny i drugi, stan zajęty, cel 48 |
| `assets/szablon-aplikacji/src/komponenty/PoleTekstowe.tsx` | pole z widoczną etykietą i błędem z rolą alert |
| `assets/szablon-aplikacji/src/komponenty/StanyEkranu.tsx` | ładowanie i komunikat (pusty, błąd) z akcją |
| `assets/szablon-aplikacji/src/komponenty/WierszZamowienia.tsx` | wiersz listy w `Link asChild` ze spłaszczonym stylem |
| `assets/szablon-aplikacji/src/app/_layout.tsx` | stos główny z motywem nagłówka |
| `assets/szablon-aplikacji/src/app/+not-found.tsx` | ekran nieznanej trasy |
| `assets/szablon-aplikacji/src/app/(zakladki)/_layout.tsx` | zakładki w motywie, cele dotyku, bez ikon-emoji |
| `assets/szablon-aplikacji/src/app/(zakladki)/index.tsx` | lista w czterech stanach |
| `assets/szablon-aplikacji/src/app/(zakladki)/nowe.tsx` | formularz z walidacją, pigułki wyboru, błąd zapisu |
| `assets/szablon-aplikacji/src/app/zamowienie/[id].tsx` | szczegóły z parametrem trasy i stanem „nie znaleziono” |
| `assets/szablon-aplikacji/src/dane/zamowienia.ts` | źródło w kontekście, hook ze stanem listy, tryby podglądu |
| `assets/szablon-aplikacji/src/walidacja/zamowienie.ts` | czysta walidacja i konwersja pól |
| `assets/szablon-aplikacji/__tests__/walidacja.test.ts` | testy walidacji, wartości graniczne |
| `assets/szablon-aplikacji/__tests__/ekrany.test.tsx` | testy stanów listy i ścieżki formularza z `renderRouter` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `SKILL.md`
