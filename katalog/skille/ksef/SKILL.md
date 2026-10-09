---
name: ksef
description: "Krajowy System e-Faktur (KSeF 2.0) z wiersza poleceń — `ksef` (ksef-client, pełny klient: profile środowisk TEST/DEMO/PROD, uwierzytelnienie tokenem, wysyłka i pobieranie faktur ustrukturyzowanych FA(3), UPO, status publiczny Latarni) oraz `ksef-narzedzia` (walidacja plików XML faktur wobec oficjalnego XSD FA(3) całkowicie offline, plus logowanie i generowanie tokenu na środowisku TEST wbudowanym certyfikatem testowym, bez żadnego klucza klienta). Sięgaj po ten skill przy: przygotowaniu integracji fakturowania z KSeF dla klienta, walidacji wygenerowanych faktur XML przed wysyłką, sprawdzeniu bieżącego stanu/awarii systemu KSeF, oraz przy nauce pełnego cyklu (uwierzytelnienie → wysyłka → UPO) na bezpiecznym środowisku testowym Ministerstwa Finansów, bez ryzyka dla rzeczywistych danych podatkowych klienta."
license: "`ksef` (pakiet `ksef-client` 0.17.1) i `ksef-narzedzia` (skrypt własny korzystający z biblioteki `ksef2`) — bez ograniczeń licencyjnych blokujących użycie. Sam Krajowy System e-Faktur to usługa państwowa (Ministerstwo Finansów), bezpłatna, obowiązkowa dla podatników VAT od 2026/2027 — korzystanie podlega przepisom prawa podatkowego, nie regulaminowi komercyjnemu."
---

# ksef — e-faktury FA(3): poprawne merytorycznie, wysłane, potwierdzone

Dwa polecenia: `ksef` (ksef-cli 0.17.1 — profile, logowanie, wysyłka, pobieranie, UPO, Latarnia)
i `ksef-narzedzia` (walidacja XSD FA(3) offline, logowanie i token na TEST certyfikatem testowym).
Plus `references/kontrola_fa3.py` — kontrola merytoryczna, której XSD nie robi.

**Najważniejsza lekcja, sprawdzona 02.10.2026 na KSeF TEST:** faktura z błędną kwotą brutto
(`P_15=1203.00` zamiast 1230.00) przeszła `ksef-narzedzia waliduj` (OK) i została **przyjęta przez
KSeF** (`status_code: 200`, `Sukces`, nadany numer KSeF). KSeF sprawdza tylko schemat. Faktury
przyjętej do KSeF nie da się usunąć ani podmienić — błąd naprawia wyłącznie faktura korygująca.
Dlatego kontrola merytoryczna **przed** wysyłką jest obowiązkowym krokiem.

## 1. Wiedza dziedzinowa

**Obowiązek (stan prawny po nowelizacji ustawy o VAT z 2025 r.; przed wdrożeniem u klienta sprawdź
komunikaty MF na ksef.podatki.gov.pl):** od 1.02.2026 — podatnicy ze sprzedażą powyżej 200 mln zł
w 2024 r.; od 1.04.2026 — pozostali czynni podatnicy VAT; najmniejsi (sprzedaż dokumentowana
fakturami do 10 000 zł brutto miesięcznie) — od 1.01.2027; kary za naruszenia — od 2027 r.

**Skutki prawne, które wpływają na integrację:**
- Faktura wysłana online jest wystawiona w dniu przesłania do KSeF, a otrzymana przez nabywcę w dniu
  nadania numeru KSeF — nie w dniu z pola `P_1` ani dniu wysłania PDF-u mailem.
- Nie ma „anulowania”. Błąd → faktura korygująca (`RodzajFaktury` = `KOR`) z `DaneFaKorygowanej`
  (numer i numer KSeF faktury pierwotnej).
