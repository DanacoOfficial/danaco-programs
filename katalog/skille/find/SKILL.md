---
name: find
description: Szukanie plików i katalogów w drzewie po nazwie, typie, czasie modyfikacji, rozmiarze, głębokości — z filtrowaniem katalogów (-prune) i uruchamianiem programu na wyniku (-exec). Użyj tego skilla ZAWSZE, gdy trzeba zbudować listę plików wg kryteriów innych niż sama treść (to `grep`), gdy trzeba bezpiecznie przetworzyć pliki z nazwami zawierającymi spacje/nowe linie (`-print0`), gdy trzeba pominąć `.git`/`node_modules`/inne katalogi przy przeszukiwaniu, albo skasować/przenieść zbiór plików spełniających warunek. Nie służy do szukania po TREŚCI plików (to `grep`) ani do jednorazowego szybkiego przeglądu małego katalogu, gdzie `ls`/`fd` wystarczą prościej — ten skill tłumaczy też, kiedy `find` jest właściwym wyborem, a kiedy szybszy `fd`.
---

# find — szukanie plików i katalogów

## 1. Do czego służy i kiedy sięgać

`find` przechodzi drzewo katalogów i zwraca ścieżki spełniające podane kryteria: nazwa, typ
(plik/katalog/dowiązanie), rozmiar, czas modyfikacji, głębokość, uprawnienia — oraz (kluczowa
cecha) pozwala **od razu uruchomić program** na każdym trafieniu (`-exec`) albo **wyłączyć**
całe poddrzewa z przeszukiwania (`-prune`, np. `.git`, `node_modules`).

**Mocne strony:**
- Zero zależności, w każdym systemie Linux, bardzo szybki na typowych rozmiarach drzew (test
  niżej: 5000 plików → 2 ms — szybciej niż równoległy `fd` na tak małym zbiorze, gdzie narzut
  uruchomienia wątków przeważa nad zyskiem z równoległości).
- `-print0` + `xargs -0`/`while read -d ''` to JEDYNY w pełni bezpieczny sposób przekazania
  listy plików dalej, gdy nazwy mogą zawierać spacje, cudzysłowy, a nawet nowe linie (skill
  `bash`, przepis 4).
- `-exec … +` (forma wsadowa) grupuje wiele plików w jedno wywołanie programu — mierzalnie mniej
  procesów niż `-exec … \;` (test: 4 pliki → **1** wywołanie zamiast **4**).
- `-prune` wycina całe poddrzewa (np. `.git`, `node_modules`, katalogi z modelami) z
  przeszukiwania, zamiast filtrować wynik już PO przejściu przez nie — różnica realna na dużych
  drzewach z ciężkimi katalogami do pominięcia.

**Kiedy NIE używać / czym zastąpić:**
- Szukanie po TREŚCI pliku — `grep -r`/`grep -rl` (osobny skill), nie `find -exec grep`, chyba
  że trzeba połączyć filtr po metadanych (czas, rozmiar) z filtrem po treści (przepis 7 łączy
  oba).
- Szybki, jednorazowy przegląd małego katalogu z czytelnym, kolorowym wyjściem i naturalnymi
  wzorcami glob — `fd` (`/danaco/programy/kod/narzedzia/fd`) bywa wygodniejszy w składni (`fd wzorzec
  katalog` zamiast `find katalog -iname '*wzorzec*'`) i domyślnie pomija `.git`/pliki z
  `.gitignore` bez ustawiania `-prune` ręcznie. Na DUŻYCH drzewach `fd` zwykle wygrywa dzięki
  równoległości — na małych (do kilku tysięcy plików) różnica bywa odwrotna, jak w teście niżej.
- Zaindeksowane, powtarzalne wyszukiwanie w bardzo dużym, względnie statycznym repozytorium —
  `zoekt` (skill w innej partii).
