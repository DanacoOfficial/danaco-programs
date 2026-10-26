---
skill: kraken
danaco-id: danaco-id-0409
program: kraken
plik: references/segmentacja.md
temat: "Nadmierna segmentacja modelu blla na czystych stronach: warianty układu, szum, ostrzeżenia"
---

# Nadmierna segmentacja blla — zapis eksperymentu

## Kiedy czytać ten plik

Sięgnij tu, gdy `kraken segment -bl` daje wyraźnie więcej linii niż wierszy na stronie, gdy
pojawia się ostrzeżenie „Polygonizer failed” albo gdy planujesz próbę segmentacji na materiale
klienta i chcesz wiedzieć, czego się spodziewać.

## Warianty strony (28.09.2026 i 10.10.2026)

Strony z trzema zdaniami krojem Liberation Serif, segmentacja `kraken -x -i … segment -bl -i blla.mlmodel`:

| Wariant | Rozmiar | Wykryte `<TextLine>` |
|---|---|---|
| A — 1000 × 400 px, duże marginesy | 3 wiersze | 14 |
| B — 900 × 300 px, ciaśniej | 3 wiersze | 44, ostrzeżenie „Polygonizer failed … TopologyException” |
| A z rozmyciem i szumem Gaussa (`-blur 0x0.6 +noise Gaussian -attenuate 0.15`) | 3 wiersze | 199, to samo ostrzeżenie |
| pojedyncza linia 700 × 110 px | 1 wiersz | 0 linii, ponad 100 drobnych regionów |
| 160 × 60 mm przy 150 dpi (weasyprint), 10.10.2026 | 3 wiersze | 19 |

Żadna zmiana materiału (ciaśniej, luźniej, szum) nie poprawiła wyniku. Hipoteza „brak tekstury
skanu myli segmenter” została obalona — szum pogorszył wynik czternastokrotnie. Prawdopodobna
przyczyna to interakcja kroju i rozmiaru z cechami modelu; potwierdzenie wymaga prawdziwego skanu
historycznego.

## Skutek dla rozpoznawania

Rozpoznawanie fragmentów zamiast wierszy: „This letter confirms receipt of / vour order. / The
shipment will arrive within fiv / 4 / — / Dusiness / dãy …”. Ten sam model na wyciętym wierszu
(`--no-segmentation`) dał „Please confirm the delivery date.” bez błędu, a `ketos test` na dwóch
wierszach — 100% dokładności znaków. Winna jest segmentacja, nie model rozpoznawania.

## Postępowanie

1. Po każdej segmentacji: `grep -c '<TextLine' wynik.xml` i porównanie z liczbą wierszy na oko.
2. Przy rozbieżności: korekta PAGE-XML w edytorze (eScriptorium używa tego samego formatu) albo
   wycięcie wierszy według `Coords` i `kraken … ocr --no-segmentation`.
3. Przy pracy wsadowej szukaj w dzienniku „Polygonizer failed” — taka strona wymaga przeglądu.
4. Model segmentacji można douczyć `ketos segtrain` na poprawionych stronach klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kraken` · danaco-id-0409 · plik `references/segmentacja.md`