- Tryby awaryjne: offline24 (wystawienie poza KSeF, przesłanie najpóźniej następnego dnia roboczego),
  awaria ogłoszona przez MF w Latarni (dłuższy termin dosłania), awaria całkowita. Faktura
  przekazywana nabywcy poza KSeF (wydruk, PDF) musi mieć kod QR weryfikacji; w trybie offline także
  kod z certyfikatem wystawcy. To wymaga certyfikatu KSeF klienta — na TEST nie sprawdzone.
- Konsument (nabywca bez NIP) nie odbiera faktur z KSeF — dostaje wizualizację z kodem QR.

**Budowa FA(3)** (schemat `http://crd.gov.pl/wzor/2025/06/25/13775/`, `KodFormularza
kodSystemowy="FA (3)" wersjaSchemy="1-0E"`):

| Element | Zawartość | Na co uważać |
|---|---|---|
| `Naglowek` | kod formularza, `DataWytworzeniaFa`, `SystemInfo` | data wytworzenia nie może być z przyszłości |
| `Podmiot1` | sprzedawca: `NIP`, `Nazwa`, `Adres` | NIP = NIP kontekstu logowania (inaczej brak uprawnień) |
| `Podmiot2` | nabywca: NIP lub `BrakID`/`KodUE`+`NrVatUE`, adres, **`JST`, `GV`** (1/2 — czy jednostka samorządu, czy członek grupy VAT) | `JST` i `GV` są wymagane po `Adres` — ich brak to częsty błąd XSD |
| `Podmiot3` | inni uczestnicy (odbiorca, płatnik, JST podrzędna) | opcjonalny |
| `Fa` | `KodWaluty`, `P_1` data, `P_2` numer, sumy `P_13_x`/`P_14_x`, `P_15`, `Adnotacje`, `RodzajFaktury`, `FaWiersz`, `Platnosc` | sumy liczone według stawek, nie wierszy |

Pola sum według stawki `P_12` (z XSD): 23/22 → `P_13_1`/`P_14_1`; 8/7 → `P_13_2`/`P_14_2`; 5 →
`P_13_3`/`P_14_3`; 4/3 (ryczałt taksówek) → `P_13_4`; `0 KR` → `P_13_6_1`; `0 WDT` → `P_13_6_2`;
`0 EX` → `P_13_6_3`; `zw` → `P_13_7`; `np I` → `P_13_8`; `np II` → `P_13_9`; `oo` (odwrotne
obciążenie) → `P_13_10`; marża → `P_13_11`. `P_15` = suma wszystkich `P_13_x` + `P_14_x`.
VAT liczy się od sumy netto danej stawki (zaokrąglenie do grosza), nie jako suma VAT z wierszy.

`RodzajFaktury`: `VAT`, `KOR`, `ZAL` (zaliczkowa), `ROZ` (rozliczająca zaliczki), `UPR`
(uproszczona do 450 zł/100 EUR), `KOR_ZAL`, `KOR_ROZ`. `FormaPlatnosci`: 1 gotówka, 2 karta,
3 bon, 4 czek, 5 kredyt, 6 przelew, 7 mobilna. `Adnotacje` (`P_16`…`P_23`, `PMarzy`, `Zwolnienie`)
są wymagane zawsze — wartości 1/2 lub „N” oznaczają tak/nie.

Wzór kompletnej faktury: `/danaco-nexus/danaco-programs/dokumenty/api-pl/program/przyklad-fa3.xml`.

## 2. Przepis główny — od danych do UPO

