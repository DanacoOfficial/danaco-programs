---
name: stock-szukaj
description: "stock-szukaj — wyszukuje wolne materiały (zdjęcia, audio, wideo) w Openverse, NASA Image and Video Library i Jamendo (muzyka, wymaga klucza), zwracając JSON z tytułem, autorem, licencją i adresem pliku. Sięgaj po ten skill, gdy trzeba znaleźć zdjęcie/dźwięk/muzykę na licencji Creative Commons albo domeny publicznej do materiału klienta bez ryzyka naruszenia praw autorskich — słowa kluczowe: „wolne zdjęcie\", „muzyka bez tantiem\", „Creative Commons\", „materiał NASA\", „licencja komercyjna do stocka\"."
license: stock-szukaj — wewnętrzne narzędzie Danaco (bez osobnej licencji open source); materiały zwracane przez wyszukiwarkę podlegają licencji WSKAZANEJ PRZY KAŻDEJ POZYCJI z osobna, nie jednej wspólnej licencji.
---

# stock-szukaj — wyszukiwanie wolnych materiałów (zdjęcia, audio, wideo)

## 1. Do czego służy i kiedy sięgać

`stock-szukaj` to wewnętrzny skrypt Danaco przeszukujący jednym, spójnym interfejsem CLI trzy
niezależne źródła wolnych materiałów: **Openverse** (zagregowana wyszukiwarka zdjęć i audio na
licencjach Creative Commons z wielu serwisów, m.in. Flickr, Freesound), **NASA Image and Video
Library** (zdjęcia i wideo NASA, zwykle domena publiczna) i **Jamendo** (muzyka, wymaga
bezpłatnego klucza API). Wynik zawsze w jednym, przewidywalnym formacie JSON: tytuł, autor,
licencja, adres strony źródłowej i adres pliku — gotowy do dalszego przetworzenia programowego
(pobrania, wstawienia do materiału klienta z podpisem autorstwa).

**Mocne strony:**
- **Jeden interfejs, trzy źródła** — nie trzeba znać osobnego API każdego serwisu.
- **Filtr `--komercyjne`** — automatycznie ogranicza wyniki Openverse do licencji dopuszczających
  użycie komercyjne (wyklucza `NC`/non-commercial), krytyczne przy materiałach dla klienta
  biznesowego.
- **Licencja przy KAŻDEJ pozycji z osobna** w wyniku — nie ma jednej wspólnej licencji całego
  źródła, trzeba sprawdzać pole `licencja` per pozycja (sekcja 5).
- Działa na tym serwerze **bezpośrednio z internetu** (nie tylko przez pośrednik agenta) podczas
  testów autorskich — w piaskownicy DEPLOYED agenta zapytania pójdą przez pośrednik
  `127.0.0.1:3128` na porty 80/443, zgodnie z ogólną zasadą sieciową (sekcja 2).

**Kiedy NIE używać / czym zastąpić:**
- **Materiał już posiadany przez klienta** (nie trzeba szukać zamiennika) — oczywiste, ale warto
  zapytać, zanim zaczniesz szukać stocka.
- **Wygenerowanie NOWEGO obrazu/dźwięku od zera** (nie znalezienie istniejącego) → `sd-cpp`/
  `stable-audio`/`acestep-cpp` — zupełnie inna kategoria zadania (generowanie, nie wyszukiwanie).
- **Pobieranie z Internet Archive** (kolekcje historyczne, nie zdjęcia/muzyka CC) → towarzyszący
  program `ia` w tym samym katalogu `stock-api` (osobne narzędzie, nie część `stock-szukaj` —
  sprawdź `ia --help`, jeśli zadanie dotyczy archiwalnych nagrań/dokumentów, nie jest częścią tego
  skilla).

## 1a. Wybór materiału, który naprawdę można użyć (zmierzone 02.10.2026)

**1. Pytaj po angielsku** — Openverse indeksuje głównie angielskie tytuły i tagi:

| Zapytanie (`openverse-obrazy --komercyjne --ile 20`) | Wyników | Źródła |
|---|---|---|
| „office teamwork” | 20 | Flickr |
| „praca zespołowa biuro” | **0** | — |
| „autumn forest” | 20 | Flickr 19, Wikimedia 1 |
| „las jesienią” | 19 | Wikimedia 18 (polskie opisy na Commons) |

