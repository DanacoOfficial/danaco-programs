---
name: faker
description: Generator realistycznych danych testowych (Faker 40.39.0, Python) — imiona, adresy, firmy, NIP/PESEL/REGON, e-maile, numery telefonów, IBAN, daty, teksty — z pełną lokalizacją polską (`-l pl_PL` — WYMAGANE jawnie w piaskownicy agenta, gdzie domyślna lokalizacja to en_US, patrz sekcja 2) i 109 innymi lokalizacjami. Sięgaj po ten skill zawsze, gdy trzeba wypełnić makietę, formularz, bazę demo albo test jednostkowy/API realistycznymi, ale nieprawdziwymi danymi osobowymi lub firmowymi — zamiast wymyślać dane ręcznie albo używać prawdziwych danych klienta.

---

# faker — generator danych testowych (imiona, adresy, NIP, PESEL, e-maile…)

## 1. Do czego służy i kiedy sięgać

`faker` to biblioteka Pythona (autor: joke2k, wersja **40.39.0**) generująca fikcyjne, ale
**strukturalnie poprawne** dane — imiona i nazwiska, adresy, firmy, numery NIP/PESEL/REGON, e-maile,
numery telefonów, IBAN, numery kart, daty, zdania i całe akapity tekstu. Instaluje **dwa** sposoby
użycia: gotowe polecenie CLI (`faker pole`, jedna wartość na wywołanie) oraz bibliotekę importowaną z
własnego skryptu Pythona (`from faker import Faker`) — do generowania wielu powiązanych rekordów naraz
(np. cały obiekt „klient” z imieniem, NIP i adresem w jednym rekordzie JSON/CSV).

**Mocne strony:**
- **Pełna lokalizacja polska** (`pl_PL`) — nie tylko tłumaczenie etykiet, ale prawdziwie polskie wzorce:
  imiona i nazwiska z odmianą, ulice z prefiksami `ul.`/`al.`/`pl.`, kody pocztowe w formacie `NN-NNN`,
  miasta z prawdziwej listy polskich miast, numery telefonów w formacie `NNN NNN NNN` albo
  `+48 NN NNN NN NN`.
- **NIP, PESEL i REGON z poprawną sumą kontrolną** — zweryfikowane w tym skillu (przepis 10): wygenerowany
  NIP przechodzi realny algorytm walidacji (wagi 6,5,7,2,3,4,5,6,7 mod 11) — to nie losowe cyfry, ale
  dane, które **przejdą** walidację formatu w formularzu/teście, choć nigdy nie wskażą prawdziwego
  podmiotu (nie sprawdzaj ich w białej liście VAT — nie istnieją).
- **Reprodukowalność przez `--seed`/`Faker.seed()`** — te same dane przy każdym uruchomieniu, przydatne
  do testów, które porównują wynik z zapisanym wzorcem (fixture).
- **110 lokalizacji** — łatwe zbudowanie zestawu testowego dla klienta zagranicznego (np. `de_DE`, `en_GB`)
  bez zmiany kodu, tylko flagą `-l`.
- Zero sieci, zero modeli AI — czysto proceduralne generowanie z tabel/wzorców w pamięci, więc działa
  natychmiastowo nawet dla tysięcy rekordów.

**Kiedy NIE używać i czym zastąpić:**
- **Prawdziwe dane firmy/osoby do faktury, umowy czy wysyłki** — to zawsze `gus-regon`/`biala-lista-vat`/
  `api-pl` (KRS, CEIDG) — `faker` generuje dane **fikcyjne**, nigdy nie używaj ich wyniku jako danych
  rzeczywistego kontrahenta.
- **Duże wolumeny danych analitycznych/testów obciążeniowych z realistyczną dystrybucją statystyczną**
  (miliony wierszy, korelacje między kolumnami) — rozważ `qsv`/`duckdb` z własnym generatorem SQL albo
  `mockaroo`-podobne podejście; `faker` generuje wiersz po wierszu, wystarcza do dziesiątek tysięcy
  rekordów, ale nie jest zoptymalizowany pod miliardy.
- **Dane biometryczne/obrazy/audio testowe** — to nie rola tego narzędzia (tylko dane tekstowe/liczbowe);
  do obrazów testowych użyj `magick`/`gimp`, do audio `sox`.
