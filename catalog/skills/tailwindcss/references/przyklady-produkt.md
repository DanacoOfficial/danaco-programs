---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/przyklady-produkt.md
temat: "Rozpracowany przykład: strona produktu z ekstremalną skalą, motywem przewodnim godziny, ciemną sekcją i winietą interfejsu"
---

# Przykład: strona produktu (Zapis, dziennik budowy)

Kiedy czytać ten plik: przy stronie produktu SaaS lub aplikacji, gdy strona ma mieć charakter
marki, a nie układ „hero + trzy karty”. Wzorzec powstał po rozpracowaniu stron Nexus Home i
e-kancelarii (`wzorce-referencyjne.md`) — przenosi ich **metodę**, nie wygląd. Pliki:
`assets/wzorce/produkt/index.html` i `wejscie.css`. Odtworzenie:
`buduj-wzorzec.sh $SKILL_DIR/assets/wzorce/produkt wyniki --nazwa produkt`.

## Karta koncepcji

```
Rdzeń:      To, co zrobiono na placu budowy o określonej godzinie, nie da się później poprawić;
            dziennik jest zapisem prawdy, a nie wspomnieniem z wieczora.
Złoża:      dziennik i wpis (godzina, autor, miejsce); beton i zbrojenie (szarość, ślad szalunku);
            ołówek ciesielski (pomarańczowy znacznik); poziomica i pion; odbiór i protokół („do poprawy”);
            dzień pracy (7:30, 12:00, 16:30).
Idea:       Dziennik — godzina jest bohaterem: strona czyta się jak dobrze prowadzony wpis, szarość
            betonu i tusz niosą tekst, a jedyny kolor to pomarańcz znacznika ciesielskiego.
Paleta:     beton #f2f3ef (tło), tusz #15201b (tekst; przyciski), znacznik #e2541b (kropki, podkreślenia,
            < 3% powierzchni; w tekście #8c2a05), ciemna sekcja #0f1612.
Typografia: Libre Franklin 800 w nagłówkach (ciężka, techniczna, polskie znaki) i 400–500 w tekście;
            godzina 256 px przy treści 17 px = 15 ×, tracking −0,055 em, interlinia 0,82.
Rytm:       godzina powtarza się trzy razy (hero, wpisy, ciemna sekcja jako widmo 14%); sekcje 72–136 px;
            lista zasad w liniach, nie w kartach; winieta z długim cieniem.
Czego nie:  gradienty, ikony w kółkach, zdjęcia stockowe budowy, żółć kasku, trzy równe karty.
```

Test zamiany nazwy: podstaw „Fakturownik” — godzina 7:40 jako bohater, wpisy z godzinami i
ołówkowy znacznik przestają pasować. Idea jest odrębna. Odrzucone kierunki: „Kask” (oczywisty), „Plan”
(błękit kalki, zbyt zbliżony do biur projektowych).

## Metoda przeniesiona z wzorców

| Reguła z wzorca | Zastosowanie |
|---|---|
| jedno słowo 230 px (Nexus Home) | godzina `7:40` 256 px, tabelaryczna, w `h1` razem z hasłem |
| tracking −0,055 em przy ≥ 150 px | `--text-godzina--letter-spacing: -0.055em` |
| trzy tony tekstu (Lc 101/80/66) | tusz Lc 96,2, przygaszony `#4b5650` Lc 79,1 |
| przycisk główny atramentowy, akcent w szczegółach | pigułka w tuszu, hover w znaczniku; znacznik w kropkach i podkreśleniach |
| winieta z realnymi danymi (Nexus Home) | dziennik z trzema wpisami: beton C25/30, zbrojenie, dostawa stali Ø16 |
| cień `0 40px 80px -48px` | `--shadow-winieta` |
| cyfry-widma 01 02 03 (e-kancelaria) | godziny 7:30, 12:00, 16:30 w ciemnej sekcji (krycie 14%) |
| etykieta z linią (e-kancelaria) | `── DZIENNIK BUDOWY W TELEFONIE`, linia 40 px po lewej |
| rytm jasne/ciemne | hero na betonie, zasady na betonie, dzień na ciemnym, baner na betonie, stopka ciemna |
| dyscyplina tokenów, poprawki udokumentowane | każdy kolor tekstu dobrany pomiarem (niżej) |

## Pomiar i poprawki

| Znalezisko | Wartość | Poprawka |
|---|---|---|
| tekst przygaszony w sekcji ciemnej | `#c5ccc4` Lc 73,7 | `#d3dad2`: Lc 82,1 |
| plakietka „Do poprawy” | tekst `#a8340a` Lc 69,2 | `#8c2a05` na `#fcebe0`: Lc 75,8 |
| plakietka „Potwierdzone” | `#1b6a45` Lc 70 | `#115236`: Lc 78,6 |
| etykieta w sekcji ciemnej | Lc 73,7 | token `noc-przygaszony` jaśniejszy |
| widmowe godziny nachodziły na nagłówek kroków | widoczne na zrzucie 1280 px | numer nad treścią (`top-4`, `pt-36 sm:pt-44` w kroku), krycie 14% |
| marker pod „zapisuje się sam” | pomiar: tło złożone (gradient) | oglądane wzrokiem: kontrast tekstu `tusz` na 45% pomarańczu jest wysoki; marker nie przykrywa liter |

Wynik końcowy: **0 błędów**; jedyne ostrzeżenie to marker (tło złożone, sprawdzone wzrokiem).
Wysokość strony 3767 px (375), 3508 px (768), 3152 px (1280).

## Co obejrzano

1280 px: pierwszy ekran z godziną 7:40, hasłem w kolorze przygaszonym i przyciskiem; winieta
z trzema wpisami i plakietkami statusu; lista zasad z pomarańczowymi kropkami; ciemna sekcja z trzema
godzinami; baner zamykający. 375 px: godzina 140 px, winieta ze statusem pod opisem wpisu.

## Ocena

Hierarchia 2 (godzina i jedno działanie), rytm 2, koncepcja 2 (motyw godziny powtórzony trzy razy),
detal 2, czytelność 375 px 2, odrębność 2. Suma 12/12 w rubryce; do poprawy w projekcie klienta:
prawdziwe zrzuty aplikacji w winiecie zamiast makiety HTML i zdjęcie z placu w jednym kierunku światła.

## Wnioski

1. Ekstremalna skala jednego elementu (≥ 8 × treść) daje pewność, ale musi wynikać z koncepcji (godzina,
   nazwa, liczba), nie z dekoracji.
2. Jeden motyw powtórzony 3–5 razy robi z układu ideę.
3. Winieta z realnymi danymi dowodzi produktu lepiej niż stock.
4. Cyfry-widma i etykiety z linią to detale, które odróżniają od szablonu, o ile mają znaczenie.
5. Każdy kolor tekstu na ciemnej sekcji mierz osobno.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/przyklady-produkt.md`
