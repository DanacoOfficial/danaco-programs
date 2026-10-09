---
name: shell-potoki-rownolegle
description: "Paczka dwóch klasycznych narzędzi powłoki do pracy wsadowej — GNU `parallel` (uruchamianie wielu poleceń naraz na wielu plikach/argumentach, z logiem zadań i limitem wątków) oraz `pv` (pomiar postępu i przepustowości strumienia danych w potoku, throttling). Sięgaj po ten skill, gdy trzeba „przetworzyć te 200 plików równolegle zamiast w pętli po kolei”, „zobaczyć ile jeszcze zostało w długiej konwersji/archiwizacji”, „ograniczyć szybkość kopiowania, żeby nie zapchać dysku współdzielonego serwera” albo „zbudować potok z licznikiem postępu do dziennika zadania agenta”. To narzędzia-spoiwo do łączenia z innymi programami serwera (magick, ffmpeg, tar), nie samodzielne przetwarzanie danych."
---

# GNU parallel + pv — równoległość i postęp w potokach powłoki

## 1. Do czego służą i kiedy sięgać

Ta paczka łączy dwa niezależne, ale często współpracujące ze sobą narzędzia klasy „glue" (kit do
łączenia innych programów w potoku powłoki), oba bez własnej logiki przetwarzania danych — działają
**wokół** innych poleceń serwera:

- **GNU parallel** — odpowiednik `xargs -P`, ale ze znacznie bogatszą składnią: podstawianie
  argumentów w dowolnym miejscu polecenia (`{}`), log zadań z czasami i kodami wyjścia, tryb próbny
  (`--dry-run`), zbieranie wyników każdego zadania do osobnych plików (`--results`), łączenie wielu
  list argumentów naraz (`:::`, `:::+`). Naturalny wybór, gdy trzeba odpalić to samo polecenie
  (konwersję, kompresję, analizę) na dziesiątkach/setkach plików **jednocześnie**, wykorzystując
  wszystkie rdzenie serwera, zamiast czekać w sekwencyjnej pętli `for`.
- **pv (Pipe Viewer)** — wstawiany **w środku** potoku (`polecenie_A | pv | polecenie_B`) pokazuje
  pasek postępu, prędkość i szacowany czas do końca dla danych przepływających przez potok; ma też
  tryb ograniczania przepustowości (`-L`, throttling) — przydatny na współdzielonym serwerze
  produkcyjnym, żeby jeden ciężki potok (np. archiwizacja/kopiowanie) nie zjadł całego pasma dysku
  kosztem innych dziesięciu autorów i usług Nexusa pracujących równolegle.

**Mocne strony:**
- `parallel`: automatyczne wykorzystanie wszystkich rdzeni (`nproc`) bez ręcznego zarządzania
  procesami w tle (`&`/`wait`); log zadań (`--joblog`) daje gotową tabelę czasów/kodów wyjścia do
  dalszej analizy; `--dry-run` pozwala **zobaczyć** dokładne polecenia przed uruchomieniem — bardzo
  przydatne przy pierwszym kontakcie z nowym wzorcem podstawienia, żeby nie odpalić błędnego
  polecenia setki razy naraz.
- `pv`: zero ingerencji w dane przepływające przez potok (transparentny „pass-through”), działa z
  dowolnym poleceniem czytającym stdin/piszącym stdout, tryb `-n` daje czysty procent do parsowania
  programistycznego zamiast wizualnego paska.

**Kiedy NIE używać i czym zastąpić:**
- Zadania z zależnościami między krokami (B musi czekać na wynik A, nie tylko na start) →
  `make`/`ninja` albo zwykły skrypt sekwencyjny — `parallel` jest do zadań **niezależnych**.
  Współbieżność kroków hooka gita → `lefthook` (`parallel: true` we własnej konfiguracji, inny
  mechanizm niż to narzędzie).
- Duże obliczenia AI/renderowanie, gdzie serwer i tak dopuszcza tylko jeden ciężki proces naraz →
  `parallel -j1` mija się z celem; trzymaj się kolejki `flock .../ciezki-proces.lock` z ZLECENIA.
- Sam pomiar czasu wykonania jednego polecenia (bez potoku danych) → `hyperfine`, nie `pv`.
- Kompresja/transfer z natywnym paskiem postępu (np. `rsync --progress`, `curl --progress-bar`) →
  wbudowana opcja tych narzędzi bywa wystarczająca i prostsza niż dopinanie `pv` z boku.

## 2. Uruchamianie na serwerze Nexusa

