---
name: api-publiczne-pl
description: "Trzy klienty polskich publicznych API danych biznesowych — Biała lista VAT Ministerstwa Finansów (status VAT i rachunki bankowe kontrahenta, `biala-lista-vat`), baza REGON GUS (dane rejestrowe, PKD, forma prawna, `gus-regon`), kursy walut i cena złota NBP (`nbp-kursy`) — plus wspólne środowisko Python `python-api-pl` z bibliotekami klienckimi tych i pokrewnych usług (KSeF, Przelewy24). Sięgaj po ten skill przy: „sprawdź, czy kontrahent jest czynnym podatnikiem VAT i czy rachunek z faktury jest na białej liście przed przelewem\", „pobierz dane firmy po NIP do umowy/faktury\", „przelicz fakturę walutową na PLN kursem z właściwego dnia\"."
license: "biala-lista-vat, gus-regon, nbp-kursy — skrypty własne (napisane na serwerze) korzystające z publicznych, bezpłatnych API rządowych (wl-api.mf.gov.pl, GUS BIR, api.nbp.pl) — brak ograniczeń licencyjnych samych skryptów; korzystanie z API podlega regulaminom właściwych instytucji (MF, GUS, NBP), bez opłat dla typowego użycia. python-api-pl: RegonAPI (MIT), zeep (MIT), httpx (BSD), ksef-client/ksef2/przelewy24 — sprawdź licencję konkretnego pakietu przy wątpliwościach."
---

# API publiczne PL: Biała lista VAT, GUS REGON, kursy NBP

## 1. Do czego służy ta paczka i kiedy sięgać

Trzy niezależne klienty polskich publicznych rejestrów/API — wszystkie **bezpłatne**, **bez
wymaganego klucza** dla podstawowego użycia (GUS wymaga klucza tylko dla środowiska produkcyjnego —
bez klucza automatycznie korzysta z **jawnie oznaczonego** środowiska testowego GUS z danymi
fikcyjnymi, patrz sekcja 3), oraz wspólne środowisko Python dla integracji programowej:

| Narzędzie | Funkcja | Źródło |
|---|---|---|
| `biala-lista-vat` | Status VAT + rachunki bankowe kontrahenta po NIP/REGON/rachunku | wl-api.mf.gov.pl (Ministerstwo Finansów) |
| `gus-regon` | Dane rejestrowe firmy (nazwa, adres, PKD, forma prawna) po NIP/REGON/KRS | GUS BIR 1.1 (SOAP) |
| `nbp-kursy` | Kursy walut i cena złota, w tym „kurs do faktury" z właściwego dnia | api.nbp.pl (NBP) |
| `python-api-pl` | Środowisko Python z bibliotekami klienckimi (KSeF, GUS, Przelewy24) | — |

**Kiedy NIE używać i czym zastąpić:**
- Dane z Krajowego Rejestru Sądowego (KRS) jako główny cel (nie tylko pole `krs` przy okazji NIP) →
  `gus-regon krs NUMER` (obsługiwane, ale węższe niż pełne API KRS) — dla pogłębionej analizy KRS
  rozważ bezpośrednie API `api-krs.ms.gov.pl` (poza zakresem tych trzech narzędzi).
- Wystawianie/wysyłka faktur elektronicznych (KSeF) → skill `ksef` (osobny, bogatszy skill w tej
  partii) — `python-api-pl` dostarcza tylko **biblioteki** do tego celu, `ksef`/`ksef-narzedzia` to
  gotowe narzędzia CLI.
- Płatności online (Przelewy24/PayU/Tpay) jako główny cel integracji → `platnosci-pl-biblioteki`
  (osobny skill) — `python-api-pl` ma `przelewy24` jako jedną z wielu bibliotek, nie dedykowane
  narzędzie.
- Kursy walut **historyczne w masowej ilości** (lata wstecz, analiza trendu) → `nbp-kursy` obsługuje
  zakresy dat (`kurs` z zakresem, patrz `--help`), ale dla bardzo długich szeregów czasowych rozważ
  bezpośrednie pobranie z `api.nbp.pl` w pętli z uwzględnieniem limitu 367 dni na zapytanie
  (ograniczenie samego API NBP, nie tego klienta).

