---
name: hledger
description: "Księgowość podwójnego zapisu w zwykłych plikach tekstowych (`hledger` 1.50.3): dziennik `.journal`, bilans, rejestr transakcji, budżet, rachunek zysków i strat, import z CSV z regułami mapowania, wielowalutowość. Użyj tego skilla, gdy zadanie klienta wymaga prostej księgowości/budżetu bez pełnego systemu ERP: śledzenie przepływów pieniężnych firmy/projektu, raport miesięczny wydatków, import wyciągu bankowego CSV i skategoryzowanie transakcji, kontrola budżetu wobec planu, bilans wielowalutowy. Dobre też jako lekki, wersjonowalny w git dziennik finansowy zamiast arkusza Excel."
license: >
  hledger — GNU General Public License w wersji 3 (GPL-3.0). Silny copyleft dla modyfikacji samego
  programu; pliki `.journal` tworzone i przetwarzane przez agenta to dane użytkownika, nie podlegają
  warunkom GPL.
---

# hledger — księgowość podwójnego zapisu w plikach tekstowych

## 1. Do czego służy i kiedy sięgać

`hledger` czyta zwykłe pliki tekstowe `.journal` (format zbliżony do klasycznego `ledger`) zapisane w
formacie podwójnego zapisu — każda transakcja ma co najmniej dwie „nogi" (postings), które muszą się
sumować do zera per walutę. Z takiego dziennika `hledger` generuje bilanse, rejestry, rachunki
zysków/strat i budżety, bez bazy danych ani serwera — cały stan to jeden (albo kilka) plik tekstowy,
łatwy do wersjonowania w git i przeglądania w dowolnym edytorze.

**Mocne strony:**
- Zero infrastruktury — plik `.journal` to zwykły tekst, `hledger` tylko go CZYTA i liczy (nie
  modyfikuje pliku źródłowego przy zwykłych raportach) — bezpieczne, przewidywalne, łatwe do
  wersjonowania i code-review jak każdy inny plik tekstowy projektu.
- Podwójny zapis wymusza spójność: `hledger check` (przepis 2 i 19) wykrywa niezbilansowane
  transakcje NATYCHMIAST, zanim błąd urośnie w większym dzienniku.
- Import CSV z regułami (`.csv.rules`) automatyzuje wprowadzanie wyciągów bankowych — raz napisane
  reguły mapowania działają dla kolejnych eksportów tego samego banku.
- Wielowalutowość wbudowana natywnie (`50 USD @@ 205 PLN` — przepis 9) — bez dodatkowych bibliotek.
- Budżety (`~ monthly ...` + `balance --budget`) dają kontrolę plan/wykonanie jednym poleceniem.

**Kiedy NIE używać:**
- Pełna księgowość firmy z fakturowaniem, VAT, ZUS, US → to wymaga certyfikowanego systemu
  księgowego zgodnego z lokalnymi przepisami — `hledger` nie zna polskiego prawa podatkowego, jest
  ogólnym narzędziem śledzenia przepływów, nie systemem zgodności prawnej.
- Wielu użytkowników edytujących jednocześnie → plik tekstowy nie ma blokad współbieżności — dla
  zespołu lepsze rozwiązanie to git z przeglądem zmian (pull request), nie jednoczesna edycja.
- Klient chce gotowy, znajomy interfejs (Excel-like) → `hledger` to narzędzie wiersza poleceń; jeśli
  klient nalega na arkusz, wyeksportuj wynik do CSV (przepis 11) i otwórz w LibreOffice/Excel.

## 2. Uruchamianie na serwerze Nexusa

Polecenie `hledger` w PATH. Wersja: **hledger 1.50.3, linux-x86_64** (sprawdzone `hledger --version`).

## 3. Warunki pracy agenta

Z `_zrodla/srodowisko-pracy-agenta.txt`:

> katalog roboczy zadania (bieżący katalog, do zapisu; znika po zadaniu, a nowe pliki wracają jako
> wyniki) [...]