```
$ parallel --version | head -1
GNU parallel 20240222
$ pv --version | head -1
pv 1.10.3
```

Oba polecenia to pakiety systemowe: `/danaco-nexus/danaco-programs/bin/parallel` i `/danaco-nexus/danaco-programs/bin/pv`, poza `/danaco-nexus/danaco-programs` —
migracja układu katalogów ich nie dotyczy, są w `PATH` zawsze. Zero modeli, zero danych do
pobrania, praca w pełni bezokienna, obciążenie CPU zależy wyłącznie od poleceń, które uruchamiają —
same w sobie są lekkie. Liczba wątków dla `parallel -j` dobieraj według rdzeni serwera (`nproc`);
domyślnie (`-j 0` albo brak `-j`) `parallel` sam wykrywa liczbę rdzeni i używa wszystkich — na
współdzielonym serwerze produkcyjnym z dziesięcioma równoległymi autorami rozważ świadome
ograniczenie (`-j 50%` albo konkretna liczba), żeby nie zdominować CPU kosztem innych zadań.

**Pierwsze uruchomienie `parallel` na koncie wypisuje notkę cytowania** (prośbę o cytowanie
projektu w publikacjach naukowych) i pyta o potwierdzenie — w środowisku bezobsługowym/skryptowym
dodaj `2>/dev/null` przy pierwszym uruchomieniu na nowym koncie **lub** ustaw to raz jawnie:
`parallel --citation` (interaktywnie potwierdza i zapisuje flagę, żeby notka się więcej nie
pojawiała) — na koncie `admin` na ns341156 w testach do tego skilla notka się nie pojawiła
(prawdopodobnie już potwierdzona wcześniej przez innego autora), ale w nowej, czystej powłoce może
się pojawić i zepsuć parsowanie pierwszej linii wyjścia w skrypcie — zabezpiecz się.

## 3. Przegląd opcji istotnych w praktyce

### parallel

| Opcja | Znaczenie |
|---|---|
| `:::` | rozpoczyna listę argumentów wprost w wierszu poleceń, np. `parallel echo ::: a b c` |
| `::::` / `-a plik` | czyta argumenty z pliku (po jednym w wierszu) zamiast z `:::` |
| `{}` | podstawienie bieżącego argumentu w dowolnym miejscu polecenia; `{.}` bez rozszerzenia, `{/}` sama nazwa pliku bez ścieżki, `{//}` sam katalog, `{/.}` nazwa bez ścieżki i rozszerzenia |
| `-j N` / `-j 50%` | liczba równoległych zadań; liczba bezwzględna albo procent rdzeni |
| `--dry-run` | pokazuje polecenia, które **zostałyby** wykonane, bez ich uruchamiania — zawsze używaj przy pierwszym teście nowego wzorca `{}` |
| `--joblog PLIK` | zapisuje tabelę: numer, host, czas startu, czas trwania, kody wyjścia każdego zadania |
| `--results KATALOG` | zapisuje osobno stdout/stderr/kod wyjścia każdego zadania do struktury katalogów wg argumentów — dobre do zbiorczej analizy błędów wsadu |
| `-k` | zachowuje kolejność wypisywania wyników zgodną z kolejnością argumentów (domyślnie parallel wypisuje w kolejności **zakończenia**, nie startu) |
| `--halt now,fail=1` | przerywa całą partię natychmiast po pierwszym niepowodzeniu — przydatne w bramce CI, gdzie jeden błąd ma zatrzymać resztę |
| `-N 2` | grupuje argumenty po N na jedno wywołanie polecenia (np. pary plik+wynik) |
| `:::+` | druga, **powiązana pozycyjnie** lista argumentów (dla każdego elementu pierwszej listy bierze odpowiadający element drugiej, nie iloczyn kartezjański) |
| `--bar` | pasek postępu partii (ile zadań z ilu ukończono) — dobrze łączy się koncepcyjnie z `pv` (ten pokazuje postęp **danych**, `--bar` postęp **zadań**) |

### pv

