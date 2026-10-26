---
skill: ksef
danaco-id: danaco-id-0102
program: ksef
plik: references/kwoty-i-zaokraglenia.md
temat: "Kwoty w fakturze FA(3): grosze, VAT od sumy stawki, ceny brutto, waluta obca, zaokrąglenie half-up i błędy pływającej przecinki"
---

# Kwoty, grosze i VAT

## Kiedy czytać ten plik

Zawsze, gdy faktura ma więcej niż jeden wiersz, ceny brutto, walutę obcą albo gdy `audyt-fa3.py` zgłasza E03,
E04, E05, E06 lub E07. To najczęstsze źródło faktur, które KSeF przyjmie, a nabywca odrzuci księgowo.

## Dlaczego to ważne

KSeF nie liczy kwot. Sprawdzone 10.10.2026 na TEST: faktura z doklejoną cyfrą w `P_15` (łączna kwota) została
przyjęta ze statusem 200, także w sesji wsadowej. Pierwszą i ostatnią kontrolą sum jest `audyt-fa3.py`.

## Reguły liczenia (art. 106e ustawy o VAT, to samo robi `buduj-fa3.py`)

1. Wartość wiersza netto `P_11` = ilość x cena netto, zaokrąglona do grosza.
2. VAT liczy się **raz od sumy netto każdej stawki** (`P_14_x` od `P_13_x`), nie jako suma VAT z wierszy.
3. Przy cenach brutto: VAT stawki = suma brutto x stawka / (100 + stawka), netto = brutto - VAT. Wiersz ma
   `P_9B` (cena brutto), `P_11A` (wartość brutto), `P_11Vat` (VAT wiersza).
4. `P_15` = suma wszystkich `P_13_x` i `P_14_x` (stawki bez VAT dodają tylko netto).
5. Zaokrąglenie **half-up** (0,005 w górę). Domyślne `Decimal.quantize` i `round()` w Pythonie zaokrąglają do
   parzystej (half-even): `Decimal("0.125").quantize(Decimal("0.01"))` daje 0,12 zamiast 0,13.

## Rozjazd groszowy: dowód i obrona

`assets/faktura-grosze.json`: sześć wierszy po 1,30 zł netto, stawka 23.

| Metoda | VAT | Uwaga |
|---|---|---|
| od sumy netto 7,80 x 23% | **1,79** | obowiązująca, tak wchodzi do `P_14_1` |
| suma VAT z wierszy (6 x 0,30) | 1,80 | każdy wiersz 1,30 x 23% = 0,299 zaokrąglone do 0,30 |

`buduj-fa3.py --raport-vat` wypisuje obie wartości i oznacza różnicę słowem `ROZNICA`. `audyt-fa3.py` zgłasza
błąd E04 z dopiskiem „to suma VAT z wierszy”, gdy w XML trafiła druga metoda. Systemy księgowe, które sumują
VAT z wierszy, dają faktury z takim błędem przy większej liczbie tanich pozycji.

## Zasady pracy z liczbami

- W JSON ceny i ilości jako napisy (`"1.30"`), bo liczba `1.3` z parsera to już przybliżenie. Skrypt akceptuje
  też przecinek (`"1,30"`).
- Nigdy `float`: `0.1 + 0.2` daje `0.30000000000000004`, a `round(2.675, 2)` daje 2,67 zamiast 2,68.
  Liczysz na `Decimal` z `ROUND_HALF_UP`, a do XML zapisujesz `format(x, "f")`.
- Ilość ma najwyżej 6, cena najwyżej 8 miejsc po przecinku (skrypt odrzuca więcej); kwoty w `P_11`,
  `P_13_x`, `P_14_x`, `P_15` mają dokładnie 2 miejsca.

## Waluta obca

`assets/faktura-eur.json`: 2450,00 + 5 x 39,99 = 2649,95 EUR netto, VAT 609,49 EUR (od sumy).

| Pole | Wartość | Skąd |
|---|---|---|
| `KodWaluty` | EUR | dane |
| `KursWalutyZ` | 4.3797 | `nbp-kursy do-faktury EUR 2026-10-08` (tabela 195/A/NBP/2026 z 7.10) |
| `P_14_1W` | 2669.38 | `P_14_1` x kurs zaokrąglone do grosza (609,49 x 4,3797) |
| `P_15` | 3259.44 | w EUR: netto + VAT |

Kurs bierzesz z ostatniego dnia roboczego **przed** datą obowiązku podatkowego (`data_sprzedazy`, a bez niej
data wystawienia), nie z dnia wystawienia. Do `do-faktury` podajesz datę obowiązku, nie dzień tabeli.
Kwoty `P_13_x` i `P_15` zostają w walucie faktury, w złotych jest tylko VAT (`P_14_xW`). Kurs ma najwyżej
6 miejsc po przecinku.

## Weryfikacja w trzech linijkach

```bash
python3 $SKILL_DIR/scripts/buduj-fa3.py dane.json -o f.xml --raport-vat   # różnica metod na stderr
python3 $SKILL_DIR/scripts/audyt-fa3.py f.xml                              # E03..E07 liczą od nowa z XML
ksef-narzedzia waliduj f.xml                                               # schemat
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `references/kwoty-i-zaokraglenia.md`