- Kasowanie z możliwością odzyskania — `find -delete` **omija** owijkę serwera `rm`
  (`/danaco/programy/bin/rm`, przenoszącą pliki do `/danaco/kosz`) całkowicie, bo nie uruchamia
  zewnętrznego programu `rm` w ogóle — sam usuwa plik wywołaniem systemowym. Sprawdzone testem
  (przepis 9): plik skasowany przez `-delete` **nie pojawił się** w `/danaco/kosz`. Gdy kasowanie
  ma być odwracalne, użyj `find … -print0 | xargs -0 rm --` (wtedy `rm` to prawdziwy program i
  owijka zadziała, jeśli jest aktywna w danym kontekście), nie `-delete`.

## 2. Uruchamianie na serwerze Danaco

### 2.1. Wersja

```
$ /usr/bin/find --version | head -1
find (GNU findutils) 4.10.0
```

**Uwaga dla testów w TEJ sesji autorskiej (nie dotyczy `run_program`):** interaktywny Bash
narzędzia developerskiego użytego do przygotowania tego skilla ma własną funkcję powłoki `find`,
która podmienia wywołanie na `bfs` (inny program, kompatybilny z `find` w dużej części składni,
ale nie identyczny) — to mechanizm samego narzędzia autorskiego, nie coś, z czym zetknie się
agent Danaco. `run_program` zawsze woła `/usr/bin/find` bezpośrednio, bez powłoki logowania i bez
tych funkcji. Wszystkie przepisy niżej testowano jawnie na `/usr/bin/find`, żeby wyniki
odpowiadały produkcyjnemu zachowaniu.

### 2.2. `run_program`

`find` czyta i (z `-delete`/`-exec rm`) może kasować — w `run_program` katalog roboczy zadania i
tak znika po zakończeniu, więc `-delete` tam jest nieszkodliwe (nic nie trafiłoby do kosza i tak,
bo `rm` w `run_program` to zwykły `/usr/bin/rm`, patrz skill `bash`, rozdział 2.2). Poza
`run_program` (praca na współdzielonym drzewie repozytorium) traktuj `-delete` jako
**nieodwracalne** i wolej `-print0 | xargs -0 rm --` gdy odwracalność ma znaczenie. `find` na
`projekt/` (montowanym tylko do odczytu) działa normalnie do przeszukiwania — `-delete`/`-exec
rm` tam po prostu dostaną błąd uprawnień systemu plików, tak jak każda inna próba zapisu.

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Do czego |
|---|---|
| `-name wzorzec` / `-iname` | dopasowanie nazwy (glob, nie regex) — `-iname` bez rozróżniania wielkości liter |
| `-type f/d/l` | tylko pliki / katalogi / dowiązania symboliczne |
| `-maxdepth N` / `-mindepth N` | ogranicz głębokość przeszukiwania — `-maxdepth 1` = tylko bezpośrednia zawartość katalogu |
| `\( -name X -o -name Y \) -prune -o … -print` | **wyklucz** całe poddrzewo (`.git`, `node_modules`) z przeszukiwania, nie tylko z wyniku — kolejność warunków ma znaczenie (przepis 3) |
| `-mtime ±N` / `-mmin ±N` | czas modyfikacji w dniach/minutach; `+N` = starsze niż N, `-N` = młodsze niż N |
| `-newer plik_wzorcowy` | zmodyfikowane później niż podany plik — do „co zmieniło się od ostatniego builda/backupu” |
| `-size ±N[kMG]` | rozmiar; `+50k` = większe niż 50 KB, `-1k` = mniejsze niż 1 KB |
| `-empty` | pliki/katalogi o zerowym rozmiarze/bez zawartości |
| `-exec program {} \;` | uruchom program RAZ na KAŻDY plik (wolniejsze, ale `{}` można wstawić kilka razy w poleceniu) |
| `-exec program {} +` | uruchom program RAZ na GRUPĘ plików (argumenty doklejone na końcu, jak `xargs`) — szybsze, mniej procesów |
| `-print0` | wypisz ścieżki oddzielone NUL zamiast nową linią — jedyny bezpieczny sposób dla nazw ze spacjami/nowymi liniami w dalszym potoku |
| `-printf format` | własny format wyjścia (`%s` rozmiar, `%p` ścieżka, `%T@` czas) — do sortowania/dalszego przetwarzania |
| `! wyrażenie` / `-not` | negacja warunku |
| `-regex` / `-iregex` | dopasowanie CAŁEJ ścieżki (od punktu startu) wzorcem regex, nie tylko nazwy pliku — `-regextype posix-extended` dla czytelniejszej składni ERE |
| `-delete` | usuń trafienia — **omija owijkę kosza**, nieodwracalne (patrz wyżej) |