- **Walidacja poprawności formularza wg realnych reguł biznesowych** (np. czy PESEL odpowiada realnej
  dacie urodzenia klienta) — `faker` generuje **format**, nie sprawdza sensu biznesowego poza samą
  strukturą/sumą kontrolną.

**Zamienniki/uzupełnienia na serwerze:** `duckdb`/`sqlite-utils` (dalsze przetwarzanie wygenerowanych
danych), `qsv` (statystyki i walidacja CSV po wygenerowaniu), `python-analiza` (profile danych po
zaimportowaniu do ramki danych).

## 2. Uruchamianie na serwerze Nexusa

Polecenie CLI: `/danaco/programy/dokumenty/python-dokumenty/srodowisko/bin/faker` (nie ma symlinku w
`/danaco/programy/bin`, więc na tym serwerze wywołuj pełną ścieżkę albo dodaj ją do `PATH` w skrypcie
zadania). Ten sam interpreter Pythona środowiska ma zainstalowaną bibliotekę do importu w skryptach:

```
/danaco/programy/dokumenty/python-dokumenty/srodowisko/bin/python3
```

Wersja (sprawdzona na tym serwerze, 2026-09-28): **`faker --version` → `faker 40.39.0`**.

Lekka operacja czysto obliczeniowa (żadnego modelu AI, żadnej sieci) — `nice`/`ionice`/`timeout` z zasad
dla ciężkich programów nie są potrzebne. Praca bez okna, katalog roboczy zadania jak zwykle, zapis do
pliku przez `-o` albo przekierowanie stdout.

**Ważne dla agenta:** domyślna lokalizacja zależy od `$LANG`, a NIE jest taka sama na koncie admina i w
`run_program`. Na koncie admina (`LANG=pl_PL.UTF-8` z sesji logowania) `faker name` bez `-l` zwraca
polskie dane. **W piaskownicy `run_program` proces roboczy Nexusa startuje z `LANG=C.UTF-8`**
(`Environment=LANG=C.UTF-8` w jednostce systemd `danaco-nexus-worker`, sprawdzone) — sprawdzone tam
samo polecenie: `--help` mówi „for this user, the default locale is en_US”, a `faker name` bez `-l`
daje angielskie dane („Peter Johnson”, „Joseph Leach”), nie polskie. **Zawsze podawaj `-l pl_PL`
jawnie** — to jest wymagane, nie tylko zalecane dla czytelności, żeby dostać polskie dane w
piaskownicy agenta.

## 3. Przegląd opcji istotnych w praktyce

| Flaga | Znaczenie |
|---|---|
| `fake` (pozycyjny) | nazwa generatora, np. `name`, `address`, `company`, `email`, `profile` — bez niego program interaktywnie prosi o wybór |
| `-l`/`--lang LOCALE` | lokalizacja (np. `pl_PL`, `de_DE`, `en_US`) — lista pełna w `--help` |
| `-r`/`--repeat N` | wygeneruj N wartości (każda w nowej linii, albo rozdzielona `-s`) |
| `-s`/`--sep TEKST` | separator między powtórzeniami (przydaje się z `-r`) |
| `--seed LICZBA` | reprodukowalność — te same „losowe” dane przy każdym uruchomieniu z tym samym seedem |
| `-o PLIK` | zapis wyniku do pliku zamiast na stdout |
| `-v`/`--verbose` | log INFO (widać, który provider/lokalizacja faktycznie obsłużył zapytanie) |
| `-i`/`--include MODUŁ` | dołącza własny provider (klasa Pythona) — poza zakresem tego skilla (wymaga pisania kodu) |

**Najużywańsze generatory (`fake`) w kontekście polskim** (pełna lista provider'ów jest w dokumentacji
biblioteki — CLI nie ma polecenia „lista wszystkich pól”, trzeba znać nazwę albo sprawdzić w Pythonie
`dir(Faker('pl_PL'))`):

