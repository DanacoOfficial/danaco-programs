---
skill: ksef
danaco-id: danaco-id-0102
program: ksef
plik: references/integracje.md
temat: "Współpraca ksef z biała-lista-vat, nbp-kursy, gus-regon, api-pl krs, python-api-pl i duckdb w jednym potoku fakturowania"
---

# Integracje z innymi programami serwera

## Kiedy czytać ten plik

Gdy faktura wymaga danych spoza samej sprzedaży: status nabywcy, kurs waluty, dane rejestrowe firmy, własny kod
integracji klienta albo zestawienia z pobranych faktur. Każdy program ma własną paczkę; tu jest tylko miejsce
w potoku i pułapki styku.

## Potok

```text
dane sprzedaży (JSON)
   |-- nabywca: biala-lista-vat (status VAT w dniu wystawienia), gus-regon / api-pl krs (nazwa i adres z rejestru)
   |-- waluta: nbp-kursy do-faktury (kurs z dnia roboczego przed obowiązkiem)
   v
scripts/kontekst-faktury.py   ->   scripts/buduj-fa3.py   ->   audyt-fa3.py + ksef-narzedzia waliduj   ->   ksef send
   po wysyłce: numer KSeF i UPO do systemu klienta; później ksef invoice list/download -> duckdb
```

`scripts/kontekst-faktury.py dane.json` robi pierwsze dwa kroki jednym poleceniem (kod 1 przy rozbieżności):

```text
nabywca: Czynny: ORLEN SPÓŁKA AKCYJNA (stan na 2026-10-09)
kurs: zgodny: kurs w danych 4.3797, NBP 4.3797 (195/A/NBP/2026 z 2026-10-07, obowiązek 2026-10-08)
```

## biala-lista-vat

| Pytanie | Polecenie | Co zrobić z wynikiem |
|---|---|---|
| czy nabywca jest czynnym podatnikiem w dniu faktury | `biala-lista-vat --data RRRR-MM-DD nip NIP` | `Czynny`: normalnie; inny status lub `subject: null`: zgłoś klientowi przed wysyłką |
| czy rachunek z faktury zakupowej jest kontrahenta | `biala-lista-vat sprawdz NIP NRB` | TAK (kod 0) płać; NIE (kod 3) nie płać bez decyzji człowieka |
| wiele NIP naraz | `biala-lista-vat nip NIP1,NIP2` (do 30) | struktura `result.entries[]`, nie `result.subject` |

Pułapki: NIP z błędną sumą kontrolną daje `subject: null` i kod 0, więc „brak w wykazie” i „zły NIP” wyglądają
tak samo; sumę kontrolną sprawdza `audyt-fa3.py` (E01) i `buduj-fa3.py`. Wynik jest ważny na dzień sprawdzenia;
`requestId` zapisz z datą. `--test` nie daje prawdziwych danych.

## nbp-kursy

`nbp-kursy do-faktury EUR DATA_OBOWIAZKU` zwraca `kurs`, `tabela`, `data_tabeli`. Do `do-faktury` podajesz datę
obowiązku podatkowego (dostawy, `data_sprzedazy`; bez niej data wystawienia), nie dzień tabeli. Kurs średni z
tabeli A, nie kupno ani sprzedaż z tabeli C. W JSON faktury: `"waluta": "EUR", "kurs": "4.3797"` (napis, kropka),
a `buduj-fa3.py` dopisuje `KursWalutyZ` i `P_14_xW`. Szczegóły liczenia: `references/kwoty-i-zaokraglenia.md`.

## gus-regon i api-pl krs

Źródło nazwy i adresu nabywcy, gdy klient ma tylko NIP. `gus-regon` na tym serwerze nie ma klucza
produkcyjnego: wynik pochodzi ze środowiska testowego GUS z fikcyjnym adresem, więc **nie przepisuj go na fakturę**;
adres produkcyjny weź z `biala-lista-vat` (pola `workingAddress`, `residenceAddress` podmiotu, a także `krs` i `regon`) albo od klienta. `api-pl krs` daje odpis z KRS
(reprezentacja, likwidacja) i numer KRS do pola `rejestry.krs` w stopce faktury (`assets/faktura-vat.json`).
Przed wysyłką porównaj nazwę w danych z rejestrową; `kontekst-faktury.py` zgłasza różnicę.

## python-api-pl

Gdy integracja ma być kodem w projekcie klienta (a nie jednorazową wysyłką): biblioteki `ksef_client` i `ksef2`,
skrypty kursu, NIP, REGON i rachunku. Zasady z tej paczki przenieś do kodu klienta: `Decimal` z `ROUND_HALF_UP`,
VAT od sumy stawki, UTF-8 bez BOM, ponawianie na `429` z `Retry-After`, zapis numeru KSeF i UPO przy każdej
fakturze, kontrola sum przed wysyłką osobnym krokiem. Wzorcem logiki liczenia jest `scripts/buduj-fa3.py`, wzorcem
kontroli `scripts/audyt-fa3.py`; zachowaj w kodzie klienta te same kody błędów E01...E16, bo opisy są w tej paczce.

## duckdb

Zestawienia z pobranych faktur zakupowych: `duckdb` czyta `indeks.tsv` z `scripts/pobierz-faktury.py`, np. sumy
VAT naliczonego według miesięcy i dostawców. Kwoty korekt są ujemne; sumuj je razem z fakturami pierwotnymi.

Kolumny `indeks.tsv` (bez nagłówka): numer KSeF, numer faktury, data wystawienia, NIP sprzedawcy, waluta, brutto, rodzaj.
Czytaj je z `read_csv(..., header=false, names=[...])` i grupuj po miesiącu i NIP.

Do kwot używaj `DECIMAL(18,2)` zamiast `DOUBLE`, gdy wynik trafia do księgowości.

## Kto za co odpowiada

| Pytanie | Rozstrzyga |
|---|---|
| czy stawka pasuje do towaru, czy potrzebny MPP (`P_18A`), czy faktura w ogóle jest wymagana | księgowość klienta; agent tylko pyta i zapisuje |
| czy XML jest zgodny ze schematem | `ksef-narzedzia waliduj` |
| czy sumy i dane się zgadzają | `scripts/audyt-fa3.py` |
| czy KSeF przyjął | `ksef` (status 200, numer, UPO) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `references/integracje.md`