## 4. Przepisy (przetestowane na tym serwerze; polecenie `find` to bfs 4.1.1, GNU findutils 4.10 pod /usr/bin/find)

### Przepis 1 — `-name` (dokładna wielkość liter) kontra `-iname`

```bash
find drzewo -name "*.TXT"     # PUSTO - pliki maja rozszerzenie .txt (małe litery)
find drzewo -iname "*.TXT"    # znajduje wszystkie .txt
```
Test potwierdził dokładnie tę różnicę — pusty wynik z `-name` (wielkość liter dosłowna), 4 pliki
z `-iname`. Pierwsza rzecz do sprawdzenia, gdy `find -name` „nic nie znajduje”, mimo że pliki
wyraźnie tam są.

### Przepis 2 — `-maxdepth`/`-mindepth`: kontrola głębokości

```bash
find drzewo -maxdepth 1 -type d          # tylko bezpośrednie podkatalogi
find drzewo -mindepth 2 -maxdepth 2 -type f   # tylko pliki dokładnie na 2. poziomie
```
Przydatne przy dużych drzewach, gdy interesuje tylko struktura najwyższego poziomu (np. lista
modułów projektu) bez schodzenia w głąb — szybsze i czytelniejsze niż filtrowanie pełnego wyniku
po fakcie.

### Przepis 3 — `-prune`: wyklucz `.git`/`node_modules` z PRZESZUKIWANIA (nie tylko z wyniku)

```bash
find drzewo \( -name .git -o -name node_modules \) -prune -o -type f -print
```
Wynik: pliki z `.git/` i `node_modules/` **nie pojawiły się** w wyniku, i (co ważniejsze niż przy
filtrowaniu po fakcie) `find` w ogóle nie zszedł w głąb tych katalogów. Kolejność wyrażeń ma
znaczenie: `-prune` musi być przed `-o -print`, a warunek wykluczenia w nawiasach `\( … \)` —
odwrotna kolejność (najpierw `-print`, potem `-prune`) wypisze pliki i DOPIERO POTEM odetnie
poddrzewo, czyli w praktyce nie odetnie nic sensownego. Na dużym drzewie z ciężkim katalogiem do
pominięcia (modele, `.git` dużego repo) różnica względem zwykłego `-not -path '*/.git/*'`
(filtrowanie po fakcie, nadal SCHODZI w `.git`) bywa rzędu wielkości w czasie wykonania.

### Przepis 4 — `-mtime`/`-mmin`: filtr po czasie modyfikacji

```bash
find drzewo -type f -mtime +5    # zmodyfikowane WCZEŚNIEJ niż 5 dni temu
find drzewo -type f -mmin -90    # zmodyfikowane W CIĄGU ostatnich 90 minut
```
Test: plik z czasem modyfikacji ustawionym na 10 dni wstecz trafił do `-mtime +5`, świeże pliki —
do `-mmin -90`. Znak `+`/`-` przy `find` jest odwrotny do intuicji „starsze/nowsze niż liczba” —
zawsze sprawdź na przykładzie, nie zgaduj, `+N` to „więcej niż N (a więc dawniej)”, `-N` to
„mniej niż N (a więc niedawno)”.

### Przepis 5 — `-size`: filtr po rozmiarze

