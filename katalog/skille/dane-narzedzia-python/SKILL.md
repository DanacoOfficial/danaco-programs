---
name: dane-narzedzia-python
description: "Sześć bibliotek Pythona do kodowania, przekształcania i przechowywania danych, każda z własnym poleceniem CLI — `glom` (dostęp i przekształcanie zagnieżdżonych struktur danych jedną specyfikacją zamiast łańcucha `dict.get()`), `cbor2` (binarne kodowanie CBOR, zwięźlejsze niż JSON, z narzędziem do walidacji/podglądu), `normalizer` (wykrywanie kodowania znaków nieznanego pliku tekstowego), `idna` (kodowanie/dekodowanie międzynarodowych nazw domen Unicode ↔ ASCII), `pwiz` (generuje gotowy kod modeli ORM Peewee z istniejącej bazy danych), `pwmigrate` (migracje schematu bazy danych dla Peewee — tworzenie, stosowanie, cofanie). Sięgaj po ten skill, gdy trzeba: wyciągnąć/przekształcić dane z głęboko zagnieżdżonego JSON-a bez pisania pętli, zapisać dane zwięźlej niż JSON w formacie binarnym, ustalić kodowanie pliku tekstowego od klienta bez znanego pochodzenia, zakodować polską/międzynarodową nazwę domeny do ASCII (punycode), wygenerować kod Pythona z istniejącego schematu bazy SQLite/PostgreSQL/MySQL, albo założyć i zastosować migrację schematu bazy bez ręcznego pisania SQL ALTER TABLE."
---

# dane-narzedzia-python — glom, cbor2, normalizer, idna, pwiz, pwmigrate

## 1. Co to jest i kiedy sięgać

Sześć wąskich narzędzi do danych, bez sieci i bez modeli; każde działa w milisekundach.

| Polecenie | Pakiet (wersja) | Python środowiska | Zadanie |
|---|---|---|---|
| `glom` | glom 25.12.0 | `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python` | wyciąganie i przekształcanie zagnieżdżonych danych |
| `cbor2` | cbor2 6.1.4 | `/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python` | binarny zapis danych (CBOR) |
| `normalizer` | charset-normalizer | `/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python` | zgadywanie kodowania pliku tekstowego |
| `idna` | idna | `…/wiedza/bin/python` | domeny Unicode ↔ `xn--` |
| `pwiz` | peewee 4.5.1 | `…/narzedzia/bin/python` | modele ORM z istniejącej bazy |
| `pwmigrate` | peewee 4.5.1 (`playhouse.migrations`) | `…/narzedzia/bin/python` | migracje schematu z historią |

Polecenia leżą w `bin/` tych środowisk (np. `/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/normalizer`).
Biblioteki importuj **pythonem tego samego środowiska** — systemowy `python3` ich nie ma.

**Kiedy nie:** płytki JSON w powłoce → `jq`/`yq`; wymiana z cudzym API → JSON (CBOR tylko gdy druga
strona go zna); plik z jawnym `charset=`/deklaracją XML → wierz deklaracji; projekt z Alembic/Django
→ ich migracje, nie mieszaj systemów; bazy usług Nexusa → nie dotykasz.

## 2. normalizer — kodowanie nieznanego pliku (najczęstsze realne zadanie)

### Wiedza dziedzinowa: polskie pliki
- Eksporty z Windows/Excela/starych ERP (Subiekt, Symfonia, Comarch) — prawie zawsze **CP1250**
  (Windows-1250); CSV z Excela „CSV (rozdzielany przecinkami)” to CP1250 + średnik.
- Stare serwery uniksowe, poczta i strony sprzed ~2010 — **ISO-8859-2** (Latin-2).
- DOS, stare kasy fiskalne, programy konsolowe — **CP852**. Stary Mac — `mac_latin2`.
- CP1250 i ISO-8859-2 różnią się tylko kilkoma pozycjami: **ą ś ź Ą Ś Ź** (np. `ś` = 0x9C w CP1250,
  0xB6 w Latin-2). Pozostałe polskie litery mają te same bajty — dlatego narzędzia je mylą.

### Pułapka zmierzona 01.10.2026
`normalizer -m` na tekstach polskich zapisanych w sześciu kodowaniach:

| Kodowanie pliku | tekst 18 znaków | tekst ~600 znaków |
|---|---|---|
| UTF-8, UTF-16, CP1250, CP852, mac_latin2 | poprawnie | poprawnie |
| **ISO-8859-2** | **`iso8859_10`** (źle) | **`iso8859_14`** (źle) |

Przy ISO-8859-2 błąd nie znika na dłuższym tekście; raport ma wtedy `"chaos": 2.5`,
`"language": "Polish"`, a dekodowanie daje `Zaṡóġæ gê¶lḟ jaỳñ`. `-a` wymienia `iso8859_2` dopiero na
5. miejscu. **Wniosek: dla polskich plików wynik `normalizer` zawsze potwierdź skryptem niżej.**

### Przepis A — rozstrzygnięcie kodowania polskiego pliku
```bash
P=/danaco-nexus/danaco-programs/katalog/skille/dane-narzedzia-python/references/kodowanie_pl.py
python3 $P plik1.csv plik2.txt
# plik1.csv  cp1250  pewne  iso-8859-2(-1) vs 7
```
Skrypt dekoduje plik kandydatami (UTF-8, CP1250, ISO-8859-2, CP852, mac_latin2, UTF-16), punktuje
polskie litery (+1) i znaki-śmieci (−3). Sprawdzone 01.10.2026: 13/13 plików próbnych rozpoznanych
poprawnie, także 18-znakowe. „remis” = w tekście brak ą/ś/ź (CP1250 i Latin-2 dają ten sam wynik —
wtedy oba odczyty są identyczne i wybór nie ma znaczenia), „brak polskich liter” = plik nie jest
polskim tekstem albo jest ASCII.

### Przepis B — konwersja z kontrolą
```bash
iconv -f CP1250 -t UTF-8 wej.csv > wyj.csv            # iconv kończy się błędem na złym bajcie — dobrze
python3 -c "t=open('wyj.csv',encoding='utf-8').read(); print(sum(c in 'ąćęłńóśźżĄĆĘŁŃÓŚŹŻ' for c in t))"
```
Kryterium poprawnej konwersji: liczba polskich liter > 0 i brak znaków-śmieci `Ã Å Ä Ĺ Â � ¶ ±`
(`/usr/bin/grep -c '[ÃÅÄĹÂ�¶±]' wyj.csv` = 0). Tekst typu `ZaĹĽĂłĹ‚Ä‡ gÄ™Ĺ›lÄ…` to UTF-8 odczytany
jako CP1250 i zapisany ponownie (podwójne kodowanie). Naprawa sprawdzona 01.10.2026:
`iconv -f UTF-8 -t CP1250 zly.txt > dobry.txt` → `Zażółć gęślą jaźń` (dla wariantu `Ã…` — `-t
ISO-8859-1`). Zawsze na kopii.
`normalizer -n plik` zapisuje kopię UTF-8 jako `plik.<kodowanie>.txt` (oryginał nietknięty) — używaj
go tylko gdy wykryte kodowanie zgadza się z przepisem A.

## 3. glom — przekształcanie zagnieżdżonych danych

### CLI: tylko proste ścieżki
```bash
G=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
$G/glom --target-file dane.json 'klient.nazwa'                      # "Danaco"
$G/glom --target-file dane.json '("klient.adresy", ["miasto"])'     # ["Warszawa", "Krakow"]
$G/glom --target-file dane.json '{"firma": "klient.nazwa"}'          # słownik wynikowy
```
- Flagi **przed** specyfikacją: `glom SPEC --target-file X` → `too many arguments`.
- CLI parsuje specyfikację przez `ast.literal_eval` **także z `--spec-format python`** — `Coalesce(…)`,
  `len`, `T` kończą się `ValueError: malformed node` (sprawdzone 01.10.2026). Cokolwiek ponad
  literały (ścieżki, krotki, listy, słowniki) — w Pythonie.
- Brak klucza: `PathAccessError: could not access 'telefon', part 1 of Path('klient', 'telefon')`,
  kod wyjścia 1 — komunikat wskazuje dokładnie, który poziom ścieżki zawiódł.