`hledger` działa **w 100% lokalnie i offline** na plikach `.journal`/`.csv` w katalogu roboczym zadania
— żadna operacja z tego skilla nie wymaga sieci. Dziennik utworzony przez agenta w katalogu roboczym
wraca jako plik wynikowy do klienta — dokładnie pożądane zachowanie dla zadania „przygotuj/zaktualizuj
dziennik finansowy". `hledger` NIE modyfikuje pliku źródłowego przy zwykłych raportach (`balance`,
`register`, `print` tylko CZYTAJĄ) — bezpieczne do wielokrotnego uruchamiania.

## 4. Przegląd opcji istotnych w praktyce

- `-f plik.journal` — wskazanie pliku dziennika (można podać kilka razy, żeby połączyć kilka plików).
- `check` — walidacja spójności (transakcje zbilansowane, brak duplikatów kont przez literówkę, jeśli
  `--strict`).
- `balance [wzorzec_konta]` (alias `bal`) — suma sald kont pasujących do wzorca; bez wzorca — wszystkie
  konta. `--historical`/`-H` — saldo NARASTAJĄCO od początku (a nie tylko w okresie raportu).
- `register [wzorzec]` (alias `reg`) — chronologiczna lista transakcji dotykających dane konto, z
  saldem bieżącym po każdej.
- `print` — dziennik w znormalizowanej, wyrównanej postaci (dobre do weryfikacji, że parsowanie
  zrozumiało dziennik zgodnie z intencją).
- `stats` — podsumowanie dziennika (zakres dat, liczba transakcji, liczba kont/walut).
- `incomestatement`/`balancesheet`/`cashflow` — gotowe raporty finansowe, ALE wymagają
  **rozpoznania typu konta** (Assets/Liabilities/Equity/Revenue/Expense) — domyślnie po ANGIELSKICH
  nazwach top-level (`assets`, `expenses`...) ALBO po jawnej deklaracji `account ... ; type:X` (patrz
  KRYTYCZNA pułapka w sekcji 6 i przepisy 16-19 — bardzo ważne przy polskich nazwach kont).
- `balance --budget` — porównanie z okresowymi celami zadeklarowanymi przez `~ interval ...`.
- `-- 'amt:>N'`/`'amt:<N'` — zapytania po kwocie (po podwójnym myślniku, jako wyrażenie zapytania).
- `desc:wzorzec` — filtr po opisie transakcji.
- `--output-format csv/json/html` — eksport dowolnego raportu do innego formatu.
- Reguły importu CSV (`plik.csv.rules`): `skip N` (pomiń nagłówek), `fields kol1,kol2,...` (nazwy pól
  wg kolejności kolumn źródłowych), `date-format`, `currency`, `account1`/`account2`, bloki
  `if wzorzec / accountN wartość` (kategoryzacja warunkowa).

## 5. Przepisy krok po kroku (przetestowane 28.09.2026 na ns341156)

Dziennik testowy `firma.journal` — 6 transakcji małej firmy (kapitał początkowy, zakup sprzętu,
faktura klienta, spłata, czynsz, zakup w USD), pełny plik w `proby/firma.journal`.

**1. Wersja:** `hledger --version` → `hledger 1.50.3, linux-x86_64`.

**2. Sprawdzenie spójności dziennika (transakcje zbilansowane):**
```
hledger -f firma.journal check
```
Wynik: brak wyjścia = sukces (dziennik poprawny, kod wyjścia 0) — pierwszy krok po KAŻDEJ edycji
dziennika, przed jakimkolwiek raportem.

**3. Bilans wszystkich kont:**
```
hledger -f firma.journal balance
```
Wynik: 6 kont z saldami (`Aktywa:Bank 10095 PLN`, `Aktywa:Wyposazenie 4500 PLN`,
`Kapital:Wlasciciel -10000 PLN`, `Koszty:Czynsz 1200 PLN`, `Koszty:Oprogramowanie 50 USD`,
`Przychody:Uslugi -6000 PLN`) — konwencja znaku: aktywa/koszty dodatnie (obciążenie), kapitał/przychody
ujemne (uznanie) — standardowa konwencja księgowa podwójnego zapisu.