Polskie zapytanie ma sens tylko dla tematów polskich (miejsca, przyroda PL — wtedy Wikimedia Commons).

**2. `--komercyjne` ≠ „wolno wszystko”.** Filtr usuwa NC, ale zostawia ND i SA. Rozkład dla „autumn
forest”: BY 10, BY-SA 7, CC0 1, **BY-ND 1**, BY-SA 2.5 1; bez filtra 12 z 20 wyników było NC.
- **ND** (bez utworów zależnych): nie wolno nakładać napisu, robić kolażu, filtrów; przycięcie jest
  sporne — do grafik reklamowych odrzucaj ND.
- **SA**: materiał przerobiony (np. baner z tym zdjęciem jako tłem) musi być udostępniony na tej
  samej licencji — zwykle nie do przyjęcia dla klienta; preferuj **CC0 > BY > BY-SA**.
- **BY / BY-SA**: obowiązkowy podpis TASL (tytuł, autor, źródło, licencja z odnośnikiem).

**3. Rozdzielczość: plik z wyniku bywa mały.** Pobrane pliki z pola `plik`:
- Flickr (Openverse): **1024 px** na dłuższym boku (5 z 6), jeden 500×334 — wystarcza do WWW, nie do
  druku ani zdjęcia na całą szerokość ekranu 4K. Większe rozmiary tylko ze strony Flickr (pole
  `strona`, jeśli autor udostępnił oryginał).
- Wikimedia Commons: **oryginał** (1278×923, 3264×2448, 7360×4912).
- NASA: pole `plik` to `~small.jpg` (640×360); oryginał przez API zasobów:
  `curl -s https://images-api.nasa.gov/asset/<NASA_ID>` → lista plików, `~orig.jpg` dał 1920×1080
  (`~medium`/`~large` — 403, nie zawsze istnieją).
- Próg: WWW ≥ 1600 px dłuższego boku dla zdjęcia tła, druk A4 300 ppi ≈ 3500 px.

**4. Podpis i ocena ryzyka — `references/atrybucja.py`** (sprawdzony):
```bash
A=/danaco-nexus/danaco-programs/katalog/skille/stock-szukaj/references/atrybucja.py
stock-szukaj openverse-obrazy "autumn forest" --komercyjne --ile 20 | python3 $A --uzycie modyfikacja
# „Late Autumn Forest, Colorized”, aut. carpetfibers, https://www.flickr.com/…, licencja BY-ND 2.0 (https://creativecommons.org/licenses/by-nd/2.0/)
#    ! ND: zakaz zmian — … → ODRZUĆ dla modyfikacji
```
Ostrzega o NC, ND, SA, NASA (logo i wizerunki osób), brak licencji. Podpis zapisz obok pliku
(`plik.jpg.txt`) albo w EXIF (`exiftool -Artist=… -Copyright=…`) — pobrany plik z Commons **nie ma**
metadanych autora (przepis 13).

