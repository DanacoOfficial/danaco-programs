---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/anatomia-hero.md
temat: "Anatomia sekcji hero: co ją tworzy, pięć archetypów z kolekcji, progi skali i treści oraz typowe usterki"
---

# Anatomia sekcji hero

Kiedy czytać ten plik: przed wyborem i przeróbką hero. To sekcja o największej wadze: w trzy sekundy mówi, czy strona jest
dla odwiedzającego. Ponieważ jest pierwsza, najłatwiej w niej o banał (gradient, wyśrodkowane hasło, trzy ikony). Poniżej
elementy, ich proporcje i pięć archetypów rozpracowanych na blokach `bloki-html-tailwind-4/hero/*` (zrzuty obejrzane, pomiar 0 błędów).

## Elementy

| Element | Rola | Waga |
|---|---|---|
| etykieta (kicker) | kontekst: branża, miejsce, wersja | najcichsza: 12 px, mono, wersaliki z trackingiem +0,12–0,16 em |
| nagłówek | obietnica | największy kształt na stronie |
| opis | jak i dla kogo | 18 px, ton drugi, szerokość do 34 rem |
| działanie | jedno główne, opcjonalnie drugie | przycisk 48 px i link z podkreśleniem |
| dowód | dlaczego uwierzyć | liczba, okno produktu, rysunek, zdjęcie, opinie |

Waga maleje w tej kolejności; jeśli etykieta albo dowód przebijają nagłówek, hierarchia jest odwrócona.

## Skala nagłówka

| Rodzaj | Rozmiar przy 1280 px | Interlinia | Tracking | Stosunek do treści (17–18 px) |
|---|---|---|---|---|
| marka (nazwa, liczba bohater) | 96–230 px | 0,9–1,0 | −0,05 do −0,06 em | ≥ 8 × |
| hasło usługi, produktu | 56–112 px (token `display`) | 0,98–1,05 | −0,03 do −0,04 em | 4–6 × |
| nagłówek sekcji | 48–64 px (token `headline`) | 1,04–1,1 | −0,02 do −0,03 em | 3–3,5 × |

Wartości `clamp()` z tokenów (`--text-display: clamp(2.75rem, 1.2rem + 6.2vw, 6.75rem)`) dają ≥ 44 px na telefonie i
≈ 100 px na komputerze bez punktów przełamania. Nagłówek wielowierszowy: interlinia 1,0–1,1, nie domyślne 1,5; `text-balance`
wyrównuje długość wierszy.

## Pięć archetypów (HTML, gotowe do kopiowania)

| Blok | Kierunek | Konstrukcja |
|---|---|---|
| `hero-typograficzny` | zaufanie słowa | serif ≈ 99 px (token `display`), jedno słowo kursywą w akcencie, linia, opis i dwa działania pod linią w siatce 34 rem / reszta |
| `hero-okno-aplikacji` | „zobacz, jak działa” | ciemne tło, kolumna tekstu 26 rem, okno z danymi (tabela, trzy liczby) przycięte dolną krawędzią sekcji |
| `hero-rysunek-techniczny` | precyzja rzemiosła | dwie kolumny, rysunek SVG z liniami wymiarowymi w kolorze akcentu, trzy liczby w siatce pod opisem |
| `hero-liczby` | autorytet danych | nagłówek, trzy liczby 72–144 px w siatce z liniami, jedna z akcentem (`%`), link do raportu |
| `hero-formularz` | jedno działanie od razu | środek, plakietka z oceną, pole e-mail 56 px + przycisk, trzy obietnice w wierszu |

Co mają wspólne (i co odróżnia je od szablonu): jeden dominujący kształt, treść z konkretnymi liczbami i nazwami, akcent w jednym
do trzech miejscach, brak gradientu i emoji, hierarchia czytelna po zmniejszeniu do 300 px.

## Co dobre hero robi w pierwszym ekranie na 375 px

- nagłówek ≥ 36 px i mieści się w ≤ 5 wierszach,
- przycisk główny widoczny bez przewijania, 48 px wysokości, pełna szerokość,
- dowód zaczyna się pod przyciskiem (liczba albo okno), nie zasłania działania,
- brak poziomego przewijania; okno aplikacji ma ukryte kolumny tabeli (`hidden sm:table-cell`).

## Warianty z React (obejrzyj na arkuszu)

`shadcn-space/hero/hero-02` i `hero-03` (zdjęcie jako bohater, duży znak, kontrolki w nakładce) pasują do marek z własną fotografią;
`shadcn-ui-blocks/hero/*` to czyste układy z miejscem na obraz (szary panel w miejscu zdjęcia: wstaw własne albo usuń kolumnę).
Rozmyta plama kolorów (`hero-01` z `shadcn-ui-blocks`) to znak rozpoznawczy generatora: użyj tylko z kolorami marki i dopiero po
teście zamiany nazwy.

## Usterki typowe

| Usterka | Skutek | Naprawa |
|---|---|---|
| hasło ogólnikowe („Nowoczesne rozwiązania dla Twojej firmy”) | pasuje do każdej marki | czynność i fakt z rdzenia karty |
| dwa przyciski o tej samej wadze | brak działania głównego | drugi jako link z podkreśleniem |
| zdjęcie stockowe z uśmiechniętymi ludźmi | obniża zaufanie | zdjęcie klienta, rysunek albo brak |
| nagłówek wyśrodkowany w czterech wierszach | rwie lewą krawędź | w osi tylko ≤ 2 wiersze, wielowierszowy do lewej |
| plakietka „Nowość” z emoji | zdradza szablon | tekst bez emoji albo usuń |
| ciemny tekst na zdjęciu bez nakładki | kontrast zmienny na powierzchni | nakładka albo tekst poza zdjęciem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/anatomia-hero.md`