```bash
export HOME=$TMPDIR/ksef-dom KSEF_CLI_TOKEN_STORE_KEY='fraza-lokalna-zadania'   # ~ jest zamknięte do zapisu
mkdir -p "$HOME"
R=/danaco-nexus/danaco-programs/katalog/skille/ksef/references

# 1. kontrola merytoryczna i schematu — obie muszą dać OK
python3 $R/kontrola_fa3.py faktura.xml && ksef-narzedzia waliduj faktura.xml

# 2. profil i logowanie (TEST: token z certyfikatu testowego; PROD: token klienta w zmiennej KSEF_TOKEN)
ksef-narzedzia test-token --nip 5261040828 --opis "integracja-proba" --zapisz "$TMPDIR/tok.txt"   # plik 600
ksef init --name t --env TEST --context-type nip --context-value 5261040828 --non-interactive --set-active
KSEF_TOKEN=$(cat "$TMPDIR/tok.txt") ksef auth login-token        # → Authentication successful, saved: True

# 3. wysyłka z czekaniem na status i UPO
ksef send online --invoice faktura.xml --wait-status --wait-upo --save-upo upo.xml
```
Sprawdzone 02.10.2026: token 3,9 s, wysyłka ze statusem i UPO 3,1 s → `status_code: 200`,
`ksef_number: 5261040828-20261002-1A3868C00000-09`, `upo.xml` 5460 B.

Ważne szczegóły:
- `--opis` tokenu musi mieć co najmniej 5 znaków (`g10` → `ValidationError … string_too_short`).
- Token **nigdy** jako `--ksef-token` w argumencie (widoczny w `ps`; program sam ostrzega) —
  zmienna `KSEF_TOKEN` albo ukryty monit.
- Bez `KSEF_CLI_TOKEN_STORE_KEY` (brak keyringu) sesja nie przetrwa do następnego wywołania:
  `ksef auth status` → `has_tokens: False`.
- `HOME` przestaw na katalog zadania — profil i sesja trafiają do `$HOME/.config/ksef-cli`.
- 5261040828 (GUS) to NIP powszechnie używany na publicznym, współdzielonym TEST — widać tam cudze
  faktury (`E2E-VAT`, `E2E-KOR-KSEF`).

**Wynik jest dobry, gdy:** kontrola merytoryczna i XSD dały OK, `status_code` 200, UPO zapisane na
dysku, numer KSeF zapisany w systemie sprzedaży przy fakturze (będzie potrzebny do korekty).

## 3. Kontrola merytoryczna (`references/kontrola_fa3.py`)

Sprawdza: sumy kontrolne NIP stron, ilość × cena = wartość wiersza, suma wierszy danej stawki =
`P_13_x`, `P_14_x` = netto × stawka (±0,01), `P_15` = netto + VAT, `P_1` nie z przyszłości, termin
płatności ≥ `P_1`, suma kontrolna IBAN rachunku, `DaneFaKorygowanej` dla korekt. Kod 0 — OK, 2 — błędy.

Sprawdzone na wzorze z czterema wprowadzonymi błędami (XSD dla tego pliku: `OK`):
```
BLAD	zla.xml
  blad:  wiersz 1: ilosc 2.0000 x cena 1000.00 != wartosc 1000.00
  blad:  P_14_1=230.50, a 1000.00 x 23% = 230.00
  blad:  P_15=1203.00, a suma netto + VAT = 1230.50
  blad:  termin platnosci 2026-09-01 przed data wystawienia 2026-09-28
```
Wiersze w cenach brutto (`P_11A`) skrypt tylko zgłasza jako uwagę — sumy liczy wtedy system
klienta inaczej. Czego skrypt nie sprawdza (decyzja księgowa): czy stawka pasuje do towaru,
czy wymagany jest mechanizm podzielonej płatności (`P_18A`), czy nabywca jest czynnym podatnikiem
VAT (`biala-lista-vat` ze skilla `api-pl`).

## 4. Walidacja XSD (`ksef-narzedzia waliduj`)

```bash
ksef-narzedzia waliduj a.xml b.xml        # wiersz OK/BLAD na plik; kod 1, gdy którykolwiek błędny; bez sieci
```
Komunikat wskazuje dokładne naruszenie, np. NIP spoza wzorca
`[1-9]((\d[1-9])|([1-9]\d))\d{7}` albo `Element 'Podmiot2': Missing child element(s). Expected is one
of (AdresKoresp, DaneKontaktowe, NrKlienta, IDNabywcy, JST)` — ten drugi pojawia się, gdy przy
kopiowaniu bloków zgubisz `JST`/`GV` z `Podmiot2`. Przy zamianie stron faktury zamieniaj tylko
`DaneIdentyfikacyjne` i `Adres`.