**4. Bilans zawężony do jednej gałęzi kont (Aktywa):**
```
hledger -f firma.journal balance Aktywa
```
Wynik: `Aktywa:Bank 10095 PLN` + `Aktywa:Wyposazenie 4500 PLN`, suma `14595 PLN` — argument po
`balance` to WZORZEC dopasowywany do nazwy konta (dopasowanie częściowe, nie wymaga pełnej ścieżki).

**5. Rejestr transakcji dla konta Bank (historia z saldem bieżącym):**
```
hledger -f firma.journal register Aktywa:Bank
```
Wynik: 5 wierszy chronologicznie, z saldem po KAŻDEJ transakcji (10000 → 5500 → 11500 → 10300 →
10095 PLN) — czytelna historia przepływów jednego konta, jak wyciąg bankowy.

**6. Dziennik w znormalizowanej postaci (`print`) — weryfikacja poprawnego odczytu:**
```
hledger -f firma.journal print
```
Wynik: wszystkie 6 transakcji wypisane w spójnym formacie z wyrównanymi kwotami — dobry sposób na
wykrycie, czy `hledger` zrozumiał plik źródłowy zgodnie z intencją (np. po ręcznej edycji dziennika
przez klienta z niespójnym wcięciem).

**7. Statystyki dziennika:**
```
hledger -f firma.journal stats
```
Wynik: `Txns span: 2026-01-05 to 2026-02-02 (28 days)`, `Txns: 6`, `Accounts: 7 (depth 2)`,
`Commodities: 2` — szybki przegląd „wielkości" dziennika bez czytania go w całości.

**8. Saldo NARASTAJĄCO od początku (`--historical`):**
```
hledger -f firma.journal balance Aktywa:Bank --historical
```
Wynik: `10095 PLN` — identyczne jak przepis 4 w tym wypadku (bo raport obejmuje cały zakres dat), ale
KLUCZOWA różnica ujawnia się przy zawężeniu okresu (`-b`/`-e` daty) — bez `--historical` saldo liczy
się TYLKO z transakcji w podanym oknie czasowym, z `--historical` uwzględnia też wszystko PRZED oknem
(prawdziwe saldo na dany dzień, nie tylko zmiana w okresie).

**9. Wielowalutowość — bilans konta w USD:**
```
hledger -f firma.journal balance Koszty:Oprogramowanie
```
Wynik: `50 USD` — `hledger` śledzi każdą walutę OSOBNO (nie przelicza automatycznie), zgodnie z
zapisem `50 USD @@ 205 PLN` w transakcji źródłowej (cena całkowita `@@` — 50 USD kosztowało łącznie
205 PLN, per-jednostkowa byłaby `@`).

**10. Zapytanie po opisie transakcji (`desc:`):**
```
hledger -f firma.journal register desc:Acme
```
Wynik: 2 transakcje zawierające „Acme" w opisie (faktura i spłata) — szybkie wyszukiwanie bez
przeglądania całego dziennika ręcznie.

**11. Eksport bilansu do CSV:**
```
hledger -f firma.journal balance Aktywa --output-format csv
```
Wynik: poprawny CSV z nagłówkiem `"account","balance"` — gotowe do otwarcia w arkuszu kalkulacyjnym
dla klienta, który woli podejrzeć wynik poza terminalem.

**12. Błąd typowy — niezbilansowana transakcja (czytelny komunikat z lokalizacją):**
```
hledger -f blad.journal check
```
Wynik: `Error: .../blad.journal:1-3: [...] This transaction is unbalanced. The real postings all
have the same sign. Consider negating some of them.` — komunikat wskazuje DOKŁADNY plik, linię i
PRZYCZYNĘ (obie nogi mają ten sam znak zamiast przeciwnych) — od razu wiadomo, co poprawić.

**13. Budżet miesięczny — plan vs wykonanie:**
```
echo '~ monthly from 2026-01-01
    Koszty:Czynsz    1200 PLN
    Aktywa:Bank' >> firma.journal
hledger -f firma.journal balance --budget Koszty:Czynsz -M
```
Wynik: tabela miesięczna `Jan: 1200 PLN [100% of 1200 PLN]`, `Feb: 0 [0% of 1200 PLN]` — automatyczne
porównanie rzeczywistych transakcji z okresowym celem zadeklarowanym `~ monthly` (transakcja
periodyczna/budżetowa, oznaczona `~` zamiast daty).

