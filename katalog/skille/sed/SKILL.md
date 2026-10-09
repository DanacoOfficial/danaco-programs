---
name: sed
description: Podmiana i przekształcanie tekstu strumieniowo — s///, adresowanie linii numerem/wzorcem/zakresem, praca w miejscu (-i), usuwanie/wstawianie linii. Użyj tego skilla ZAWSZE, gdy trzeba zamienić fragment tekstu w pliku (jedna reguła albo kilka naraz), wyciąć zakres linii między dwoma wzorcami, wstawić/usunąć linie warunkowo, albo zmienić wiele plików naraz jednym poleceniem. Nie służy do przetwarzania kolumn/agregacji liczbowej (to `awk`) ani do samego SZUKANIA bez zmiany (to `grep`); do prostszej składni pojedynczej podmiany bez adresowania linii lepszy bywa `sd` (`/danaco-nexus/danaco-programs/kod/narzedzia/sd`, skill `narzedzia`) — ten skill tłumaczy różnicę.
---

# sed — podmiana i przekształcanie tekstu strumieniowo

## 1. Do czego służy i kiedy sięgać

`sed` (stream editor) czyta tekst linia po linii i stosuje do niego reguły — najczęściej podmianę
(`s///`), ale też usuwanie, wstawianie, wybiórcze wypisywanie linii wg numeru albo wzorca. Jest
właściwym narzędziem, gdy zmiana jest **mechaniczna i powtarzalna** (ta sama reguła na wielu
liniach/plikach), w odróżnieniu od edycji pojedynczego, konkretnego miejsca (do tego `Edit`).

**Mocne strony:**
- Adresowanie: numer linii, zakres numerów, wzorzec, zakres MIĘDZY dwoma wzorcami (przepis 4) —
  precyzyjne „zmień tylko tutaj”, bez ryzyka trafienia gdzie indziej w pliku.
- `-i` (w miejscu, z opcjonalną kopią zapasową) na **wielu plikach jednym poleceniem** — zmiana
  hurtowa bez pętli bash (przepis 14).
- Grupy przechwytujące (`\1`, `\2`) i `&` (całe dopasowanie) do przekształceń zależnych od
  dopasowanej treści, nie tylko prostej podmiany stałego tekstu.
- `0,/wzorzec/` (rozszerzenie GNU) — podmiana TYLKO pierwszego globalnego wystąpienia w całym
  pliku, w odróżnieniu od zwykłego `s///` bez adresu, który działa PER LINIA (przepis 10).
- Szybki na dużych plikach — test niżej: 9,6 MB / 300 tys. linii → 40 ms.

**Kiedy NIE używać / czym zastąpić:**
- Przetwarzanie kolumnowe, sumy, warunki na wartościach liczbowych z pliku — `awk` (osobny
  skill); `sed` nie ma pojęcia „pole/kolumna”, tylko całą linię jako tekst.
- Samo szukanie, bez modyfikacji — `grep` (osobny skill); `sed -n '/wzorzec/p'` DZIAŁA jak
  `grep`, ale po co, skoro `grep` jest do tego zrobiony i szybszy.
- Pojedyncza, prosta podmiana bez adresowania linii, zwłaszcza gdy wzorzec ma dużo znaków
  specjalnych do escapowania — `sd` (`/danaco-nexus/danaco-programs/kod/narzedzia/sd`, skill `narzedzia`) ma prostszą
  składnię (`sd wzorzec zamiana plik`, bez ograniczników `/`). Test wydajności na tym samym
  pliku (9,6 MB): `sed` **40 ms**, `sd` **135 ms** — `sed` był szybszy w tym pomiarze mimo że
  `sd` bywa reklamowany jako szybszy odpowiednik; różnica realna leży w WYGODZIE składni, nie w
  surowej szybkości na tym rozmiarze pliku.
