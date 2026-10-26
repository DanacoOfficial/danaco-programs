---
skill: ksef
danaco-id: danaco-id-0102
program: ksef
plik: references/przyklady-rozpracowane.md
temat: "Cztery rozpracowane zlecenia na środowisku TEST: faktura z groszami, faktura w euro, odrzucenia i naprawa, korekta"
---

# Rozpracowane przykłady (TEST, 10.10.2026)

## Kiedy czytać ten plik

Gdy zlecenie jest podobne do jednego z czterech przypadków i chcesz zobaczyć rozumowanie, polecenia i wynik od
początku do końca. Wszystkie wysyłki poszły na publiczny TEST w kontekście NIP 5261040828; odpowiedzi są fikcyjne.

Wspólne przygotowanie (SKILL.md, „Przygotowanie sesji”): `HOME` na katalog zadania, `KSEF_CLI_TOKEN_STORE_KEY`,
`ksef-narzedzia test-token --zapisz tok.txt`, `ksef init ... --env TEST`, `KSEF_TOKEN=$(cat tok.txt) ksef auth login-token`.

## 1. Faktura za sześć tanich wkrętów (grosze)

**Zlecenie:** „Wystaw fakturę za 6 wkrętów po 1,30 zł netto, 23%.”

**Rozumowanie:** kilka tanich wierszy w jednej stawce to dokładnie przypadek, w którym VAT z wierszy i VAT od
sumy się rozjeżdżają. Zacznij od danych (`assets/faktura-grosze.json`), nie od XML.

```bash
python3 $SKILL_DIR/scripts/buduj-fa3.py dane.json -o f.xml --raport-vat
#   stawka 23: netto 7.80, VAT od sumy 1.79, suma VAT z wierszy 1.80  ROZNICA +0.01
python3 $SKILL_DIR/scripts/audyt-fa3.py f.xml        # OK
ksef-narzedzia waliduj f.xml                          # OK
ksef send online --invoice f.xml --wait-status --wait-upo --save-upo upo.xml
```

**Wynik:** `status_code` 200, numer KSeF, UPO 5464 B w 2,9 s. W `P_14_1` jest 1,79, `P_15` 9,59.
**Ocena:** gdyby VAT zsumowano z wierszy (1,80), KSeF przyjąłby fakturę tak samo, a nabywca z arkuszem „od sumy”
miałby 1 grosz różnicy; tylko `audyt-fa3.py` (E04) to widzi.

## 2. Usługa projektowa w euro

**Zlecenie:** „Faktura dla spedytora, 2450 EUR za projekt i 5 pakietów czcionek po 39,99 EUR, sprzedaż 8.10, wystawiona 9.10.”

**Rozumowanie:** obowiązek podatkowy to 8.10 (dostawa), więc kurs jest z ostatniego dnia roboczego przed nim, czyli
z 7.10. Nie z 9.10 (wystawienie) ani z tabeli C.

```bash
nbp-kursy do-faktury EUR 2026-10-08            # 4.3797, tabela 195/A/NBP/2026 z 2026-10-07
python3 $SKILL_DIR/scripts/kontekst-faktury.py dane.json   # nabywca Czynny, kurs zgodny, kod 0
python3 $SKILL_DIR/scripts/buduj-fa3.py dane.json -o eur.xml
```

**Wynik:** `P_13_1` 2649,95 EUR, `P_14_1` 609,49 EUR, `P_14_1W` 2669,38 PLN (609,49 x 4,3797), `P_15` 3259,44 EUR,
`KursWalutyZ` 4,3797. Przyjęta na TEST (200).
**Pułapka:** `kontekst-faktury.py` z kursem 4.4000 w danych daje `ROZBIEZNOSC` i kod 1, a KSeF przyjąłby i taki.

## 3. Trzy odrzucenia i jedna poprawka

Jedna seria prób, każda z inną przyczyną:

| Próba | Odpowiedź | Rozumowanie | Naprawa |
|---|---|---|---|
| `Podmiot1/NIP` = 7740001454 w kontekście 5261040828 | 410 „Kontekst 5261040828 nie jest uprawniony do wystawienia faktury w imieniu sprzedawcy (NIP: 7740001454)” | problem uprawnień, nie XML | zaloguj się w kontekście sprzedawcy; nie podmieniaj NIP |
| nabywca bez `JST` | 450 „invalid child element 'GV' ... expected 'AdresKoresp, DaneKontaktowe, NrKlienta, IDNabywcy, JST'” | komunikat nazywa pierwszy element, który nie pasuje; brakuje poprzedniego (`JST`) | dodaj `JST` 2 i `GV` 2 po `Adres`; wysyłka z tym samym `P_2` → 200 |
| ta sama faktura drugi raz | 440 „Duplikat faktury. Faktura o numerze KSeF ... została już prawidłowo przesłana” | pierwsza wysyłka się udała | nie ponawiaj; użyj numeru z odpowiedzi |
| ten sam numer, zmieniona nazwa towaru | 440 | numer faktury jest zajęty po przyjęciu, treść nie ma znaczenia | korekta, nie nowa wersja |

## 4. Korekta ilości

**Zlecenie:** „Dostarczono 30 m kabla zamiast 37,5 m na fakturze FV/2026/10/0042. Skoryguj.”

**Rozumowanie:** potrzebna korekta różnicowa `KOR` z wierszem „przed” (`StanPrzed`) i „po”; numer KSeF pierwotnej
jest wymagany, a KSeF go nie sprawdzi, więc agent musi pobrać pierwotną i porównać.

```bash
ksef invoice download --ksef-number NUMER_PIERWOTNEJ --out pierwotna.xml     # porównaj numer, datę i wiersze
python3 $SKILL_DIR/scripts/buduj-fa3.py korekta.json -o kor.xml --raport-vat
python3 $SKILL_DIR/scripts/audyt-fa3.py kor.xml && ksef-narzedzia waliduj kor.xml
```

**Wynik:** netto 119,63 przed i 95,70 po; sumy korekty `P_13_1` -23,93, `P_14_1` -5,50, `P_15` -29,43; na liście
KSeF `invoiceType` Kor, `grossAmount` -29.43. W paczce numer pierwotnej jest atrapą (przyjęty mimo to): w pracy
produkcyjnej nie wolno wysyłać korekty bez weryfikacji pierwotnej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `references/przyklady-rozpracowane.md`
