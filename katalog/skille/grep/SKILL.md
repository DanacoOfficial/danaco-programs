---
name: grep
description: Szukanie tekstu wzorcem (BRE/ERE/PCRE) w plikach i strumieniach — dopasowania, kontekst, rekurencja po katalogach, liczenie wystąpień. Użyj tego skilla ZAWSZE, gdy trzeba znaleźć linie pasujące do wzorca w pliku/katalogu, policzyć wystąpienia, wyciągnąć same dopasowania (-o), przefiltrować listę plików po treści, albo złożyć `grep` w potoku z `sed`/`awk`/`find`. Nie służy do samej podmiany tekstu (to `sed`) ani do przetwarzania kolumn/sum (to `awk`); do wielokrotnego przeszukiwania dużego, niezmiennego repozytorium kodu lepszy bywa zaindeksowany `zoekt` albo szybszy `rg`/`sd` (skill `narzedzia`) — ten skill tłumaczy, kiedy `grep` wystarcza, a kiedy sięgnąć po nie.
---

# grep — szukanie tekstu wzorcem

## 1. Do czego służy i kiedy sięgać

`grep` filtruje linie tekstu wzorcem — zwraca te, które pasują (albo, z `-v`, te które NIE
pasują). Podstawowe narzędzie „znajdź gdzie w tych plikach jest X”, zarówno na pojedynczym
pliku, jak i rekurencyjnie po katalogu, i w potoku z dowolnym innym programem.

**Mocne strony:**
- Wszędzie jest, zero zależności, bardzo szybki na typowych rozmiarach plików (test niżej:
  14 MB / 300 tys. linii → 3–11 ms).
- Trzy warianty składni wzorca w jednym programie: podstawowa (BRE, domyślnie), rozszerzona
  (`-E`, bez konieczności `\(...\)`), Perl-owa (`-P`, ze spojrzeniem w przód/wstecz `(?=...)`,
  klasami `\d`/`\w`).
- Kontekst (`-A`/`-B`/`-C`), rekurencja z filtrem po rozszerzeniu (`--include`/`--exclude`),
  liczenie (`-c`), same nazwy plików (`-l`/`-L`), tryb NUL-owy (`-z`) do współpracy z
  `find -print0`.
- Kody wyjścia (0/1/2) czynią go naturalnym warunkiem w skrypcie (`if grep -q wzorzec plik`),
  bez potrzeby parsowania wyjścia.

**Kiedy NIE używać / czym zastąpić:**
- Podmiana tekstu — `sed` (osobny skill) albo `sd` (`/danaco-nexus/danaco-programs/kod/narzedzia/sd`,
  prostsza składnia, opisane w skillu `narzedzia`); `grep` tylko czyta, nigdy nie zapisuje.
- Przetwarzanie kolumnowe, sumy, obliczenia na dopasowanych danych — `awk` (osobny skill);
  `grep -A/-B` daje kontekst wierszowy, nie pola.
- Wielokrotne zapytania w **dużym, względnie statycznym** repozytorium kodu (setki tysięcy
  plików, wiele zapytań pod rząd) — zaindeksowany `zoekt` (skill w innej partii) odpowiada
  rzędy wielkości szybciej niż przeszukiwanie plików za każdym razem od nowa.
- Samo „ile razy szybciej” na dużych zbiorach — `rg` (ripgrep, `/danaco-nexus/danaco-programs/kod/narzedzia/rg`,
  skill `narzedzia`) w teście na 14 MB dał **3 ms** wobec **11 ms** dla `grep` (ten sam wzorzec) —
  różnica realna przy plikach dziesiątki-setki MB, nieistotna na małych plikach zadania.
- Szukanie po **historii** commitów, nie po stanie bieżącym — to `git log -S`/`-G` (skill
  `git`), nie `grep` po plikach na dysku.
- Szukanie plików PO NAZWIE — to `find`/`fd` (osobne skille), nie `grep -l` po całej treści.

