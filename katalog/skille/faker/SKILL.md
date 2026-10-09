---
name: faker
description: "Generator realistycznych danych testowych (Faker 40.39, środowisko python-dokumenty): imiona, adresy, firmy, e-maile, telefony, IBAN, a z lokalizacją pl_PL także NIP, PESEL i REGON z poprawną sumą kontrolną; opcje -r (liczba rekordów), --seed (powtarzalność), -o (zapis do pliku), generator profile jako słownik Pythona. Sięgaj po faker zawsze, gdy trzeba wypełnić makietę, formularz, bazę demo albo test jednostkowy lub API realistycznymi, ale fikcyjnymi danymi osobowymi lub firmowymi, zamiast wymyślać dane ręcznie albo używać prawdziwych danych klienta. Lokalizację -l pl_PL podawaj jawnie."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program faker (biblioteka Faker): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0133
  program: faker
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "40.39.0"
---

# faker — generator danych testowych (imiona, adresy, NIP, PESEL, e-maile)

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Wywołania i opcje
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`faker` to polecenie z biblioteką Faker (autor: joke2k) w wersji 40.39.0.
Generuje fikcyjne, ale strukturalnie poprawne dane.

Co potrafi wygenerować:

- imiona i nazwiska, adresy, firmy;
- numery NIP, PESEL i REGON;
- e-maile, numery telefonów, IBAN, numery kart;
- daty, zdania i akapity tekstu.

Są dwa sposoby użycia:

- polecenie `faker` w wierszu poleceń, jedna wartość na powtórzenie;
- biblioteka importowana z własnego skryptu Pythona (`from faker import Faker`), do wielu powiązanych rekordów naraz.

### Mocne strony

- **Pełna lokalizacja polska (`pl_PL`).** Imiona i nazwiska z odmianą, ulice z prefiksami, kody pocztowe `NN-NNN`, polskie miasta, telefony w polskim formacie.
- **NIP, PESEL i REGON z poprawną sumą kontrolną.** Dane przejdą walidację formatu w formularzu lub teście, ale nigdy nie wskażą prawdziwego podmiotu.
- **Powtarzalność przez `--seed`.** Te same dane przy każdym uruchomieniu, przydatne do porównań z zapisanym wzorcem.
- **110 lokalizacji.** Zestaw testowy dla klienta zagranicznego zmienia się samą flagą `-l`.
- **Bez sieci i bez modeli AI.** Generowanie jest proceduralne i trwa ułamki sekundy.

### Kiedy użyć `faker`

- dane przykładowe do testów i makiet po polsku;
- lista fikcyjnych klientów z NIP i adresem;
- powtarzalne dane testowe (`--seed`).

### Kiedy nie używać

- Dane o zadanym schemacie z relacjami między tabelami: skrypt Pythona z biblioteką Faker.
- Prawdziwe dane klienta: anonimizuj je, nie generuj.
- Prawdziwe dane kontrahenta do faktury: `gus-regon`, `biala-lista-vat`, `api-pl`.
- Miliony wierszy z realistycznym rozkładem statystycznym: generator SQL w `duckdb` albo `qsv`.
- Obrazy i audio testowe: `magick`, `sox`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| prawdziwe dane firmy (REGON, KRS, VAT) | `gus-regon`, `biala-lista-vat`, `api-pl` | `faker` generuje dane fikcyjne |
| dalsze przetwarzanie danych | `duckdb`, `mlr`, `jq`, `sqlite-utils` | po wygenerowaniu pliku |
| statystyki i walidacja CSV | `qsv` | kontrola zakresów po wygenerowaniu |
| profil danych w ramce | `python-analiza` | po wczytaniu pliku |
| obrazy testowe | `magick` | `faker` generuje tylko tekst i liczby |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/faker` |
| Środowisko Pythona | `/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko` |
| Interpreter z biblioteką | `/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python3` |
| Wersja | 40.39.0 (`faker --version`) |
| Opis w rejestrze | `danaco-id-0133`, dział `dane` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-dane`.
- Jest to lekka operacja obliczeniowa; `nice`, `ionice` i `timeout` nie są potrzebne.