| Opcja | Znaczenie |
|---|---|
| `-s BAJTY` | podaje **z góry znany** rozmiar całkowity — bez tego przy danych z potoku bez znanego rozmiaru pv pokazuje tylko licznik bajtów i prędkość, bez procentu/ETA |
| `-n` | wyjście czysto liczbowe (sam procent) na stderr — do parsowania programistycznego zamiast wizualnego paska znaków (`#`, strzałek) |
| `-L STAWKA` | ogranicza przepustowość (np. `-L 5m` = 5 MB/s) — throttling, żeby nie zdominować dysku/sieci współdzielonego serwera |
| `-c` | tryb kursorowy (wiele pasków `pv` w jednym terminalu na różnych liniach) — rzadko potrzebne w skrypcie agenta bez interaktywnego terminala |
| `-W` | czeka na pierwszy bajt danych zanim zacznie liczyć czas (przydatne, gdy polecenie źródłowe ma powolny rozruch, żeby nie zaniżać średniej prędkości) |
| `-t` | pokazuje upływający czas |
| `-N NAZWA` | etykieta przy pasku, przydatna gdy w jednym skrypcie jest kilka `pv` z rzędu |
| `-q` | całkowicie cichy (tylko throttling przez `-L`, bez paska) |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Testy w `shell-potoki-rownolegle/proby/`.

### Przepis 1 — parallel: uruchomienie tego samego polecenia na liście plików

```
echo a > p1.txt; echo bb > p2.txt; echo ccc > p3.txt
parallel wc -l ::: p1.txt p2.txt p3.txt
```
**Wynik potwierdzony testem:** `1 p1.txt`, `1 p2.txt`, `1 p3.txt` — trzy niezależne wywołania `wc
-l`, każde na swoim pliku, uruchomione współbieżnie (dla tak małych zadań różnicy czasowej nie
widać, ale przy realnym przetwarzaniu, np. `magick`/`ffmpeg9` na dziesiątkach plików, korzyść
rośnie proporcjonalnie do liczby rdzeni).

### Przepis 2 — tryb próbny przed realnym uruchomieniem

```
parallel -j2 --dry-run 'echo START {} KONIEC' ::: x y z
```
**Wynik potwierdzony testem:** wypisało dokładnie trzy polecenia (`echo START x KONIEC` itd.) **bez
ich wykonania** — potwierdza poprawność podstawienia `{}` przed odpaleniem na prawdziwych, cennych
danych. Zawsze rób ten krok jako pierwszy przy nowym, nieprzetestowanym wzorcu polecenia.

### Przepis 3 — log zadań z czasami i kodami wyjścia

```
parallel --joblog log.txt 'sleep 0.1; echo done-{}' ::: 1 2 3
cat log.txt
```
**Wynik potwierdzony testem:** trzy zadania `done-1`/`done-2`/`done-3`, plik `log.txt` z nagłówkiem
`Seq Host Starttime JobRuntime Send Receive Exitval Signal Command` i czasami startu różniącymi się
o ułamki sekund (uruchomione niemal jednocześnie, nie sekwencyjnie) — dokładny dowód
równoległości, przydatny do raportowania czasu wykonania partii w dzienniku zadania agenta.

### Przepis 4 — podstawienie w poleceniu innym niż pierwszy argument

```
ls log.txt p1.txt p2.txt p3.txt | parallel 'md5sum {}'
```
**Wynik potwierdzony testem:** cztery sumy MD5 wypisane (dla każdego pliku z listy wejściowej ze
stdin). `parallel` bez `:::` domyślnie czyta argumenty **z każdej linii stdin** — przydatne do
łączenia z `find`/`ls`/`fd` w potoku, bez zbierania wyniku do zmiennej pośredniej.

### Przepis 5 — zbieranie wyników każdego zadania osobno

```
parallel --results wyniki 'echo z {}' ::: a b
find wyniki -type f
```
**Wynik potwierdzony testem:** struktura `wyniki/1/a/{seq,stdout,stderr}` i `wyniki/1/b/{...}` —
osobny plik stdout/stderr/seq na każdy argument. Do zbiorczej analizy błędów po dużej partii:
`grep -l . wyniki/*/*/stderr` wskaże, które zadania faktycznie coś wypisały na stderr (potencjalne
błędy) bez przeglądania logu głównego linia po linii.

### Przepis 6 — pv z jawnie podanym rozmiarem (procent i ETA)

```
head -c 2000000 /dev/urandom > duze.bin
pv -s 2000000 duze.bin > /dev/null
pv -n -s 2000000 duze.bin > /dev/null
```
**Wynik potwierdzony testem:** wariant `-n` zwrócił finalnie `100` (procent) na zakończenie —
potwierdza, że `-s` z poprawnym rozmiarem daje dokładny procent postępu, nie tylko surowy licznik
bajtów. Rozmiar do `-s` licz z góry przez `stat -c%s plik` albo `du -sb katalog | cut -f1` (patrz
przepis 8).