**5. Zanim użyjesz:** otwórz `strona` i potwierdź licencję u źródła (agregator może mieć nieaktualny
stan); na zdjęciach z rozpoznawalnymi ludźmi, logo, wnętrzami prywatnymi CC nie zastępuje zgody
osoby/właściciela marki — do reklamy wybieraj materiał bez ludzi albo z serwisów z model release.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
stock-szukaj --help
```
Polecenie w `PATH` (`/danaco-nexus/danaco-programs/bin/stock-szukaj`), skrypt Python w
`/danaco-nexus/danaco-programs/zasoby/stock-api/program/stock-szukaj`, własne środowisko wirtualne
`/danaco-nexus/danaco-programs/zasoby/stock-api/srodowisko/` (Python 3.13, biblioteki `httpx`/
`internetarchive`). Wersja: **stock-szukaj 1.0 (Danaco)**.

**Warunki pracy agenta w piaskownicy** (`srodowisko-pracy-agenta.txt`): to jeden z niewielu
programów tej partii, który **z definicji wymaga sieci zewnętrznej** (zapytania HTTP do API
Openverse/NASA/Jamendo) — w piaskownicy agenta idzie to przez pośrednika `127.0.0.1:3128` na
portach 80/443 (adresy publiczne), zgodnie z ogólną zasadą sieciową; nie próbuj żadnych innych
portów ani protokołów. Same odpowiedzi API bywają wolniejsze niż typowe polecenia lokalne (sekundy,
nie milisekundy) — mieści się to jednak wygodnie w limicie 600 s `run_program`. Program **nie
pobiera** samych plików multimedialnych — zwraca tylko adresy URL; pobranie pliku (jeśli zadanie
tego wymaga) to osobny krok przez `curl`/`wget`, też przez pośrednika sieciowy.

## 3. Przegląd opcji istotnych w praktyce

```
stock-szukaj {openverse-audio,openverse-obrazy,nasa,jamendo} zapytanie [--komercyjne] [--typ {image,video,audio}] [--ile ILE]
```

| Argument/opcja | Działanie |
|---|---|
| `zrodlo` (pozycyjny) | `openverse-audio`, `openverse-obrazy`, `nasa`, `jamendo` — źródło do przeszukania |
| `zapytanie` (pozycyjny) | fraza wyszukiwania |
| `--komercyjne` | Openverse: **tylko** licencje dopuszczające użycie komercyjne (wyklucza `NC`) — **nie ma żadnego efektu na `nasa` (zawsze domena publiczna/NASA) ani `jamendo` (patrz pułapka w sekcji 5)** |
| `--typ {image,video,audio}` | tylko dla `nasa` — rodzaj materiału |
| `--ile ILE` | limit liczby wyników |

Format wyniku (JSON, lista obiektów): `tytul`, `autor`, `licencja`, `strona` (URL strony
źródłowej, dla poświadczenia/podpisu), `plik` (bezpośredni URL do pliku albo miniatury dla wideo,
patrz przepis 4), `zrodlo` (nazwa serwisu pochodzenia w obrębie Openverse: `flickr`, `freesound`
itd.).

## 4. Przepisy krok po kroku (przetestowane na serwerze, 28.09.2026)

### Przepis 1 — zdjęcie z licencją dopuszczającą użycie komercyjne (Openverse)

```bash
stock-szukaj openverse-obrazy "forest" --komercyjne --ile 2
```
**Wynik potwierdzony testem:** dwie pozycje z Flickr, licencje `by-sa 2.0` i `by 2.0` — obie
dopuszczają użycie komercyjne (wymagają tylko atrybucji, `by-sa` dodatkowo tej samej licencji dla
pochodnych). Pole `plik` to bezpośredni link do obrazu w pełnej rozdzielczości podglądowej.

### Przepis 2 — to samo zapytanie BEZ `--komercyjne`: pojawiają się licencje niekomercyjne

```bash
stock-szukaj openverse-obrazy "forest" --ile 3
```
**Wynik potwierdzony testem:** licencje `by-nc-nd 2.0`, `by-nc-sa 2.0`, `by-sa 2.0` — **dwie z
trzech zawierają `nc` (non-commercial)**, niedopuszczalne dla materiału klienta biznesowego.
**Kluczowy wniosek: zawsze dodawaj `--komercyjne` przy szukaniu materiału do projektu
komercyjnego** — bez tej flagi wynik może zawierać pozycje, których nie wolno użyć, i program
**nie ostrzega o tym w żaden sposób**, po prostu zwraca to, o co poproszono.

### Przepis 3 — dźwięk z Openverse (agregacja z Freesound)

```bash
stock-szukaj openverse-audio "rain ambience" --komercyjne --ile 2
```
**Wynik potwierdzony testem:** dwie pozycje z `freesound`, licencja `cc0 1.0` (domena publiczna —
brak jakichkolwiek ograniczeń, nawet atrybucji), `plik` wskazuje bezpośrednio na plik `.mp3`
podglądowy hostowany przez Freesound (`cdn.freesound.org/previews/...`) — do pełnej jakości może
być potrzebne pobranie z oryginalnego serwisu (`strona`), jeśli plik podglądowy jest kompresowany.

### Przepis 4 — materiał NASA: zdjęcie i wideo (różne pole `plik`)

```bash
stock-szukaj nasa "apollo 11" --typ image --ile 2
stock-szukaj nasa "apollo 11" --typ video --ile 1
```
**Wynik potwierdzony testem:** dla `--typ image` pole `plik` to bezpośredni link do zdjęcia
(`.jpg`); dla `--typ video` pole `plik` wskazuje na **miniaturę JPG wideo**, NIE na sam plik
wideo — trzeba przejść pod adres ze `strona` (np. `https://images.nasa.gov/details/...`), żeby
znaleźć faktyczny plik wideo do pobrania. **Pułapka: nie zakładaj, że pole `plik` dla wyników
wideo NASA to gotowy do pobrania plik multimedialny** — dla `nasa`+`video` to zawsze miniatura.
Licencja we wszystkich wynikach NASA: stały tekst `"NASA - zwykle domena publiczna, sprawdz
pozycje"` — hedge świadomie wbudowany w narzędzie (NASA ma nieliczne wyjątki od domeny
publicznej, np. materiały partnerskie) — **zawsze zweryfikuj konkretną pozycję pod adresem
`strona` przed użyciem w materiale klienta**, nie polegaj wyłącznie na tym ogólnym komunikacie.