## 4. Wywołania i opcje

```
faker [-l LOKALIZACJA] [-r N] [-s SEPARATOR] [--seed LICZBA] [-o PLIK] GENERATOR [argumenty generatora]
```

### Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-l pl_PL` | lokalizacja; podawaj zawsze jawnie |
| `-r N` | liczba powtórzeń |
| `-s ''` | pusty separator; bez niego po każdym rekordzie pojawia się pusty wiersz |
| `--seed N` | powtarzalność wyniku |
| `-o PLIK` | zapis do pliku |
| `--version` | wersja programu |

Pełny opis flag, tabela generatorów i kody wyjścia: `references/generatory-i-lokalizacja.md`.

### Wzorce wywołań

Jedna wartość w lokalizacji polskiej:

```
faker -l pl_PL name
```

Dwadzieścia rekordów z kompletem pól osoby, powtarzalnie:

```
faker -l pl_PL -r 20 -s '' --seed 42 profile name,mail,address
```

Dziesięć numerów NIP, po jednym w wierszu:

```
faker -l pl_PL -r 10 -s '' nip
```

Trzy numery PESEL, powtarzalnie:

```
faker -l pl_PL -r 3 -s '' --seed 42 pesel
```

Lista pięciu nazwisk do pliku:

```
faker -l pl_PL -r 5 -s '' name -o nazwiska.txt
```

Wartości z wybranej lokalizacji obcej:

```
faker -l de_DE -r 3 -s '' name
```

### Generatory najczęściej używane po polsku

| Generator | Przykładowy wynik (pl_PL) |
|---|---|
| `name` | `Justyna Długozima` |
| `first_name`, `last_name` | osobno imię i nazwisko |
| `address` | `al. Wyszyńskiego 75` i w nowej linii `48-612 Dąbrowa Górnicza` |
| `street_address` | tylko ulica i numer |
| `city` | `Oława` |
| `postcode` | `29-646` |
| `company` | `Engel S.A.` |
| `phone_number` | `727 320 074` albo `+48 32 776 04 97` |
| `email`, `company_email` | domena losowa, domena z nazwy firmy |
| `nip` | 10 cyfr z poprawną sumą kontrolną |
| `pesel` | 11 cyfr, format poprawny |
| `regon` | 9 cyfr |
| `iban` | polski IBAN (`PL` i 26 cyfr) |
| `job` | nazwa zawodu po polsku |
| `date_of_birth`, `date_this_year` | daty |
| `text`, `sentence`, `word` | tekst wypełniający |
| `profile` | słownik z kompletem pól jednej osoby |

Polecenie nie ma opcji „lista wszystkich pól”.
Nazwę trzeba znać albo sprawdzić w Pythonie: `dir(Faker('pl_PL'))`.

### Adres jest dwuliniowy

- Wynik `address` zawiera znak nowego wiersza między ulicą a kodem z miastem.
- Przy zapisie do jednowierszowego CSV albo JSON zamień go na `, `.
- Możesz też zachować pole wieloliniowe, zależnie od formatu docelowego.

### Generator `profile`

- Wypisuje słownik Pythona (pojedyncze cudzysłowy), a nie JSON.
- Pole `ssn` w `profile` to PESEL; biblioteka nazywa je tak niezależnie od lokalizacji.
- Dla JSON użyj biblioteki w Pythonie z `json.dumps`.

### Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | sukces |
| 1 | nieznany generator: `ValueError: No faker found for "nazwa([])"`; sprawdź literówkę albo czy pole istnieje w tej lokalizacji |
| 2 | błędny argument, np. nieznana lokalizacja |

## 5. Zasady pracy

