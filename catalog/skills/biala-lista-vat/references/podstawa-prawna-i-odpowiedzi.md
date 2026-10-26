---
skill: biala-lista-vat
danaco-id: danaco-id-0094
program: biala-lista-vat
plik: references/podstawa-prawna-i-odpowiedzi.md
temat: "Po co sprawdzać rachunek (15 000 zł, ZAW-NR, requestId), struktura odpowiedzi JSON, kody błędów MF i limity"
---

# Podstawa prawna i odpowiedzi API

## Kiedy czytać ten plik

Gdy wynik sprawdzenia ma wpływ na decyzję o przelewie, piszesz kod parsujący odpowiedź, dostajesz błąd
`WL-…` albo planujesz wiele zapytań dziennie.

## Po co sprawdzać rachunek

Stan prawny do weryfikacji przy zmianach przepisów:

- Płatność za transakcję B2B powyżej 15 000 zł brutto na rachunek spoza wykazu: wydatek nie jest kosztem
  podatkowym (art. 15d ust. 1 pkt 3 ustawy o CIT, art. 22p ustawy o PIT), a nabywca odpowiada solidarnie
  za VAT sprzedawcy (art. 117ba Ordynacji podatkowej).
- Wyjątek: zawiadomienie ZAW-NR do urzędu skarbowego w ciągu 7 dni od zlecenia przelewu.
- Sprawdzenie robi się na dzień zlecenia przelewu. Dowodem staranności jest `requestId` z odpowiedzi —
  zapisz go z datą (skrypt `scripts/przed-przelewem.sh` robi to w dzienniku CSV).
- Przy towarach i usługach z załącznika nr 15 do ustawy o VAT powyżej 15 000 zł obowiązuje też mechanizm
  podzielonej płatności.

## Struktury odpowiedzi

| Wywołanie | Struktura |
|---|---|
| `nip N`, `regon R` (jeden numer) | `result.subject` (obiekt albo `null`), `result.requestId` |
| `nip N1,N2` (wiele numerów) | `result.entries[]` z `identifier` i `subjects[]` |
| `rachunek NRB` | `result.subjects[]` |
| `sprawdz NIP NRB` | najpierw wiersz `rachunek na liscie: TAK  requestId: …`, potem JSON `result.accountAssigned` |

Kod obsługujący pojedynczy i wielokrotny numer sprawdza obecność klucza `entries` zamiast zakładać jedną
strukturę. Najważniejsze pola podmiotu: `name`, `statusVat` (`Czynny`, `Zwolniony`, brak podmiotu = `null`),
`regon`, `krs`, `workingAddress`, `accountNumbers[]`, `registrationLegalDate`, `removalDate`.

Przed obróbką wyniku `sprawdz` przez `jq` usuń pierwszy wiersz tekstowy: `sed -n '/^{/,$p'`.

## Kody wyjścia i błędy

Sprawdzone 10.10.2026:

| Sytuacja | Kod wyjścia | Wynik |
|---|---|---|
| `sprawdz`, rachunek na liście | 0 | `accountAssigned: TAK` |
| `sprawdz`, rachunek spoza listy podatnika | 3 | `accountAssigned: NIE` i `requestId` |
| `sprawdz` z numerem bez poprawnej sumy kontrolnej NRB | 1 | HTTP 400, `WL-111 Nieprawidłowy numer konta bankowego.` |
| `nip` z numerem spoza wykazu albo z błędną sumą NIP | 0 | `subject: null` |

`subject: null` z kodem 0 przy NIP z błędną sumą kontrolną (`1234567890`) oznacza, że API nie waliduje NIP —
sumę sprawdź sam (wagi 6,5,7,2,3,4,5,6,7, suma mod 11 = ostatnia cyfra).

## Środowisko testowe

`--test` kieruje do `wl-test.mf.gov.pl`. Dla prawdziwych NIP zwraca `subject: null`, ale `requestId` działa
jak w produkcji — dobre do sprawdzenia, czy kod integracji obsłuży odpowiedź. Danych z `--test` nie podawaj
jako wyniku weryfikacji.

## Limity

API MF ma dzienny limit zapytań wyszukujących; jedno zapytanie przyjmuje do 30 numerów po przecinku. Zamiast
pętli po NIP-ach łącz je w jedno zapytanie. Przy cyklicznym odpytywaniu zapisuj wynik raz dziennie do bazy
(`sqlite3`, `duckdb`) zamiast pytać przy każdym użyciu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `biala-lista-vat` · danaco-id-0094 · plik `references/podstawa-prawna-i-odpowiedzi.md`