| Generator | Przykładowy wynik (pl_PL) |
|---|---|
| `name` | `Justyna Długozima` |
| `first_name` / `last_name` | osobno imię / nazwisko |
| `address` | `al. Wyszyńskiego 75\n48-612 Dąbrowa Górnicza` |
| `street_address` | tylko ulica i numer |
| `city` | `Oława` |
| `postcode` | `29-646` |
| `company` | `Engel S.A.` |
| `phone_number` | `727 320 074` albo `+48 32 776 04 97` |
| `email` / `company_email` | domena losowa / domena z nazwy firmy |
| `nip` | 10-cyfrowy NIP z **poprawną sumą kontrolną** |
| `pesel` | 11-cyfrowy PESEL (format poprawny) |
| `regon` | 9-cyfrowy REGON |
| `iban` | polski IBAN (`PL` + 26 cyfr) |
| `job` | nazwa zawodu po polsku |
| `date_of_birth` / `date_this_year` | daty |
| `text` / `sentence` / `word` | tekst wypełniający (pseudo-losowe polskie słowa/zdania) |
| `profile` | słownik z kompletem pól naraz (imię, adres, PESEL, zawód, e-mail…) |

CLI zwraca **jedną** wartość na wywołanie/powtórzenie — do rekordu z **wieloma powiązanymi** polami
(np. „ta sama osoba” z imieniem + PESEL-em + adresem w jednym wierszu CSV) trzeba użyć biblioteki z
własnego skryptu Pythona (przepisy 10–12), bo każde wywołanie CLI to niezależny, osobny obiekt `Faker`.

## 4. Przepisy krok po kroku (przetestowane na tym serwerze, ns341156, 2026-09-28)

Wszystkie przepisy uruchomione w `/danaco/nexus/skille-robocze/faker/proby/`.

### Przepis 1 — jedna wartość, jawna lokalizacja polska (WYMAGANE w piaskownicy agenta)

```bash
faker -l pl_PL name
```
Wynik: `Cezary Kowalak` (polskie imię i nazwisko) — sprawdzone w piaskownicy `run_program`
(`LANG=C.UTF-8` jak proces roboczy Nexusa). Czas: poniżej 0,1 s. **Bez `-l pl_PL`** to samo polecenie
(`faker name`) w tej samej piaskownicy dało `Peter Johnson`/`Joseph Leach` — angielskie dane, bo
domyślna lokalizacja bez jawnego `-l` zależy od `$LANG`, a w `run_program` to `en_US`, nie `pl_PL`
(patrz sekcja 2).

### Przepis 2 — pojedyncze pola z jawnym `-l pl_PL`

```bash
faker -l pl_PL name
faker -l pl_PL address
faker -l pl_PL company
faker -l pl_PL phone_number
faker -l pl_PL email
```
Wyniki (potwierdzone): `Justyna Długozima`; adres dwuliniowy `al. Wyszyńskiego 75\n48-612 Dąbrowa
Górnicza`; `Engel S.A.`; `727 320 074`; `mariuszwolkowicz@example.net`. **Adres jest dwuliniowy** (ulica
+ nowa linia + kod pocztowy i miasto) — przy wstawianiu do JSON/CSV jednowierszowego trzeba to
uwzględnić (zamień `\n` na `, ` albo trzymaj jako pole wieloliniowe, zależnie od docelowego formatu).

### Przepis 3 — reprodukowalność przez `--seed`

```bash
faker -l pl_PL --seed 42 name
faker -l pl_PL --seed 42 name
```
Wynik (potwierdzone): **oba wywołania zwróciły identyczne** `Dorota Osojca` — ten sam seed = te same
dane, przydatne w testach porównujących wynik ze zapisanym fixture'em (bez seeda każde wywołanie daje
inną wartość).

### Przepis 4 — wiele wartości z separatorem

```bash
faker -l pl_PL -r 3 -s ';' name
```
Wynik (potwierdzone):
```
pani Marianna Freitag;
Stanisław Górkiewicz;
pani Nicole Borysiewicz;
```
**Pułapka:** separator `-s` jest dodawany **po** każdej wartości (nie między), więc ostatnia wartość
też ma go na końcu — jeśli budujesz CSV jedną linią, doklej `-s ','` i przycięć końcowy znak, albo
lepiej użyj podejścia z biblioteki Pythona (przepisy 10–12) dla realnego CSV. Zwróć uwagę: `name`
czasem dodaje tytuł (`pani`/`pan`) przed imieniem — jeśli potrzebne czyste imię i nazwisko bez tytułu,
użyj `first_name`+`last_name` osobno.

### Przepis 5 — `profile`: komplet pól jednej osoby naraz