- **Lokalizacja jawnie.** W piaskownicy `run_program` domyślna lokalizacja to `en_US`; bez `-l pl_PL` dane są angielskie.
- **Separator pusty.** W potokach i plikach zawsze `-s ''`.
- **Powtarzalność.** W testach powtarzalnych podawaj `--seed`; bez niego każde uruchomienie daje inne dane.
- **Rekordy powiązane.** Jedna osoba z imieniem, PESEL-em i adresem wymaga skryptu Pythona, bo każde wywołanie polecenia to osobny obiekt.
- **Unikalność.** Klucze i pola unikalne generuj przez `f.unique.<metoda>()` w skrypcie.
- **Dane fikcyjne.** Nie sprawdzaj ich w usługach zewnętrznych i nie przekazuj jako prawdziwych.
- **Duże partie.** Powyżej tysiąca rekordów wybieraj skrypt, nie powtarzane wywołania polecenia.
- **Wyniki w katalogu projektu lub `$TMPDIR`**, nigdy w katalogu domowym.

## 6. Przepisy

Przepisy tworzą własne pliki w bieżącym katalogu.
Interpreter z biblioteką Faker oznaczono jako `PY`.

### 6.1. NIP w poprawnym formacie

```bash przepis
faker -l pl_PL -r 2 -s '' nip | awk '/^[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]$/ {n++} END {print n}'
# oczekiwane: 2
```

To jest próba działania zapisana w rejestrze: dwa numery po dziesięć cyfr.

### 6.2. Powtarzalność przez ziarno

```bash przepis
a=$(faker -l pl_PL --seed 42 name)
b=$(faker -l pl_PL --seed 42 name)
[ "$a" = "$b" ] && echo powtarzalne
# oczekiwane: powtarzalne
```

### 6.3. PESEL w formacie 11 cyfr

```bash przepis
faker -l pl_PL -r 3 -s '' --seed 42 pesel | awk '/^[0-9]+$/ && length($0) == 11 {n++} END {print "pesele: " n}'
# oczekiwane: pesele: 3
```

### 6.4. Suma kontrolna NIP

```bash przepis
faker -l pl_PL -r 20 -s '' --seed 1 nip | python3 "$SKILL_DIR/scripts/sprawdz-nip.py"
# oczekiwane: poprawne: 20 z 20
```

### 6.5. Zapis do pliku

```bash przepis
faker -l pl_PL -r 5 -s '' name -o nazwiska.txt
test -s nazwiska.txt && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### 6.6. Błędny generator daje kod 1

```bash przepis
faker nieistniejacyprovider > /dev/null 2>&1; echo "kod: $?"
# oczekiwane: kod: 1
```

### 6.7. Błędna lokalizacja daje kod 2

```bash przepis
faker -l xx_XX name > /dev/null 2>&1; echo "kod: $?"
# oczekiwane: kod: 2
```

### 6.8. Klienci jako JSON

```bash przepis
PY=/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python3
$PY "$SKILL_DIR/scripts/generuj-klientow.py"
$PY -m json.tool < klienci.json > /dev/null && echo json-poprawny
# oczekiwane: zapisano 5 klientow
# oczekiwane: json-poprawny
```

Każdy z pięciu rekordów ma własny NIP, REGON i adres.

### 6.9. Zamówienia jako CSV zweryfikowane w `duckdb`

```bash przepis
PY=/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python3
$PY "$SKILL_DIR/scripts/generuj-zamowienia.py"
duckdb -csv -c "SELECT count(*) AS wiersze FROM read_csv_auto('zamowienia.csv');"
# oczekiwane: zapisano zamowienia.csv
# oczekiwane: 7
```

### 6.10. Rekord osoby jako słownik

```bash przepis-bez-uruchomienia
# powód: wynik zawiera losowe dane osoby i obiekty Pythona (daty), więc nie ma stałej wartości do porównania
faker -l pl_PL -s '' profile name,mail,address
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| angielskie imiona w piaskownicy | brak `-l`, domyślna lokalizacja `en_US` | `-l pl_PL` zawsze jawnie |
| pusty wiersz po każdym rekordzie | brak `-s ''` | dodaj `-s ''` |
| inne dane przy każdym uruchomieniu | brak `--seed` | podaj `--seed` |
| słownik z pojedynczymi cudzysłowami zamiast JSON | `profile` wypisuje słownik Pythona | w Pythonie użyj `json.dumps` |
| adres zajmuje dwa wiersze | `address` zawiera znak nowej linii | zamień go na `, ` przed zapisem do CSV |
| duplikaty NIP w dużej partii | zwykłe wywołania mogą się powtórzyć | `f.unique.nip()` w skrypcie |
| tytuły „pan” i „pani” w nazwach | generator `name` dokłada tytuły | `first_name` i `last_name` osobno |
| kod 1 | nieznany generator | sprawdź literówkę i dostępność pola w lokalizacji |
| kod 2 | błędny argument, np. lokalizacja | wybierz kod z listy podanej przez polecenie |