### Przepis 5 — Jamendo bez klucza API: czytelny komunikat, nie cichy błąd

```bash
stock-szukaj jamendo piano
```
**Wynik potwierdzony testem:** `Brak JAMENDO_CLIENT_ID - zaloz bezplatny klucz na
https://devportal.jamendo.com i ustaw zmienna.`, kod wyjścia **1** — zgodnie z ogólną zasadą
serwera dla programów wymagających klucza API: komunikat jasno mówi, czego brakuje i skąd to
wziąć, program **nie próbuje** wykonać zapytania bez klucza ani nie zwraca mylącego pustego
wyniku. **Nie wykonano w tej sesji z braku klucza** — jeśli zadanie faktycznie wymaga Jamendo,
ustaw zmienną `JAMENDO_CLIENT_ID` (albo `JAMENDO_CLIENT_ID_FILE` wskazujący plik z kluczem,
zgodnie z ogólną konwencją serwera) przed wywołaniem; nigdy nie wypisuj wartości klucza w logu
zadania.

### Przepis 6 — zapytanie bez wyników: pusta lista, nie błąd

```bash
stock-szukaj openverse-obrazy "asdfqwzxnonexistentquery12345" --ile 2
```
**Wynik potwierdzony testem:** `[]` — poprawny, pusty JSON, kod wyjścia 0. Program odróżnia
„brak wyników" (poprawne zapytanie, nic nie znaleziono) od błędu (zły klucz, zła nazwa źródła) —
w automatyzacji agenta sprawdzaj `len(wynik) == 0` jako osobny, prawidłowy przypadek, nie jako
awarię.

### Przepis 7 — walidacja nazwy źródła przez argparse

```bash
stock-szukaj zlybackend "test"
```
**Wynik potwierdzony testem:** czytelny błąd argparse: `error: argument zrodlo: invalid choice:
'zlybackend' (choose from 'openverse-audio', 'openverse-obrazy', 'nasa', 'jamendo')`, kod wyjścia
**2** (konwencja argparse: błąd parsowania argumentów = 2, różny od błędów logiki programu jak w
przepisie 5, które kończą się kodem 1) — przydatne rozróżnienie przy automatycznej obsłudze
błędów w skrypcie agenta.

### Przepis 8 — `--ile` precyzyjnie ogranicza liczbę wyników

```bash
stock-szukaj openverse-obrazy "mountain" --komercyjne --ile 1 | grep -c '"tytul"'
stock-szukaj openverse-obrazy "mountain" --komercyjne --ile 5 | grep -c '"tytul"'
```
**Wynik potwierdzony testem:** dokładnie **1** i **5** pozycji odpowiednio — `--ile` to twardy
limit, nie sugestia; przydatne do kontrolowania kosztu/czasu zapytania i objętości wyniku
przekazywanego dalej w automatyzacji agenta.