```bash
find drzewo -type f -size +50k     # wieksze niz 50 KB
find drzewo -type f -size -1k      # mniejsze niz 1 KB
```
Test: plik 200 KB trafił do `+50k`, sześć małych plików (poniżej 1 KB) do `-1k`. Sufiksy: `c`
(bajty), `k` (KiB), `M` (MiB), `G` (GiB) — bez sufiksu jednostką są bloki 512-bajtowe (rzadko to,
co się zamierza — zawsze podawaj jednostkę jawnie).

### Przepis 6 — `-exec … \;` kontra `-exec … +`: realna różnica w liczbie procesów

```bash
find drzewo -name "*.txt" -exec program {} \;    # RAZ na KAŻDY plik
find drzewo -name "*.txt" -exec program {} +      # RAZ na GRUPĘ plików
```
Test na 4 plikach `.txt`: forma `\;` uruchomiła program **4 razy** (po jednym pliku każde),
forma `+` — **1 raz** z 4 argumentami naraz (`program plik1 plik2 plik3 plik4`). Dla programu z
zauważalnym czasem startu (interpreter, ładowanie biblioteki) różnica jest wprost proporcjonalna
do liczby plików. Ograniczenie formy `+`: program musi umieć przyjąć wiele plików naraz w jednym
wywołaniu (jak `xargs` bez `-n1`) — jeśli musi być wywołany osobno na każdym (np. zapisuje
wynik pod nazwą zależną od jednego pliku wejściowego), zostań przy `\;`.

### Przepis 7 — `-print0` + `xargs -0`: bezpieczne dla nazw ze spacjami

```bash
find drzewo -name "*.txt" -print0 | xargs -0 -n1 basename
```
Test na pliku `nazwa ze spacja/plik ze spacja.txt` — poprawnie potraktowany jako JEDNA ścieżka,
nie rozbity na fragmenty. Dokładnie ten sam wzorzec co w skillu `bash` (przepis 4) — `find` jest
zwykle źródłem listy plików dla tego wzorca.

### Przepis 8 — `-regex`: dopasowanie CAŁEJ ścieżki, nie tylko nazwy

```bash
find drzewo -regextype posix-extended -regex '.*/(plik[0-9]|duzy)\.txt'
```
Wynik: dokładnie pliki `plik1.txt` i `duzy.txt` (dopasowanie do pełnej ścieżki względem punktu
startu, nie samej nazwy jak `-name`). `-regextype posix-extended` włącza składnię ERE
(czytelniejszą niż domyślna GNU emacs-owa) — warto ustawiać zawsze, gdy wzorzec ma być
zrozumiały dla kogoś przyzwyczajonego do `grep -E`/`sed -E`.

### Przepis 9 — pułapka: `-delete` omija owijkę kosza serwera

```bash
find katalog -name "*.tmp" -delete
```
Test: plik skasowany tym poleceniem **nie pojawił się** w `/danaco/kosz` — `-delete` to
wewnętrzne wywołanie systemowe `unlink()` w samym programie `find`, nie uruchomienie zewnętrznego
`rm` (owijka kosza, `/danaco/programy/bin/rm`, może zadziałać tylko wtedy, gdy `rm` jest faktycznie
URUCHOMIONY jako program). W `run_program` nie ma to znaczenia (katalog roboczy zadania i tak
znika, a `rm` tam i tak jest prawdziwym `/usr/bin/rm`, patrz skill `bash`) — ale na
współdzielonym drzewie repozytorium (poza `run_program`) `find -delete` jest kasowaniem BEZ
możliwości odzyskania, inaczej niż `rm` wołane wprost przez człowieka/agenta w tamtym kontekście.
Gdy odwracalność ma znaczenie: `find … -print0 | xargs -0 rm --` (uruchamia prawdziwy program
`rm`, więc owijka — jeśli aktywna w danym kontekście — zadziała).

### Przepis 10 — `-empty`: puste pliki/katalogi

```bash
find katalog -type f -empty
```
Do sprzątania artefaktów zerowej długości (nieudany zapis, przerwany proces) albo audytu „czy
coś w ogóle wygenerowało treść”.