### Python: pełne możliwości (sprawdzone 01.10.2026)
```python
from glom import glom, Coalesce, SKIP, Assign
glom(d, Coalesce('klient.telefon', 'klient.email', default='brak'))        # 'brak'
glom(d, ('klient.adresy', [Coalesce('kod', default=None)]))                 # ['00-001', None]
glom(d, {'firma': 'klient.nazwa', 'miasta': ('klient.adresy', ['miasto']),
         'liczba': ('klient.adresy', len)})        # {'firma':'Danaco','miasta':[…],'liczba':2}
glom(d, ('klient.adresy', [lambda a: a if 'kod' in a else SKIP], ['miasto']))  # filtr: ['Warszawa']
glom(d, Assign('klient.nip', '123'))               # zapis w głąb (modyfikuje d)
glom(d, 'klient.adresy.0.miasto')                  # indeks listy w ścieżce
```

### Kryteria dobrej specyfikacji
- **Brak danych jawnie**: każde pole opcjonalne w `Coalesce(…, default=None)`; pola obowiązkowe bez
  `default`, żeby brak wywołał błąd z dokładną ścieżką, zamiast cicho wstawić `None`.
- **Kształt wyniku = słownik specyfikacji** — jedna specyfikacja to jednocześnie dokumentacja
  mapowania API → model; trzymaj ją w kodzie jako stałą.
- Gdy specyfikacja ma > 3 lambdy — przejdź na zwykły kod Pythona; glom traci czytelność.

## 4. cbor2 — zapis binarny

### Kiedy CBOR ma sens (zmierzone 01.10.2026, 10 000 rekordów klientów)
| Format | Rozmiar | Odczyt (`loads`) |
|---|---|---|
| JSON | 888 928 B | 4,6 ms |
| CBOR | 568 611 B (−36 %) | 6,9 ms |
| JSON + gzip | 108 964 B | — |
| CBOR + gzip | 96 909 B | — |

Wnioski: po kompresji różnica spada do 11 %, a JSON czyta się szybciej. CBOR wybieraj dla **typów**,
nie dla rozmiaru: zachowuje bez konwersji `bytes`, `Decimal('12.10')` (z zerem na końcu), `set`,
`datetime` ze strefą — round-trip `loads(dumps(x)) == x` dał `True` dla wszystkich czterech. Typowe
zastosowania: cache wyników z bajtami/kwotami, kolejki między własnymi procesami, urządzenia IoT
(COSE/CWT).

### Pułapki
- `datetime` bez strefy → `CBOREncodeError: naive datetime encountered and no default timezone has
  been set`. Ustaw strefę albo `cbor2.dumps(x, timezone=datetime.timezone.utc)`.
- Liczby zmiennoprzecinkowe domyślnie 9 B (`0.1`, `1.5`); `canonical=True` skraca, gdy wartość mieści się
  w float16/32 (`1.5` → 3 B, `0.1` zostaje 9 B); liczba całkowita 100 → 2 B.
- Podgląd pliku: `cbor2 -p -k dane.cbor` (`-p` wcięcia, `-k` klucze posortowane; `-s` to **ciąg**
  sklejonych obiektów CBOR, nie sortowanie); `-` zamiast pliku czyta stdin, `-d` — wejście base64.

Test obowiązkowy po każdej zmianie struktury: `assert cbor2.loads(cbor2.dumps(x)) == x`.

## 5. idna — nazwy domen

```bash
W=/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin
$W/idna -e żółw.pl Łódź.PL straße.de       # xn--w-uga1v8h.pl  xn--d-uga0v4h.pl  xn--strae-oqa.de
echo xn--mnchen-3ya.de | $W/idna -d         # münchen.de
```
Wyniki sprawdzone 01.10.2026. Wiedza potrzebna do poprawnej pracy:
- **IDNA 2008 vs wbudowany kodek Pythona.** `'straße.de'.encode('idna')` daje `strasse.de` (stary
  standard IDNA 2003 — **inna domena**!), pakiet `idna` daje `xn--strae-oqa.de`. Rejestry (.de, .pl)
  stosują IDNA 2008 — w kodzie używaj `idna.encode(…)`, nigdy `.encode('idna')`.
- Wielkie litery: CLI i `idna.encode(d, uts46=True)` mapują `Łódź.PL` → małe litery; bez `uts46`
  biblioteka zgłasza `Codepoint U+0141 … not allowed`. Dane od użytkownika zawsze przez `uts46=True`.
- Walidacja przy okazji: `a_b.pl` → `U+005F not allowed`, `ab--c.pl` → `disallowed hyphens in 3rd
  and 4th position`, `☃.net` → odrzucone (emoji/symbole niedozwolone w IDNA 2008).