### Przepis 9 — `nasa` bez `--typ`: przeszukuje wszystkie rodzaje materiału naraz

```bash
stock-szukaj nasa "moon landing" --ile 2
```
**Wynik potwierdzony testem:** zwrócił trafne wyniki bez podawania `--typ` — domyślnie NASA
Image and Video Library jest przeszukiwana bez zawężania do jednego rodzaju materiału; użyj
`--typ` (przepis 4) tylko wtedy, gdy zadanie faktycznie wymaga konkretnie zdjęcia ALBO wideo, nie
obu naraz.

### Przepis 10 — zapytanie z polskimi znakami diakrytycznymi

```bash
stock-szukaj openverse-obrazy "las jesienią" --komercyjne --ile 2
```
**Wynik potwierdzony testem:** poprawne wyniki z polskimi tytułami zachowanymi w UTF-8 ("Las
jesienią w Nienawiszczu", autor Artur Mikut, licencja `by-sa 4.0`, źródło **Wikimedia Commons** —
dodatkowe źródło agregowane przez Openverse, niewidoczne w prostszych zapytaniach angielskich
wcześniej w tym skillu), adresy plików z poprawnym kodowaniem procentowym polskich znaków w URL
(`Las_jesieni%C4%85...`). **Wniosek: zapytania po polsku działają w pełni poprawnie** — warte
wykorzystania przy szukaniu materiału o polskiej tematyce/nazwach własnych (miejscowości,
wydarzenia), gdzie angielskie tłumaczenie zapytania dałoby gorsze, mniej trafne wyniki.

### Przepis 11 — zapytanie wieloczłonowe

```bash
stock-szukaj openverse-audio "piano jazz" --komercyjne --ile 1
```
**Wynik potwierdzony testem:** trafny wynik zawierający oba słowa zapytania w tytule ("TOMORROW-
piano jazz version") — zapytanie wieloczłonowe działa jak wyszukiwanie pełnotekstowe (dopasowanie
częściowe/rankingowe), nie wymaga dokładnej frazy w cudzysłowie po stronie API (cudzysłów w
przykładach tego skilla to tylko ochrona przed rozbiciem frazy przez powłokę, nie składnia
wyszukiwania).

### Przepis 12 — typowy czas odpowiedzi

```bash
time stock-szukaj openverse-obrazy "ocean" --komercyjne --ile 3 > /dev/null
```
**Wynik potwierdzony testem:** **2,4 s** rzeczywistego czasu dla typowego zapytania — dominuje
czas odpowiedzi zewnętrznego API (sam skrypt zużył **0,098 s** czasu CPU), nie obciążenie
lokalnego CPU serwera. Przy planowaniu automatyzacji z wieloma zapytaniami pod rząd licz się z
rzędem kilku sekund NA ZAPYTANIE, nie z natychmiastową odpowiedzią jak przy programach czysto
lokalnych w innych skillach tej partii.

### Przepis 13 — pełny cykl: wyszukanie, pobranie, sprawdzenie, że plik NIE niesie metadanych licencji

```bash
curl -sL -o pobrany.jpg "https://upload.wikimedia.org/wikipedia/commons/4/4a/Las_jesieni%C4%85_w_Nienawiszczu.jpg"
magick identify pobrany.jpg
exiftool -Artist -Copyright pobrany.jpg
```
**Wynik potwierdzony testem:** plik pobrany poprawnie (414 707 B, JPEG 1278×923), ale
`exiftool -Artist -Copyright` **nie zwrócił żadnej wartości** dla tych pól — plik z Wikimedia
Commons **nie niesie w sobie** metadanych autora/licencji mimo że strona źródłowa je podaje.
**Wniosek krytyczny: `stock-szukaj` zwraca `autor`/`licencja`/`strona` jako dane TEKSTOWE w JSON,
nie jako coś zapisanego w samym pliku** — agent musi **osobno zachować** te trzy pola (np. w
towarzyszącym pliku tekstowym/arkuszu obok materiału, albo dopisać je do EXIF przez `exiftool
-Artist="..." -Copyright="..."` po pobraniu) przy każdym użyciu materiału w projekcie klienta,
inaczej informacja o wymaganej atrybucji zostanie utracona w chwili, gdy sam plik trafi dalej bez
towarzyszącego kontekstu z wyniku wyszukiwania.