- Zmiana struktury dokumentu (JSON/YAML/XML) — parsowanie strukturalne (`jq`/`yq`/Python), nie
  `sed` po tekście — `sed` nie rozumie zagnieżdżenia, złamie strukturę przy nieoczywistych
  przypadkach.

## 2. Uruchamianie na serwerze Nexusa

### 2.1. Wersja

```
$ /usr/bin/sed --version | head -1
sed (GNU sed) 4.9
```

Program systemowy, w PATH bez pełnej ścieżki. Zachowanie GNU sed (rozszerzenia jak `-i` bez
argumentu, `0,/wzorzec/`, `I` case-insensitive) różni się od sed BSD/macOS — na tym serwerze
zawsze masz GNU sed, więc `-i` (bez podania sufiksu jako OSOBNEGO argumentu) działa; przenoszenie
skryptów z macOS wymaga czasem korekty (`-i ''` w BSD → `-i` w GNU).

### 2.2. `run_program`

`sed -i` modyfikuje pliki w katalogu roboczym zadania w miejscu — bezpieczne, bo cały katalog i
tak jest kopią/obszarem roboczym zadania. `sed` na `projekt/` (montowanym tylko do odczytu przez
pole `projekt`) działa do CZYTANIA (`sed -n '…p' projekt/plik`), ale `-i` tam dostanie błąd
uprawnień — do modyfikacji projektu najpierw skopiuj/sklonuj do zapisywalnego miejsca (patrz
skill `git`, przepis 7, ten sam wzorzec montowania).

## 3. Przegląd opcji istotnych w praktyce

