---
name: narzedzia-tekst-strumienie
description: "Paczka 25 podstawowych narzędzi tekstowych i strumieniowych (na serwerze uutils coreutils 0.10 w Rust, wersje GNU jako gnusort, gnutr…; plus GNU xargs i diff) — base64, cat, comm, csplit, cut, diff, expand/unexpand, head, join, nl, numfmt, printf, rev, seq, shuf, sort, split, tac, tail, tee, tr, uniq, wc, xargs. Sięgaj po tę paczkę przy przetwarzaniu logów i TSV, porównywaniu list i plików, raportach „top N”, dzieleniu i łączeniu strumieni, budowaniu bezpiecznych potoków powłoki (pipefail, xargs -0) oraz przy problemach z polskimi znakami, locale i sortowaniem — to codzienny warsztat agenta pracującego z tekstem, uzupełniający jq (JSON), yq (YAML), awk, rg, sd, mlr/qsv/duckdb (CSV)."
license: uutils coreutils — MIT; GNU coreutils, findutils, diffutils — GPL-3.0-or-later. Wolne, użycie komercyjne bez ograniczeń.
---

# narzedzia-tekst-strumienie — warsztat potoków tekstowych

## 1. Do czego służy i co odróżnia dobry potok

Wąskie narzędzia składane w potoki: podgląd (`head`, `tail`, `cat`, `nl`, `tac`), wycinanie i
dzielenie (`cut`, `split`, `csplit`), łączenie i porównywanie (`join`, `comm`, `diff`, `tee`),
porządkowanie (`sort`, `uniq`, `shuf`, `rev`), zamiana znaków (`tr`, `expand`, `unexpand`),
liczenie i formatowanie (`wc`, `printf`, `numfmt`, `seq`), budowanie poleceń (`xargs`), kodowanie
(`base64`).

**Dobry potok:**
1. **nie gubi błędów** — `set -o pipefail`, sprawdzony kod wyjścia, liczba rekordów przed i po;
2. **jest deterministyczny** — jawne `LC_ALL` przy sortowaniu, porównywaniu i liczbach;
3. **nie psuje polskich znaków** — świadomość, które narzędzia działają na bajtach;
4. **nie łamie się na nazwach plików** ze spacjami i nowymi liniami (`-print0` / `xargs -0`);
5. **używa właściwego narzędzia do formatu** — CSV z cudzysłowami to nie zadanie dla `cut`.

**Kiedy NIE używać:**
- JSON/YAML → `jq`/`yq`; CSV z polami w cudzysłowach → `mlr`, `qsv`, `duckdb` (wszystkie w
  `/danaco-nexus/danaco-programs/bin`); logika warunkowa na kolumnach → `awk`.
- Wyszukiwanie w drzewie plików → `rg` (skill `rg`); zamiana tekstu w plikach → `sd` (skill `sd`).
- Transliteracja/zmiana wielkości liter w tekście polskim → `sed 's/.*/\U&/'`, `iconv`, Python —
  **nie `tr`** (sekcja 3.2).

## 2. Uruchamianie na serwerze Nexusa — która implementacja

Sprawdzone 01.10.2026 (Ubuntu 26.04): `/usr/bin/sort`, `cut`, `tr`, `head`, `join`… to **uutils
coreutils 0.10.0** (Rust; `sort --version` → `sort (uutils coreutils) 0.10.0`, pakiet
`coreutils-from-uutils`). Wersje GNU 9.7 są obok z przedrostkiem `gnu`: `gnusort`, `gnucut`, `gnutr`,
`gnujoin`, `gnunumfmt`… (pakiet `gnu-coreutils`). `xargs` to GNU findutils 4.10.0, `diff` — GNU
diffutils 3.12. Locale domyślne: `LANG=pl_PL.UTF-8`.