## 5. Jakość, licencje, limity, pułapki

**Słownik licencji Creative Commons napotkanych w testach tego skilla** (przydatny do szybkiej
oceny pozycji bez każdorazowego sprawdzania na stronie licencji): `cc0` — domena publiczna, zero
ograniczeń, nawet atrybucja niewymagana; `by` — wymaga tylko podania autora; `by-sa` — wymaga
autora ORAZ udostępnienia pochodnej na tej samej licencji; `by-nc*` (`by-nc`, `by-nc-sa`,
`by-nc-nd`) — **zawiera „nc" (non-commercial)**, niedopuszczalne dla materiału klienta
biznesowego niezależnie od pozostałych liter w skrócie; `by-nd` — zakaz tworzenia utworów
pochodnych (można użyć materiału w całości, nie można go modyfikować). Flaga `--komercyjne`
(przepisy 1-2) filtruje dokładnie pod kątem obecności `nc` w skrócie licencji.

- **`--komercyjne` nie działa tak samo dla wszystkich źródeł**: ma pełny efekt dla
  `openverse-*` (przepisy 1-2), jest **nieistotne** dla `nasa` (materiał i tak zwykle domena
  publiczna, flaga nie zmienia zapytania) i nie ma zastosowania do `jamendo` w trybie
  bezpłatnym — rejestr programu wprost zaznacza: „Jamendo zwraca też licencje NC — do użytku
  komercyjnego potrzebna płatna licencja Jamendo Licensing", czyli **nawet wynik Jamendo z
  pozoru wolny wymaga osobnej, płatnej licencji do użycia komercyjnego** — nie traktuj samej
  obecności utworu w Jamendo jako dowodu, że jest darmowy do użycia biznesowego.
- **Zawsze czytaj pole `licencja` KAŻDEJ pozycji z osobna** — to najważniejsza zasada pracy z tym
  narzędziem; nie ma jednego, uniwersalnego statusu prawnego dla całego wyniku wyszukiwania.
- **Pole `plik` dla wideo NASA to miniatura, nie plik wideo** (przepis 4) — zawsze idź przez
  `strona` dla materiału wideo.
- **Wydajność**: zapytania trwają pojedyncze sekundy (zależnie od odpowiedzi zewnętrznego API) —
  nie ma potrzeby `nice`/`flock`, to nie jest obciążenie CPU tego serwera.
- **Limity zewnętrznych API**: Openverse/NASA/Jamendo mogą mieć własne limity zapytań na
  godzinę/dzień — przy dużej liczbie wyszukiwań w krótkim czasie licz się z możliwym
  throttlingiem (nietestowane w tej sesji, pojedyncze zapytania nie napotkały limitu).

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **`curl`/`wget`** — pobranie faktycznego pliku spod adresu `plik`/`strona` po znalezieniu
  właściwej pozycji (przez pośrednika sieciowego w piaskownicy agenta).
- **`exiftool`** — sprawdzenie metadanych pobranego pliku (czy zawiera już wbudowane informacje o
  autorze/licencji, warte zachowania przy dalszej obróbce).
- **`ffmpeg9`/`magick`** — dalsza obróbka pobranego materiału (przycięcie, konwersja formatu,
  dopasowanie do materiału klienta).
- **`ia`** (towarzyszące narzędzie w tym samym katalogu `stock-api`, osobne polecenie od
  `stock-szukaj`, w PATH jako `/danaco-nexus/danaco-programs/bin/ia`) — pełny klient Internet Archive
  (potwierdzone `ia --help`: podkomendy do wyszukiwania, pobierania, przesyłania zasobów),
  przydatny gdy potrzebny jest materiał archiwalny (stare nagrania, dokumenty, skany) spoza
  trzech źródeł objętych tym skillem — np. `ia search 'collection:nasa AND title:apollo'` albo
  `ia download IDENTYFIKATOR --glob='*.mp3'` (składnia z rejestru programu, nietestowana osobno w
  tej sesji, bo `ia` to inny program niż przedmiot tego skilla — sprawdź jego własne `--help` przy
  faktycznym użyciu).