| Element | Do czego |
|---|---|
| `s/wzorzec/zamiana/` | podstawowa podmiana — PIERWSZE dopasowanie w KAŻDEJ linii (bez `g`) |
| `s/wzorzec/zamiana/g` | podmiana WSZYSTKICH dopasowań w linii |
| `s/wzorzec/zamiana/N` | tylko N-te dopasowanie w linii; `s///Ng` = od N-tego do końca (przepis 7) |
| `s#a/b#c/d#` | inny ogranicznik niż `/` (dowolny znak) — gdy wzorzec/zamiana zawiera `/` (ścieżki), unika masowego escapowania |
| `-i` / `-i.bak` | edycja w miejscu, opcjonalnie z kopią zapasową o podanym sufiksie |
| `-E` | rozszerzona składnia regex (ERE: `+`, `?`, `\|`, `(...)` bez `\`) — jak `grep -E` |
| `-n` + `p` | wypisz TYLKO jawnie zaznaczone linie (domyślnie `sed` wypisuje wszystko) — `sed -n '/wzorzec/p'` działa jak `grep` |
| adres `N` / `N,M` / `/wzorzec/` / `/w1/,/w2/` | który wiersz/zakres dotyczy reguły — numer, zakres numerów, wzorzec, zakres między dwoma wzorcami |
| `0,/wzorzec/` | (GNU) zakres od początku pliku do PIERWSZEGO dopasowania — jedyny sposób ograniczyć `s///` do pierwszego globalnego wystąpienia zamiast każdej linii |
| `d` | usuń pasujące linie |
| `a\`, `i\`, `c\` | dopisz PO / wstaw PRZED / zastąp CAŁĄ pasującą linię |
| `N` | dołącz następną linię do bufora wzorca (do reguł wieloliniowych, przepis 11) |
| `\1`, `\2`… | odwołanie do grupy przechwytującej `\(...\)` (BRE) / `(...)` (ERE z `-E`) |
| `&` | całe dopasowanie, wstawione z powrotem w zamianie |
| `I` (po `s///` albo w adresie) | dopasowanie bez rozróżniania wielkości liter |
| `-f skrypt.sed` | wiele reguł z pliku zamiast wielu `-e` w wierszu poleceń |
| `e` (flaga `s///e` albo polecenie `e`) | **wykonuje wynik jako polecenie powłoki** — realne ryzyko bezpieczeństwa, patrz rozdział 5 |

## 4. Przepisy (przetestowane na tym serwerze, GNU sed 4.9)

### Przepis 1 — podstawowa podmiana i praca w miejscu

```bash
sed -i 's/TODO/ZROBIONE/' plik.txt
```
Test: linia `linia 2 TODO` → `linia 2 ZROBIONE`, plik zmieniony w miejscu, reszta bez zmian
(podmiana bez `g` dotyczy pierwszego dopasowania W KAŻDEJ linii, nie całego pliku).

### Przepis 2 — kopia zapasowa przy edycji w miejscu

```bash
sed -i.bak 's/linia/wiersz/' plik.txt
```
Wynik: `plik.txt` zmieniony, `plik.txt.bak` zawiera oryginał. Warto przy zmianach hurtowych na
wielu plikach, gdy chcesz mieć możliwość porównania/cofnięcia bez polegania na kontroli wersji
(np. plik spoza repozytorium).

### Przepis 3 — adresowanie zakresem numerów linii

```bash
sed -n '2,4p' plik.txt
```
Wypisuje TYLKO linie 2–4 (dzięki `-n`, które wyłącza domyślne wypisywanie wszystkiego). Szybki
podgląd fragmentu dużego pliku bez `head`/`tail` łączonych.

### Przepis 4 — adresowanie zakresem MIĘDZY dwoma wzorcami

```bash
sed -n '/SEKCJA-START/,/SEKCJA-KONIEC/p' plik.txt
```
Wynik: dokładnie linie od `SEKCJA-START` do `SEKCJA-KONIEC` włącznie, niezależnie od numerów
linii — wyciąganie bloku ograniczonego znacznikami (fragment configu, sekcja logu między dwoma
znacznikami czasu) bez znajomości numerów linii z góry.

### Przepis 5 — inny ogranicznik niż `/` przy wzorcach ze ścieżkami

```bash
sed 's#/usr/bin#/danaco-nexus/danaco-programs#' plik.txt
```
Uniknięcie `s/\/usr\/bin/\/danaco\/programy/` (czytelne, ale męczące) — `#` (albo dowolny inny
znak niewystępujący we wzorcu) jako ogranicznik zamiast `/`. Przydatne przy mapowaniu starych
ścieżek programów na nowe (dokładnie ten scenariusz przy przenosinach katalogów Danaco).

### Przepis 6 — grupy przechwytujące i `&`

```bash
sed -E 's/([A-Za-z]+) ([A-Za-z]+)/\2 \1/' plik.txt   # zamiana kolejności "Imię Nazwisko" -> "Nazwisko Imię"
sed 's/wazne/[&]/' plik.txt                            # otoczenie dopasowania nawiasami
```
Test: `Jan Kowalski` → `Kowalski Jan`; `wazne` → `[wazne]`. `-E` daje grupy bez `\(...\)`
(czytelniejsze dla wzorców z wieloma grupami).

### Przepis 7 — `g` kontra numer wystąpienia

```bash
sed 's/a/X/' plik.txt      # tylko 1. "a" w KAŻDEJ linii
sed 's/a/X/g' plik.txt     # WSZYSTKIE "a"
sed 's/a/X/2' plik.txt     # TYLKO 2. wystąpienie w linii
sed 's/a/X/2g' plik.txt    # od 2. wystąpienia DO KOŃCA linii
```
Test na `a a a a`: kolejno `X a a a`, `X X X X`, `a X a a`, `a X X X` — cztery różne, precyzyjnie
kontrolowane wyniki z tego samego wzorca podstawowego.

### Przepis 8 — usuwanie linii pasujących do wzorca (w tym pustych)

```bash
sed '/^$/d' plik.txt
```
Usuwa wszystkie puste linie (w tym wielokrotne pod rząd, każda osobno dopasowana). Ogólnie
`sed '/wzorzec/d'` usuwa każdą linię pasującą do wzorca — odwrotność `grep -v` z tym, że wynik
od razu nadpisuje/tworzy nowy plik (`-i` albo przekierowanie), nie tylko filtruje strumień.

### Przepis 9 — `a`/`i`/`c`: dopisanie, wstawienie, zastąpienie linii

```bash
sed '/dwa/a\
WSTAWIONE PO' plik.txt

sed '/dwa/i\
WSTAWIONE PRZED' plik.txt

sed '/dwa/c\
ZASTAPIONE' plik.txt
```
Test potwierdził dokładnie trzy różne zachowania: `a` dodaje linię PO dopasowaniu (oryginał
zostaje), `i` PRZED (oryginał zostaje), `c` ZASTĘPUJE całą dopasowaną linię. Składnia wymaga
znaku `\` na końcu pierwszej linii polecenia i treści w kolejnej linii skryptu (klasyczna
składnia GNU sed) — w `pliki_tekstowe` łatwiej pisać to jako wieloliniowy `-f skrypt.sed`
(przepis 13) niż jednowierszowy `-e` z ukrytymi znakami nowej linii.

### Przepis 10 — `0,/wzorzec/`: PIERWSZE globalne wystąpienie, nie każda linia

```bash
sed 's/TODO/ZROBIONE/' plik.txt          # zmienia TODO w KAŻDEJ linii (bo s/// działa per linia)
sed '0,/TODO/s/TODO/ZROBIONE/' plik.txt  # zmienia TYLKO pierwsze wystąpienie W CAŁYM PLIKU
```
Test na 3 liniach z `TODO`: zwykłe `s///` zmieniło **wszystkie trzy** (każda linia to osobne
„pierwsze dopasowanie w linii”), `0,/TODO/s///` zmieniło **tylko pierwszą**. Częsta pułapka:
oczekiwanie, że `sed 's/x/y/'` (bez `g`) zmieni tylko pierwsze wystąpienie W CAŁYM PLIKU — w
rzeczywistości zmienia pierwsze wystąpienie W KAŻDEJ LINII. `0,/wzorzec/` (rozszerzenie GNU) to
jedyny sposób uzyskać naprawdę „tylko pierwsze w całym pliku”.

