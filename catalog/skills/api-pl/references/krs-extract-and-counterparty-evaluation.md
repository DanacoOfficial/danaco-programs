---
skill: api-pl
danaco-id: danaco-id-0093
program: api-pl
plik: references/krs-extract-and-counterparty-evaluation.md
temat: "Odpis KRS: działy, odpis pełny, maskowanie danych osobowych, sumy kontrolne i decyzje po karcie kontrahenta"
---

# Odpis KRS i ocena kontrahenta

## Kiedy czytać ten plik

Gdy oceniasz kontrahenta z odpisu KRS, czytasz surowy JSON (`api-pl --json krs`), potrzebujesz historii
podmiotu (`--pelny`) albo wynik skryptu `scripts/karta-kontrahenta.py` zawiera ostrzeżenia.

## Działy odpisu

Odpis z API Ministerstwa Sprawiedliwości (`api-krs.ms.gov.pl`) ma klucze `odpis.dane.dzial1` … `dzial6`.

| Dział | Klucze w JSON | Na co patrzeć |
|---|---|---|
| 1 | `danePodmiotu` (nazwa, forma, `identyfikatory.nip`, `regon`), `siedzibaIAdres`, `kapital` | zgodność nazwy i NIP z fakturą lub umową; kapitał zakładowy |
| 2 | `reprezentacja` (`nazwaOrganu`, `sposobReprezentacji`, `sklad`), `prokurenci` | kto i w jakim składzie podpisuje umowę |
| 3 | `przedmiotDzialalnosci`, `wzmiankiOZlozonychDokumentach` | PKD pasujące do usługi; czy spółka składa sprawozdania |
| 4 | zaległości, wierzytelności, egzekucje | zaległości podatkowe i ZUS z tytułem wykonawczym |
| 5 | kuratorzy | rzadko wypełniony |
| 6 | `likwidacja`, `rozwiazanieUniewaznienie`, `zawieszenieWznowienie`, upadłość, `polaczeniePodzialPrzeksztalcenie` | likwidacja lub upadłość: nie podpisuj bez decyzji właściciela |

Wartości liczbowe są napisami z przecinkiem (`"99910510,00"`); przed obliczeniami zamień `,` na `.`.

```bash
api-pl --json krs 6865 > krs.json
jq -r '.odpis.dane.dzial2.reprezentacja.sposobReprezentacji' krs.json
jq '[.odpis.dane.dzial6 | to_entries[] | select(.value != null and .value != []) | .key]' krs.json
```

## Czego w odpisie z API nie ma

- Nazwiska, imiona i PESEL członków zarządu są zamaskowane (`"N**********"`, `"7**********"`). API podaje
  liczbę osób i funkcje. Tożsamość podpisującego ustala się z odpisu PDF z wyszukiwarki ekrs.ms.gov.pl albo
  z dokumentu od kontrahenta.
- Statusu VAT i rachunków: `biala-lista-vat`.
- Danych finansowych (przychody, wynik): Repozytorium Dokumentów Finansowych.
- Podmiotów wykreślonych: API zwraca „Nie znaleziono” (kod 1) — brak w API nie znaczy, że numer nigdy nie
  istniał (sprawdzone 10.10.2026: `api-pl krs 100`).

## Odpis aktualny i pełny

Aktualny (`naglowekA`) ma tylko stan bieżący. Pełny (`--pelny`, `naglowekP`) ma historię: każde pole to lista
wpisów z `nrWpisuWprow` i `nrWpisuWykr`; wartość bieżąca to wpis bez `nrWpisuWykr`. Służy do pytań „od kiedy”,
„kto był wcześniej w zarządzie”, „czy była fuzja”. Skrypt karty obsługuje oba rodzaje odpisu.

## Rejestr P i S

P — przedsiębiorcy, S — stowarzyszenia, fundacje i inne organizacje bez działalności gospodarczej. Gdy przy
domyślnym `--rejestr P` program wypisze „Nie znaleziono … (dla stowarzyszeń: --rejestr S)”, powtórz zapytanie
z `--rejestr S`. 10.10.2026 KRS 116212 (Związek OSP RP) był zwracany w obu wariantach.

## Sumy kontrolne przed zapytaniem

Literówka w numerze z faktury daje „Nie znaleziono”, więc najpierw sprawdź sumę:

- NIP: wagi 6,5,7,2,3,4,5,6,7; suma mod 11 = ostatnia cyfra (wynik 10 — NIP nieprawidłowy).
- REGON-9: wagi 8,9,2,3,4,5,6,7; REGON-14: 2,4,8,5,0,9,7,3,6,1,2,4,8; suma mod 11 mod 10.
- KRS podaje REGON jednostki głównej jako 14 cyfr z dopisanym `00000` (`49270733300000`) — to nie jest
  poprawny REGON-14; liczy się pierwsze 9 cyfr. Skrypt karty uwzględnia ten przypadek.

## Decyzje po karcie kontrahenta

| Sygnał | Decyzja |
|---|---|
| reprezentacja „łącznie” (dwóch członków, członek z prokurentem) | umowa podpisana przez jedną osobę jest wadliwa; poproś o drugi podpis albo pełnomocnictwo |
| `dzial 6: likwidacja`, upadłość | nie zawieraj umowy bez decyzji właściciela; w likwidacji reprezentuje likwidator |
| `dzial 6: zawieszenieWznowienie` | porównaj `dataZawieszenia` i `dataWznowienia`; brak daty wznowienia = działalność zawieszona |
| `dzial 4: …` | ryzyko niewypłacalności; przy przedpłacie odmów albo zabezpiecz |
| sprawozdanie starsze niż rok poprzedni | sygnał spółki nieprowadzącej działalności |
| `ZLA SUMA` przy NIP | błąd w rejestrze albo w danych; nie przyjmuj NIP bez potwierdzenia |

Po karcie zawsze `biala-lista-vat sprawdz NIP NRB` w dniu przelewu: zapłata powyżej 15 000 zł brutto na
rachunek spoza wykazu pozbawia kosztu podatkowego i grozi solidarną odpowiedzialnością za VAT; `requestId`
z odpowiedzi jest dowodem sprawdzenia.

## Weryfikacja wielu numerów

```bash
while read -r n; do
  api-pl --json krs "$n" > "krs-$n.json" 2>/dev/null || { echo "$n BRAK"; continue; }
  python3 "$SKILL_DIR/scripts/karta-kontrahenta.py" < "krs-$n.json" > "karta-$n.txt"; echo "$n kod=$?"
  sleep 0.5
done < numery.txt
```

API nie publikuje limitu; 02.10.2026 76 zapytań po kolei przeszło bez blokady (ok. 0,25 s na zapytanie).
Przy setkach numerów zostaw przerwę, a numery „BRAK” sprawdź jeszcze z `--rejestr S`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `api-pl` · danaco-id-0093 · plik `references/krs-extract-and-counterparty-evaluation.md`
