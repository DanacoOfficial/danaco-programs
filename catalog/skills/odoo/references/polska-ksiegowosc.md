---
skill: odoo
danaco-id: danaco-id-1094
program: odoo
plik: references/polska-ksiegowosc.md
temat: "Polska księgowość w Odoo 19: l10n_pl, faktura i XML FA(3) z walidacją schematem, KSeF, czego instalacja nie ma"
---

# Polska księgowość

## Kiedy czytać ten plik

Przy fakturowaniu w Polsce, e-fakturach FA(3), integracji z KSeF i planowaniu zakresu księgowości w Odoo.

## Moduły

`l10n_pl` instaluje plan kont, podatki i znaczniki pól JPK_V7; razem z nim wchodzą automatycznie (`auto_install`) `l10n_pl_edi` (XML FA(3), wysyłka przez API KSeF v2, pobieranie faktur kosztowych, UPO), `l10n_pl_edi_jst` (faktury dla jednostek samorządu) i `l10n_pl_bank_verification` (sprawdzenie pary NIP i rachunek w rządowym API przy płatnościach z Polski do Polski powyżej 15 000 zł), a także `account`, `account_edi_ubl_cii`, `base_vat`, `base_iban`, `certificate`.

```bash
nice -n 10 odoo module install -c odoo.conf -d BAZA l10n_pl
```

Zmierzone na bazie z `db init` (kraj PL): 39 s, moduły 14 do 56, plan kont `pl` (242 konta, 29 podatków). Plan kont przypisuje się sam, bo firma ma już kraj PL; sprawdź `select chart_template from res_company` (wynik `pl`).

## Faktura i XML FA(3)

`scripts/faktura-fa3.py` uruchamiany przez `odoo shell` ustawia dane firmy (NIP, adres), zakłada nabywcę, fakturę z VAT 23%, księguje ją i zapisuje XML:

```bash
FA3_PLIK=fa3.xml odoo shell -c odoo.conf -d BAZA --no-http < scripts/faktura-fa3.py
# FAKTURA FV/2026/00001 1000.0 230.0 1230.0 braki: {}
```

Plik (ok. 2,3 KB) ma `kodSystemowy="FA (3)"` i `wersjaSchemy="1-0E"`, NIP-y obu stron, `P_13_1` 1000.00, `P_14_1` 230.00 i `P_15` 1230.00. `_l10n_pl_edi_check_mandatory_fields()` sprawdza NIP i adres firmy; pusty słownik oznacza komplet. NIP-y w przykładzie mają poprawne cyfry kontrolne (wagi 6, 5, 7, 2, 3, 4, 5, 6, 7, suma modulo 11); `base_vat` sprawdza numer przy zapisie partnera i przy błędnym zgłasza `ValidationError`.

## Walidacja schematem

```bash
/danaco-nexus/danaco-programs/applications/odoo/srodowisko/bin/python scripts/waliduj-fa3.py fa3.xml
# FA(3) zgodna ze schematem
```

Po usunięciu `<P_2>` skrypt wypisuje `linia 35: Element '…P_13_1': This element is not expected. Expected is ( …P_2 ).` i kończy się kodem 1. Schemat (`l10n_pl_edi/data/fa3_schema.xsd`) importuje typy z adresów `crd.gov.pl`, więc parser potrzebuje sieci; bez niej pobierz pliki zależne i podmień `schemaLocation` na lokalne ścieżki.

## KSeF (z kodu modułu; połączenia z KSeF nie wykonywano)

Integrację włącza certyfikat KSeF wskazany w ustawieniach firmy; uwierzytelnienie podpisem XAdES lub tokenem. Wysyłka z kreatora wysyłki faktury (`account.move.send`) nadaje fakturze status `sent`, numer referencyjny i załącznik XML. Adres API wyznacza parametr systemowy `l10n_pl_edi_ksef.mode`: `prod` to `https://api.ksef.mf.gov.pl/v2`, `test` to `https://api-test.ksef.mf.gov.pl/v2`. Zadania cykliczne: status faktur co tydzień, pobieranie faktur kosztowych co 3 godziny, odnawianie tokenów co 6 dni. Pierwsze wdrożenie zawsze w trybie `test`, a kopia produkcji przechodzi neutralizację, która przełącza tryb na `test` i usuwa certyfikat.

## Czego ta instalacja nie ma

- **Pliku JPK_V7**: żaden moduł go nie generuje; `l10n_pl` daje tylko znaczniki podatkowe (K_19, K_17, K_15…) odpowiadające polom JPK_V7. Plik zbuduj własnym modułem albo w programie księgowym.
- **Modułów Enterprise** (raporty księgowe Enterprise): to wydanie Community.
- **Części modułów OCA pms**: `references/moduly-i-wybor.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `odoo` · danaco-id-1094 · plik `references/polska-ksiegowosc.md`