- **Weryfikacja wyniku**: sprawdzenie pola `licencja` PRZED pobraniem (nie po), kod HTTP przy
  faktycznym pobraniu pliku spod `plik` (200 = plik istnieje pod tym adresem), zachowanie `strona`
  i `autor` razem z pobranym plikiem jako dowód poświadczenia licencji na wypadek późniejszej
  weryfikacji (np. przy reklamacji dotyczącej praw autorskich materiału użytego w projekcie
  klienta).

## 6a. Scenariusz złożony: komplet materiałów do jednego projektu klienta

Typowe zadanie agenta to nie pojedyncze zapytanie, tylko skompletowanie kilku różnych materiałów
do jednego projektu (np. strona/wideo promocyjne firmy). Złożenie z niezależnie zweryfikowanych
elementów tego skilla:

```bash
# zdjecie tla - tylko licencje komercyjne
stock-szukaj openverse-obrazy "nowoczesne biuro" --komercyjne --ile 5 > kandydaci-zdjecie.json
# podklad dzwiekowy do wideo
stock-szukaj openverse-audio "ambient corporate" --komercyjne --ile 5 > kandydaci-audio.json
# ewentualny materiał historyczny/kontekstowy
stock-szukaj nasa "earth from space" --typ image --ile 3 > kandydaci-nasa.json
```
Trzy niezależne wywołania, każde z osobnym plikiem wyniku do dalszej selekcji (przez agenta albo
do przedstawienia człowiekowi do wyboru) — każde zajmuje rząd 2-3 sekund (przepis 12), więc komplet
trzech zapytań to wciąż niecałe 10 sekund, dużo poniżej limitu `run_program`. **Zawsze zapisuj
wynik do pliku JSON zamiast tylko wypisywać na ekran**, jeśli dalszy krok ma automatycznie
wybrać/pobrać konkretną pozycję ze zbioru kandydatów — łatwiej sparsować zapisany plik niż
przechwytywać wyjście z pamięci między krokami skryptu.

## 7. Programy z kluczem API

`jamendo` wymaga zmiennej `JAMENDO_CLIENT_ID` (bezpłatny klucz z
`https://devportal.jamendo.com`) — zgodnie z ogólną zasadą serwera: klucz ze zmiennej
środowiskowej, z pliku wskazanego zmienną `JAMENDO_CLIENT_ID_FILE`, albo z
`/etc/danaco/klucze/jamendo`; agent nigdy nie wypisuje wartości klucza w logu ani wyniku zadania.
Bez klucza przetestowano w tej sesji wszystko, co się dało (parsowanie argumentów, komunikat
błędu przy braku klucza — przepis 5) — samo wyszukiwanie w Jamendo oznacz jako **nie wykonano —
brak klucza**, dopóki zadanie nie dostarczy `JAMENDO_CLIENT_ID`. `openverse-*` i `nasa` **nie
wymagają żadnego klucza** — działają od razu.

## 7a. Sieć

Zapytania idą do zewnętrznych API (Openverse, NASA, Jamendo) — sprawdzone 02.10.2026 z konta admin
(~1,2 s na zapytanie). Program używa `httpx`, który respektuje `HTTPS_PROXY`; jeśli zapytania nie
przechodzą, sprawdź obecność zmiennej przez `compgen -e | /usr/bin/grep -i proxy` (nie wypisuj
wartości środowiska) i dostępność `https://api.openverse.org`.

## 8. Licencja

`stock-szukaj`: narzędzie **wewnętrzne Danaco**, bez osobnej licencji open source do
rozpowszechniania. Materiały zwracane przez wyszukiwarkę podlegają **licencji wskazanej przy
każdej pozycji z osobna** (Creative Commons w różnych wariantach, domena publiczna NASA, warunki
Jamendo) — nigdy nie traktuj samego faktu znalezienia materiału tym narzędziem jako dowodu, że
jest wolny do dowolnego użycia; zawsze sprawdź konkretną licencję konkretnej pozycji przed
wykorzystaniem w materiale klienta.