### Przepis 11 — `-printf`: własny format do dalszego przetwarzania

```bash
find drzewo -type f -printf '%s\t%p\n' | sort -rn | head -5
```
Wynik: lista plików posortowana malejąco po rozmiarze (`%s`), z pełną ścieżką (`%p`) —
tabulator jako separator ułatwia dalsze cięcie `awk`/`cut`. Przydatne do „które pliki zajmują
najwięcej miejsca w tym katalogu”, bez osobnego `du` per plik.

### Przepis 12 — `!`/`-not` i łączenie warunków

```bash
find drzewo -type f ! -name "*.txt"                       # pliki NIE .txt
find drzewo/a -type f -name "*.txt" -size +0c               # .txt I niepuste (domyślne AND)
```
Warunki obok siebie łączą się domyślnie przez AND (`-a` niejawne) — `-o` (OR) wymaga zwykle
nawiasów `\( … \)`, żeby pierwszeństwo działań było jednoznaczne (patrz przepis 3, gdzie brak
nawiasów zmieniłby znaczenie całego wyrażenia).

### Przepis 13 — wydajność: `find` kontra `fd` na drzewie ~5000 plików

```bash
time find wielkie-drzewo -name "*.txt" | wc -l    # 0,002 s (real)
time fd -e txt . wielkie-drzewo | wc -l            # 0,017 s (real)
```
Zmierzony wynik na TYM serwerze, na 5000 małych plików w 50 katalogach: **`find` był szybszy**
niż `fd` — narzut uruchomienia wątków roboczych `fd` (równoległość) przeważył nad zyskiem na tak
małym drzewie. Na znacznie większych drzewach (dziesiątki/setki tysięcy plików, głęboka
struktura) przewaga zwykle się odwraca na korzyść `fd` dzięki równoległości i domyślnemu
pomijaniu `.git`/`.gitignore`. Wniosek praktyczny: dla typowych, niewielkich katalogów zadania
agenta (pojedyncze projekty, wypakowane archiwa) zwykły `find` jest co najmniej równie dobry i
nie wymaga uczenia się dodatkowej składni — sięgaj po `fd` świadomie, na dużych drzewach albo
gdy jego wygodniejsza składnia realnie skraca polecenie.

## 5. Jakość, wydajność, limity i typowe błędy

- **`-prune` wymaga poprawnej kolejności wyrażeń** (przepis 3) — najczęstszy błąd to
  `-print` przed `-prune`, które wtedy nie odcina nic realnie (drzewo i tak jest przeszukane).
- **`+N`/`-N` przy `-mtime`/`-mmin`/`-size` jest przeciwne intuicji** — zawsze zweryfikuj na
  przykładzie zamiast zgadywać, który znak oznacza „starsze”, a który „większe”.
- **`-delete` jest nieodwracalne** poza kontekstem `run_program` (przepis 9) — użyj `xargs -0 rm`
  gdy zależy ci na możliwości odzyskania przez kosz serwera.
- **`-exec … \;` na dużej liczbie plików jest wolne** przez narzut uruchamiania procesu za każdym
  razem — zawsze rozważ `+` (batching) najpierw, `\;` tylko gdy program naprawdę musi dostać
  jeden plik na wywołanie.
- **Dowiązania symboliczne:** domyślnie `find` NIE podąża za dowiązaniami (`-type l` znajdzie
  samo dowiązanie, nie cel) — `find -L` (podążanie) potrafi wpaść w pętlę na dowiązaniach
  cyklicznych albo przypadkiem zejść w bardzo duży katalog docelowy (np. `/danaco/programy`
  podpięty przez dowiązanie) — używaj `-L` świadomie, nie jako domyślnego trybu.
