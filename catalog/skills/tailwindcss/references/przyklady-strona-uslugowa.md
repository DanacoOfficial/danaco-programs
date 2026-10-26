---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/przyklady-strona-uslugowa.md
temat: "Rozpracowany przykład: strona usługowa stolarni (karta koncepcji, decyzje, pomiar, poprawki po zrzutach)"
---

# Przykład: strona usługowa (Stolarnia Wierzba)

Kiedy czytać ten plik: przy stronie firmy usługowej (rzemiosło, kancelaria, gabinet, serwis), gdy
chcesz zobaczyć, jak koncepcja zamienia się w tokeny, układ i poprawki po pomiarze. Pliki:
`assets/wzorce/stolarnia/index.html` i `wejscie.css`. Odtworzenie:
`$SKILL_DIR/scripts/buduj-wzorzec.sh $SKILL_DIR/assets/wzorce/stolarnia wyniki --nazwa stolarnia`.

## Karta koncepcji

```
Rdzeń:      Meble na wymiar, bo mieszkanie nie jest prostokątem; mierzymy co do milimetra i sami montujemy.
Złoża:      rysunek techniczny i wymiarowanie; słoje i olej; papier i kalka; miara zwijana;
            wierzba (giętkość, nazwa); kosztorys (pozycje, ceny po prawej); rodzinność (od 1998).
Idea:       Rysunek warsztatowy — wymiar jest bohaterem: strona czyta się jak rysunek z pracowni,
            bo klient kupuje dokładność.
Paleta:     papier #f5efe4 (tło), atrament #231c14 (tekst), atrament przygaszony #4d4132,
            drewno #7f4015 (jedyny akcent, < 5% powierzchni), ciemna sekcja procesu #1e1913.
Typografia: Newsreader (szeryf książkowy: wiarygodność, ciepło) + Figtree (rzemieślniczy tekst);
            h1 80 px przy treści 17 px (4,7 ×), tracking −0,028 em, interlinia 1,02.
Rytm:       lista oferty jak pozycje kosztorysu (numer, opis, cena po prawej), linie 1 px zamiast ramek,
            asymetria 4/8 w sekcjach, sekcje 72–120 px (`py-sekcja`).
Czego nie:  tekstury drewna, zdjęcia stockowe, gradienty, emoji, trzy równe karty.
```

Test zamiany nazwy: podstaw „Salon Łazienek Aqua” — rysunek z wymiarami szafy, kosztorysowa lista
i papier przestają pasować. Idea jest odrębna.

## Z karty do decyzji

| Decyzja | Wartość | Uzasadnienie z karty |
|---|---|---|
| obraz pierwszego ekranu | rysunek SVG szafy z liniami wymiarowymi 2400 mm i 2700 mm | wymiar jest bohaterem; brak zdjęć niczego nie psuje |
| kolor linii wymiarowych | drewno `#7f4015` | jedyny akcent niesie wymiary i ceny |
| lista oferty | `ol` z `divide-y`, numer `01–04` w serif, cena `liczby` po prawej | kosztorys |
| ciemna sekcja procesu | `bg-noc` z czterema krokami w liniach | rytm dzień/noc, zmiana gęstości |
| cytat | 44 px serif w osi 9/12, podpis z linią w kolorze drewna | zaufanie głosem klienta |
| liczby | `27 lat, ponad 1 400 realizacji` w pasku pod hero | dowód zamiast hasła |
| przyciski | wypełniony drewnem (główny), link z podkreśleniem (drugi) | 1 działanie główne |

Tokeny: `--font-display`, `--font-sans`, 12 kolorów po roli, skala `text-etykieta … text-tytul` z
interlinią i trackingiem, `--spacing-sekcja: clamp(4rem, 2.6rem + 6vw, 7.5rem)`.

## Pomiar i poprawki

Pierwszy przebieg: 0 błędów, **20 ostrzeżeń APCA** (drobny tekst, tekst na ciemnej sekcji, etykiety
w kolorze drewna). Decyzje:

| Ostrzeżenie | Pomiar | Poprawka | Wynik |
|---|---|---|---|
| tekst przygaszony na papierze | Lc 79,1 (pomocniczy 14 px na tle głębszym 71,7) | `#5a4d3e` → `#4d4132` | 83,8 i 76,4 |
| etykiety w kolorze drewna | Lc 74,7 (13 px/600) | `#8a4719` → `#7f4015` | 77,9 |
| etykieta w sekcji na tle głębszym | Lc 70,4 | `text-drewno-ciemne` `#6b3510` w tej sekcji | > 75 |
| tekst przygaszony w sekcji ciemnej | Lc 56,8 (WCAG 8:1!) | `#b9ac96` → `#d8cdb8` | 75,6 |
| etykiety w sekcji ciemnej | Lc 59,3 | `#e0a674` → `#f6c9a0` | 77,6 |

Lekcja: WCAG 2 przepuszczał jasny tekst na ciemnej sekcji (8:1), a APCA pokazała Lc 57 — tekst
przygaszony na ciemnym tle musi być jaśniejszy, niż podpowiada intuicja (`tryb-ciemny.md`).

Po obejrzeniu zrzutów (3 szerokości) poprawione układowo:

| Zrzut | Usterka widoczna wzrokiem | Poprawka |
|---|---|---|
| 768 px | rysunek zajmuje całą szerokość i zjada pierwszy ekran | `max-w-md lg:max-w-none` na `figure` |
| 768 px | pozycja „Jak pracujemy” w nawigacji łamie się na dwa wiersze | nawigacja od `lg:`, `whitespace-nowrap` |
| 375 px | podtytuł logo łamie się na dwa wiersze i spycha przycisk | `hidden sm:block` na podtytule |

Wynik końcowy: **0 błędów, 0 ostrzeżeń** w 375, 768 i 1280 px. Wysokość strony 5395, 4836 i 3796 px;
rozmiary tekstu (375 px): 13, 14, 17, 19,1, 24, 28, 32, 42,1 px (8 ról). Najsłabszy kontrast tekstu
6,93:1 (Lc 77,9).

## Co zostało obejrzane na zrzutach

1280 px: hierarchia (h1 serif, przycisk w kolorze drewna, rysunek po prawej), pasek liczb, lista
oferty z cenami w prawej kolumnie, ciemna sekcja procesu, cytat, FAQ, kontakt z dużym numerem. 768 px:
układ jednokolumnowy z ograniczonym rysunkiem. 375 px: nagłówek z jednym przyciskiem, kolejność sekcji,
lista oferty z ceną pod opisem.

## Ocena (rubryka z `petla-wariantow.md`)

Hierarchia 2, rytm 2, zgodność z koncepcją 2, detal 2 (fokus, hover, `details` z obrotem ikony),
czytelność w 375 px 2, odrębność 1 (rysunek jest mocny, brak własnych zdjęć realizacji — w
projekcie klienta dodaj prawdziwe fotografie w jednym kierunku światła). Suma 11/12.

## Co z tego wynika dla innych stron usługowych

1. Zacznij od rysunku, danych lub dokumentu branży, nie od zdjęcia stockowego.
2. Jeden kolor akcentu, dwa kroje, linie zamiast ramek.
3. Lista usług jak cennik: numer, opis, cena — czytelniejsza niż siatka kart.
4. Ciemna sekcja dla procesu lub dowodu: rytm i zmiana tempa.
5. Zmierz kontrast w sekcjach ciemnych osobno, nie tylko na papierze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/przyklady-strona-uslugowa.md`