### Przepis 11 — łączenie linii (`N`) do reguł wieloliniowych

```bash
sed 'N;s/\n/ = /' plik.txt
```
Test na pliku klucz/wartość na przemiennych liniach — `N` dołącza kolejną linię do bufora,
`s/\n/ = /` zamienia znak nowej linii między nimi na `" = "`: `klucz1\nwartosc1` →
`klucz1 = wartosc1`. `sed` domyślnie jest jednoliniowy — `N` (i pokrewne `P`/`D`) to jedyny
sposób na reguły rozciągnięte na więcej niż jedną linię, bez przechodzenia na `awk`/Python.

### Przepis 12 — `I`: dopasowanie bez rozróżniania wielkości liter

```bash
sed 's/blad/PROBLEM/I' plik.txt        # w podmianie
sed -n '/blad/Ip' plik.txt              # w adresie
```
Test: `Blad`/`BLAD`/`blad` wszystkie trafione i zamienione na `PROBLEM` z flagą `I` (bez niej
tylko dokładne `blad` małymi literami). Czytelniejsze niż `[Bb][Ll][Aa][Dd]` ręcznie.

### Przepis 13 — kilka reguł naraz z pliku (`-f`)

```bash
sed -f skrypt.sed plik.txt
```
Gdzie `skrypt.sed` ma kilka linii, każda osobną regułą (`s///`, `/wzorzec/d`…). Czytelniejsze niż
łańcuch `-e regula1 -e regula2 -e regula3` w jednym poleceniu, i naturalny format do wpisania w
`pliki_tekstowe` `run_program` jako osobny plik.

### Przepis 14 — `-i` na wielu plikach jednym poleceniem