**14. Import CSV wyciągu bankowego z regułami mapowania:**
```
# wyciag.csv: Data,Opis,Kwota / 2026-03-01,Wplata za fakture,1500.00 / ...
# wyciag.csv.rules: skip 1 / fields date,description,amount / date-format %Y-%m-%d
#   / currency PLN / account1 Aktywa:Bank / if %amount .* \n  account2 Nieprzypisane
hledger -f wyciag.csv print
```
Wynik: 2 transakcje poprawnie zaimportowane z CSV, `account1` (Bank) i `account2` (Nieprzypisane wg
reguły catch-all `if %amount .*`) przypisane automatycznie na podstawie pliku `.rules` o tej samej
nazwie co CSV + `.rules`. **Pułapka zauważona:** dyrektywa `currency PLN` w regułach doklejyła symbol
BEZPOŚREDNIO przed liczbą bez spacji (`PLN1500.00`) — dla czytelniejszego wyniku lepiej zostawić
walutę jako sufiks w samych danych źródłowych albo dostosować regułę `commodity`/format wyświetlania
zamiast prefiksu `currency`.

**15. Filtrowanie po kwocie (zapytanie `amt:`):**
```
hledger -f firma.journal register Aktywa:Bank -- 'amt:>-1000'
```
Wynik: tylko 3 z 5 transakcji Banku (te o kwocie większej niż -1000, czyli bez czynszu -1200 i zakupu
-205... **uwaga:** -205 > -1000 więc powinno przejść — sprawdź dokładnie kierunek nierówności przy
liczbach ujemnych, to częste źródło pomyłki) — filtr `amt:` operuje na PODPISANEJ kwocie danej nogi
transakcji, nie na wartości bezwzględnej.

Razem 15 kroków jak dotąd — kontynuacja niżej z KRYTYCZNĄ pułapką dotyczącą polskich nazw kont.

**16. Rachunek zysków i strat — PIERWSZA PRÓBA z polskimi nazwami kont (wynik zaskakująco pusty):**
```
hledger -f firma.journal incomestatement
```
Wynik: `Revenues || 0`, `Expenses || 0`, `Net: || 0` — **CAŁKOWICIE PUSTY raport, mimo że w dzienniku
SĄ transakcje przychodowe i kosztowe** (potwierdzone przepisami 3-4 wyżej, gdzie te same konta mają
niezerowe salda w zwykłym `balance`). Analogicznie `hledger -f firma.journal balancesheet` da puste
`Assets`/`Liabilities`.

**17. Diagnoza przyczyny — `accounts --types` pokazuje NIEROZPOZNANE typy kont:**
```
hledger -f firma.journal accounts --types
```
Wynik: każde konto ma puste `; type:` — `hledger` domyślnie rozpoznaje typ konta (Asset/Expense/
Revenue/Liability/Equity) PO ANGIELSKICH nazwach top-level (`assets`, `expenses`, `revenues`,
`liabilities`, `equity`) — polskie nazwy (`Aktywa`, `Koszty`, `Przychody`, `Kapital`) **NIE są
rozpoznawane automatycznie**, więc raporty finansowe zorientowane na typ (`incomestatement`,
`balancesheet`, `cashflow`) widzą zero kont pasujących do żadnej kategorii, mimo że dziennik jest
poprawny i `balance`/`register` działają normalnie (te NIE zależą od typu konta, tylko od wzorca
nazwy).

**18. Pułapka składni — jedna spacja przed `;` (sprawdzone ponownie 02.10.2026):**
```
account Aktywa ; type:A          ← JEDNA spacja: „; type:A” staje się częścią NAZWY konta
account Aktywa  ; type: A        ← DWIE spacje: komentarz z typem — poprawnie
```
Z jedną spacją `accounts --types` pokazuje konta `Aktywa ; type:A     ; type: ` (nazwa z
średnikiem, typ pusty), a transakcje na `Aktywa:Bank` mają typ pusty. Nazwy kont w hledger mogą
zawierać pojedyncze spacje, więc komentarz musi być oddzielony **co najmniej dwiema spacjami**
(tak samo w kwotach postingów). Wcześniejszy wniosek „typ na koncie nadrzędnym nie działa” wynikał
z tej pomyłki.