**Zamienniki na serwerze:** `ksef`/`ksef-narzedzia` (e-faktury, osobny skill), `httpx` (ogólny klient
HTTP, gdyby żadne z trzech narzędzi nie pokrywało specyficznego endpointu), `duckdb`/`jq` (dalsza
obróbka wyników JSON tych narzędzi).

## 1a. Po co te sprawdzenia – zasady, które decydują o użyciu (stan prawny: zweryfikuj przy zmianach przepisów)

**Biała lista podatników VAT.** Płatność za transakcję B2B o wartości **powyżej 15 000 zł brutto** na
rachunek **spoza** wykazu: wydatek nie jest kosztem podatkowym (art. 15d ust. 1 pkt 3 ustawy o CIT,
art. 22p PIT), a nabywca odpowiada solidarnie za VAT sprzedawcy (art. 117ba Ordynacji podatkowej) –
chyba że w ciągu **7 dni** od zlecenia przelewu złoży zawiadomienie **ZAW-NR**. Sprawdzenie robi się
**na dzień zlecenia przelewu**, a dowodem staranności jest `requestId` z odpowiedzi – zapisuj go.
Przy towarach i usługach z załącznika nr 15 do ustawy o VAT powyżej 15 000 zł obowiązuje też
mechanizm podzielonej płatności.

**Kurs do faktury w walucie (art. 31a ustawy o VAT):** kurs średni NBP z ostatniego dnia roboczego
**poprzedzającego** dzień powstania obowiązku podatkowego (zwykle dzień wystawienia/dostawy).
`nbp-kursy do-faktury WALUTA DATA` stosuje tę regułę (sprawdzone 01.10.2026: dla 2026-10-01 tabela
`190/A/NBP/2026` z 2026-09-30, kurs EUR 4,3672; dla poniedziałku 2026-09-28 – tabela z piątku
2026-09-25). Na fakturze podaj kurs, numer tabeli i jej datę.

**REGON/KRS** – weryfikacja kontrahenta przed umową (nazwa, adres, forma prawna, reprezentacja);
dane z GUS nie pokazują zadłużenia ani upadłości – do tego KRS (skill `api-pl`) i rejestry dłużników.

### Przepis 0. Bramka przed przelewem z dziennikiem dowodów