- **Wielkie drzewa na dysku ze współdzielonym, ograniczonym miejscem:** `find` sam nie zużywa znaczących zasobów, ale
  `-exec program {} +` na tysiącach dużych plików potrafi uruchomić program z ogromną listą
  argumentów naraz — dla bezpieczeństwa `xargs` (bez `find -exec`) ma wbudowany limit długości
  wiersza poleceń i automatycznie dzieli na partie, `find -exec … +` też dzieli, ale mniej
  przewidywalnie; przy bardzo dużych zbiorach preferuj `find -print0 | xargs -0`.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`find -print0 | xargs -0 grep -l wzorzec`** — filtr po metadanych, potem po treści (skill
  `grep`), gdy `grep -r --include` nie daje wystarczającej kontroli (np. filtr po dacie razem z
  treścią).
- **`find … -printf '%s\t%p\n' | sort -rn`** — ranking rozmiarów bez `du` per plik (przepis 11).
- **`find … -exec sha256sum {} +`** — sumy kontrolne zbioru plików w jednym poleceniu, do
  wykrywania duplikatów (`sort | uniq -c` na wyniku) albo weryfikacji integralności po
  kopiowaniu/rozpakowaniu.
- **Weryfikacja wyniku:** licz trafienia (`find … | wc -l`) i porównuj z oczekiwaną liczbą rzędu
  wielkości — pusty wynik przy pewności, że pliki tam są, to zwykle zła składnia wzorca (`-name`
  zamiast `-iname`, brak `-regextype posix-extended` przy `-regex` w stylu ERE) albo `-maxdepth`
  ustawione za nisko, nie faktyczny brak plików.

## 8. WAŻNA korekta: `find` na tym serwerze to `bfs`, nie GNU findutils

Zweryfikowano: polecenie `find` w PATH uruchamia **bfs 4.1.1** (`find --version` → `bfs 4.1.1`), a NIE
GNU findutils. bfs to przeszukiwacz działający wszerz (breadth-first), zaprojektowany jako zgodny z
GNU find — te same wyrażenia działają (zweryfikowano `-name`, `-type`, `-size`, `-mtime`, `-newermt`,
`-maxdepth`, `-exec`, `-print0`, a nawet GNU-izm `-printf '%s\t%p\n'`). GNU findutils 4.10.0 jest
osobno pod **`/usr/bin/find`** — użyj pełnej ścieżki, gdy potrzebujesz DOKŁADNIE GNU (np. skrypt
zależny od niuansu specyficznego dla GNU).

Praktyczna różnica bfs: przeszukuje **wszerz** (najpierw płytkie katalogi), więc płytko położone
trafienia pojawiają się szybciej — wygodne przy „znajdź pierwsze wystąpienie" w płytkiej strukturze.
Dla zwykłych zadań (nazwa/typ/rozmiar/czas + `-exec`) bfs i GNU find są wymienne; różnice ujawniają
się dopiero w rzadkich, egzotycznych wyrażeniach — wtedy `/usr/bin/find`.

## 9. Pliki tymczasowe, kosz i bezpieczeństwo `-delete`

- **`find` sam nie tworzy plików** — próby i wyniki (np. listy z `-printf > plik`) do `$TMPDIR` =
  `/danaco/cache/konta/admin/tmp`, nie do `~` (0750).