- Adres e-mail: koduj tylko część po `@`; część lokalna z polskimi znakami wymaga SMTPUTF8 po stronie
  serwera — ryzykowne, zalecaj ASCII.
- Do konfiguracji Caddy/DNS/certyfikatów zapisuj formę `xn--`; użytkownikowi pokazuj Unicode.

## 6. pwiz + pwmigrate — schemat bazy z historią zmian

`pwmigrate` to moduł `playhouse.migrations` z peewee 4.x (nie osobny pakiet `peewee-migrate`).
Polecenia: `status`, `up`, `down` (cofa **ostatnią**), `create NAZWA` (szkielet), `generate NAZWA
MODUL` (migracja z różnicy modele↔baza), `diff MODUL`, `initial MODUL`, `fake`. Moduł modeli musi być
importowalny: `PYTHONPATH=. pwmigrate baza.db diff modele`.

### Przepis C — przejęcie istniejącej bazy i pierwsza zmiana (sprawdzone 01.10.2026, SQLite)
```bash
N=/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin
$N/pwiz -e sqlite test.db > modele.py          # modele z bazy (FK jako ForeignKeyField)
# edytuj modele.py: dodaj pole   email = TextField(null=True)
PYTHONPATH=. $N/pwmigrate test.db diff modele             # add column klienci.email
PYTHONPATH=. $N/pwmigrate test.db generate dodaj_email modele   # migrations/0002_dodaj_email.py z up i down
$N/pwmigrate test.db up                                   # applied: 0002_dodaj_email
PYTHONPATH=. $N/pwmigrate test.db diff modele             # schema matches models.
```
`generate` pisze **obie** funkcje (`up` z `add_column`, `down` z `drop_column`); `create` daje pusty
szkielet z zakomentowanym `down` — wtedy `down` napisz sam.

### Przepis D — migracja ręczna z indeksem
```python
def up(migrator, db):
    migrator.migrate(
        migrator.add_column('klienci', 'nip', CharField(max_length=10, null=True)),
        migrator.add_index('klienci', ('nip',), unique=True))

def down(migrator, db):
    migrator.migrate(
        migrator.drop_index('klienci', 'klienci_nip'),
        migrator.drop_column('klienci', 'nip'))
```
Sprawdzone: `up` → kolumna i indeks `klienci_nip`; `down` → schemat jak przed migracją, dane
(2 wiersze) zachowane.

### Zachowanie przy błędach (sprawdzone)
- Migracja z błędem w połowie (`no such table`) — **wycofana w całości** (pierwsza z dwóch zmian też
  nie została), `status` pokazuje `[ ]`, kod wyjścia **2**. Na SQLite i PostgreSQL DDL jest
  transakcyjny; na **MySQL nie** — tam częściowa migracja zostaje, dziel zmiany na małe pliki.
- Kolumna `NOT NULL` bez wartości domyślnej → `error: kraj is not null but has no default`. Dla
  tabel z danymi: `default='PL'` albo trzy kroki (dodaj `null=True` → uzupełnij dane →
  `add_not_null`).
- Historia w tabeli `schema_migration` w samej bazie — `status` działa z każdego procesu.

### Kryteria dobrej migracji
1. Jedna zmiana logiczna na plik, nazwa opisowa (`dodaj_nip_klienta`).
2. Działający `down`, przetestowany: `up` → `down` → `up` na kopii bazy (`cp baza.db próba.db`).
3. `diff` po migracji = `schema matches models.` — model w kodzie i baza się zgadzają.
4. Dane zachowane: `SELECT count(*)` przed i po taki sam.
5. Poświadczenia baz sieciowych w pliku `.pwmigrate` (`-c`), nie w wierszu poleceń.

## 7. Łączenie i weryfikacja

- Plik od klienta: przepis A → `iconv` → `glom`/`pandas`/`duckdb` → baza przez modele z `pwiz`.
- Domeny klienta: `idna` → `caddy` (skill `caddy`) / rekordy DNS.
- Bramki przed oddaniem: kodowanie potwierdzone przepisem A i 0 znaków-śmieci po konwersji;
  `glom` bez cichych `None` w polach obowiązkowych; CBOR round-trip `True`; `pwmigrate status` same
  `[x]` i `diff` = `schema matches models.`.

## 8. Licencje

glom, idna — BSD-3-Clause; cbor2, charset-normalizer, peewee — MIT. Wolne użycie komercyjne.