`references/przed_przelewem.sh NIP NRB KWOTA [dziennik.csv]` – status VAT, obecność rachunku na
liście, zapis `requestId` do dziennika CSV, kod 0 = można płacić, 1 = decyzja człowieka (z
ostrzeżeniem o ZAW-NR przy kwocie > 15 000 zł). Sprawdzone 01.10.2026: GUS z własnym rachunkiem →
`Czynny`, `TAK`, kod 0; inny NIP z tym samym rachunkiem → `NIE`, ostrzeżenie, kod 1; w dzienniku
NRB zapisywany skrótowo (`0710…0000`).

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
biala-lista-vat --help
gus-regon --help
nbp-kursy --help
```

Wszystkie trzy w `PATH` przez `/danaco-nexus/danaco-programs/bin/<nazwa>` (skrypty Python autorskie, napisane na
serwerze, korzystające z bibliotek w środowisku `python-api-pl`). **Sieć wymagana** — to jedyna
paczka w tej partii komunikująca się z prawdziwymi, zewnętrznymi serwerami przez HTTP(S); w
środowisku produkcyjnym agenta Nexusa ruch idzie przez pośrednika `127.0.0.1:3128` na portach 80/443
(adresy `wl-api.mf.gov.pl`, `wyszukiwarkaregon.stat.gov.pl`, `api.nbp.pl` to publiczne adresy HTTPS —
zgodne z regułami piaskownicy). **Testy w tym skillu wykonano z serwera testowego ns341156 z
bezpośrednim dostępem HTTPS** (potwierdzone `curl` do `api.nbp.pl` przed rozpoczęciem testów) — w
razie problemów z połączeniem w rzeczywistym zadaniu agenta, pierwszym krokiem diagnostycznym jest
sprawdzenie, czy pośrednik przepuszcza ruch do konkretnej domeny rządowej.

**Klucze API**: `gus-regon` obsługuje `GUS_BIR_KLUCZ` (wartość wprost) albo `GUS_BIR_KLUCZ_PLIK`
(ścieżka do pliku z kluczem) dla środowiska **produkcyjnego** GUS — agent **nigdy** nie odczytuje ani
nie wypisuje tych zmiennych/plików samodzielnie; jeśli zadanie nie dostarczy klucza, `gus-regon`
**automatycznie i jawnie** przełącza się na środowisko testowe GUS (komunikat na stderr, patrz
sekcja 4) — **wszystkie** przepisy tego skilla przetestowano właśnie **bez** klucza. `biala-lista-vat`
i `nbp-kursy` **nie wymagają żadnego klucza** nawet dla środowiska produkcyjnego — oba testowano z
pełnym dostępem do prawdziwych, aktualnych danych.

## 3. biala-lista-vat — status VAT i rachunki (Ministerstwo Finansów)

### Polecenia

```
biala-lista-vat [--data RRRR-MM-DD] [--test] {nip,regon,rachunek,sprawdz} ...
```
`nip`/`regon` (do 30 identyfikatorów po przecinku) — pełne dane podatnika. `rachunek NRB` — lista
podatników posiadających dany rachunek. `sprawdz NIP NRB` — bezpośrednia odpowiedź TAK/NIE + `requestId`
(**dowód** kontroli do zachowania — `requestId` jest oficjalnym potwierdzeniem wykonania sprawdzenia
zgodnie z ustawą, istotne prawnie przy sporach o należytą staranność podatkową). `--test` — środowisko
testowe MF (`wl-test.mf.gov.pl`) zamiast produkcyjnego. `--data` — stan na dowolny dzień wstecz.

### Przepisy przetestowane

Podmiot testowy: NIP **5261040828** — Główny Urząd Statystyczny (rzeczywisty, publiczny podmiot,
dobrze udokumentowany, bez ryzyka ujawnienia danych wrażliwych prywatnego kontrahenta).

**1. Środowisko testowe (`--test`) — dane zawsze puste/kontrolowane.**
```bash
biala-lista-vat --test nip 5261040828
```
Wynik próby: **0,x s**, `{"result": {"subject": null, "requestId": "RisrF-98l0jh3", ...}}` —
środowisko testowe MF nie ma rzeczywistych danych tego podmiotu (zwraca `null`), ale mechanizm
`requestId` działa identycznie jak produkcyjnie — dobre do testowania **integracji** (czy kod
poprawnie obsłuży odpowiedź) bez ryzyka pomyłki na prawdziwych danych.

**2. Środowisko PRODUKCYJNE — pełne, rzeczywiste dane.**
```bash
biala-lista-vat nip 5261040828
```
Wynik próby: **1,19 s**, pełny, rzeczywisty rekord: `"name": "GŁÓWNY URZĄD STATYSTYCZNY"`,
`"statusVat": "Czynny"`, `"regon": "000331501"`, adres, data rejestracji **1996-01-29**, oraz **7
rzeczywistych numerów rachunków bankowych** na białej liście tego podmiotu. Potwierdzone: bez
żadnego klucza, pełny dostęp produkcyjny do rzeczywistego rejestru MF.

**3. Wiele NIP-ów naraz — struktura JSON różni się od pojedynczego zapytania.**
```bash
biala-lista-vat nip 5261040828,7740001454
```
Wynik: **struktura zagnieżdżona inaczej** niż w zapytaniu pojedynczym — `{"result": {"entries":
[{"identifier": "5261040828", "subjects": [{...}]}, {"identifier": "7740001454", "subjects":
[...]}]}}`, **nie** płaska lista `result.subjects[]`. **Pułapka dla kodu parsującego**: pisząc
skrypt obsługujący **oba** przypadki (pojedynczy i wielokrotny NIP), sprawdzaj obecność klucza
`entries` (wiele) vs `subject` (pojedynczy) zamiast zakładać jedną, stałą strukturę odpowiedzi.

**4. `sprawdz` — kontrola formatu numeru rachunku (bramka walidacji API).**
```bash
biala-lista-vat sprawdz 5261040828 26999999990000000000000000
```
Wynik: **HTTP 400**, `{"code": "WL-111", "message": "Nieprawidłowy numer konta bankowego."}` —
zmyślony numer (nawet poprawnej długości 26 cyfr) **nie przeszedł** walidacji API MF (numer NRB ma
wbudowaną sumę kontrolną — nie każdy ciąg 26 cyfr jest poprawnym numerem rachunku). Klient
poprawnie przekazuje kod błędu MF (`WL-111`) i czytelny komunikat zamiast surowego wyjątku HTTP —
do realnej kontroli rachunku **zawsze** używaj prawdziwego numeru NRB z faktury klienta, nie
przykładowego/losowego ciągu cyfr.

**5. Stan na dzień historyczny (`--data`).**
```bash
biala-lista-vat --data 2026-01-15 nip 5261040828
```
Wynik: dane identyczne jak bieżące (rejestracja VAT tego podmiotu nie zmieniła się od 2026-01-15) —
mechanizm działa, przydatny do sprawdzenia **retrospektywnego** przy sporze o to, czy kontrahent był
czynnym podatnikiem VAT **w dniu wystawienia** konkretnej faktury z przeszłości, nie tylko dziś.

**6. `rachunek` — wyszukanie podatnika po numerze rachunku (kierunek odwrotny do `sprawdz`).**
```bash
biala-lista-vat rachunek 07101010100024791339300000
```
Wynik: `{"result": {"subjects": [{"name": "GŁÓWNY URZĄD STATYSTYCZNY", ...}]}}` — poprawnie
zidentyfikowany właściciel rachunku (jeden z siedmiu numerów znalezionych wcześniej dla tego NIP,
przepis 2) — użyteczne w kierunku **odwrotnym** niż `sprawdz`: „mam tylko numer rachunku z przelewu
przychodzącego, chcę wiedzieć, czyj to rachunek", zamiast „mam NIP i rachunek, chcę potwierdzić
zgodność".

## 4. gus-regon — dane rejestrowe (baza REGON)

### Polecenia

```
gus-regon {nip,regon,krs} IDENTYFIKATOR
gus-regon raport REGON --typ {P,F,LP,LF} --pkd
```

### Przepisy przetestowane

**1. Wyszukanie po NIP — bez klucza, jawnie oznaczone środowisko testowe.**
```bash
gus-regon nip 5261040828
```
Wynik próby: **0,81 s**, komunikat na stderr: `gus-regon: brak GUS_BIR_KLUCZ/GUS_BIR_KLUCZ_PLIK -
srodowisko TESTOWE GUS (dane testowe)` — **przejrzyste, jawne** ostrzeżenie, że to dane **testowe**,
nie produkcyjne (w kontraście do `biala-lista-vat`, które bez klucza i tak korzysta z produkcji).
Zwrócony rekord **wygląda podobnie** do realnego (ten sam REGON `000331501`, ta sama nazwa), ale z
wyraźnie fikcyjnym adresem: `"Ulica": "ul. Test-Krucza"` (ulica o tej nazwie nie istnieje w
Warszawie) — jednoznaczny sygnał danych testowych GUS, nie prawdziwego rejestru.

**2. PUŁAPKA potwierdzona testem: `raport` wymaga REGON, NIE działa z NIP.**
```bash
gus-regon raport 5261040828 --typ P --pkd
```
Wynik: błąd API `"ErrorCode": "5", "ErrorMessagePl": "Nieprawidłowa lub pusta nazwa raportu lub
nieprawidłowy identyfikator."` — mimo że `nip`/`regon`/`krs` jako **wyszukiwanie** akceptują
odpowiedni identyfikator każdy swojego typu, **`raport` wymaga wyłącznie REGON**, niezależnie od tego,
jakim identyfikatorem posłużono się wcześniej do znalezienia podmiotu. Zawsze **najpierw**
`nip`/`krs` → odczytaj pole `Regon` z wyniku → **dopiero potem** `raport REGON`.

