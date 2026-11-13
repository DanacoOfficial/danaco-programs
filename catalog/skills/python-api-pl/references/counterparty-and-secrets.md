---
skill: python-api-pl
danaco-id: danaco-id-0105
program: python-api-pl
plik: references/counterparty-and-secrets.md
temat: "Weryfikacja kontrahenta (biała lista VAT, GUS REGON) w integracjach, środowiska testowe i produkcyjne, obsługa kluczy"
---

# Kontrahent, biała lista VAT, GUS REGON i sekrety

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz w `python-api-pl` integrację, która sprawdza kontrahenta (status
VAT, rachunek, dane rejestrowe), gdy musisz obsłużyć klucze do GUS, KSeF lub Przelewy24, albo gdy
wybierasz między środowiskiem testowym a produkcyjnym usługi.

## Spis treści

1. Co jest gotowym poleceniem, a co biblioteką
2. Biała lista podatników VAT
3. Baza REGON GUS (BIR)
4. Środowisko testowe a produkcyjne
5. Klucze i sekrety
6. Sprawdzenie obecności kluczy skryptem
7. Dowody kontroli

## 1. Co jest gotowym poleceniem, a co biblioteką

| Potrzeba | Gotowe polecenie | Biblioteka w `python-api-pl` |
|---|---|---|
| status VAT i rachunki kontrahenta | `biala-lista-vat` | `httpx` do własnego zapytania |
| dane rejestrowe po NIP, REGON, KRS | `gus-regon` | `RegonAPI`, `zeep` |
| kursy walut i złota | `nbp-kursy` | `httpx` |
| faktury ustrukturyzowane | `ksef` | `ksef-client`, `ksef2` |

Gdy zadanie sprowadza się do jednego zapytania, użyj gotowego polecenia. `python-api-pl` jest
właściwy, gdy kontrola kontrahenta ma być częścią większego programu.

## 2. Biała lista podatników VAT

Stan prawny zweryfikuj przy zmianach przepisów. Płatność za transakcję B2B o wartości powyżej 15 000
zł brutto na rachunek spoza wykazu: wydatek nie jest kosztem podatkowym (art. 15d ust. 1 pkt 3
ustawy o CIT, art. 22p PIT), a nabywca odpowiada solidarnie za VAT sprzedawcy (art. 117ba Ordynacji
podatkowej), chyba że w ciągu 7 dni od zlecenia przelewu złoży zawiadomienie ZAW-NR. Sprawdzenie
wykonuje się na dzień zlecenia przelewu, a dowodem staranności jest `requestId` z odpowiedzi
usługi. Zapisuj go w dzienniku.

Kontrola w programie powinna:

1. sprawdzić status VAT podmiotu (czynny lub nie);
2. sprawdzić, czy rachunek z faktury jest na liście tego podmiotu;
3. zapisać `requestId`, datę, NIP i skrót numeru rachunku (nie cały numer);
4. przy wyniku negatywnym oddać decyzję człowiekowi i wypisać ostrzeżenie o ZAW-NR dla kwot powyżej
   15 000 zł.

Numer rachunku (NRB) ma sumę kontrolną: nie każdy ciąg 26 cyfr jest poprawnym numerem, a usługa
odrzuca zmyślone numery kodem błędu `WL-111`. Do kontroli używaj numeru z faktury klienta.

## 3. Baza REGON GUS (BIR)

Usługa SOAP; biblioteki `RegonAPI` i `zeep`. Przy wyszukiwaniu po NIP, REGON i KRS identyfikator
odpowiada typowi wyszukiwania. Raport szczegółowy (`raport`) wymaga wyłącznie numeru REGON, a nie NIP:
najpierw wyszukaj podmiot po NIP lub KRS, odczytaj pole `Regon`, dopiero potem pobierz raport.
Dane GUS nie pokazują zadłużenia ani upadłości; do tego służy KRS i rejestry dłużników.

## 4. Środowisko testowe a produkcyjne

| Usługa | Bez klucza | Z kluczem |
|---|---|---|
| biała lista VAT | produkcja, dane rzeczywiste | tak samo (klucz niepotrzebny) |
| kursy NBP | produkcja | tak samo |
| GUS BIR | środowisko testowe z danymi testowymi | środowisko produkcyjne |

Dane testowe GUS wyglądają zwodniczo podobnie do prawdziwych: ten sam REGON i nazwa, ale adres
fikcyjny (np. `ul. Test-Krucza`). W raporcie dla klienta zawsze zapisuj, z którego środowiska
pochodzą dane GUS, żeby klient nie dostał fikcyjnego adresu jako informacji rejestrowej
kontrahenta.

## 5. Klucze i sekrety

- Klucze GUS, KSeF i Przelewy24 czytaj ze zmiennych środowiska albo z plików sekretów, nigdy z
  kodu ani z polecenia.
- Gotowe polecenie `gus-regon` czyta klucz ze zmiennej `GUS_BIR_KLUCZ` (wartość) albo
  `GUS_BIR_KLUCZ_PLIK` (ścieżka do pliku z kluczem).
- Pliki sekretów miej z prawami 0600 poza repozytorium.
- Nie wypisuj kluczy na ekran, w logach ani w wynikach; sprawdzaj samą obecność.
- Agent nie odczytuje kluczy samodzielnie; klucz ma dostarczyć zlecenie.

## 6. Sprawdzenie obecności kluczy skryptem

```
GUS_BIR_KLUCZ=wartosc python-api-pl $SKILL_DIR/scripts/sprawdz-sekrety.py GUS_BIR_KLUCZ GUS_BIR_KLUCZ_PLIK
```

Skrypt wypisuje wiersz `NAZWA: ustawiona` albo `NAZWA: brak` dla każdej podanej nazwy zmiennej i
nigdy nie wypisuje wartości. Użyj go do ustalenia, czy integracja pójdzie na środowisko produkcyjne,
czy testowe.

## 7. Dowody kontroli

| Dowód | Skąd |
|---|---|
| `requestId` | odpowiedź białej listy; oficjalne potwierdzenie kontroli |
| środowisko (testowe/produkcyjne) | komunikat usługi GUS |
| numer tabeli i data | odpowiedź NBP |
| kod błędu (`code`, `ErrorCode`) | JSON usługi; odróżnia błąd usługi od błędu sieci |

Zapisuj dowody razem z wynikiem kontroli, w dzienniku w katalogu projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-api-pl` · danaco-id-0105 · plik `references/counterparty-and-secrets.md`