Kiedy sięgnąć po wersję `gnu*`: gdy zachowanie uutils różni się od dokumentacji GNU (przykład:
`sort -f` w 3.3) albo skrypt musi zachowywać się jak na innych dystrybucjach. Wszystkie działają
lokalnie, bez sieci; duże pliki trzymaj w katalogu zadania lub `$TMPDIR`.

## 3. Wiedza, która decyduje o poprawności

### 3.1 `pipefail` i SIGPIPE
Bez `pipefail` kod wyjścia potoku to kod **ostatniego** polecenia — błąd `join`, `sort` czy skryptu
na początku potoku znika. Z `pipefail` pojawia się inny efekt: `seq 1 1000000 | head -1` →
kod **141** (SIGPIPE: `head` zamknął wejście, producent dostał sygnał). Sprawdzone 01.10.2026.
Reguła: w skryptach `set -euo pipefail`; tam, gdzie celowo ucinasz strumień (`| head`), zaakceptuj
141 jawnie (`|| [ $? -eq 141 ]`) albo ogranicz producenta (`sed -n '1,10p'`, `head` jako jedyny
czytający plik).

### 3.2 UTF-8 i polskie znaki
Sprawdzone 01.10.2026 (uutils, `pl_PL.UTF-8`):

| Polecenie | Wynik | Ocena |
|---|---|---|
| `echo 'Zażółć gęślą jaźń' \| tr 'a-z' 'A-Z'` | `ZAżółć GęśLą JAźń` | polskie litery pominięte |
| `… \| tr 'ąćęłńóśźż' 'acelnoszz'` | `Zazzzzzznl gnozzlnc jazzzz` | **tekst zniszczony** — `tr` mapuje bajty |
| `… \| sed 's/.*/\U&/'` | `ZAŻÓŁĆ GĘŚLĄ JAŹŃ` | poprawnie |
| `… \| iconv -f utf-8 -t ascii//TRANSLIT` | `Zazolc gesla jazn` | poprawna transliteracja (np. do nazw plików, slugów) |
| `… \| cut -c1-4` | `Zażó` | uutils liczy znaki (GNU `cut -c` liczy bajty) |
| `echo 'Zażółć' \| wc -c -m` | `11` bajtów, `7` znaków | `-c` = bajty, `-m` = znaki (z `\n`) |
| `echo 'Zażółć' \| rev` | `ćłóżaZ` | poprawnie |

Wniosek: `tr` tylko do znaków ASCII (`tr -d '\r'`, `tr ',' '\t'`, `tr -s ' '`). Limit „N znaków"
mierz `wc -m`, limit rozmiaru pliku — `wc -c`.

### 3.3 Locale a sortowanie i porównywanie
Sprawdzone 01.10.2026 na liście `Żory Zabrze Łódź Lublin ząbki Ania ala Ćmielów Czersk zebra`:

| Wywołanie | Kolejność |
|---|---|
| `sort` (pl_PL) | ala Ania Czersk Ćmielów Lublin Łódź Zabrze ząbki zebra Żory — słownikowo |
| `LC_ALL=C sort` | Ania Czersk Lublin Zabrze ala zebra ząbki Ćmielów Łódź Żory — bajtowo |
| `sort -f` (uutils) | ala Ania Czersk Lublin Zabrze zebra ząbki Ćmielów Łódź Żory — **ignoruje locale** |
| `gnusort -f` | jak `sort` w pl_PL — poprawnie |

Decyzja: wynik dla człowieka (lista nazwisk, miast) → `sort` w `pl_PL` (bez `-f`; gdy potrzebne
`-f`, użyj `gnusort -f`). Przetwarzanie maszynowe (`join`, `comm`, `uniq`, deduplikacja,
porównanie dwóch list) → **`LC_ALL=C` dla wszystkich kroków** potoku — szybciej i powtarzalnie.

Szybkość (2 mln wierszy, 35,5 MB, `/usr/bin/time`): `sort` pl_PL 2,09 s / 160 MB RAM;
`gnusort` pl_PL 1,31 s / 284 MB; `LC_ALL=C sort` **0,35 s** / 90 MB; `LC_ALL=C gnusort` 0,43 s.

