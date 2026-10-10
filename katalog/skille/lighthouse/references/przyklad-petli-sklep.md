---
skill: lighthouse
danaco-id: danaco-id-1034
program: lighthouse
plik: references/przyklad-petli-sklep.md
temat: "rozpracowany przykład: strona sklepu z wynikiem 31 do 100 w trzech poprawkach, z liczbami przed i po"
---

# Przykład: sklep z ceramiką, wynik 31 do 100

Kiedy czytać ten plik: żeby zobaczyć całą pętlę na realnych liczbach: zlecenie, ranking, trzy poprawki,
różnica przed i po. Strony odtwarza `scripts/sklep-wydajnosc.py` (katalogi `przed` i `po`).

## Zlecenie

„Strona sklepu jest wolna na telefonie, popraw wynik Lighthouse do 90.” Budżet z `assets/budzet.json`.

## Pomiar bazowy (telefon, 3 przebiegi, mediana)

`python3 scripts/mediana.py http://127.0.0.1:PORT/przed/index.html przed.json --przebiegi 3`

Wydajność 31 (rozrzut 31–48 przy tej samej stronie), LCP 9454 ms, CLS 0,346, TBT 1771 ms, waga 1,7 MB.
Rozrzut 17 punktów to pokaz, dlaczego jedna liczba nie wystarcza.

## Ranking (`przyczyny.py` na raporcie JSON)

| Punkty do zdobycia | Metryka | Sprawca |
|---|---|---|
| 27 | TBT | zadanie 1803 ms w `index.html` |
| 25 | LCP | `img.glowne`: 1676 KiB PNG, brak `fetchpriority`, oszczędność 1665 KiB |
| 17 | CLS | `div#kubki` przesunięty przez pasek wstawiony skryptem; 5 obrazów bez wymiarów |

## Poprawki, każda z hipotezy

1. **TBT**: obliczenie 450 ms w jednym zadaniu (4× dławienie daje 1800 ms). Pocięte na porcje po 8 ms:
   32 ms po dławieniu, poniżej progu 50 ms. Hipoteza: TBT spadnie do ok. 0.
2. **LCP**: zdjęcie główne zamienione na lekki plik, `width`, `height`, `fetchpriority="high"`,
   bez `lazy`. Hipoteza: LCP poniżej 2500 ms, waga poniżej 100 KB.
3. **CLS**: pasek dostawy wyrenderowany w HTML z `min-height` zamiast wstawianego skryptem; obrazy kart z
   wymiarami i `loading="lazy"` (poniżej pierwszego ekranu). Hipoteza: CLS poniżej 0,1.

## Pomiar po i różnica (`roznica.py przed.json po.json --budzet assets/budzet.json`)

| Metryka | Przed | Po | Ocena |
|---|---|---|---|
| wydajność | 31 | 100 | +69, rozrzuty rozłączne |
| LCP | 9454 ms | 926 ms | budżet 2500 ms spełniony |
| CLS | 0,346 | 0,000 | budżet 0,1 spełniony |
| TBT | 1771 ms | 0 ms | budżet 200 ms spełniony |
| FCP | 764 ms | 797 ms | +33 ms (4 %), szum; budżet 1800 ms spełniony |
| waga | 1,73 MB | 23 KB | budżet 500 KB spełniony |

Kod 0 z `roznica.py`: żaden próg nie jest przekroczony. Dostępność 100, SEO 100 przed i po:
poprawki wydajności nie zepsuły pozostałych kategorii.

## Oczy

Zrzut strony `po` w szerokości telefonu (412 px): pasek na górze, zdjęcie główne z zachowanymi
proporcjami, karty produktów. Układ nie skacze, nic nie zniknęło. Bez tego kroku „100 punktów”
nie byłoby dowodem.

## Czego ten przykład uczy

- Jeden raport JSON i skrypt rankingowy zastępują zgadywanie: największa pozycja (TBT) nie była tą,
  którą agent wybrałby z głowy (zwykle obrazy).
- Trzy przyczyny, trzy niezależne poprawki: stąd pewność, co poprawiło co.
- Wynik końcowy to tabela z medianą i budżetem, nie „wydaje się szybsze”.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lighthouse` · danaco-id-1034 · plik `references/przyklad-petli-sklep.md`
