---
skill: ksef-narzedzia
danaco-id: danaco-id-0103
program: ksef-narzedzia
plik: references/budowa-fa3-i-bledy.md
temat: "Budowa faktury FA(3): elementy, pola sum według stawek, rodzaje faktur, adnotacje i typowe błędy schematu"
---

# Budowa FA(3) i typowe błędy

## Kiedy czytać ten plik

Gdy generujesz XML faktury FA(3), `ksef-narzedzia waliduj` zgłasza błąd schematu albo skrypt
`scripts/kontrola-fa3.py` wskazuje niezgodność sum.

## Nagłówek i schemat

Przestrzeń nazw `http://crd.gov.pl/wzor/2025/06/25/13775/`, `KodFormularza kodSystemowy="FA (3)"
wersjaSchemy="1-0E"`, `WariantFormularza` 3. Wzór kompletnej faktury, który przechodzi oba sprawdzenia:
`/danaco-nexus/danaco-programs/documents/api-pl/program/przyklad-fa3.xml`.

## Elementy

| Element | Zawartość | Na co uważać |
|---|---|---|
| `Naglowek` | kod formularza, `DataWytworzeniaFa`, `SystemInfo` | data wytworzenia nie może być z przyszłości |
| `Podmiot1` | sprzedawca: `NIP`, `Nazwa`, `Adres` | NIP = NIP kontekstu logowania w KSeF |
| `Podmiot2` | nabywca: `NIP` albo `BrakID` lub `KodUE` z `NrVatUE`, `Adres`, `JST`, `GV` | `JST` i `GV` (1 tak, 2 nie) są wymagane po `Adres` |
| `Podmiot3` | inni uczestnicy (odbiorca, płatnik, jednostka podrzędna JST) | opcjonalny |
| `Fa` | `KodWaluty`, `P_1` data, `P_2` numer, sumy `P_13_x` i `P_14_x`, `P_15`, `Adnotacje`, `RodzajFaktury`, `FaWiersz`, `Platnosc` | sumy liczone według stawek, nie wierszy |

## Pola sum według stawki `P_12`

| Stawka | Netto | VAT |
|---|---|---|
| 23, 22 | `P_13_1` | `P_14_1` |
| 8, 7 | `P_13_2` | `P_14_2` |
| 5 | `P_13_3` | `P_14_3` |
| 4, 3 (ryczałt taksówek) | `P_13_4` | `P_14_4` |
| `0 KR` | `P_13_6_1` | — |
| `0 WDT` | `P_13_6_2` | — |
| `0 EX` | `P_13_6_3` | — |
| `zw` | `P_13_7` | — |
| `np I`, `np II` | `P_13_8`, `P_13_9` | — |
| `oo` (odwrotne obciążenie) | `P_13_10` | — |
| marża | `P_13_11` | — |

`P_15` = suma wszystkich `P_13_x` i `P_14_x`. VAT liczy się od sumy netto danej stawki z zaokrągleniem do
grosza, nie jako suma VAT z wierszy. Faktura w walucie ma dodatkowo `P_14_xW` (VAT w złotych, kurs z dnia
poprzedzającego — `nbp-kursy do-faktury`).

## Rodzaje faktur i płatność

- `RodzajFaktury`: `VAT`, `KOR` (korygująca, wymaga `DaneFaKorygowanej` z numerem i numerem KSeF faktury
  pierwotnej), `ZAL` (zaliczkowa), `ROZ` (rozliczająca zaliczki), `UPR` (uproszczona), `KOR_ZAL`, `KOR_ROZ`.
- `FormaPlatnosci`: 1 gotówka, 2 karta, 3 bon, 4 czek, 5 kredyt, 6 przelew, 7 mobilna.
- `Adnotacje` (`P_16`…`P_23`, `PMarzy`, `Zwolnienie`, `NoweSrodkiTransportu`) są wymagane zawsze; wartości 1 i 2
  albo elementy z końcówką `N` oznaczają tak i nie.

## Typowe błędy schematu

| Komunikat `waliduj` | Przyczyna | Naprawa |
|---|---|---|
| `The value '0876543210' is not accepted by the pattern …` (`SCHEMAV_CVC_PATTERN_VALID`) | NIP zaczyna się od 0 albo ma złą budowę (wzorzec niżej) | popraw NIP; sumę kontrolną sprawdzi `kontrola-fa3.py` |
| `Element 'Podmiot2': Missing child element(s). Expected is one of (AdresKoresp, DaneKontaktowe, NrKlienta, IDNabywcy, JST)` | zgubione `JST` i `GV` | dodaj po `Adres` (`2` i `2` dla zwykłej firmy) |
| `This element is not expected` | zła kolejność elementów | kolejność jak w XSD; przy zamianie stron przenoś tylko `DaneIdentyfikacyjne` i `Adres` |

Wzorzec NIP w XSD:

```text
[1-9]((\d[1-9])|([1-9]\d))\d{7}
```

## Czego nie sprawdza żadne z narzędzi

Czy stawka pasuje do towaru, czy wymagany jest mechanizm podzielonej płatności (`P_18A`), czy nabywca jest
czynnym podatnikiem VAT (`biala-lista-vat`). To decyzje księgowe.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef-narzedzia` · danaco-id-0103 · plik `references/budowa-fa3-i-bledy.md`