Liczby z jednostkami: `sort -h` w pl_PL oczekuje przecinka — `printf '1.5M\n900K\n2G\n' | sort -h`
→ `1.5M 900K 2G` (**źle**); z `LC_ALL=C` → `900K 1.5M 2G`. `printf '1,5M…'` w pl_PL sortuje się
dobrze. Zawsze ustawiaj locale zgodne z formatem danych.

### 3.4 `printf` i liczby dziesiętne
Wbudowany `printf` basha w pl_PL: `printf '%.2f\n' 3.14159` → `printf: 3.14159: nieprawidłowa
liczba` i wynik `3,00`. Działa: `/usr/bin/printf '%.2f\n' 3.14159` → `3.14` albo
`LC_NUMERIC=C printf …` → `3.14`. W skryptach generujących CSV/JSON zawsze `LC_ALL=C`.

### 3.5 Pliki muszą być posortowane — i to tym samym locale
`join` i `comm` wymagają wejścia posortowanego po kluczu. Na nieposortowanym pliku `join` wypisuje
**część wyniku** (`d 4 D`), komunikat `is not sorted: b B` i kod 1 (uutils i GNU tak samo,
sprawdzone). W potoku bez `pipefail` zostaje niepełny wynik bez błędu. Wzorzec:
`LC_ALL=C join <(LC_ALL=C sort -k1,1 a) <(LC_ALL=C sort -k1,1 b)`; dodaj `--check-order`.
`uniq` usuwa tylko powtórzenia **sąsiednie**: `x x y x | uniq` → `x y x`; `sort -u` → `x y`.

### 3.6 Nazwy plików i `xargs`
`find … | xargs wc -l` dla pliku `raport roczny.txt` → `No such file or directory` dla `pl/raport` i
`roczny.txt` (sprawdzone). Zawsze `find … -print0 | xargs -0 …`. Bez wejścia `xargs` i tak uruchamia
polecenie raz (sprawdzone) — dodaj `-r`. Równolegle: 8 zadań po 0,5 s → 4,05 s sekwencyjnie,
1,03 s z `-P 4`.

### 3.7 CSV to nie tekst rozdzielany przecinkami
`"Kowalski, Jan",Kraków,1200.50` → `cut -d, -f2` daje ` Jan"` (sprawdzone). Dla CSV z
cudzysłowami: `duckdb -csv -c "select miasto, kwota from read_csv('k.csv')"` (poprawnie: Kraków,
1200.5), `mlr --icsv --opprint cut -f miasto k.csv`, `qsv select miasto k.csv`. `cut`/`sort -t` —
tylko dla TSV i prostych formatów bez cytowania.

## 4. Ściągawka narzędzi (opcje istotne w praktyce)