## 5. Odczyt faktur i diagnostyka

```bash
ksef invoice list --from 2026-07-01 --to 2026-09-28 --page-size 50      # zakres najwyżej 100 dni
ksef --json invoice list --from … --to …   # {ok, command, profile, data:{items:[{ksefNumber, invoiceHash, seller, buyer, netAmount, grossAmount}]}, errors, meta}
ksef invoice download --ksef-number NUMER --out f.xml --overwrite         # sha256_base64 = invoiceHash z listy
ksef health check                                                         # base_url, auth, token_store
ksef lighthouse status; ksef lighthouse messages                         # komunikaty o awariach
ksef-narzedzia test-logowanie --nip 5261040828                           # limity: 1 MB/fakturę (3 MB z załącznikiem), 10 000 faktur w sesji
```
- Zakres > 100 dni → lokalny `VALIDATION_ERROR` — dziel na okresy.
- Latarnia na TEST wciąż pokazuje 02.10.2026 `TOTAL_FAILURE` z 31.01.2026 i `end: null` — patrz na
  daty `start`/`published`; świeży wpis bez `end` traktuj jako trwającą awarię (tryb awaryjny).
- `ksef send batch`, `ksef session` (sesje wznawialne), `ksef iz` (identyfikator zbiorczy, do 500
  faktur), `ksef export` — dostępne, nie sprawdzane w tym skillu; zacznij od `--help` i limitów.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| faktura przyjęta, a kwoty złe | KSeF sprawdza tylko schemat | `kontrola_fa3.py` przed wysyłką; po fakcie — korekta KOR |
| `Missing child element(s) … JST` | brak `JST`/`GV` w `Podmiot2` | dodaj po `Adres` (`2`/`2` dla zwykłej firmy) |
| `has_tokens: False` w kolejnym wywołaniu | brak zapisu sesji | `KSEF_CLI_TOKEN_STORE_KEY` + `HOME` zadania |
| `KSeF token is required` | `KSEF_TOKEN` pusty | sprawdź plik tokenu (`--zapisz` nie tworzy pliku przy błędzie) |
| `string_too_short` przy tokenie | `--opis` krótszy niż 5 znaków | dłuższy opis |
| `Permission denied` w `~/.config` | `~` zamknięte do zapisu | `HOME=$TMPDIR/…` |
| `Date range exceeds KSeF limit` | > 100 dni | porcje ≤ 100 dni |
| brak uprawnień przy wysyłce | NIP `Podmiot1` ≠ kontekst logowania | ten sam NIP w profilu i fakturze |

## 7. Łączenie z innymi programami

- `api-pl` (skill): karta kontrahenta z KRS, `biala-lista-vat` (status VAT i rachunek nabywcy),
  `nbp-kursy do-faktury` (kurs z dnia poprzedzającego dla faktur w walucie, pola `P_14_xW`).
- `xmllint --format` — czytelny podgląd XML; `jq` — wynik `ksef --json`.
- `carbone-render`/`weasyprint` — wizualizacja faktury dla nabywcy bez KSeF (pamiętaj o kodzie QR).
- Odoo (`/danaco-nexus/danaco-programs/aplikacje/odoo`, moduł `l10n_pl_edi`) — gdy klient potrzebuje pełnego
  systemu fakturowania zamiast skryptów.

## 8. Licencja

`ksef-client` 0.17.1 i `ksef-narzedzia` (na bibliotece `ksef2`) — użycie komercyjne bez ograniczeń.
KSeF — bezpłatna usługa Ministerstwa Finansów; środowisko TEST służy wprost do testów integracji.