- **KLUCZOWE: `-delete` OMIJA kosz `/danaco/kosz`** — na serwerze `rm` jest podstawione i przenosi
  usuwane pliki do kosza `/danaco/kosz` (zweryfikowano: nagłówek `rm` „Wszystko, co usuwane, trafia do
  kosza /danaco/kosz"). Ale `find ... -delete` kasuje TRWALE, z pominięciem tego zabezpieczenia. Dlatego
  do usuwania używaj **`find ... -exec rm {} +`** (trafia do kosza), NIE `-delete`, chyba że świadomie
  chcesz trwałego, natychmiastowego skasowania (np. duże pliki tymczasowe, gdzie kosz szkodzi).
- **Zawsze `-print` PRZED `-delete`/`-exec rm`** — najpierw zobacz, co pasuje, potem usuwaj. Pomyłka w
  kryteriach + akcja usuwania to najkosztowniejszy błąd find.

## 10. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `find --version` mówi `bfs`, nie GNU | `find` w PATH to bfs 4.1.1 | to poprawne; GNU findutils pod `/usr/bin/find`, gdy DOKŁADNIE GNU potrzebne |
| `-delete` usunął trwale (brak w koszu) | `-delete` omija podstawione `rm`/kosz `/danaco/kosz` | użyj `-exec rm {} +` (trafia do kosza), nie `-delete` |
| skasowano nie to, co trzeba | akcja usuwania bez wcześniejszego podglądu | najpierw `-print`, sprawdź listę, POTEM usuwaj |
| `-name` nie łapie (wielkość liter) | `-name` rozróżnia wielkość | `-iname` (bez rozróżniania) |
| bardzo wolne na wielkim drzewie | pełne przejście + kosztowne `-exec` per plik | `fd` (szybsze po nazwie); `-exec ... {} +` (grupuje) zamiast `\;` (per plik) |
| błędy „permission denied" zaśmiecają wynik | brak dostępu do części katalogów | `2>/dev/null` albo zawęź `-maxdepth`/ścieżkę startową |
| spacje w nazwach psują potok | brak `-print0` | `find ... -print0 \| xargs -0 ...` |
| szukam tylko po nazwie, a piszę złożone find | find to kombajn kryteriów | do samej nazwy `fd` (szybsze, prostsze); `rg` do treści |

## 11. Checklista

1. `export TMPDIR=/danaco/cache/konta/admin/tmp`; listy/wyniki tam, nie w `~`.
2. Świadomość: `find` = bfs 4.1.1 (GNU-zgodny); GNU findutils = `/usr/bin/find`.
3. **Usuwanie: `-exec rm {} +`** (do kosza `/danaco/kosz`), NIE `-delete` (trwałe, omija kosz).
4. Zawsze `-print` PRZED akcją usuwania — sprawdź listę.
5. Grupuj: `-exec ... {} +` (jeden proces) zamiast `\;` (proces per plik).
6. Spacje: `-print0` + `xargs -0`.
7. Zawężaj: `-maxdepth`, ścieżka startowa, `-type f/d`; `2>/dev/null` na błędy dostępu.
8. Sama nazwa → `fd` (szybsze); treść → `rg`; find do złożonych kryteriów (rozmiar/czas/prawa + akcja).
9. Wielkość liter: `-iname`; czas: `-mtime`/`-newermt`; rozmiar: `-size`.
10. Weryfikacja: `-print`/`-printf` przed akcją; policz `find ... | wc -l`.

## 12. Ścieżka nauki

1. **Czym jest tutejszy `find`.** Sekcja 8: bfs 4.1.1 (wszerz, GNU-zgodny) vs `/usr/bin/find` (GNU).
   Zweryfikuj `find --version`.
2. **Kryteria.** `-name`/`-iname`, `-type`, `-size`, `-mtime`/`-newermt`, `-maxdepth` — buduj filtr.
3. **Akcje bezpiecznie.** Sekcja 9: `-print` → sprawdź → `-exec rm {} +` (kosz), nigdy `-delete` na
   ważnych danych. To najważniejsza dyscyplina find na tym serwerze.
4. **Potoki.** `-print0 | xargs -0`; `-exec {} +` vs `\;`.
5. **Wydajność.** `fd` po nazwie, `rg` po treści; `-maxdepth`/zawężanie ścieżki.
6. **GNU gdy trzeba.** `/usr/bin/find` dla niuansów specyficznych dla GNU findutils.
7. **Integracja.** `fd`/`rg` (szybsze wyszukiwanie), `xargs`, `tar`/`rsync` (`--files-from` z listy
   find), `rm`-kosz. find to precyzyjny kombajn kryteriów + akcji, nie zwykłe „szukanie po nazwie".

## 13. Licencja

GNU findutils: **GNU GPLv3+**. Wolne oprogramowanie, bez ograniczeń użycia
komercyjnego/wewnętrznego. Brak modeli, brak komponentów o licencji niekomercyjnej.