## 8. Weryfikacja wyniku

- Kod wyjścia 0 oznacza sukces, 1 nieznany generator, 2 błędny argument.
- NIP: `faker -l pl_PL -r 20 -s '' nip | python3 scripts/sprawdz-nip.py` daje `poprawne: 20 z 20`.
- JSON: `python3 -m json.tool < plik.json > /dev/null`.
- CSV: `duckdb -c "SELECT * FROM read_csv_auto('plik.csv') LIMIT 3"` pokazuje typy i pierwsze wiersze.
- Powtarzalność: dwa uruchomienia z tym samym `--seed` dają to samo.
- Wynik zawiera tylko dane fikcyjne.

## 9. Licencja programu

Biblioteka Faker (autor: joke2k i społeczność) jest udostępniana na licencji MIT.

Licencja zezwala na:

- dowolne użycie, w tym komercyjne;
- modyfikację;
- redystrybucję.

Brak modeli AI i danych chronionych prawem autorskim: wszystkie wzorce to syntetycznie generowane kombinacje, nie kopie rzeczywistych rejestrów.

## 10. Procedury krok po kroku

### 10.1. Lista fikcyjnych klientów z NIP i adresem

1. Uruchom `PY=/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python3`.
2. Wykonaj `$PY "$SKILL_DIR/scripts/generuj-klientow.py"` w katalogu projektu.
3. Sprawdź poprawność: `$PY -m json.tool < klienci.json > /dev/null`.
4. Sprawdź sumy kontrolne NIP skryptem `sprawdz-nip.py`.
5. Nie przekazuj wyniku jako prawdziwych kontrahentów.

### 10.2. Dane do makiety lub demo

1. Ustal lokalizację (`pl_PL`) i potrzebne pola.
2. Ustaw stałe `--seed`, żeby makieta wyglądała tak samo przy kolejnych budowach.
3. Wygeneruj dane poleceniem z `-s ''`.
4. Zapisz wynik do pliku w projekcie, nie generuj go przy każdym odświeżeniu.

### 10.3. Powtarzalne dane do testu jednostkowego

1. Wygeneruj zbiór ze stałym ziarnem.
2. Zapisz go do pliku (JSON lub CSV) w repozytorium testów.
3. W teście wczytuj plik zamiast generować dane, bo ziarno gwarantuje powtarzalność tylko w tej samej wersji biblioteki.

### 10.4. Zbiór z unikalnymi kluczami

1. Użyj skryptu z biblioteką, nie polecenia.
2. Dla pól unikalnych wywołuj `f.unique.nip()`, `f.unique.email()` i podobne.
3. Zweryfikuj brak duplikatów (`sort | uniq -d`).

### 10.5. PESEL spójny z datą urodzenia i płcią

1. W skrypcie ustal datę urodzenia i płeć rekordu.
2. Wywołaj `f.pesel(date_of_birth=data, sex='F')` albo `'M'`.
3. Wiek wylicz z tej samej daty.

### 10.6. CSV z kwotami i datami

1. Wykonaj `$PY "$SKILL_DIR/scripts/generuj-zamowienia.py"`.
2. Wczytaj plik w `duckdb`: `SELECT count(*) FROM read_csv_auto('zamowienia.csv')`.
3. Dla statystyk kolumn użyj `qsv stats zamowienia.csv`.

### 10.7. Dane w obcej lokalizacji