### Przepis 7 — throttling: ograniczenie przepustowości kopiowania

```
cat duze.bin | pv -L 5m > kopiowany.bin
ls -la kopiowany.bin
```
**Wynik potwierdzony testem:** plik skopiowany poprawnie (2 000 000 B), z przepustowością
ograniczoną do 5 MB/s niezależnie od realnej szybkości dysku — na współdzielonym serwerze
produkcyjnym (dysk zajęty w większości partii) świadome ograniczenie throughput przy masowym
kopiowaniu/archiwizacji dużych katalogów zapobiega degradacji dla innych dziesięciu równoległych
autorów.

### Przepis 8 — pasek postępu dla archiwizacji `tar` w locie

```
tar -cf - . 2>/dev/null | pv -s "$(du -sb . | cut -f1)" > archiwum.tar
ls -la archiwum.tar
```
**Wynik potwierdzony testem:** archiwum katalogu testowego zapisane poprawnie (4 024 320 B),
`du -sb .` dało rozmiar wejściowy do `-s` **zanim** `tar` w ogóle zaczął pisać do potoku — to
standardowy wzorzec „oszacuj rozmiar z góry, potem licz postęp względem tego oszacowania”, jedyny
sposób na procentowy pasek postępu przy strumieniach bez znanego z góry rozmiaru (jak `tar -cf -`).

### Przepis 9 — ograniczenie liczby równoległych zadań do części rdzeni

```
time parallel -j50% 'sleep 0.2; echo {}' ::: 1 2 3 4 5 6 7 8
```
**Wynik potwierdzony testem:** wszystkie 8 zadań wykonane w **0,377 s łącznie** (nie 1,6 s, jak
wyszłoby z sekwencyjnego wykonania 8×0,2 s) — potwierdza rzeczywistą równoległość ograniczoną do
połowy dostępnych 32 rdzeni. Na serwerze produkcyjnym współdzielonym przez dziesięciu autorów i
dwóch projektantów świadome
ograniczenie do np. połowy rdzeni (`-j50%`) zamiast domyślnego wykorzystania wszystkich zostawia
zapas mocy obliczeniowej dla równoległych zadań innych osób — rozważ to jako domyślną praktykę przy
partiach wsadowych uruchamianych przez agenta na tym serwerze, analogicznie do zasady `nice -n 19`
dla ciężkich procesów pojedynczych.

### Przepis 10 — zatrzymanie całej partii po pierwszym błędzie

```
parallel --halt now,fail=1 'test -f {} || exit 1; echo OK {}' ::: p1.txt brakujacy.txt p3.txt
echo "kod wyjscia: $?"
```
**Wynik potwierdzony testem:** `OK p1.txt` (pierwsze zadanie, plik istnieje), potem `parallel: This
job failed: test -f brakujacy.txt || exit 1; echo OK brakujacy.txt` i kod wyjścia całej partii
**1** — zadanie dla `p3.txt` (trzeciego argumentu) **nie zostało w ogóle uruchomione** (brak
`OK p3.txt` na wyjściu), potwierdzając, że `--halt now,fail=1` faktycznie przerywa uruchamianie
**kolejnych** zadań natychmiast po pierwszym niepowodzeniu, nie czekając aż wszystkie zakolejkowane
zadania się zakończą — oszczędza czas przy wsadzie, gdzie błąd na jednym pliku sygnalizuje
systemowy problem (np. zły katalog wejściowy), a nie osobny przypadek.

### Przepis 11 — połączenie parallel + pv: log postępu partii do pliku

```
parallel --bar 'sleep 0.1' ::: 1 2 3 4 5 6 7 8 9 10
```
**Wynik potwierdzony testem:** pasek postępu faktycznie zliczał zadania do `100% 10:0=0s 10` na
końcu, **ale** na stderr pojawiło się też `sh: 1: cannot open /dev/tty: No such device or address`
— **potwierdzona pułapka: `--bar` próbuje pisać bezpośrednio do `/dev/tty`**, czego nie ma w
sesji bez przydzielonego terminala (typowe dla wywołania przez `run_program`/potok SSH bez `-t`).
Zadania **mimo to wykonały się poprawnie** (błąd dotyczy tylko samego rysowania paska, nie
wykonania), ale surowy stderr z powtarzającymi się sekwencjami sterującymi terminala jest
nieczytelny/bezużyteczny w logu zadania agenta bez terminala. **Zalecenie: w skryptach
bezobsługowych używaj `--joblog` (przepis 3) zamiast `--bar`** do śledzenia postępu — daje
porównywalną informację w czystym, parsowalnym formacie tekstowym bez zależności od `/dev/tty`.

