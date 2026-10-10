---
skill: ksef
danaco-id: danaco-id-0102
program: ksef
plik: references/przeplyw-pracy.md
temat: "Od danych sprzedaży do UPO: kolejność kroków, bramki przed wysyłką i decyzje na każdym etapie"
---

# Przepływ pracy: dane, XML, kontrola, wysyłka, UPO

## Kiedy czytać ten plik

Przy każdym zleceniu, które kończy się fakturą w KSeF. Kolejność jest wiążąca, bo KSeF zatrzymuje tylko błędy
schematu, a faktury przyjętej nie da się usunąć.

## Zasada: agent nie pisze XML ręcznie

Ręcznie pisany XML psuje się w trzech miejscach: kolejność elementów (XSD), sumy (KSeF ich nie liczy) i znaki
specjalne (`&` w nazwie firmy). Dlatego dane trzymaj w JSON, a XML generuj skryptem
`scripts/buduj-fa3.py` (liczy na `Decimal`, escapuje, pilnuje kolejności, odrzuca zły NIP i rachunek).
Wzorce danych w `assets/`: `faktura-vat.json` (trzy stawki), `faktura-grosze.json` (rozjazd groszowy),
`faktura-brutto.json` (ceny brutto), `faktura-eur.json` (waluta), `faktura-zwolniona.json`,
`faktura-odwrotne-obciazenie.json`, `korekta.json`. Skopiuj najbliższy i zmień dane.

## Kroki

| # | Krok | Polecenie albo decyzja | Zatrzymaj, gdy |
|---|---|---|---|
| 1 | Ustal środowisko | TEST w próbach i ćwiczeniach, PROD tylko na polecenie klienta z jego tokenem | nie wiadomo, które środowisko |
| 2 | Zweryfikuj nabywcę | `biala-lista-vat nip NIP`; dla firmy z umowy `gus-regon` albo `api-pl krs` | status inny niż Czynny: zgłoś klientowi, faktura i tak jest możliwa |
| 3 | Kurs dla waluty | `nbp-kursy do-faktury EUR DATA_OBOWIAZKU` | brak daty obowiązku podatkowego |
| 4 | Zbuduj dane JSON | kopia wzorca z `assets/`; ceny jako napisy (`"2450.00"`), nie liczby | brak podstawy zwolnienia przy `zw` (skrypt odmówi) |
| 5 | Wygeneruj XML | `python3 $SKILL_DIR/scripts/buduj-fa3.py dane.json -o faktura.xml --raport-vat` | kod 2 i komunikat `blad danych` |
| 6 | Kontrola treści | `python3 $SKILL_DIR/scripts/audyt-fa3.py faktura.xml` | kod 2 (E.. to błędy; U.. to uwagi do przeczytania) |
| 7 | Kontrola schematu | `ksef-narzedzia waliduj faktura.xml` | wiersz `BLAD` |
| 8 | Wysyłka | `ksef send online --invoice faktura.xml --wait-status --wait-upo --save-upo upo.xml` | `ok: false` |
| 9 | Zapis wyniku | numer KSeF, `status_code`, plik UPO, środowisko przy fakturze w systemie klienta | brak numeru KSeF |

Kroki 6 i 7 są osobno, bo robią różne rzeczy: `audyt-fa3.py` liczy sumy i sprawdza NIP, rachunek, daty i
korektę; `waliduj` sprawdza zgodność z XSD. Faktura poprawna w jednym i zła w drugim jest zła.

## Dlaczego wysyłka online, a nie wsadowa

`send online` daje status i numer KSeF jednej faktury w ok. 3 s (sprawdzone 10.10.2026 na TEST: 2,9 s z UPO
5464 B). `send batch` ma sens od kilkudziesięciu faktur, ale ma własne pułapki
(`references/sesje-wsad-i-limity.md`). Przy kilku fakturach pętla `send online` jest prostsza i daje wynik
na każdą z osobna.

## Sesja i poświadczenia

`HOME` na katalog zadania, `KSEF_CLI_TOKEN_STORE_KEY` ustawiony, token tylko w zmiennej `KSEF_TOKEN`
(SKILL.md, rozdział „Przygotowanie sesji”). Token TEST: `ksef-narzedzia test-token --zapisz plik`. Tokenów
produkcyjnych klienta nie ma w `/danaco-nexus/danaco-config/secrets/api/` (brak pliku poświadczeń KSeF w wykazie
sekretów); klient podaje własny, a Ty czytasz go z pliku 0600, nigdy z argumentu.

## Odpowiedź KSeF: co czytać

`ksef --json send online ...` zwraca `ok`, a w `data`: `status_code` (200 = przyjęta), `ksef_number`,
`session_ref`, `invoice_ref`, `upo_path`. Przy odrzuceniu `ok: false`, `errors[0].message` mówi `Invoice
processing failed with status NNN`, a `hint` zawiera opis kodu i szczegóły (`references/kody-odrzucenia.md`).

## Raport z wysyłki

Podaj: środowisko, numer faktury z systemu, numer KSeF, status, ścieżkę UPO, wynik `audyt-fa3.py` i `waliduj`.
Na TEST dodaj zdanie, że odpowiedzi środowiska testowego są fikcyjne i nie mają skutków podatkowych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `references/przeplyw-pracy.md`