```bash
sed -i -E 's/(linia) ([0-9]+)/\1_\2/g' plik1.txt plik2.txt
```
Test: oba pliki zmienione tą samą regułą w jednym wywołaniu — hurtowa zmiana bez pętli bash,
gdy reguła jest identyczna dla całego zbioru plików (np. aktualizacja starej ścieżki programu we
wszystkich konfiguracjach na raz, przydatne przy migracji układu katalogów).

### Przepis 15 — polskie litery i zmiana wielkości liter (sprawdzone 01.10.2026)

```bash
echo "zażółć gęślą jaźń" | sed -E 's/(\w+)/\u\1/g'      # Zażółć Gęślą Jaźń   (\u – pierwsza litera wielka)
echo "ZAŻÓŁĆ Gęślą" | sed 's/.*/\L&/'                   # zażółć gęślą        (\L – całość małymi, \U – wielkimi)
echo "żółw" | LC_ALL=C sed 's/.*/\U&/'                  # ������W            ← zepsute polskie znaki
```
`\w`, `\u`, `\L`, `\U` działają na polskich literach tylko w lokalizacji UTF-8 (na serwerze domyślna).
**`LC_ALL=C` (często dodawane „dla szybkości”) psuje wielobajtowe znaki** – sed dzieli je na bajty. W
skryptach przetwarzających polski tekst nie ustawiaj `LC_ALL=C`; jeśli środowisko jest nieznane,
ustaw jawnie `LC_ALL=C.UTF-8`.

### Przepis 16 — rekordy wieloliniowe → CSV, plik jako całość (`-z`), wynik do osobnego pliku (`w`)

```bash
printf 'nazwa: Jan\nemail: jan@x.pl\n\nnazwa: Ewa\nemail: ewa@x.pl\n' > rek.txt
sed -n '/^nazwa:/{N;s/nazwa: \(.*\)\nemail: \(.*\)/\1;\2/p}' rek.txt     # Jan;jan@x.pl / Ewa;ewa@x.pl
sed -n '/^email:/w maile.txt' rek.txt                                    # same adresy do maile.txt
printf '<p>\nPierwszy\nakapit\n</p>\n' > a.html
sed -z 's/<p>\n/<p>/g; s/\n<\/p>/<\/p>/g' a.html                        # <p>Pierwszy\nakapit</p>
```
`N` dokleja następną linię do bufora (wzorzec obejmuje `\n`), `-z` traktuje cały plik jako jeden rekord
(rozdzielany NUL) – wtedy `\n` w wyrażeniu łapie przejścia między liniami. `w plik` zapisuje pasujące
linie bez przekierowań powłoki.

### Przepis 17 — wiele plików: `-s`, bezpieczna edycja w miejscu z `find`

```bash
sed -n '$p' f1.txt f2.txt          # z   – jeden strumień: tylko ostatnia linia ostatniego pliku
sed -s -n '$p' f1.txt f2.txt       # y z – -s: każdy plik osobno ($ i numery linii liczone per plik)
find . -name '*.conf' -print0 | xargs -0 sed -i 's/^klucz=.*/klucz=nowa/'      # nazwy ze spacjami bezpieczne
printf 'Ala\tma\tkota\n' | sed 's/\t/;/g'                                      # Ala;ma;kota
printf 'a\r\nb\r\n' > crlf.txt && sed -i 's/\r$//' crlf.txt && file crlf.txt   # ASCII text (bez CRLF)
```
`-i` zawsze działa per plik (jak `-s`). Pliki z Windows (CRLF) psują wzorce z `$` – najpierw `s/\r$//`.

### Przepis 18 — wydajność i diagnostyka

```bash
seq 1 5000000 > duzy.txt                       # 5 mln linii
time sed -n '/^4999999$/p' duzy.txt            # 0,091 s
time sed -n '/^100$/{p;q}' duzy.txt            # 0,001 s – q kończy przy pierwszym trafieniu
time awk '$0=="4999999"' duzy.txt              # 0,308 s
time grep -x 4999999 duzy.txt                  # 0,006 s – do samego wyszukiwania grep/rg
sed --debug -n '1p' rek.txt                    # SED PROGRAM / INPUT / PATTERN / COMMAND – krok po kroku
```
Do wyszukiwania używaj `grep`/`rg` (15× szybsze), do przekształceń linia po linii – `sed`; `q` po
pierwszym trafieniu oszczędza czytanie reszty pliku. `--debug` pokazuje, co sed widzi w buforze przy
każdym poleceniu – najszybsza diagnoza wyrażeń z `N`, `h`, `G`.