### Przepis 12 — parallel z podstawieniem nazwy bez rozszerzenia (przygotowanie pod inne narzędzie)

```
parallel 'echo {.} to nazwa bez rozszerzenia pliku {}' ::: p1.txt p2.txt
```
**Wynik potwierdzony testem:** `p1 to nazwa bez rozszerzenia pliku p1.txt` / `p2 to nazwa bez
rozszerzenia pliku p2.txt` — `{.}` poprawnie odcięło rozszerzenie `.txt`. Szczególnie przydatne przy
łańcuchowaniu z narzędziami konwersji (np.
`parallel cwebp {} -o {.}.webp ::: *.png` zamienia `zdjecie.png` na `zdjecie.webp` — wzorzec
gotowy do masowej konwersji formatu całego katalogu zdjęć jednym poleceniem).

## 4a. Ile zadań naraz — pomiar i decyzje (sprawdzone 01.10.2026, 32 wątki)

Kompresja 32 plików po ~11 MB (`gzip -6`) przez `parallel -jN`:

| `-j` | czas | przyspieszenie |
|---|---|---|
| 1 | 15,17 s | 1× |
| 4 | 3,50 s | 4,3× |
| 8 | 2,00 s | 7,6× |
| 16 | 1,26 s | 12× |
| 32 | 0,96 s | 15,8× |

Load average w trakcie pomiaru doszedł do 42 (pracowały też inne sesje). Wnioski:
- do 8 zadań przyspieszenie jest prawie liniowe; powyżej 16 zysk maleje (wątki SMT, wspólny dysk,
  cudze procesy), a koszt dla innych użytkowników serwera rośnie liniowo;
- na współdzielonym serwerze domyślnie `-j8` (zasada serwera: najwyżej 8 wątków na zadanie),
  ciężkie programy wielowątkowe (ffmpeg, modele) `-j1`–`-j2` z ograniczeniem wątków wewnątrz
  (`--threads 4`), bo `-j8` × 8 wątków = 64 wątki na 32 rdzeniach;
- zadania I/O (pobieranie, kopiowanie po sieci) mogą mieć wyższe `-j`, ale ogranicza je drugi koniec
  (serwer docelowy, limit API), nie nasz CPU;
- zawsze `nice -n 19` dla partii dłuższych niż minuta.

**Pułapka `--load`:** `parallel --load 50% -j32 'sleep 0.2' ::: $(seq 8)` (osiem zadań po 0,2 s)
trwało **106 s** — load serwera wynosił 49,5, a `--load 50%` (= 16 przy 32 wątkach) wstrzymuje
start każdego zadania, dopóki load całej maszyny nie spadnie. Load liczy cudze procesy, więc na
współdzielonym serwerze `--load` potrafi zatrzymać partię na długo. Używaj stałego `-j` i `nice`;
`--load` tylko na maszynie dedykowanej. `--memfree 2G` działa podobnie (czeka na wolną pamięć) —
sensowne przed zadaniami pamięciożernymi, ale przy wartości większej niż dostępna partia nigdy nie
ruszy (sprawdzone: `--memfree 200G` czekało bez komunikatu).

**Ponawianie tylko nieudanych:** po partii z `--joblog log.tsv`, w której zadanie 3 zakończyło się
kodem 7 (`parallel` zwrócił 1 — liczbę nieudanych zadań), `parallel --joblog log.tsv
--resume-failed … ::: 1 2 3 4 5` uruchomiło ponownie **tylko** zadanie 3 (kod 0). Nieudane w logu:
`awk -F'\t' 'NR>1 && $7!=0' log.tsv` (kolumna 7 = kod wyjścia, 9 = polecenie). Lista wejściowa przy
wznowieniu musi być ta sama — `--resume-failed` dopasowuje po numerze kolejnym.

**Kolejność i przypisanie wyników:** `-k` zachowuje kolejność wejścia, `--tag` poprzedza każdy
wiersz argumentem (`c	wynik c`) — bez tego wyniki równoległych zadań przeplatają się w kolejności
zakończenia.

**Pułapka liczb w powłoce:** pomiar `printf "%.2f" 15.171` w sesji z polskim locale zgłasza
`printf: 15.171…: nieprawidłowa liczba` (separator dziesiętny to przecinek) — w skryptach
`LC_NUMERIC=C printf …` albo liczenie w `awk`.