| Narzędzie | Najważniejsze użycia |
|---|---|
| `head`/`tail` | `-n N`, `-c N` (bajty), `tail -n +2` (bez nagłówka), `tail -F log` (śledzi także po rotacji) |
| `cat`/`nl`/`tac` | `cat -A` (pokazuje `^M`, tabulatory `^I`), `nl -ba`, `tac` (odwrotna kolejność linii) |
| `cut` | `-f2,4 -d$'\t'`, `--complement`, `-s` (pomiń wiersze bez separatora) |
| `sort` | `-k2,2n` (tylko pole 2, numerycznie; samo `-k2` = od pola 2 do końca wiersza), `-t$'\t'`, `-s` (stabilne), `-u`, `-h`, `-g` (notacja naukowa), `-r`, `-S 50%`, `--parallel=8` |
| `uniq` | `-c` (zliczanie), `-d` (tylko powtórzone), `-u` (tylko unikalne), `-f N` (pomiń N pól) |
| `join` | `-t$'\t'`, `-1 2 -2 1` (pola klucza), `-a 1` (left join), `-v 1` (tylko bez pary), `-o 1.1,2.2`, `--check-order` |
| `comm` | `-12` (część wspólna), `-23` (tylko w pierwszym), `-13` (tylko w drugim) |
| `diff` | `-u` (format do przeglądu), `-q` (tylko czy różne), `-r` (katalogi), `--strip-trailing-cr` |
| `split`/`csplit` | `split -l 100000`, `split -n l/4` (4 części bez łamania linii), `-d --additional-suffix=.tsv`; `csplit plik '/^---/' '{*}'` |
| `tr` | `-d '\r'`, `-s ' '`, `'\n' ','` — tylko ASCII (3.2) |
| `xargs` | `-0`, `-r`, `-n N`, `-P N`, `-I{}` |
| `tee` | `-a` (dopisywanie), kilka plików naraz |
| `numfmt` | `--to=iec` (`1048576` → `1,0M`), `--from=iec` (`1K` → `1024`, `2M` → `2097152`) |
| `printf` | `/usr/bin/printf '%-10s %8.2f\n'` (3.4) |
| `seq`/`shuf` | `seq -w 1 100` (zera wiodące), `shuf -n 100 --random-source=<(yes)` (powtarzalna próbka) |
| `base64` | `-w0` (jedna linia, do JSON), `-d` |
| `wc` | `-l`, `-m` (znaki), `-c` (bajty) |

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026 w `$TMPDIR`)

**Przepis 1 — „top N" z logu dostępu (wzorzec raportu).**
```bash
set -o pipefail
LC_ALL=C cut -d' ' -f1 access.log | LC_ALL=C sort | uniq -c | LC_ALL=C sort -k1,1nr | head -10
```
Kroki: wycięcie pola → sortowanie (wymagane przez `uniq`) → zliczenie → sortowanie malejąco po
liczbie → 10 pierwszych. Kontrola: suma kolumny liczników = `wc -l access.log`.

**Przepis 2 — różnica dwóch list (co doszło, co zniknęło).**
```bash
LC_ALL=C sort -u stare.txt > s; LC_ALL=C sort -u nowe.txt > n
LC_ALL=C comm -13 s n > doszlo.txt; LC_ALL=C comm -23 s n > zniknelo.txt
wc -l s n doszlo.txt zniknelo.txt
```
Kontrola: `|n| = |s| − |zniknęło| + |doszło|`.

**Przepis 3 — złączenie dwóch plików TSV po kluczu (left join).**
```bash
T=$'\t'
LC_ALL=C sort -t"$T" -k1,1 klienci.tsv > k.s
LC_ALL=C sort -t"$T" -k1,1 zamowienia.tsv > z.s
LC_ALL=C join -t"$T" --check-order -a 1 -e BRAK -o auto k.s z.s > wynik.tsv
```
`-a 1` zostawia klientów bez zamówień, `-e BRAK -o auto` wypełnia puste pola. Kontrola: liczba
wierszy wyniku ≥ liczba klientów.

**Przepis 4 — import pliku z Windows.**
```bash
cat -A plik.txt | head -3          # linia1^M$ — końce CRLF
tr -d '\r' < plik.txt > plik.unix
file plik.txt                      # zdradza też kodowanie (np. ISO-8859)
iconv -f cp1250 -t utf-8 plik.unix > plik.utf8   # polskie znaki z Windows-1250
```

**Przepis 5 — bezpieczne przetwarzanie wielu plików równolegle.**
```bash
find dane -name '*.tsv' -print0 | xargs -0 -r -P 4 -n 1 ./przetworz.sh
```
`-n 1` — jeden plik na wywołanie; `-P` nie większe niż przydział procesora zadania.

**Przepis 6 — podział dużego pliku na równe części bez łamania wierszy i scalenie.**
```bash
split -n l/4 -d --additional-suffix=.txt duzy.txt cz_
wc -l cz_*.txt        # sumy = wc -l duzy.txt
cat cz_*.txt | cmp - duzy.txt && echo identyczne
```
Sprawdzone: 10 wierszy → `l/3` daje 4/3/3. Plik z nagłówkiem: `tail -n +2` przed podziałem,
nagłówek doklej do każdej części.