**3. `raport` z poprawnym identyfikatorem (REGON z przepisu 1) — sukces.**
```bash
gus-regon raport 000331501 --typ P --pkd
```
Wynik: `[{"praw_pkdKod": "8411Z", "praw_pkdNazwa": "KIEROWANIE PODSTAWOWYMI RODZAJAMI DZIAŁALNOŚCI
PUBLICZNEJ", "praw_pkdPrzewazajace": "1"}]` — poprawny kod PKD **8411Z** (administracja publiczna
ogólna) dla GUS, oznaczony jako **przeważający** rodzaj działalności (`praw_pkdPrzewazajace: "1"`).
Potwierdza pełny, poprawny łańcuch: `nip` → odczyt `Regon` → `raport REGON --pkd`.

**4. Wyszukiwanie bezpośrednio po REGON (zamiast NIP).**
```bash
gus-regon regon 000331501
```
Wynik: identyczny rekord co wyszukiwanie po NIP (przepis 1) — potwierdza, że oba identyfikatory
(`nip`/`regon`) prowadzą do tego samego podmiotu, przydatne gdy dostępny jest tylko jeden z dwóch
numerów (np. REGON z wcześniejszego dokumentu, bez znajomości NIP).

## 5. nbp-kursy — kursy walut i cena złota (NBP)