## 2. Uruchamianie na serwerze Nexusa

### 2.1. Wersja

```
$ /usr/bin/grep --version | head -1
grep (GNU grep) 3.12
```

Program systemowy w PATH. **Uwaga dla testów na tym serwerze przez powłokę narzędzia autorskiego
(nie dotyczy uruchomień produkcyjnych agenta Nexusa przez `run_program`):** ta konkretna sesja CLI
użyta do przygotowania skilla ma własną funkcję powłoki `grep`, która w interaktywnym Bashu
podmienia wywołanie na `ugrep` z dodatkowymi filtrami (`--exclude-dir=.git` itd.) — to mechanizm
samego narzędzia autorskiego do przeszukiwania kodu, nie coś, co dotyczy agenta Nexusa ani
`run_program` (tam `grep` to zawsze zwykły `/usr/bin/grep`, wywoływany bez powłoki logowania).
Testy w tym skillu użyto jawnie `/usr/bin/grep`, żeby wyniki odpowiadały temu, co naprawdę
zobaczy `run_program`.

### 2.2. `run_program`

`polecenie: "grep"` z argumentami działa jak każdy program — dane wejściowe to pliki w katalogu
roboczym (z pola `pliki`) albo plik z `pliki_tekstowe`. Program czyta, nigdy nie modyfikuje —
bezpieczny do łączenia w skryptach bez ryzyka nadpisania danych użytkownika. Rekurencja `-r`
działa też na `projekt/` (montowanym tylko do odczytu przez pole `projekt`) — to naturalne
narzędzie do audytu kodu bez ryzyka przypadkowej zmiany.

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Do czego |
|---|---|
| `-E` | składnia rozszerzona (ERE): `+`, `?`, `\|`, `(...)` bez ucieczki `\` — pisz nowe wzorce w `-E`, czytelniej niż BRE |
| `-P` | składnia Perl (PCRE2): `\d`, `\w`, `\s`, `(?=...)`/`(?!...)` (lookahead) — jedyny tryb z prawdziwym lookahead/lookbehind w grepie |
| `-F` | wzorzec to LITERALNY tekst, nie regex — bezpieczne dla stringów z `.`, `(`, `[` które inaczej są metaznakami (przepis 5) |
| `-i` | bez rozróżniania wielkości liter |
| `-v` | odwrócenie: linie, które NIE pasują |
| `-w` | dopasowanie całego słowa (granice `\b`) — bez tego wzorzec `kod` łapie też `kodowanie`, `kodowac` |
| `-x` | dopasowanie całej LINII, nie fragmentu |
| `-o` | wypisz tylko dopasowany fragment, nie całą linię — do liczenia wystąpień (`-o \| wc -l`) albo wyciągania wartości |
| `-c` | liczba PASUJĄCYCH LINII (nie liczba dopasowań — przepis 13, częsta pułapka) |
| `-l` / `-L` | tylko nazwy plików z dopasowaniem / BEZ dopasowania |
| `-n` | numer linii przy dopasowaniu — prawie zawsze warto dodać |
| `-A N` / `-B N` / `-C N` | N linii kontekstu po/przed/dookoła dopasowania |
| `-r` / `-R` | rekurencyjnie po katalogu (`-R` dodatkowo wchodzi w dowiązania symboliczne, `-r` — nie) |
| `--include='*.py'` / `--exclude='*.md'` | filtr rozszerzeń przy `-r`, bez osobnego `find` |
| `-f plik` | wiele wzorców naraz, jeden na linię pliku (przepis 7) |
| `-z` | rekordy oddzielone NUL zamiast nową linią — współpraca z `find -print0`/`xargs -0` |
| `-m N` | zatrzymaj się po N dopasowaniach na plik — szybciej, gdy interesuje tylko „czy w ogóle jest” |
| `-q` | brak wyjścia, tylko kod (0/1) — do `if grep -q … ; then` |
| `--color=always/never/auto` | podświetlenie dopasowania — `never` przy przekierowaniu do pliku/dalszego przetwarzania, inaczej kody ANSI zaśmiecą wynik |

## 4. Przepisy (przetestowane na tym serwerze, GNU grep 3.12)

### Przepis 1 — liczenie wystąpień frazy w projekcie

```bash
grep -rc "TODO" -- projekt | awk -F: '{s+=$2} END{print s}'
```
Wynik testu: 500-linijkowy plik z TODO co 7 linii + 2 pliki jednolinijkowe → **502** łącznie.
`--` przed ścieżką chroni przed interpretacją nazwy zaczynającej się od `-` jako opcji.

### Przepis 2 — `-w` (całe słowo) kontra dopasowanie podciągu

```bash
grep -o -w "kod" slowa.txt      # tylko "kod" jako osobne słowo
grep -o "kod" slowa.txt          # "kod" wewnątrz "kodowanie", "kodowac" też
```
Wynik: bez `-w` na wejściu `kod kodowanie kodowac` dopasowania **trzy** (raz w każdym słowie),
z `-w` — **jedno**. Zawsze `-w`, gdy szukasz identyfikatora/słowa, nie fragmentu nazwy.

### Przepis 3 — kontekst `-A`/`-B` do szybkiego podglądu bez otwierania pliku

```bash
grep -n -B1 -A1 "wartosc=30 " plik.txt
```
Wynik: linia dopasowania plus po jednej linii przed i po, z numerami — czytelny fragment bez
kopiowania całego pliku do odpowiedzi.

### Przepis 4 — `-P` (PCRE) do wzorców, których BRE/ERE nie wyrażą wprost

```bash
grep -P '^(?=.*[a-zA-Z])(?=.*\d).{6,}$' hasla.txt
```
Test: z 4 kandydatów (`abc123`, `abcdef`, `123456`, `A1b2C3`) reguła „min. 6 znaków, litera I
cyfra” poprawnie wybrała **dwa** (`abc123`, `A1b2C3`), odrzuciła `abcdef` (brak cyfry) i
`123456` (brak litery) — lookahead (`(?=...)`) sprawdza dwa niezależne warunki na tym samym
ciągu, czego BRE/ERE (bez `-P`) nie potrafią bez rozbijania na osobne przebiegi.

### Przepis 5 — `-F` (dosłowny tekst) tam, gdzie wzorzec ma znaki specjalne regex

```bash
grep -F -c "3.14" plik.txt
```
Test: bez `-F` wzorzec `3.14` (kropka = „dowolny znak” w regex) dopasował też linię z `3a14`
(fałszywe trafienie) — licznik **2** zamiast **1**. Z `-F` — dokładnie **1**, tylko prawdziwe
`3.14`. Używaj `-F` zawsze, gdy szukany tekst może zawierać `.`, `(`, `)`, `[`, `]`, `*`, `+`,
`?`, `$`, `^` jako **dosłowne** znaki (ceny, wersje, adresy IP, nazwy plików).

### Przepis 6 — rekurencja z filtrem rozszerzenia, bez osobnego `find`

```bash
grep -rl --include='*.py' "TODO" projekt
grep -rl --exclude='*.md' "TODO" projekt
```
Wynik: `--include` zawęził trafienia do plików `.py` (jeden plik), `--exclude` odrzucił `.md`
(dwa pozostałe pliki z trafieniem). Szybsze do napisania niż `find … -name '*.py' -exec grep …`,
choć dla bardziej złożonych filtrów (czas modyfikacji, rozmiar, głębokość) `find | xargs grep`
(skill `find`) daje więcej kontroli.

### Przepis 7 — wiele wzorców naraz z pliku (`-f`)

```bash
grep -rniE -f wzorce.txt -- katalog
```
Wynik: plik `wzorce.txt` z trzema wzorcami (`TOKEN=`, `sekret`, `haslo`), jeden na linię,
znalazł w jednym przebiegu linię pasującą do pierwszego z nich. Szybszy i czytelniejszy niż
`grep -e wzorzec1 -e wzorzec2 -e wzorzec3` przy więcej niż kilku wzorcach, i łatwy do
wygenerowania programowo (np. lista nazw plików/tokenów do sprawdzenia).

### Przepis 8 — `-l`/`-L`: tylko nazwy plików, z/bez dopasowania

```bash
grep -rl "TODO" projekt     # pliki, w których TODO WYSTĘPUJE
grep -rL "TODO" projekt     # pliki, w których TODO NIE występuje
```
`-L` przydaje się do audytu odwrotnego: „które pliki NIE mają nagłówka licencji / NIE mają
testu” — bez potrzeby negowania wyniku ręcznie.

### Przepis 9 — kody wyjścia jako warunek w skrypcie

```bash
grep -q "TODO" plik.py; echo $?     # 0 = znaleziono
grep -q "BRAK" plik.py; echo $?     # 1 = brak dopasowania (NIE błąd)
grep -q "x" nieistniejacy.txt 2>/dev/null; echo $?   # 2 = błąd (plik nie istnieje)
```
Test potwierdził dokładnie te trzy kody. Pod `set -e` (skill `bash`) kod 1 **zabija** skrypt,
jeśli `grep` nie jest w `if`/`||` — patrz przepis 3 skilla `bash` o tej samej pułapce.

### Przepis 10 — `-z` do pracy z rekordami NUL (`find -print0`)

```bash
find . -print0 | xargs -0 -I{} grep -l "wzorzec" {} 2>/dev/null
# albo bezposrednio dane binarne z separatorem NUL:
grep -z -o "b[^\x00]*" plik.bin | tr '\0' '\n'
```
`-z` traktuje `\0` jako separator rekordów zamiast `\n` — jedyny bezpieczny sposób przetworzenia
strumienia z nazwami plików zawierającymi nowe linie (patrz przepis 4 skilla `bash`), gdy
`grep` ma pracować bezpośrednio na takim strumieniu zamiast być wołany per plik przez `xargs`.

### Przepis 11 — `-m` do szybkiego „czy jest, bez liczenia wszystkiego”

```bash
grep -m 1 -q "wzorzec" bardzo-duzy-plik.txt
```
Zatrzymuje przeszukiwanie pliku po pierwszym dopasowaniu zamiast czytać go do końca — istotne
przy bardzo dużych plikach, gdy interesuje tylko obecność, nie liczba/lista wystąpień.

### Przepis 12 — wydajność: `grep` kontra `rg` na 14 MB / 300 000 linii

```bash
time grep -c "TODO7" duzy.txt     # 0,011 s (rzeczywisty pomiar na tym serwerze)
time rg -c "TODO7" duzy.txt       # 0,003 s
```
Na małych plikach zadania (typowy przypadek agenta) różnica jest nieodczuwalna — `grep` jest
wszędzie i wystarcza. Dla dużych zbiorów albo wielu wywołań pod rząd `rg`
(`rg`, `/danaco-nexus/danaco-programs/kod/narzedzia/rg`) jest wyraźnie szybszy z tego samego powodu, dla którego jest
używany jako domyślne narzędzie przeszukiwania kodu w wielu edytorach: równoległe przeszukiwanie
i lepsza obsługa `.gitignore` bez dodatkowych flag.

### Przepis 13 — pułapka: `-c` liczy LINIE z dopasowaniem, nie liczbę dopasowań

```bash
echo "aaa bbb aaa ccc aaa" > wiele.txt
grep -c "aaa" wiele.txt        # 1  (jedna LINIA, mimo trzech wystąpień)
grep -o "aaa" wiele.txt | wc -l  # 3  (prawdziwa liczba wystąpień)
```
Częsty błąd przy raportowaniu „ile razy X występuje w pliku” — `-c` odpowiada na pytanie „w ilu
LINIACH”, nie „ile razy”. Do prawdziwego zliczenia wystąpień zawsze `-o | wc -l`.

### Przepis 14 — kontrola nad `--color` w potoku

```bash
grep --color=never -rn "wzorzec" katalog > wynik.txt
```
`--color=auto` (domyślne) wyłącza się samo, gdy wyjście nie jest terminalem — ale bywa
zaskoczeniem w potoku, gdy coś po drodze (np. `less`, `cat -A`) udaje terminal. Jawne
`--color=never` przy zapisie do pliku/dalszym przetwarzaniu jest bezpieczniejsze niż poleganie
na autodetekcji.

### Przepis 15 — ten sam `grep -r`, trzy różne wyniki: funkcja Claude Code, `/usr/bin/grep`, `rg` (sprawdzone 01.10.2026)

Katalog: repozytorium git z `.gitignore` = `build/`, plikami `src/a.txt`, `build/b.txt` (oba z tekstem
`SZUKANE`) i binarnym `src/plik.bin` (tekst + bajt NUL).
```bash
grep -r SZUKANE .            # w sesji Claude Code (funkcja powłoki → ugrep 7.8.4 z --ignore-files -I):
# src/a.txt:SZUKANE                                        ← build/ pominięte (.gitignore), binarny pominięty
/usr/bin/grep -r SZUKANE .   # GNU grep 3.12 (skrypty, run_program, Nexus):
# /usr/bin/grep: ./src/plik.bin: plik binarny pasuje do wzorca
# ./build/b.txt:SZUKANE
# ./src/a.txt:SZUKANE
rg SZUKANE                   # ripgrep: src/a.txt:SZUKANE   (też respektuje .gitignore i pomija binarne)
```
W sesjach Claude Code `type grep` → `grep jest funkcją` (podmiana na wbudowany `ugrep` z
`--ignore-files --hidden -I --exclude-dir=.git …`); `bash -c 'type grep'` → `/usr/bin/grep`. **Skrypt
przetestowany ręcznie w sesji może dać inny wynik w zadaniu**: pliki ignorowane przez git i binarne
znikają z wyników tylko w sesji. W skryptach i przy porównaniach pisz jawnie `/usr/bin/grep` (albo
`command grep`), a gdy pomijanie `.gitignore` jest pożądane – użyj `rg` świadomie.

### Przepis 16 — polskie litery, PCRE z lookaround, wydajność na 3 mln linii

```bash
printf 'ZAŻÓŁĆ gęślą\nżółw\nŻÓŁW\n' > pl.txt
/usr/bin/grep -ci 'żółw' pl.txt                                 # 2 – -i działa dla ż/Ż, ó/Ó, ł/Ł (UTF-8)
LC_ALL=C /usr/bin/grep -ci 'żółw' pl.txt                        # 1 – w lokalizacji C „ŻÓŁW” nie pasuje
printf 'FV/12/2026\nFV/7/2025\n' | /usr/bin/grep -oP '(?<=FV/)\d+(?=/2026)'   # 12 – sam numer, bez prefiksu i roku
seq 1 3000000 | sed 's/$/ linia testowa z treścią/' > duzy.txt   # 3 mln linii, ok. 100 MB
time /usr/bin/grep -c 'linia testowa z treścią' duzy.txt         # 0,048 s (GNU grep 3.12)
time /usr/bin/grep -cF 'linia testowa z treścią' duzy.txt        # 0,048 s
time /usr/bin/grep -ci 'LINIA TESTOWA Z TREŚCIĄ' duzy.txt        # 0,150 s – -i ok. 3× wolniej
time grep -c 'linia testowa z treścią' duzy.txt                  # 0,039 s – funkcja sesji (ugrep)
time rg -c 'linia testowa z treścią' duzy.txt                    # 0,075 s (jeden plik – rg bez przewagi)
```
Lookbehind/lookahead (`(?<=…)`, `(?=…)`) i `\d` wymagają `-P`; z `-o` wyciągasz samą wartość bez `sed`.
Na pojedynczym dużym pliku grep jest tak szybki jak ripgrep (albo szybszy); `rg` wygrywa na wielu plikach
(równoległość, pomijanie `.gitignore`). `-F` przyspiesza przy wzorcach ze znakami specjalnymi i wielu
wzorcach z pliku (`-F -f lista.txt`).

### Przepis 17 — pliki skompresowane, `git grep`, strumienie na żywo

```bash
gzip -k duzy.txt && zgrep -c '2999999 linia' duzy.txt.gz     # 1 (0,035 s) – bez rozpakowywania na dysk
git grep -n SZUKANE                                           # src/a.txt:1:SZUKANE / Binary file src/plik.bin matches
tail -f app.log | /usr/bin/grep --line-buffered BŁĄD | while read l; do echo "odebrano: $l"; done
```
`zgrep`/`zcat | grep` – dzienniki rotowane (`*.gz`); `xzgrep`, `bzgrep` dla innych formatów. `git grep`
przeszukuje tylko pliki śledzone w repozytorium (bez `build/` z `.gitignore`), także dowolną historię:
`git grep -n wzorzec v1.2.0 -- '*.py'`. `--line-buffered` jest potrzebne, gdy wynik grepa idzie dalej
w potoku na bieżąco (bez niego wiersze przychodzą paczkami po zapełnieniu bufora 4 kB).

## 5. Jakość, wydajność, limity i typowe błędy

- **BRE (domyślne) wymaga ucieczki `\(`, `\)`, `\+`, `\?`, `\|`** — najczęstsza przyczyna „mój
  wzorzec nie działa”: pisanie wzorca w stylu ERE (`(a|b)+`) bez `-E`. Odruch: pisz nowe wzorce
  zawsze z `-E`, chyba że kopiujesz istniejący wzorzec BRE.
- **`.` w BRE/ERE to dowolny znak**, nie dosłowna kropka — przy szukaniu liczb/wersji/adresów
  IP użyj `-F` (dosłowny tekst) albo escapuj `\.` (przepis 5).
- **`-r` a `-R`:** `-R` wchodzi w dowiązania symboliczne, `-r` nie — przy katalogu z
  dowiązaniami do dużych zasobów (`/danaco-nexus/danaco-programs/modele` itp.) `-R` może próbować
  przeszukać znacznie więcej niż zamierzone; domyślnie używaj `-r`.
- **Pliki binarne:** `grep` domyślnie wypisuje `Binary file X matches` zamiast treści przy
  trafieniu w pliku binarnym — `--binary-files=text` wymusza traktowanie jak tekst (przydatne
  przy `strings plik | grep` zamiast bezpośrednio na binarce), `-I` (rekurencyjnie) pomija
  binaria całkiem.
- **`set -e -o pipefail` + `grep` bez dopasowań = zabity skrypt** — patrz skill `bash`, przepis 3:
  zawsze `grep … || true` albo `if grep -q …`, gdy brak dopasowania jest dopuszczalnym wynikiem.
- **Wydajność na dużych zbiorach:** `grep -r` pojedynczym procesem na tysiącach plików jest
  wolniejszy niż `rg`/`zoekt` (równoległe przeszukiwanie, indeks) — dla jednorazowego zadania na
  małym katalogu różnica nieistotna, dla powtarzalnych zapytań na dużym repo — istotna.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`find`/`fd` → `xargs`/`-print0` → `grep`:** filtr po nazwie/czasie, potem po treści —
  klasyczny łańcuch, gdy `grep -r --include` nie wystarcza (np. filtr po dacie modyfikacji).
- **`grep -o` → `awk`/`sort`/`uniq -c`:** wyciągnięcie wartości i policzenie/zestawienie —
  `grep` wyławia, `awk`/`sort`/`uniq` agregują.
- **`grep -l` → dowolny program przetwarzający:** lista plików spełniających warunek jako
  wejście dla kolejnego kroku (konwersja, kontrola jakości) zamiast przetwarzania wszystkiego.
- **Weryfikacja wyniku:** sprawdzaj kod wyjścia (0/1/2, przepis 9), a przy `-c`/`-o | wc -l`
  porównuj się z oczekiwaniem rzędu wielkości (pusty wynik przy pewności, że coś powinno się
  znaleźć, to sygnał złej składni wzorca — BRE vs ERE, brak `-i`, literówka) zamiast zakładać
  brak trafień jako fakt.
- **`gitleaks`/`semgrep`:** gdy pytanie brzmi „czy jest tu sekret/podatność”, to gotowe narzędzia
  ze skończonym zestawem reguł (skille w innej partii) są dokładniejsze niż ręczny `grep -riE
  "secret|password|token"` — ten ostatni jest dobrym DODATKOWYM sprawdzeniem (patrz przepis 2
  skilla `gitleaks`), nie zamiennikiem.

## Checklista

- [ ] W skryptach `/usr/bin/grep` (albo `command grep`) – nie funkcja sesji; wynik porównany z oczekiwanym
      na małym przykładzie.
- [ ] Wzorzec dopasowany do potrzeby: `-F` dla tekstu dosłownego, `-w` dla całych słów, `-E`/`-P` dla
      złożonych; `-o` + `-P` z lookaround do wyciągania wartości.
- [ ] Rekurencja z filtrami (`--include`, `--exclude-dir=.git,node_modules`) albo `rg`, gdy `.gitignore`
      ma być respektowany.
- [ ] Polski tekst w lokalizacji UTF-8 (bez `LC_ALL=C` przy `-i` i klasach znaków).
- [ ] Kody wyjścia w warunkach: 0 – znaleziono, 1 – nie znaleziono, 2 – błąd (np. brak pliku); `-q` gdy
      wynik nie jest potrzebny.
- [ ] Liczenie: `-c` liczy linie, liczbę dopasowań daje `-o … | wc -l` (przepis 13).
- [ ] Dzienniki: `zgrep` dla archiwów `.gz`, `--line-buffered` w potokach na żywo, `-a` gdy plik
      tekstowy ma pojedyncze bajty binarne (inaczej tylko „plik binarny pasuje do wzorca”;
      sprawdzone: z `-a` linia `SZUKANE\0bin` wypisana w całości).
- [ ] Wynik dla człowieka z kontekstem (`-n -C 2`), dla skryptu – `-o`, `-l`, `-c` albo `-q` z kodem wyjścia.

## Ścieżka nauki

1. Przepisy 1–3, 8–9, 11 – szukanie, całe słowa, kontekst, nazwy plików, kody wyjścia.
2. Przepisy 4–7, 10 – PCRE, dosłowny tekst, rekurencja z filtrami, wiele wzorców, rekordy NUL.
3. Przepisy 12–14, 16 – wydajność, liczenie, kolory, polskie litery.
4. Przepisy 15, 17 – różnice między funkcją sesji, GNU grep i ripgrep; archiwa, `git grep`, strumienie.

Zasada: przed wnioskiem „nie ma” (i przed raportem „znaleziono N”) upewnij się, że szukałeś we właściwych
plikach właściwym narzędziem – ignorowane katalogi,
pliki binarne i lokalizacja potrafią ukryć trafienia.

## 7. Licencja

GNU grep: **GNU GPLv3+**. Wolne oprogramowanie, bez ograniczeń użycia komercyjnego/wewnętrznego.
Brak modeli, brak komponentów o licencji niekomercyjnej.