1. Wybierz kod lokalizacji, na przykład `de_DE` albo `en_GB`.
2. Uruchom `faker -l KOD -r N -s '' GENERATOR`.
3. Pamiętaj, że pola `nip`, `pesel` i `regon` istnieją tylko dla `pl_PL`.
4. Przy błędnym kodzie polecenie wypisze listę poprawnych i zakończy się kodem 2.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| generator | nazwa pola do wygenerowania, np. `name` |
| lokalizacja | kod języka i kraju, np. `pl_PL` |
| ziarno (`seed`) | liczba zapewniająca te same dane przy ponownym uruchomieniu |
| suma kontrolna | cyfra weryfikująca poprawność numeru (NIP, PESEL, REGON) |
| `profile` | generator zwracający słownik z kompletem pól osoby |
| `ssn` | pole `profile`; w lokalizacji polskiej to PESEL |
| provider | moduł biblioteki dostarczający zestaw generatorów |
| fixture | zapisany zbiór danych testowych |

## 12. Najczęstsze pytania

**Dlaczego dostaję angielskie dane?**
Brakuje `-l pl_PL`, a domyślna lokalizacja w piaskownicy to `en_US`.

**Czy wygenerowany NIP jest prawdziwy?**
Nie. Ma poprawną sumę kontrolną, ale nie wskazuje istniejącego podmiotu.

**Jak dostać tę samą listę przy każdym uruchomieniu?**
Podaj `--seed`.

**Dlaczego pojawia się pusty wiersz po każdej wartości?**
Brakuje `-s ''`.

**Jak wygenerować rekord z kilkoma powiązanymi polami?**
Skryptem Pythona z biblioteką; przykład w `scripts/generuj-klientow.py`.

**Czy mogę sprawdzić wygenerowany NIP w białej liście VAT?**
Nie. Dane są fikcyjne.

**Jak uniknąć duplikatów?**
`f.unique.<metoda>()` w skrypcie.

**Czy ziarno daje te same dane po aktualizacji biblioteki?**
Niekoniecznie. Zapisz zbiór do pliku.

**Jak uzyskać JSON z `profile`?**
W Pythonie z `json.dumps`; polecenie wypisuje słownik Pythona.

## 13. Lista kontrolna przed oddaniem

- [ ] Lokalizacja `-l pl_PL` podana jawnie.
- [ ] Separator `-s ''` w potokach i plikach.
- [ ] Ziarno ustawione tam, gdzie potrzebna jest powtarzalność.
- [ ] Rekordy powiązane wygenerowane skryptem.
- [ ] Pola unikalne przez `f.unique`.
- [ ] Sumy kontrolne NIP sprawdzone.
- [ ] Pliki JSON i CSV zweryfikowane.
- [ ] Dane oznaczone jako fikcyjne.
- [ ] Adresy dwuliniowe obsłużone przed zapisem do CSV lub JSON.
- [ ] Wynik zapisano w pliku w projekcie, jeśli ma być powtarzalny po aktualizacji biblioteki.
- [ ] Kody wyjścia polecenia sprawdzone w skryptach.
- [ ] Wygenerowane dane nie trafiły do usług zewnętrznych ani do prawdziwych kontrahentów.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/generatory-i-lokalizacja.md](references/generatory-i-lokalizacja.md) | gdy szukasz nazwy generatora, ustawiasz lokalizację i separator albo rozpoznajesz błąd po kodzie wyjścia |
| [references/jakosc-danych-i-skrypty.md](references/jakosc-danych-i-skrypty.md) | gdy dane mają być spójne, unikalne i sprawdzone albo generujesz ponad kilkaset rekordów |
| [scripts/generuj-klientow.py](scripts/generuj-klientow.py) | gdy potrzebny jest JSON z pięcioma spójnymi rekordami firm |
| [scripts/generuj-zamowienia.py](scripts/generuj-zamowienia.py) | gdy potrzebny jest CSV z zamówieniami, kwotami i datami |
| [scripts/sprawdz-nip.py](scripts/sprawdz-nip.py) | gdy trzeba potwierdzić sumę kontrolną numerów NIP czytanych ze standardowego wejścia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `faker` · danaco-id-0133 · plik `SKILL.md`