**Przepis 7 — sortowanie dla człowieka po polsku i dla maszyny.**
```bash
sort nazwiska.txt > dla_czlowieka.txt             # pl_PL: Ć po C, Ł po L, Ż na końcu
LC_ALL=C sort -u nazwiska.txt > do_porownan.txt   # bajtowo, szybko, powtarzalnie
```

**Przepis 8 — przycięcie wyjścia do limitu znaków (np. odpowiedź narzędzia).**
```bash
polecenie | head -c 6000          # bajty — bezpieczne dla limitu rozmiaru
polecenie | head -n 200           # wiersze — gdy liczy się kompletność rekordów
```
`head -c` może przeciąć wielobajtowy znak na końcu — dla tekstu z polskimi znakami tnij wierszami.

**Przepis 9 — porównanie wyniku z oczekiwanym (test regresji).**
```bash
diff -u oczekiwany.txt <(./generuj.sh) && echo ZGODNE
diff -q --strip-trailing-cr a.txt b.txt    # tylko „czy różne”, ignoruje CRLF
```

**Przepis 10 — wyrównany raport liczbowy.**
```bash
LC_ALL=C /usr/bin/printf '%-12s %10.2f PLN\n' "Faktura 1" 1500 "Faktura 22" 99.5
numfmt --to=iec --suffix=B 1048576 123456789      # 1,0MB  118MB
```

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polskie litery zamienione na śmieci | `tr` na znakach nie-ASCII | `sed`, `iconv`, Python (3.2) |
| `join: … is not sorted`, niepełny wynik | brak sortowania albo inne locale | `LC_ALL=C sort -k` + `LC_ALL=C join --check-order` |
| `uniq -c` zwraca te same wartości wiele razy | nieposortowane wejście | `sort` przed `uniq` |
| `sort -n` po drugiej kolumnie „nie działa” | `-k2` zamiast `-k2,2n`, brak `-t` | `-t$'\t' -k2,2n` |
| `sort -h` układa `1.5M` przed `900K` | kropka dziesiętna w pl_PL | `LC_ALL=C sort -h` |
| `printf: nieprawidłowa liczba`, `3,00` | locale pl w builtinie basha | `/usr/bin/printf` lub `LC_NUMERIC=C` |
| skrypt „przechodzi”, choć krok w środku padł | brak `pipefail` | `set -o pipefail` |
| kod 141 | SIGPIPE przy `| head` z `pipefail` | zaakceptuj jawnie (3.1) |
| `No such file or directory` dla połówek nazwy | spacje w nazwach przy `xargs` | `-print0 \| xargs -0` |
| `cut` rozcina pole `"Kowalski, Jan"` | CSV z cudzysłowami | `duckdb`, `mlr`, `qsv` |
| `^M` na końcach linii, porównania nie pasują | pliki CRLF | `tr -d '\r'`, `diff --strip-trailing-cr` |

## 7. Łączenie z innymi programami i weryfikacja wyniku

- `awk` (obliczenia na kolumnach), `rg` (wyszukiwanie), `sd`/`sed` (zamiana), `jq`/`yq`,
  `mlr`/`qsv`/`duckdb` (CSV, agregacje, SQL na plikach), `iconv` (kodowanie znaków).
- **Weryfikacja każdego potoku:** liczba rekordów na wejściu i wyjściu (`wc -l`), suma kontrolna
  przy dzieleniu/scalaniu (`cmp`, `sha256sum`), `diff -u` z wynikiem oczekiwanym, `set -o pipefail`
  i sprawdzenie kodu wyjścia, próbka wyrywkowa `shuf -n 20` do ręcznego przeglądu.

## 8. Licencja

uutils coreutils — MIT. GNU coreutils (`gnu*`), findutils (`xargs`), diffutils (`diff`) — GPL-3.0+.
Licencja narzędzi nie dotyczy przetwarzanych danych.