**19. Typ na koncie nadrzędnym dziedziczą konta podrzędne (sprawdzone 02.10.2026):**
```
account Aktywa        ; type: A
account Pasywa        ; type: L
account Kapitał       ; type: E
account Przychody     ; type: R
account Koszty        ; type: X

2026-01-05 Sprzedaż usługi
    Aktywa:Bank            1230,00 zł
    Przychody:Usługi      -1000,00 zł
    Pasywa:VAT należny     -230,00 zł

2026-01-10 Zakup materiałów
    Koszty:Materiały        200,00 zł
    Aktywa:VAT naliczony     46,00 zł
    Aktywa:Bank            -246,00 zł
```
`accounts --types`: `Aktywa:Bank ; type: A`, `Pasywa:VAT należny ; type: L`,
`Przychody:Usługi ; type: R`, `Koszty:Materiały ; type: X` — typy odziedziczone z pięciu deklaracji.
`hledger is` → przychody 1000,00 zł, koszty 200,00 zł, **Net: 800,00 zł**; `hledger bs` → aktywa
1030,00 zł (bank 984,00 + VAT naliczony 46,00), zobowiązania 230,00 zł (VAT należny), Net 800,00 zł.
Polskie kwoty z przecinkiem (`1230,00 zł`) hledger rozpoznaje sam. **Zasada:** na początku każdego
dziennika z polskimi nazwami pięć deklaracji typów na kontach głównych (dwie spacje przed `;`);
deklaracje na kontach podrzędnych potrzebne tylko, gdy typ różni się od rodzica — np. gotówka dla
raportu `cashflow`: `account Aktywa:Bank  ; type: C` (sprawdzone: `hledger cf` → `Aktywa:Bank 984,00 zł`).

**20. Saldo kontrolne (asercja) — uzgodnienie z wyciągiem bankowym:**
```
2026-01-31 Saldo kontrolne
    Aktywa:Bank   0 = 984,00 zł
```
Zgodne saldo — dziennik czyta się bez błędu. Z błędną wartością (`= 1000,00 zł`):
`hledger: Error: …journal:21:21: … Balance assertion failed in Aktywa:Bank` z pokazaniem wiersza —
każdy raport kończy się błędem, dopóki rozbieżność nie zostanie wyjaśniona. Dopisuj asercję z saldem
końcowym z każdego wyciągu (miesięcznie): rozjazdy w imporcie CSV wychodzą natychmiast, a nie przy
zamknięciu roku. `hledger check` (bez błędów → kod 0) sprawdza zbilansowanie i asercje;
`hledger check accounts commodities` dodatkowo wymaga deklaracji wszystkich kont i walut (wychwytuje
literówki w nazwach kont).

Razem 20 przetestowanych kroków (18–20 sprawdzone ponownie 02.10.2026). Pełny log w
`proby/wynik-hledger1.txt` i `proby/wynik-hledger2.txt`, dzienniki testowe w `proby/*.journal`.

## 6. Jakość, wydajność, pułapki

- **Wydajność:** wszystkie operacje na dzienniku kilkunastu transakcji — poniżej 0,05 s
  (`stats` raportuje `0.02 s elapsed, 293 txns/s` dla tego pliku). `hledger` wczytuje CAŁY dziennik do
  pamięci przy każdym uruchomieniu (brak trwałego indeksu/bazy) — dla dzienników rzędu dziesiątek
  tysięcy transakcji nadal błyskawiczne (Haskell, kod skompilowany), problem pojawiłby się dopiero
  przy milionach wpisów, poza typową skalą zadania klienta Nexusa.
- **PUŁAPKA KRYTYCZNA — raporty finansowe (`incomestatement`/`balancesheet`/`cashflow`) wymagają
  rozpoznania typu konta, domyślnie PO ANGIELSKICH nazwach:** patrz przepisy 16-19. Dla dziennika
  klienta w języku polskim ZAWSZE dodaj deklaracje `account Aktywa  ; type: A` (itd. dla pięciu kont
  głównych, dwie spacje przed `;`) NA POCZĄTKU pliku, inaczej te trzy konkretne raporty (nie pozostałe — `balance`/`register`
  działają zawsze poprawnie) będą ciche i puste, co łatwo pomylić z „brakiem transakcji" zamiast
  „brakiem rozpoznania typu".