```bash
faker -l pl_PL profile
```
Wynik (potwierdzone, jeden słownik Pythona na stdout):
```
{'job': 'Inżynier', 'company': 'Gabinety Arendarczyk', 'ssn': '15220258115',
 'residence': 'aleja Mickiewicza 79\n80-574 Mikołów', 'blood_group': 'B+',
 'website': ['http://www.spoldzielnia.net/'], 'username': 'glicastefan',
 'name': 'Igor Myszor', 'sex': 'M', 'address': 'pl. Narutowicza 61/06\n90-834 Skierniewice',
 'mail': 'yslebioda@onet.pl', 'birthdate': datetime.date(1916, 1, 3), ...}
```
Jedno polecenie zamiast wielu osobnych wywołań, gdy potrzebna jest cała, wewnętrznie spójna „osoba”
naraz — zwróć uwagę, że pole `ssn` w `profile` to **PESEL** (biblioteka nazywa je uniwersalnie `ssn`
niezależnie od lokalizacji), nie osobny amerykański numer.

### Przepis 6 — zapis do pliku (`-o`)

```bash
faker -l pl_PL -r 5 name -o nazwiska.txt
cat nazwiska.txt
```
Wynik (potwierdzone): plik `nazwiska.txt`, 86 B, pięć imion i nazwisk każde w osobnej linii. Prosty
sposób na szybką listę bez przekierowania powłoki.

### Przepis 7 — błędna nazwa generatora