### Przepis 19 — bufor pomocniczy (hold space): akapit z trafieniem, odwrócenie, pary linii, daty

```bash
sed -n '/./{H;$!d};x;/Ewa/p' rek.txt            # cały akapit (rekord) zawierający „Ewa”:
#                                                #   nazwa: Ewa / email: ewa@x.pl (z pustą linią na początku)
printf '1\n2\n3\n' | sed -n '1!G;h;$p'           # 3 2 1 – odwrócenie kolejności linii (jak tac)
printf 'linia1\nlinia2\nlinia3\n' | sed '$!N;s/\n/ + /'      # linia1 + linia2 / linia3 – łączenie par
printf 'abc 2026-10-01 x\n' | sed -E 's/([0-9]{4})-([0-9]{2})-([0-9]{2})/\3.\2.\1/'   # abc 01.10.2026 x
```
`H` dokleja linię do bufora pomocniczego, `x` zamienia bufory, `G` dokleja bufor pomocniczy do
bieżącego, `h` kopiuje bieżący do pomocniczego. Pierwszy przykład zbiera linie akapitu, a na pustej
linii (i na końcu pliku – `$!d`) wymienia bufory i drukuje akapit, jeśli pasuje. Przy dłuższych
programach z buforem pomocniczym `--debug` (przepis 18) pokazuje zawartość obu buforów krok po kroku;
ISO → polski format daty (`dd.mm.rrrr`) to częsta operacja przy raportach dla klientów.

## 5. Jakość, wydajność, limity i typowe błędy — w tym bezpieczeństwo flagi `e`

- **Flaga `e` WYKONUJE wynik jako polecenie powłoki.** Test: `sed 's/.*/&/e' plik.txt`, gdzie
  plik zawierał linię `echo pozdrowienia`, wypisał `pozdrowienia` — `sed` faktycznie uruchomił tę
  linię jako polecenie. **Nigdy** nie używaj `s///e`/polecenia `e` na treści pochodzącej od
  użytkownika albo z niezaufanego źródła (plik przesłany w rozmowie, dane z internetu pobrane
  przez `run_program`) — to bezpośrednie wykonanie dowolnego kodu. Jeśli zadanie wygląda na
  wymagające `e`, prawie zawsze lepszym i bezpieczniejszym narzędziem jest krótki skrypt bash/
  python (skill `bash`).
- **`s///` bez `g` działa PER LINIA, nie per plik** — pułapka z przepisu 10; gdy potrzebna jest
  zmiana tylko pierwszego globalnego wystąpienia, użyj `0,/wzorzec/s///`, nie zakładaj domyślnego
  zachowania.
- **`-i` bez kopii zapasowej jest nieodwracalne** (nadpisuje plik od razu) — w `run_program` to
  akceptowalne (katalog roboczy zadania jest i tak jednorazowy), ale przy pracy na
  współdzielonym/trwałym pliku warto `-i.bak` albo najpierw `sed … plik > wynik.txt` bez `-i` do
  weryfikacji.
- **Znaki specjalne w zamianie:** `&` w tekście zamiany oznacza „całe dopasowanie” (przepis 6) —
  literalny znak `&` w wyniku wymaga ucieczki `\&`. Podobnie `\n`, `\t` w BRE bywają
  interpretowane różnie niż oczekiwane — testuj na małym fragmencie przed uruchomieniem na
  całym pliku.