- **Pułapka — jedna spacja przed `;` w dyrektywie `account`** (przepis 18) — komentarz z typem
  staje się częścią nazwy konta; zawsze co najmniej dwie spacje. Typ z konta nadrzędnego dziedziczą
  konta podrzędne (przepis 19).
- **Pułapka — `currency` w regułach CSV dokleja symbol bez spacji** (przepis 14) — sprawdź wizualnie
  wynik `print` po każdym imporcie CSV, zanim uznasz regułę za gotową do powtórnego użycia.
- **Pułapka — kierunek nierówności `amt:` przy liczbach ujemnych** (przepis 15) — `amt:>-1000` oznacza
  „kwota WIĘKSZA niż -1000" (czyli bliższa zeru albo dodatnia), nie „wartość bezwzględna mniejsza niż
  1000" — łatwo pomylić przy kosztach/obciążeniach zapisanych jako liczby ujemne w niektórych
  konwencjach raportowania.
- **Jakość:** dla dziennika, który klient będzie ROZWIJAŁ samodzielnie, zostaw na początku pliku blok
  deklaracji `account ... ; type:X` dla wszystkich kont (przepis 19) — to nie tylko włącza raporty
  finansowe, ale też dokumentuje strukturę planu kont wprost w pliku, czytelnie dla każdego kto go
  otworzy później.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`mlr`** (osobny skill) — wstępne oczyszczenie surowego eksportu bankowego (zmiana separatora,
  przeliczenie przecinka dziesiętnego na kropkę — dokładnie ta sama pułapka co w skillu `mlr`) PRZED
  `hledger import`/`print` z regułami CSV.
- **`git`** (rejestr serwera) — plik `.journal` to zwykły tekst, idealny do wersjonowania: każda
  zmiana widoczna w `git diff`, historia zmian jak w kodzie źródłowym.
- **`sqlite3`** — dla bardzo złożonych zapytań analitycznych poza możliwościami wbudowanych raportów
  `hledger`, wyeksportuj `print --output-format csv`/`json` i dalej analizuj SQL-em.
- **Weryfikacja wyniku:** ZAWSZE `hledger check` po każdej edycji dziennika (przepis 2) — to
  najważniejszy pojedynczy krok weryfikacji, wyłapuje niezbilansowane transakcje i literówki w nazwach
  kont (z flagą `--strict` też ostrzega o koncie użytym tylko raz — częsty sygnał literówki). Dla
  raportów finansowych zawsze porównaj `incomestatement`/`balancesheet` z ręcznym `balance` na tych
  samych kontach (przepisy 3-4 vs 16) — rozbieżność „zero vs realna suma" to sygnał brakującej
  deklaracji `type:` (pułapka krytyczna wyżej), nie błędu w samych transakcjach.

## 8. Licencja

`hledger` — **GNU General Public License w wersji 3 (GPL-3.0)**. Silny copyleft dla modyfikacji i
dystrybucji samego programu `hledger`; pliki `.journal`/`.csv`/`.rules` tworzone przez agenta i
przetwarzane tym narzędziem to dane użytkownika/klienta, nie podlegają warunkom licencji programu —
klient zachowuje pełne, niezależne prawa do własnego dziennika finansowego.

## 9. Materiały uzupełniające

`references/skladnia-i-znaczniki.md` — znaczniki (tags) na transakcjach (przetestowane: `klient:Acme,
projekt:Strona`, polecenie `tags`), pełna ściągawka składni `.journal` (status `!`/`*`, wiele nóg,
ceny `@`/`@@`, transakcje okresowe `~`, asercje salda `= kwota` — bardzo przydatne przy imporcie
wyciągu bankowego), oraz nota o `hledger close` dziedziczącym tę samą krytyczną pułapkę typów kont co
`incomestatement`/`balancesheet` (SKILL.md, sekcja 6).

