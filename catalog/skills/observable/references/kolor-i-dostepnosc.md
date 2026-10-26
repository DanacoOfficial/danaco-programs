---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/kolor-i-dostepnosc.md
temat: "Kolor w wykresach: paleta Okabe-Ito, skale sekwencyjne, kontrast, pomiar daltonizmu"
---

# Kolor dostępny dla daltonistów

## Kiedy czytać ten plik

Przy wyborze koloru czegokolwiek w wykresie. Domyślne schematy `tableau10` i `category10` nie są bezpieczne:
zmierzono je programem `paleta-cvd.py`.

## Pomiar (ΔE2000, najgorsza para; próg: dobre ≥ 10, uwaga 7–10, odpada < 7)

| Paleta | Widzenie typowe | Protanopia | Deuteranopia | Tritanopia | Werdykt |
|---|---|---|---|---|---|
| Okabe-Ito: `#0072B2 #E69F00 #009E73 #CC79A7` | 38,4 | 12,3 | 15,7 | 10,9 | dobre |
| akcent + szary: `#0072B2 #9aa3ae` | 25,0 | 22,6 | 27,5 | 21,9 | dobre |
| klasyczne `#1f77b4 #ff7f0e #2ca02c #d62728` | 26,5 | **1,2** | **4,6** | 12,1 | odpada |

Pomiar 10.10.2026: `python-ocena paleta-cvd.py "#0072B2" "#E69F00" …` (skrypt z paczki programu `python-ocena`; opis w jego skillu).
Zielony i czerwony z klasycznej palety są dla ok. 8% mężczyzn tym samym kolorem. Każdą własną paletę przepuść przez ten
program przed użyciem; wynik poniżej 10 dla którejkolwiek wady to powód do zmiany.

## Zasady

1. **Kolor to wzmocnienie, nie jedyny nośnik.** Seria ma też podpis bezpośredni, kształt znacznika albo pozycję.
2. **Najpierw jeden akcent.** Raport ma jeden kolor marki/akcentu (`#0072B2`) i szarość `#9aa3ae` dla reszty. Kolory
   kategorii dopiero wtedy, gdy kategorie trzeba odróżnić; wtedy Okabe-Ito od początku listy (`serie` w `lib/pl.js`).
3. **Najwyżej 4–5 kolorów kategorii** na wykres; więcej oznacza zmianę formy (mała wielokrotność, słupki).
4. **Skale sekwencyjne** (jasne = mało): `viridis`, `cividis`, `blues`. **Rozbieżne** (z punktem środkowym, np. zmiana
   względem celu): `PuOr` lub `BuRd` z `pivot` ustawionym na wartość neutralną. Nigdy `rainbow`/`turbo`.
5. **Czerwony i zielony jako „źle” i „dobrze”** zastąp niebieskim i pomarańczowym oraz znakiem (▲ ▼ w tekście, „+17,8%”).
6. **Kontrast tekstu** ≥ 4,5:1 (WCAG AA); `--przygaszony: #5b6573` na białym ma 5,9:1. Biały tekst na komórce
   mapy cieplnej tylko tam, gdzie tło jest ciemne (górny kwartyl wartości).
7. **Szarość na tle** `#9aa3ae` na białym ma 2,6:1: wystarcza dla słupków i linii (grafika wymaga 3:1 przy znaczeniu,
   dlatego bohater jest w kolorze), nie dla tekstu.
8. **Tło strony jasne i neutralne**, kolor tylko tam, gdzie niesie dane; reszta (nagłówki, ramki) w grafitowym `#1b2430`.

## Sprawdzenie w pętli

Zrzut obejrzyj także w odcieniach szarości (`magick zrzut.png -colorspace Gray szary.png`): wykres czytelny w szarości jest czytelny dla większości wad widzenia barw. Symulację wad dają
`python-ocena daltonizm.py zrzut.png PREFIKS` (też z paczki `python-ocena`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/kolor-i-dostepnosc.md`
