---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/przyklad-aplikacja-zamowien.md
temat: "Przykład pełnej pętli: aplikacja zamówień kawy od koncepcji do APK"
---

# Przykład: aplikacja zamówień kawy od zlecenia do APK

## Kiedy czytać ten plik

Gdy chcesz zobaczyć pełną pętlę na jednym przykładzie, z wykrytymi usterkami i ich naprawami, albo szukasz punktu wyjścia do własnej aplikacji.

Zlecenie: „Zrób aplikację na telefon, w której właściciel palarni zapisuje zamówienia klientów.”
Wynik tej pętli to szablon w `assets/szablon-aplikacji/`.

## 1. Przegląd i koncepcja (10 minut)

Przegląd arkuszy `interfejsy-aplikacji` i `web`. Wnioski: jeden dominujący kolor na spokojnej bazie,
nagłówek z charakterem, jedna rzecz największa. Banały do uniknięcia: niebieski domyślny, emoji w kartach,
szary tekst pomocniczy.

Rdzeń: „Właściciel małej palarni zapisuje zamówienia, gdy dzwonią w trakcie palenia — ręce zajęte”.
Stąd: duże cele (48 dp), trzy pola do wyboru z pigułek zamiast listy, krótki formularz.
Kierunek: „Papier i atrament” — kremowe tło `#F6F0E6`, brąz `#231A14`, akcent wiśniowa czerwień `#B3301B`
(etykieta paczki kawy), nagłówek szeryfowy. Ciemny: „Palarnia w nocy” `#17110D` z jaśniejszym
akcentem `#EE7B63`.

## 2. Szkielet

```bash
export __UNSAFE_EXPO_HOME_DIRECTORY="$TMPDIR/expo-dom"
$SKILL_DIR/scripts/szkielet-aplikacji.sh $TMPDIR/ziarno pl.danaco.ziarno
cd $TMPDIR/ziarno && ./node_modules/.bin/tsc --noEmit && ./node_modules/.bin/jest
```

Po 14 s: trzy trasy, motyw, cztery komponenty, 16 testów. Dalej zmieniasz **treść i koncepcję**, nie
architekturę: nazwy, kolory w `tokeny.ts`, pola w `walidacja/zamowienie.ts`, źródło w `dane/`.

## 3. Tokeny i kontrast

`python3 -I $SKILL_DIR/scripts/kontrast-tokenow.py src/motyw/tokeny.ts` → 24 pary, 0 poniżej progu
(najniższa: granica pola w ciemnym na powierzchni 3,32:1 przy progu 3).

## 4. Pierwszy przebieg zrzutów wykrył

| Usterka | Skąd | Naprawa |
|---|---|---|
| zakładki `195×32` px | ukryte ikony, brak minimalnej wysokości | `minHeight: 48` na elemencie, `paddingVertical` na etykiecie |
| tytuł „Zamówienie” 1,07:1 w ciemnym | fałszywy alarm: pomiar szukał tła u przodków, a tło nagłówka to osobna warstwa | pomiar przez `elementsFromPoint` (warstwa realnie pod tekstem) |
| błąd testu Slot | `Link asChild` ze stylami w tablicy | `StyleSheet.flatten` |
| tytuł nagłówka w ciemnym | brak koloru tytułu | `headerTitleStyle.color` |

Po poprawkach: przepełnienie 0 px, małe cele 0, słaby kontrast 0 w 6 zrzutach. Zrzuty obejrzane
(lista jasna i ciemna, formularz ciemny, szczegóły ciemne, błąd jasny).

## 5. Stany

`EXPO_PUBLIC_TRYB_ZRODLA=blad` (komunikat „Nie udało się wczytać zamówień”, przycisk „Spróbuj ponownie”)
i `pusty` (zaproszenie do dodania pierwszego zamówienia) obejrzane osobno.

## 6. Testy (16, kod 0)

Walidacja: 9 przypadków wartości granicznych. Lista: ładowanie, dane, pusty, błąd i ponowienie.
Formularz: pusty nie wysyła, poprawny zapisuje i przechodzi do szczegółów, błąd zapisu daje komunikat.

## 7. APK

Patrz `android-apk.md`: zmierzony czas i rozmiar, podpis kluczem debug szablonu.

## Co zmienić, żeby powstała inna aplikacja

| Chcę | Zmień |
|---|---|
| inna dziedzina (zadania, wydatki) | `Zamowienie` → własny typ, `zamowienia.ts`, `walidacja/`, teksty w ekranach |
| inny charakter | role w `kolory.jasny` i `kolory.ciemny`, `krojNaglowka`, `promienie` |
| prawdziwe dane | nowa implementacja `ZrodloZamowien` (fetch) i `ZrodloKontekst.Provider` w `_layout.tsx` |
| logowanie | grupy `(auth)`/`(aplikacja)` i `Stack.Protected` w `nawigacja-expo-router.md` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/przyklad-aplikacja-zamowien.md`