### Polecenia

```
nbp-kursy kurs WALUTA [--data RRRR-MM-DD]
nbp-kursy do-faktury WALUTA DATA
nbp-kursy tabela [--data RRRR-MM-DD]
nbp-kursy zloto [--data RRRR-MM-DD]
```

### Przepisy przetestowane

**1. Kurs bieżący EUR.**
```bash
nbp-kursy kurs EUR
```
Wynik próby: **0,34 s**, `{"table": "A", "currency": "euro", "code": "EUR", "rates": [{"no":
"188/A/NBP/2026", "effectiveDate": "2026-09-28", "mid": 4.3769}]}` — realny, aktualny kurs
średni NBP.

**2. Kurs z konkretnego dnia (tabela A, przeliczeniowa).**
```bash
nbp-kursy kurs EUR --data 2026-09-25
```
Wynik: `4.375` z tabeli `187/A/NBP/2026` — potwierdzone, że parametr daty poprawnie zwraca
**historyczny** kurs z konkretnej, publikowanej tabeli NBP.

**3. `do-faktury` — logika „ostatni dzień roboczy przed datą" sprawdzona na weekendzie.**
```bash
nbp-kursy do-faktury EUR 2026-09-26
```
`2026-09-26` to **sobota** (dzień bez publikowanej tabeli NBP). Wynik: `{"tabela": "187/A/NBP/2026",
"data_tabeli": "2026-09-25", "kurs": 4.375, "podstawa": "ostatni dzien roboczy przed 2026-09-26"}`
— **potwierdzone: narzędzie poprawnie cofnęło się do piątku 2026-09-25** (ostatni dzień roboczy z
opublikowaną tabelą), dokładnie zgodnie z ustawową zasadą przeliczania faktur walutowych (kurs z
ostatniego dnia roboczego **poprzedzającego** dzień powstania obowiązku podatkowego). Pole
`podstawa` w odpowiedzi jawnie dokumentuje zastosowaną regułę — gotowe do zacytowania w opisie
księgowym faktury.

**4. Pełna tabela kursów.**
```bash
nbp-kursy tabela
```
Wynik: **32 waluty** w bieżącej tabeli A — do jednorazowego pobrania wszystkich kursów zamiast N
osobnych zapytań o pojedyncze waluty.

**5. Cena złota.**
```bash
nbp-kursy zloto
```
Wynik: `[{"data": "2026-09-28", "cena": 530.05}]` — cena 1 grama złota w PLN wg NBP na dany dzień.

**6. PUŁAPKA potwierdzona testem: nazwa flag zakresu dat w `kurs` to `--od`/`--do`, nie `--data-od`/`--data-do`.**
```bash
nbp-kursy kurs EUR --data-od 2026-09-22 --data-do 2026-09-25   # BŁĄD: unrecognized arguments
nbp-kursy kurs EUR --od 2026-09-22 --do 2026-09-25             # POPRAWNIE
```
Wynik poprawnego wywołania: **4 notowania** z tabel `184`–`187/A/NBP/2026` (22–25 września), każde z
własnym numerem tabeli i kursem średnim (`4.3463` → `4.3588` → `4.39` → `4.375`) — gotowy szereg do
wykresu zmienności kursu w zadanym okresie, jednym wywołaniem zamiast czterech osobnych zapytań o
pojedyncze dni. Argparse zgłasza błędne flagi **czytelnym** komunikatem `unrecognized arguments`
(nie crashem) — zawsze sprawdzaj `SUBKOMENDA --help` (nie tylko `nbp-kursy --help` ogólny) przy
niepewności co do dokładnej nazwy flagi danej podkomendy, każda z czterech (`kurs`/`do-faktury`/
`tabela`/`zloto`) może mieć własny, nieoczywisty z góry zestaw opcji.