- **Wydajność:** `sed` jest szybki liniowo względem rozmiaru pliku (test: 9,6 MB → 40 ms) —
  koszt praktyczny to zwykle liczba WYWOŁAŃ `sed` (jak przy `bash`/`find -exec`), nie sam czas
  przetwarzania jednego dużego pliku. Wiele reguł w jednym `-f`/kilku `-e` w JEDNYM wywołaniu
  jest zawsze lepsze niż wiele osobnych wywołań `sed` w pętli.
- **BRE domyślnie** (jak w `grep`) wymaga `\(`, `\+`, `\|` — pisz nowe wzorce z `-E`, żeby uniknąć
  tej samej pułapki co w skillu `grep`.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`find -print0 | xargs -0 sed -i 's/…/…/'`** — hurtowa podmiana w wielu plikach znalezionych
  po kryterium innym niż nazwa wprost (data, rozmiar) — skill `find`, przepis 7.
- **`grep -l wzorzec | xargs sed -i`** — zmień TYLKO w plikach, które faktycznie zawierają
  wzorzec (szybsze niż `sed -i` bezwarunkowo na całym zbiorze, gdy większość plików i tak nie
  pasuje).
- **`sed` → `awk`** w potoku: `sed` normalizuje/czyści format linii, `awk` liczy/agreguje —
  naturalny podział ról, gdy jedno narzędzie nie wystarcza samo.
- **Weryfikacja wyniku:** `diff oryginał.bak zmieniony` (przy `-i.bak`) albo `git diff` (gdy plik
  jest pod kontrolą wersji) — zawsze sprawdź RÓŻNICĘ, nie tylko brak błędu; `sed` bez dopasowań
  kończy się kodem 0 i NIC nie zmienia, co łatwo przeoczyć przy literówce we wzorcu.

## Checklista

- [ ] Najpierw bez `-i` (podgląd na ekranie albo `diff <(sed '…' plik) plik`), potem `-i` – najlepiej w
      repozytorium git albo z kopią (`-i.bak`).
- [ ] Ogranicznik dopasowany do treści (`s#…#…#` przy ścieżkach), `-E` przy złożonych wyrażeniach.
- [ ] Lokalizacja UTF-8 przy polskim tekście (bez `LC_ALL=C`); pliki z Windows – usunięty `\r`.
- [ ] Wiele plików: `find … -print0 | xargs -0 sed -i …`; pliki binarne wykluczone (`grep -Il` jako filtr).
- [ ] Zmiany sprawdzone: `git diff`, liczba zmienionych wystąpień (`grep -c` przed i po); przy zmianach
      w konfiguracji – walidacja programem, który ją czyta (np. `nginx -t`, `caddy validate`, `yamllint`).
- [ ] Do JSON/YAML/XML/CSV użyj narzędzi strukturalnych (`jq`, `yq`, `xmlstarlet`, `mlr`), nie wyrażeń
      regularnych – sed nie zna cudzysłowów, zagnieżdżeń ani ucieczek.

## Ścieżka nauki

1. Przepisy 1–2, 5–8 – podmiana, kopia, ograniczniki, grupy, wystąpienia, usuwanie linii.
2. Przepisy 3–4, 9–10, 12 – adresowanie zakresami, wstawianie, pierwsze wystąpienie, wielkość liter.
3. Przepisy 11, 13–14, 16–17 – reguły wieloliniowe, pliki reguł, wiele plików.
4. Przepisy 15, 18–19 – polskie znaki, wydajność, diagnostyka `--debug`, bufor pomocniczy.

Zasada: sed jest do prostych, liniowych przekształceń tekstu (podmiany, wycinanie, porządki w plikach konfiguracyjnych i dziennikach) – gdy wyrażenie przestaje być czytelne w
jednej linii, przejdź na `awk`, Pythona albo narzędzie strukturalne.

## 7. Licencja

GNU sed: **GNU GPLv3+**. Wolne oprogramowanie, bez ograniczeń użycia komercyjnego/wewnętrznego.
Brak modeli, brak komponentów o licencji niekomercyjnej.
