---
skill: ksef
danaco-id: danaco-id-0102
program: ksef
plik: references/korekty.md
temat: "Faktury korygujące FA(3): budowa różnicowa, StanPrzed, typ korekty, numer KSeF faktury pierwotnej i czego KSeF nie sprawdza"
---

# Korekty

## Kiedy czytać ten plik

Gdy przyjęta faktura ma błąd (ilość, cena, stawka, nabywca) albo trzeba ją zmniejszyć lub zwiększyć. Przyjętej
faktury nie usuwa się i nie anuluje; jedyna droga to faktura korygująca z `RodzajFaktury` `KOR`.

## Budowa korekty różnicowej

Wzór: `assets/korekta.json`, wynik `buduj-fa3.py` (sprawdzony: `waliduj` OK, `audyt-fa3.py` OK, wysyłka na TEST
200).

| Element | Zawartość |
|---|---|
| `RodzajFaktury` | `KOR` |
| `PrzyczynaKorekty` | tekst dla nabywcy („dostarczono 30 m zamiast 37,5 m”); pole opcjonalne, ale księgowość go oczekuje (U11) |
| `TypKorekty` | 1 skutek w okresie faktury pierwotnej, 2 w okresie wystawienia korekty, 3 w innym okresie; wybiera księgowość klienta, nie agent |
| `DaneFaKorygowanej` | `DataWystFaKorygowanej`, `NrFaKorygowanej`, a dla faktury z KSeF `NrKSeF` = 1 i `NrKSeFFaKorygowanej` |
| wiersze | najpierw wiersz „przed” z `StanPrzed` = 1, potem wiersz „po”; numery wierszy ciągłe od 1 |
| `P_13_x`, `P_14_x`, `P_15` | **różnica** po minus przed, więc przy zmniejszeniu ujemne |

Przykład z paczki: 37,5 m x 3,19 = 119,63 netto przed, 30 m = 95,70 po. Sumy korekty: `P_13_1` -23,93, `P_14_1`
-5,50, `P_15` -29,43. Lista faktur w KSeF pokazuje je tak samo (`netAmount` -23.93, `vatAmount` -5.5,
`invoiceType` Kor).

VAT korekty to VAT(po) minus VAT(przed), każdy od sumy swojej stawki. Może różnić się o grosz od VAT liczonego od
różnicy netto: dla netto 1,01 przed i 0,24 po daje -0,17, a od różnicy -0,77 wyszłoby -0,18. Skrypt przyjmuje pierwszą
wartość, bo po korekcie faktura ma VAT(po); sposób potwierdź z księgowością klienta. `audyt-fa3.py` liczy to samo (E04), więc poprawnej korekty nie odrzuci.

## Numer KSeF faktury pierwotnej

- Pochodzi z odpowiedzi na wysyłkę (`data.ksef_number`) albo z `ksef invoice list`. **Zapisuj go przy fakturze
  w systemie sprzedaży w chwili wysyłki**, bo odtwarzanie z listy po miesiącach jest uciążliwe.
- Wzorzec: `NIP-RRRRMMDD-sześć znaków szesnastkowych-sześć-dwa`, np. `5261040828-20261011-0B34F4000000-78`.
  `audyt-fa3.py` (E11) sprawdza wzorzec, a nie istnienie.
- **KSeF nie sprawdza, czy ten numer istnieje.** Korekta z zmyślonym numerem
  (`5261040828-20261009-0123AB-456CDE-12`, taki jest w `assets/korekta.json`) została przyjęta ze statusem 200.
  Wniosek dla agenta: przed wysyłką pobierz fakturę pierwotną (`ksef invoice download --ksef-number ...`) i
  porównaj numer, datę i kwoty z korektą. Numer z przykładu paczki jest atrapą do ćwiczeń na TEST.
- Faktura pierwotna spoza KSeF (wystawiona przed obowiązkiem albo w trybie awaryjnym): `NrKSeFN` = 1 zamiast
  `NrKSeF`; skrypt robi to, gdy w `korekta.faktura` nie ma pola `ksef` (audyt daje wtedy uwagę U10).

## Błędy typowe

| Błąd | Skutek | Reguła |
|---|---|---|
| korekta wystawiona jako nowa faktura sprzedaży z ujemną kwotą (`VAT`) | nabywca nie wie, co korygujesz; brak powiązania | zawsze `KOR` z `DaneFaKorygowanej` |
| tylko wiersz „po”, bez „przed” | sumy są różnicą, a wiersze tego nie pokazują (U12) | oba wiersze, `StanPrzed` na pierwszym |
| ten sam numer `P_2` co faktura pierwotna | 440 duplikat | korekta ma własny numer (np. prefiks KFV) |
| korekta do faktury w walucie bez kursu | brak `P_14_xW`, E06 | kurs jak w pierwotnej, pola `waluta` i `kurs` w JSON |
| próba „usunięcia” zbędnej faktury | niemożliwe | korekta zerująca (ilość „po” równa 0) albo nota; decyduje księgowość klienta |

Korekta zerująca nie była sprawdzana w paczce; zbuduj ją z wierszem „po” o ilości 0 i przepuść przez
`audyt-fa3.py` oraz `waliduj` przed wysyłką.

## Kolejność pracy przy korekcie

1. Pobierz fakturę pierwotną (numer KSeF, data, numer, wiersze) i porównaj z systemem klienta.
2. Skopiuj `assets/korekta.json`, wstaw wiersze „przed” (dokładnie jak w pierwotnej) i „po”.
3. `buduj-fa3.py` z `--raport-vat`, potem `audyt-fa3.py` i `waliduj`.
4. Wyślij `ksef send online`, zapisz numer KSeF korekty obok pierwotnej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `references/korekty.md`