## 6. python-api-pl — środowisko Python

### Przepisy przetestowane

**1. Kontrola importu wszystkich kluczowych bibliotek jednym poleceniem.**
```bash
python-api-pl -c "import ksef_client, ksef2, RegonAPI, zeep, httpx, przelewy24; print('OK')"
```
Wynik: **`OK`** — wszystkie sześć bibliotek (KSeF 2.0 przez dwa różne pakiety klienckie, GUS BIR
przez `RegonAPI`+`zeep` jako zależność SOAP, ogólny klient HTTP `httpx`, i `przelewy24` do
płatności) importuje się bezbłędnie w tym jednym, współdzielonym środowisku.

**2. Wersje kluczowych bibliotek.**
```bash
python-api-pl -c "import httpx, zeep; print(httpx.__version__, zeep.__version__)"
```
Wynik: **httpx 0.28.1**, **zeep 4.3.3** (`RegonAPI` nie eksponuje `__version__`, rejestr programów
podaje osobno „RegonAPI 1.1.1" jako wersję pakietu). Przydatne do udokumentowania dokładnych wersji
w projekcie integracyjnym klienta, gdyby zależało na konkretnym zachowaniu API SOAP (biblioteki SOAP
bywają wrażliwe na drobne różnice wersji przy obsłudze WSDL).

## 7. Jakość studyjna, wydajność, limity, pułapki — zbiorczo

- **Wydajność**: wszystkie zapytania w tym skillu (prawdziwe wywołania sieciowe do serwerów
  rządowych) zamknęły się w **0,3–1,2 s** — szybkie, responsywne API, bez potrzeby specjalnych
  środków ostrożności czasowej.
- **Różne środowiska domyślne bez klucza**: `biala-lista-vat`/`nbp-kursy` → **produkcja** bez klucza;
  `gus-regon` → **test** bez klucza (jawnie zakomunikowane). Nie zakładaj tej samej konwencji dla
  wszystkich trzech — zawsze sprawdź komunikat na stderr przy pierwszym użyciu `gus-regon` w nowym
  kontekście, żeby nie pomylić danych testowych z produkcyjnymi w raporcie dla klienta.
- **`raport` (gus-regon) wymaga REGON, nie NIP** (sekcja 4, przepis 2) — częsta, łatwa do popełnienia
  pomyłka przy pierwszym kontakcie z tym poleceniem.
- **Struktura JSON `biala-lista-vat` różni się między zapytaniem pojedynczym a wielokrotnym** (sekcja
  3, przepis 3) — pisz kod parsujący odporny na oba warianty.
- **`sprawdz` (biala-lista-vat) waliduje sumę kontrolną numeru rachunku** (sekcja 3, przepis 4) —
  błąd „nieprawidłowy numer konta" nie zawsze oznacza problem z samym narzędziem, może oznaczać
  literówkę w numerze przepisanym z faktury.
- **Poziom praktyczny/prawny**: dla realnej kontroli „należytej staranności" przed przelewem
  (wymóg ustawowy przy transakcjach powyżej progu) **zawsze zachowaj `requestId`** ze `sprawdz` jako
  dowód wykonania kontroli w dniu płatności — to oficjalne potwierdzenie akceptowane w razie kontroli
  skarbowej.
- **Podkomendy mają własne, nieoczywiste flagi** (sekcja 5, przepis 6) — zawsze sprawdzaj pomoc
  konkretnej podkomendy (`nbp-kursy kurs --help`), nie tylko ogólną pomoc narzędzia, przed zgadywaniem
  nazwy flagi z intuicji lub analogii do innego polecenia w tej samej paczce.
- **Dane testowe GUS wyglądają zwodniczo podobnie do prawdziwych** (ta sama nazwa/REGON/NIP, tylko
  ulica zamieniona na fikcyjną) — przy budowaniu automatycznego raportu dla klienta **zawsze**
  jawnie odnotuj w wyniku, z którego środowiska (test/produkcja) pochodzą dane GUS, żeby klient nie
  otrzymał przypadkiem fikcyjnego adresu jako rzekomo prawdziwej informacji rejestrowej kontrahenta.

## 8. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch weryfikacji kontrahenta przed płatnością**: NIP z faktury → `biala-lista-vat nip NIP`
(status VAT + lista rachunków) → `biala-lista-vat sprawdz NIP RACHUNEK_Z_FAKTURY` (zgodność
konkretnego rachunku, zachowaj `requestId`) → `gus-regon nip NIP` (dane rejestrowe do umowy, **z
kluczem produkcyjnym**, jeśli dostępny w projekcie klienta) → decyzja o płatności.

**Łańcuch przeliczenia faktury walutowej**: data wystawienia faktury → `nbp-kursy do-faktury WALUTA
DATA` (kurs + uzasadnienie prawne w polu `podstawa`) → przeliczenie kwoty → zapis w księgach z
odniesieniem do numeru tabeli NBP (pole `tabela` w odpowiedzi).

**Łańcuch raportu miesięcznego kursów dla księgowości klienta**: lista dni roboczych miesiąca →
`nbp-kursy kurs WALUTA --od PIERWSZY --do OSTATNI` (jedno zapytanie zamiast ~20 osobnych) →
`duckdb`/arkusz kalkulacyjny (dalsza agregacja, np. kurs średni miesięczny do rozliczenia CIT) —
znacznie efektywniejsze niż pętla powłoki wywołująca `nbp-kursy kurs` osobno dla każdego dnia.

**Weryfikacja wyniku**:
- Pole `requestId` (biala-lista-vat) jako dowód wykonania zapytania z konkretną datą/godziną.
- Komunikat stderr `gus-regon` o środowisku (testowe/produkcyjne) jako pierwsza kontrola przed
  zaufaniem zwróconym danym.
- Pole `podstawa`/`tabela` (nbp-kursy `do-faktury`) jako samodokumentujące się uzasadnienie
  zastosowanego kursu — wklej wprost do opisu księgowego.
- Kod wyjścia procesu + obecność klucza `code`/`ErrorCode` w JSON jako bramka błędu API (odróżnij od
  błędu połączenia sieciowego, który zgłosiłby się inaczej, np. `httpx.ConnectError`).

**Kiedy NIE używać tej paczki**: żadne z trzech poleceń nie jest właściwym narzędziem do masowego,
cyklicznego pobierania (np. co minutę) — wszystkie trzy API mają nieudokumentowane, ale realne limity
grzecznościowe; przy potrzebie regularnego, częstego odpytywania (np. codzienna aktualizacja kursu dla
wielu walut) zaplanuj pojedyncze zapytanie dzienne z zapisem wyniku do lokalnej bazy (`sqlite3`,
`duckdb`) zamiast odpytywania na żądanie przy każdym użyciu w innym procesie. Do wystawiania faktur
ustrukturyzowanych (KSeF) ta paczka dostarcza tylko dane pomocnicze (status VAT, kurs przeliczeniowy)
— samo wystawienie i wysyłkę faktury obsługuje osobny skill `ksef`. Do pełnej analizy finansowej
spółki (bilans, sprawozdania) `gus-regon`/`biala-lista-vat` nie wystarczą — to rejestry statusu i
tożsamości, nie źródła danych finansowych szczegółowych.

## 9. Licencja

Same skrypty `biala-lista-vat`/`gus-regon`/`nbp-kursy` — napisane na serwerze, bez zewnętrznej
licencji ograniczającej. Korzystanie z bazowych API podlega regulaminom właściwych instytucji:
wl-api.mf.gov.pl (Ministerstwo Finansów), GUS BIR (Główny Urząd Statystyczny), api.nbp.pl (Narodowy
Bank Polski) — wszystkie trzy są **bezpłatnymi, publicznymi** rejestrami/API bez opłat za typowe
użycie. `python-api-pl`: `RegonAPI` (MIT), `zeep` (MIT), `httpx` (BSD-3-Clause) — biblioteki
`ksef-client`/`ksef2`/`przelewy24` mają własne, niezależne licencje — sprawdź konkretny pakiet przed
komercyjną redystrybucją kodu opartego na nich (samo użycie do integracji projektu klienta jest
typowym, bezpiecznym zastosowaniem). Brak wymaganego klucza dla żadnego z trzech narzędzi w
podstawowym trybie przetestowanym w tym skillu.