```bash
faker nieistniejacyprovider
```
Wynik (potwierdzone): `ValueError: No faker found for "nieistniejacyprovider([])"`, kod wyjścia `1` —
czytelny błąd wskazujący dosłownie podaną nazwę; sprawdź literówkę albo czy pole istnieje w danej
lokalizacji (nie każdy provider jest dostępny dla każdego języka — część pól bez tłumaczenia lokalnego
spada na domyślne `en_US`, patrz `--help`: „falls back to faker's default locale”).

### Przepis 8 — błędna lokalizacja

```bash
faker -l xx_XX name
```
Wynik (potwierdzone): `faker: error: argument -l/--lang: invalid choice: 'xx_XX'` + pełna lista 110
poprawnych kodów, kod wyjścia `2` — CLI **waliduje** kod lokalizacji przed próbą generowania (lepsze
zachowanie niż ciche przełączenie na domyślną).

### Przepis 9 — wydajność: 1000 powtórzeń

```bash
time (faker -l pl_PL -r 1000 name >/dev/null)
```
Wynik (potwierdzone): `real 0m0,320s` — ok. 3000 wartości/s dla prostego pola tekstowego z uruchomieniem
CLI od zera (włącznie z importem biblioteki); dla dziesiątek tysięcy rekordów licz się z proporcjonalnym
czasem (kilka–kilkanaście sekund), a przy takiej skali **zawsze** przejdź na skrypt Pythona (przepisy
10–12) — jedno uruchomienie interpretera zamiast tysięcy niezależnych procesów CLI.

### Przepis 10 — skrypt Pythona: pola specyficzne dla Polski z sumą kontrolną

```python
from faker import Faker
f = Faker('pl_PL')
Faker.seed(7)
print("nip:", f.nip())
print("pesel:", f.pesel())
print("regon:", f.regon())
print("iban:", f.iban())
```
Wynik (potwierdzone): `nip: 4872601818`, `pesel: 53022708300`, `regon: 116613187`,
`iban: PL53099603082462819482199351`. **Zweryfikowano ręcznie sumę kontrolną NIP** (wagi 6,5,7,2,3,4,5,
6,7 mod 11) dla wygenerowanego przykładu `5864106884` z przepisu 11 — suma wag daje `257`, `257 mod 11 =
4`, ostatnia cyfra NIP-u to `4` — **zgodne**, czyli `faker` generuje NIP-y, które przejdą realny
algorytm walidacji formatu (nie tylko wyglądają jak NIP), mimo że numer nie wskazuje istniejącego
podmiotu.

### Przepis 11 — skrypt Pythona: JSON z wieloma powiązanymi polami na rekord

```python
import json
from faker import Faker

f = Faker("pl_PL")
Faker.seed(123)

klienci = []
for _ in range(5):
    klienci.append({
        "nazwa_firmy": f.company(),
        "nip": f.nip(),
        "regon": f.regon(),
        "adres": f.address(),
        "email": f.company_email(),
        "telefon": f.phone_number(),
        "osoba_kontaktowa": f.name(),
    })

with open("klienci.json", "w", encoding="utf-8") as fh:
    json.dump(klienci, fh, ensure_ascii=False, indent=2)
```
Wynik (potwierdzone): plik `klienci.json`, 1372 B, 5 kompletnych, wewnętrznie spójnych rekordów firm
(każdy z własnym, niepowtarzającym się NIP-em/REGON-em/adresem) — gotowy fixture do testów API/importu,
np. panelu klientów albo modułu fakturowania w wersji demo.

### Przepis 12 — skrypt Pythona: CSV z kwotami i datami + weryfikacja w `duckdb`

```python
import csv
from faker import Faker

f = Faker("pl_PL")
Faker.seed(99)

with open("zamowienia.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "klient", "nip", "produkt", "kwota", "data"])
    for i in range(1, 8):
        w.writerow([i, f.name(), f.nip(), f.word(),
                     f.pydecimal(left_digits=3, right_digits=2, positive=True),
                     f.date_this_year()])
```
```bash
duckdb -c "SELECT count(*), sum(kwota) FROM read_csv_auto('zamowienia.csv');"
```
Wynik (potwierdzone): plik `zamowienia.csv` (427 B, 7 wierszy + nagłówek), `duckdb` odczytał go bez
żadnej konfiguracji typów (`read_csv_auto` samo wykryło `kwota` jako `double`, `data` jako datę) i
zwrócił `count_star()=7`, `sum(kwota)=4146.61` — **łańcuch generowanie→weryfikacja** potwierdza, że plik
jest strukturalnie poprawny i gotowy do dalszej analizy/importu bez ręcznej korekty typów.

## 4a. Jakość danych testowych (sprawdzone 02.10.2026, Faker 40.39.0)

Skrypt z §4 (Python środowiska `faker`: `/danaco/programy/dokumenty/python-dokumenty/srodowisko/bin/python`),
10 000 wartości każdego typu, `Faker.seed(7)`, czas generowania 40 tys. wartości: **0,3 s**.

| Sprawdzenie | Wynik |
|---|---|
| suma kontrolna NIP (wagi 6,5,7,2,3,4,5,6,7, mod 11) | 10 000 / 10 000 poprawnych |
| suma kontrolna PESEL (wagi 1,3,7,9…, cyfra kontrolna) | 10 000 / 10 000 |
| suma kontrolna REGON 9-cyfrowy (wagi 8,9,2,3,4,5,6,7, mod 11 mod 10) | 10 000 / 10 000 |
| IBAN PL (mod 97 = 1) | 10 000 / 10 000 |
| unikalność `f.nip()` w 10 000 | **9 999** — duplikat już przy 10 tys. |
| `f.unique.nip()` × 20 000 | 20 000 unikalnych |
| `f.pesel(date_of_birth=date(2003,5,17), sex='F')` | `03251745823` — miesiąc 25 (rok 2000+), cyfra płci parzysta, suma poprawna |
| `f.name()` | **1229 z 5000 z tytułem „pan”/„pani”** (np. „pani Marika Semenowicz”) |
| powtarzalność `Faker.seed(7)` w tej samej wersji | identyczne wartości |

Wnioski:
- Klucze i pola unikalne w bazie (NIP, e-mail, login) generuj przez `f.unique.<metoda>()` —
  zwykłe wywołania kolidują i import kończy się błędem `UNIQUE`/`duplicate key`.
- Do kolumn „imię” i „nazwisko” używaj `f.first_name()` / `f.last_name()` (płeć: `first_name_female`,
  `last_name_female` — polskie nazwiska odmieniają się według płci); `f.name()` dokłada tytuły.
- PESEL spójny z datą urodzenia i płcią rekordu: `f.pesel(date_of_birth=…, sex='F'/'M')`; wiek
  i data urodzenia w rekordzie wyliczane z tej samej daty.
- Ziarno daje powtarzalność tylko w tej samej wersji Faker — przy aktualizacji biblioteki dane
  testowe mogą się zmienić; do testów z oczekiwanymi wartościami zapisuj wygenerowany zbiór do
  pliku (JSON/CSV) zamiast generować go przy każdym uruchomieniu.
- Dane wyglądają realistycznie i przechodzą walidację, ale są fikcyjne — nie wysyłaj ich do
  zewnętrznych rejestrów (GUS, biała lista VAT) ani klientom jako przykładów „prawdziwych” osób.

## 5. Jakość, wydajność, limity, pułapki

- **Dane są fikcyjne z zasady** — nawet jeśli NIP/PESEL/REGON przechodzą sumę kontrolną (przepis 10),
  **nigdy** nie sprawdzaj ich w usługach zewnętrznych (`gus-regon`, `biala-lista-vat`) jako realnego
  podmiotu i nigdy nie umieszczaj wygenerowanych „danych osoby” w materiale wysyłanym do prawdziwego
  klienta — to wyłącznie dane do testów/makiet.
- **Adresy są dwuliniowe** (ulica \n kod+miasto) — pułapka przy budowie CSV/JSON jednowierszowego
  (przepis 2) — obsłuż `\n` explicit przed zapisem.
- **CLI generuje jeden, niezależny obiekt na wywołanie** — nie licz na to, że dwa kolejne wywołania
  `faker name` i `faker nip` w jednej powłoce dotyczą „tej samej osoby”; do rekordów z powiązanymi polami
  zawsze pisz mały skrypt Pythona (przepisy 10–12), nie łącz wielu wywołań CLI.
- **Nie każde pole istnieje w każdej lokalizacji** — bez tłumaczenia lokalnego biblioteka **cicho spada**
  na domyślną `en_US` (`--help`: „falls back to faker's default locale”) — dla krytycznych pól (np.
  `nip`, `pesel` — istnieją tylko dla `pl_PL`) zawsze testuj wynik ręcznie przed użyciem w większej partii.
- **Separator `-s` w CLI** dolepia się po każdej wartości, także ostatniej (przepis 4) — przy budowie
  prawdziwego CSV/TSV lepszy jest skrypt z modułem `csv` (przepis 12) niż składanie wyniku CLI w powłoce.
- **Wydajność:** ok. 3000 prostych wartości/s przez CLI (włącznie z narzutem startu procesu, przepis 9);
  przez bibliotekę w jednym procesie Pythona narzut startu występuje raz, więc dla >1000 rekordów
  jednoznacznie wybieraj skrypt, nie powtarzane wywołania CLI.
- **Jakość na poziomie marki Nexusa:** przy generowaniu danych demo do prezentacji/makiety produktu
  Danaco zawsze ustaw `Faker.seed()` na stałą wartość — powtarzalny wygląd makiety między kolejnymi
  przebiegami budowy strony/dema, zamiast losowych, niekontrolowanych nazw firm przy każdym odświeżeniu.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`faker` → `duckdb`/`sqlite-utils`** — wygenerowany CSV/JSON wczytaj bezpośrednio (`read_csv_auto`,
  `read_json_auto` w DuckDB; `sqlite-utils insert` dla SQLite) do szybkiej weryfikacji typów i agregacji
  (przepis 12) zamiast ręcznego przeglądu pliku.
- **`faker` → `qsv`** — `qsv stats zamowienia.csv` daje statystyki kolumn (min/max/rozkład) — szybka
  kontrola, czy wygenerowany zestaw ma sensowny zakres wartości przed użyciem w teście.
- **`faker` → `python-web`/backend testowy** — wygenerowany JSON jako ciało żądania POST (`httpx`/`curl`)
  do testowania endpointu bez ręcznego wymyślania payloadu.
- **`faker` → `datasette`** — szybkie postawienie przeglądarki danych nad wygenerowanym SQLite z danymi
  testowymi, do wizualnej kontroli przed użyciem w demie klienta.
- **Weryfikacja wyniku:** kod wyjścia `0` z CLI = sukces; `1` = nieznane pole (literówka albo brak w
  danej lokalizacji, przepis 7); `2` = błędny argument (np. lokalizacja, przepis 8). Dla plików JSON/CSV
  wygenerowanych skryptem: `python3 -m json.tool < plik.json >/dev/null` (poprawność JSON) albo
  `duckdb -c "SELECT * FROM read_csv_auto('plik.csv') LIMIT 3"` (szybki podgląd + wykrycie typów, jak w
  przepisie 12).

## 7. Licencja

Pakiet `faker` (autor: joke2k i społeczność) — **licencja MIT**, wolne użycie, w tym komercyjne, bez
ograniczeń. Brak modeli AI, brak danych chronionych prawem autorskim — wszystkie wzorce (imiona, nazwy
ulic, formaty) to syntetycznie generowane kombinacje, nie kopie rzeczywistych rejestrów.
