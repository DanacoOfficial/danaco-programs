---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/przyklad-ceramika.md
temat: "Rozpracowany przykład: cennik biura rachunkowego przerobiony na markę pracowni ceramicznej; koncepcja, dobór, trzy dźwignie, motyw przewodni i wyniki pomiaru"
---

# Przykład: pracownia ceramiczna

Kiedy czytać ten plik: gdy chcesz zobaczyć całą drogę od zlecenia do przerobionego bloku z liczbami z uruchomień. Pliki:
`assets/przyklad-ceramika/przed.html` (blok bez zmian), `po.html` (wynik) i `tokeny-ceramika.css`. Zrzuty odtworzysz poleceniami z końca pliku.

## Zlecenie i koncepcja

Zlecenie: „Cennik dla pracowni ceramicznej w Gdańsku: wieczór z kołem, kurs, własne stanowisko”.

| Pole | Zapis |
|---|---|
| Rdzeń | naczynie zrobione własnymi rękami wraca z pieca po trzech tygodniach; cena obejmuje glinę, szkliwo i wypał |
| Złoża | koło, piec, szkliwo, odcisk palca na spodzie naczynia, temperatura wypału, tlenek kobaltu, terakota |
| Kierunki | **Piec**: temperatura wypału jako oś cennika, bo wypał jest tym, za co płaci klient; **Warsztat**: fartuchy i fotografie rąk; **Katalog form**: rysunki naczyń. Wybór: Piec (niecodzienny, wynika z produktu, nie wymaga zdjęć) |
| Ton i dowód | rzemieślniczy; dowodem jest proces (spotkania, wypał) |

Z macierzy `dobor-blokow.md` (rzemieślniczy, proces) wychodzi kierunek rysunku technicznego; dla cennika pasuje `pricing-lista-pakietow`:
usługi o stałych cenach, wiersze z nazwą, zakresem i ceną, jeden wiersz wyróżniony.

## Co zmieniono

| Dźwignia | Przed (biuro rachunkowe) | Po (pracownia) |
|---|---|---|
| krój nagłówków | Newsreader (szeryf) | Bricolage Grotesque, waga 700 |
| krój tekstu | Inter | Figtree |
| tło i kolory | papier chłodny, atrament granatowy, akcent czerwień | kość słoniowa (oklch 0,965 0,02 80), tlenek kobaltu (0,25 0,07 265), akcent terakota (0,55 0,15 45) |
| kształt | linia 1 px nad listą, przyciski z obrysem 1 px | linia 2 px, obrys przycisków 2 px, waga 700 w przyciskach |
| treść | pakiety zakładania firmy, ceny netto | wieczór, kurs, stanowisko; ceny brutto, wypał wliczony |
| motyw przewodni | brak | etykieta „wypał 980°C / 1060°C / do 1240°C” pod opisem pakietu (mono, wersaliki) |

Struktura bloku (siatka 16 rem / reszta / 14 rem, wiersz wyróżniony tłem `paper-2`, przyciski) pozostała bez zmian: blok niesie rytm,
a markę niosą tokeny, treść i motyw.

## Wynik pomiaru

| Wersja | Błędy w 375, 768, 1280 px | Najsłabszy kontrast | Ostrzeżenia APCA | Kontrola gotowca |
|---|---|---|---|---|
| przed | 0 | 5,85:1 (Lc 80,5) | 0 | 0 błędów |
| po | 0 | 4,93:1 (Lc 76,9), plakietka `on-accent` na `accent` | 0 | 0 błędów, 0 ostrzeżeń |

Pierwsza wersja „po” miała ostrzeżenia APCA (Lc 74,1) na opisach w wierszu wyróżnionym: `ink-2` na `paper-2` był za jasny. Naprawa
była w tokenach (`--color-ink-2` z 0,42 na 0,37), nie w klasach; wszystkie sekcje strony dostały ją jednocześnie.

## Test koncepcji po przeróbce

- Zamiana nazwy: podstaw „Biuro Rachunkowe Orzech” w nagłówek i etykietę — przestaje pasować („Zrób kubek, odbierz go po wypale”,
  „wypał 980°C”). Strona ma ideę, nie tylko kolor.
- Akcent (terakota) występuje w trzech miejscach: etykieta, plakietka „najczęściej”, przycisk wiersza wyróżnionego.
- Ciągłość: te same tokeny dałyby spójną stopkę (`footer-kontakt`) i hero (`hero-rysunek-techniczny`), bo role się nie zmieniają.

## Odtworzenie

```bash
bash $SKILL_DIR/scripts/podglad-bloku.sh $SKILL_DIR/assets/przyklad-ceramika/przed.html --katalog przed
bash $SKILL_DIR/scripts/podglad-bloku.sh $SKILL_DIR/assets/przyklad-ceramika/po.html --tokeny $SKILL_DIR/assets/przyklad-ceramika/tokeny-ceramika.css --katalog po
python3 $SKILL_DIR/scripts/kontrola-gotowca.py $SKILL_DIR/assets/przyklad-ceramika/po.html
```

Obejrzyj `przed/przed-1280.png` i `po/po-1280.png` obok siebie (`kolumny.py arkusz.png 900 …`); to samo zrób dla 375 px.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/przyklad-ceramika.md`