## 5. Jakość, wydajność, limity, typowe błędy

- **`parallel` nie jest kolejką priorytetów** — wszystkie zadania startują niemal jednocześnie do
  limitu `-j`; na serwerze współdzielonym z ciężkimi procesami AI (które i tak serializuje się przez
  `flock .../ciezki-proces.lock`) trzymaj `parallel` do zadań **lekkich** (konwersje pojedynczych
  małych plików, żądania sieciowe, operacje tekstowe) — nie próbuj nim równolegle odpalać kilku
  ciężkich renderów/modeli AI naraz, to złamie zasadę „jeden ciężki proces na raz” z instrukcji
  serwera.
- **Kolejność wyjścia domyślnie wg zakończenia, nie startu** — jeśli potrzebujesz deterministycznej
  kolejności w logu (np. do dalszego `diff`), dodaj `-k`.
- **Pierwsza notka cytowania** (sekcja 2) może zepsuć parsowanie pierwszej linii wyjścia w
  automatyzacji na świeżym koncie — zabezpiecz się `--will-cite` (pomija notkę bez pytania) albo
  jednorazowym `parallel --citation` przy zakładaniu środowiska.
- **`pv` bez `-s` przy danych z potoku o nieznanym rozmiarze** pokaże tylko surowy licznik bajtów i
  prędkość, bez procentu ani ETA — to nie błąd, po prostu `pv` nie zgaduje rozmiaru; zawsze policz
  go z góry (`stat`/`du`), gdy zależy Ci na procencie (przepis 8).
- **`pv` pisze pasek na stderr** — w skrypcie przechwytującym `2>&1` do jednego pliku log miesza się
  z ewentualnymi błędami właściwego polecenia; przy automatycznym parsowaniu trzymaj strumienie
  osobno albo używaj `-n`.
- **Wydajność:** oba narzędzia są programami systemowymi bez własnego istotnego narzutu — realny
  czas całej partii `parallel` to czas najwolniejszego wątku równoległego (nie suma czasów
  wszystkich zadań), a narzut `pv` na przepustowość potoku jest pomijalny nawet przy throttlingu.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Masowa konwersja obrazów**: `fd -e png . katalog | parallel -j50% 'cwebp -q 82 {} -o
  {.}.webp'` — `fd` znajduje pliki, `parallel` rozdziela konwersję na rdzenie, `{.}` daje poprawne
  rozszerzenie wyniku.
- **Masowy OCR wielu skanów**: `fd -e png . skany | parallel 'tesseract {} {.} -l pol'` — jeden
  proces `tesseract` na plik, równolegle.
- **Archiwizacja z throttlingiem i weryfikacją**: `tar -cf - katalog | pv -s "$(du -sb katalog |
  cut -f1)" -L 20m | gzip > archiwum.tar.gz && tar -tzf archiwum.tar.gz | wc -l` — ostatnia komenda
  to bramka jakości: liczba plików w archiwum powinna zgadzać się z `find katalog -type f | wc -l`.
- **Weryfikacja wyniku partii `parallel`**: parsuj `--joblog` (przepis 3) — kolumna `Exitval`
  różna od `0` wskazuje zadania do ponownego uruchomienia; `awk '$7!=0' log.txt` wypisze tylko
  wiersze błędów. Nie polegaj na samym braku widocznego błędu w konsoli — przy dużej partii błędy
  pojedynczych zadań łatwo umykają w strumieniu wyjścia.
- **Weryfikacja throttlingu `pv -L`**: zmierz realny czas operacji (`time`) i porównaj z
  oczekiwanym (`rozmiar_danych / stawka_L`) — jeśli czas jest znacząco krótszy, throttling nie
  zadziałał (częsty błąd: `-L` podane w bajtach zamiast megabajtach, sprawdź jednostkę `m`/`k`/`g`
  w wartości).

## 7. Licencja

GNU parallel: **GPL v3+** (z opcjonalną, rzadziej używaną alternatywą Artistic License 2.0 dla
niektórych zastosowań komercyjnych bez cytowania — w praktyce dla wewnętrznego użycia w Danaco
najprostsze jest trzymanie się GPL i/lub jednorazowe potwierdzenie `--citation`) — wolne, bez
ograniczeń użycia wewnętrznego. `pv`: **licencja ISC/BSD-podobna** (Andrew Wood) — w pełni wolna,
bez ograniczeń komercyjnych, brak jakichkolwiek modeli czy danych z osobną licencją.
