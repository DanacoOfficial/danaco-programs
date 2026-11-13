---
skill: python-api-pl
danaco-id: danaco-id-0105
program: python-api-pl
plik: references/nbp-rates-and-foreign-currency-invoices.md
temat: "Kursy NBP przez httpx: kurs bieżący i z daty, kurs do faktury, zakres 367 dni, przykłady zmierzone"
---

# Kursy NBP i faktury w walucie

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy przeliczasz fakturę walutową na złote, pobierasz kurs średni NBP w
skrypcie albo budujesz szereg kursów z kilku dni, i chcesz zrobić to w `python-api-pl` przez
`httpx` zamiast gotowego polecenia `nbp-kursy`.

## Spis treści

1. Źródło danych
2. Kurs bieżący i z daty
3. Kurs do faktury
4. Wyniki zmierzone
5. Zakres dat i limit
6. Błędy i dni bez tabeli
7. Kiedy gotowe polecenie nbp-kursy

## 1. Źródło danych

Kursy średnie walut (tabela A) publikuje Narodowy Bank Polski pod adresem
`https://api.nbp.pl/api/exchangerates/rates/a/<kod waluty>/`. Dostęp jest bezpłatny i nie wymaga
klucza. Przykład z rejestru programów:

```
python-api-pl -c "import httpx; print(httpx.get('https://api.nbp.pl/api/exchangerates/rates/a/eur/?format=json').json()['rates'][0]['mid'])"
```

Sieć jest wymagana. W środowisku produkcyjnym agenta ruch HTTPS idzie przez proxy; domena
`api.nbp.pl` jest publicznym adresem HTTPS.

## 2. Kurs bieżący i z daty

```
python-api-pl $SKILL_DIR/scripts/kurs-nbp.py eur
python-api-pl $SKILL_DIR/scripts/kurs-nbp.py eur --data 2026-09-25
```

Skrypt wypisuje cztery wiersze: `waluta:`, `tabela:`, `data:`, `kurs:`. Dla EUR z 2026-09-25 wynik
to tabela `187/A/NBP/2026` i kurs `4.375`. Gdy dla danej daty nie ma tabeli (sobota, niedziela,
święto), NBP odpowiada kodem 404, a skrypt kończy się komunikatem
`BŁĄD: NBP nie ma notowania ... (dzień bez tabeli?)`.

## 3. Kurs do faktury

Zasada (art. 31a ustawy o VAT; stan prawny zweryfikuj przy zmianach przepisów): przy fakturach w
walucie obcej stosuje się kurs średni NBP z ostatniego dnia roboczego poprzedzającego dzień
powstania obowiązku podatkowego, zwykle dzień wystawienia lub dostawy. Na fakturze podaj kurs,
numer tabeli i jej datę.

```
python-api-pl $SKILL_DIR/scripts/kurs-do-faktury.py eur 2026-09-26
```

Skrypt pobiera notowania z dziesięciu dni przed podaną datą (do dnia poprzedzającego) i wybiera
ostatnie. Wiersze wyniku: `tabela:`, `data_tabeli:`, `kurs:`, `podstawa:`; ostatni zapisuje
zastosowaną regułę i nadaje się do wklejenia w opis księgowy.

## 4. Wyniki zmierzone

| Waluta i data faktury | Tabela | Data tabeli | Kurs |
|---|---|---|---|
| EUR, 2026-09-26 (sobota) | `187/A/NBP/2026` | 2026-09-25 | 4.375 |
| EUR, 2026-10-01 | `190/A/NBP/2026` | 2026-09-30 | 4.3672 |
| EUR, poniedziałek 2026-09-28 | tabela z piątku | 2026-09-25 | 4.375 |

Dla soboty skrypt cofa się do piątku, bo ostatnim dniem roboczym z tabelą jest piątek.

## 5. Zakres dat i limit

API NBP pozwala pobrać notowania z zakresu dat jednym zapytaniem
(`.../rates/a/<waluta>/<od>/<do>/`), ale nie więcej niż 367 dni na zapytanie. Dla dłuższych szeregów
wykonuj kolejne zapytania w pętli, każde dla zakresu do 367 dni. Zakres jednym zapytaniem jest
szybszy niż osobne zapytanie dla każdego dnia (np. kursy z całego miesiąca dla księgowości).

## 6. Błędy i dni bez tabeli

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `BŁĄD: NBP nie ma notowania` | data bez tabeli (weekend, święto) lub waluta spoza tabeli A | użyj `kurs-do-faktury.py` albo inny dzień |
| `httpx.ConnectError` | brak sieci lub proxy | sprawdź połączenie z `api.nbp.pl` |
| `httpx.HTTPStatusError` | błąd po stronie NBP | ponów później |
| `BŁĄD: brak notowań ... w 10 dniach` | bardzo długa przerwa lub zła waluta | sprawdź kod waluty |

## 7. Kiedy gotowe polecenie nbp-kursy

Polecenie `nbp-kursy` robi to samo bez pisania kodu: `nbp-kursy kurs WALUTA`,
`nbp-kursy do-faktury WALUTA DATA`, `nbp-kursy tabela`, `nbp-kursy zloto`. Zakres dat w
`nbp-kursy kurs` podaje się opcjami `--od` i `--do`. Użyj skryptów z tej paczki, gdy kurs jest
częścią większego programu w Pythonie, który i tak działa w `python-api-pl`. Nie odpytuj API
cyklicznie w krótkich odstępach; pobierz kurs raz dziennie i zapisz w lokalnej bazie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-api-pl` · danaco-id-0105 · plik `references/nbp-rates-and-foreign-currency-invoices.md`
