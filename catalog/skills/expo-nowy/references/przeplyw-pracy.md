---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/przeplyw-pracy.md
temat: "Przepływ pracy: od zlecenia do aplikacji, kolejność kroków, czasy"
---

# Przepływ pracy: od zlecenia do aplikacji, którą można oddać

## Kiedy czytać ten plik

Na początku zadania „zrób aplikację w Expo” oraz gdy nie wiesz, który krok jest następny. Model zwykle pisze od razu ekrany w `App.tsx` i przechodzi do budowy APK; ta kolejność przesuwa kontrole od najdroższej do najtańszej.

Kolejność ma znaczenie, bo każdy krok usuwa klasę błędów, zanim stanie się droga. Najdroższy jest błąd
wykryty na etapie budowy APK (6 minut), najtańszy — w teście jednostkowym (2 sekundy). Pracuj więc od
najtańszej kontroli do najdroższej.

| # | Krok | Wynik | Narzędzie | Plik |
|---|---|---|---|---|
| 0 | przegląd wzorców (obowiązkowy przed pracą wizualną) | 3 cechy dobrych wzorców, 3 banały na piśmie | `wzorce-przegladaj arkusz -k interfejsy-aplikacji`, Read na PNG | `koncepcja-aplikacji.md` |
| 1 | koncepcja: rdzeń, akcja główna, ekrany, stany, kierunek wizualny | karta koncepcji (10 wierszy) | głowa i notatka | `koncepcja-aplikacji.md` |
| 2 | szkielet z szablonu | działający projekt z trasami, motywem, testami | `scripts/szkielet-aplikacji.sh` | `nawigacja-expo-router.md` |
| 3 | tokeny, motyw jasny i ciemny, kontrast liczony | `src/motyw/tokeny.ts` | `scripts/kontrast-tokenow.py` | `motyw-i-tokeny.md` |
| 4 | ekrany w czterech stanach, formularze z walidacją | trasy w `src/app/`, komponenty w `src/komponenty/` | edycja | `komponenty-i-stany.md`, `formularze-i-walidacja.md` |
| 5 | testy: walidacja, stany, ścieżka formularza | `jest` z kodem 0 | `jest`, `tsc --noEmit` | `testy.md` |
| 6 | podgląd web i zrzuty w 390 px, obejrzane | PNG, pomiar przepełnień, celów dotyku, kontrastu | `expo export`, `scripts/zrzuty-ekranow.cjs` | `podglad-web-i-zrzuty.md` |
| 7 | kontrola kodu i wersji pakietów | `uwag: 0`, `Dependencies are up to date` | `scripts/kontrola-kodu-ui.py`, `expo install --check` | `wersje-pakietow.md` |
| 8 | prebuild i APK z pomiarem | czas, rozmiar, podpis | `scripts/pomiar-apk.sh` przez `ciezka-proba.sh` | `android-apk.md` |

## Decyzje na każdym etapie

- **Zanim założysz projekt**: czy to na pewno Expo? `wybor-technologii.md` rozstrzyga w minutę.
- **Zanim napiszesz ekran**: jaka jest jedna akcja główna? Ekran bez niej to lista bez celu. Stany
  (ładowanie, pusty, błąd) planujesz razem z ekranem, nie po nim.
- **Zanim dodasz pakiet**: `npx expo install nazwa`, nigdy `npm install nazwa` — Expo dobiera wersję zgodną
  z SDK. Pakiet z kodem natywnym wymaga nowej budowy APK, a w Expo Go w ogóle może nie działać.
- **Zanim zbudujesz APK**: testy, `tsc`, zrzuty web i kontrola wersji muszą przejść. APK to pomiar rozmiaru
  i podpisu, nie sposób na znalezienie błędu logiki.

## Pętla poprawek (to, co daje jakość)

1. Zmiana w `src/`.
2. `jest` i `tsc --noEmit` (4 s razem).
3. Co kilka zmian: `expo export --platform web` (9 s) i `zrzuty-ekranow.cjs` (8 s) i **Read na PNG**.
4. Odpowiedz na osiem pytań z `podglad-web-i-zrzuty.md`; każde „nie” to poprawka, nie uwaga w raporcie.
5. Dopiero gdy zrzuty i pomiary są czyste: budowa APK.

Nie oddawaj aplikacji, której zrzutów nie obejrzałeś. Pomiar mówi „nie ma przepełnienia”, ale nie powie, że
ekran jest nijaki.

## Czasy na tym serwerze (zmierzone 10.10.2026)

| Operacja | Czas |
|---|---|
| `szkielet-aplikacji.sh` (z `expo install`, sieć npm) | 14–40 s |
| `jest` (16 testów) | 2 s po rozgrzaniu, 13 s pierwszy raz |
| `expo export --platform web` | 9 s |
| zrzuty 3 tras × 2 motywy | 8 s |
| `expo prebuild --platform android` | ok. 20 s |
| `assembleRelease`, jedna architektura | patrz `android-apk.md` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/przeplyw-pracy.md`
