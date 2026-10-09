---
name: beets
description: "Porządkuje bibliotekę muzyczną (polecenie `beet`, beets 2.14) — import plików audio do jednolitej struktury katalogów, poprawa/uzupełnienie znaczników (artysta, album, gatunek, numer utworu), zmiana nazw plików według szablonu, wyszukiwanie i masowa edycja metadanych, baza SQLite całej kolekcji. Sięgaj po ten skill, gdy trzeba uporządkować zbiór utworów/podkładów — ujednolicić nazwy plików i katalogów, poprawić/dopisać znaczniki ID3/Vorbis, przeszukać kolekcję zapytaniem, albo masowo zmienić metadane. Wyzwalacze: „uporządkuj muzykę\", „popraw tagi ID3\", „zmień nazwy plików audio wg wzoru\", „baza metadanych kolekcji\". Dopasowanie do MusicBrainz wymaga sieci; bez niej import `-A` (as-is)."
---

# beets — zarządzanie biblioteką muzyczną (polecenie `beet`)

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

`beets` (polecenie `beet`, wersja 2.14.1) to menedżer biblioteki muzycznej: importuje pliki audio do
jednej, spójnie zorganizowanej struktury katalogów (domyślnie `Wykonawca/Album/NumerTytuł.rozszerzenie`),
zapisuje metadane do wewnętrznej bazy SQLite ORAZ do samych plików (ID3/Vorbis), a potem pozwala
przeszukiwać, filtrować i masowo edytować kolekcję poleceniami zbliżonymi do zapytań (`beet list
artist:...`, `beet modify ...`). Środowisko Python: `/danaco-nexus/danaco-programs/dzwiek/beets/srodowisko`
(Python 3.12.14), wtyczka domyślna `musicbrainz`.

**Mocne strony:**
- **Import z dopasowaniem do MusicBrainz** — rozpoznaje utwór po tagach/nazwie i uzupełnia brakujące/
  błędne dane (pisownia wykonawcy, rok, numer utworu). Wymaga sieci.
- **Import bez sieci (`-A`)** — dla materiału własnego/niepublicznego (podkłady, nagrania klienta),
  gdzie MusicBrainz i tak nic nie znajdzie; zachowuje istniejące tagi bez prób internetowych.
- **Język zapytań** do filtrowania (`beet list artist:X year:2020..2023`) i masowej edycji
  (`beet modify`) — szybszy niż tagowanie pliku po pliku.
- **Reorganizacja nazw wg szablonu** — konfigurowalny `directory`/`paths` stosowany przy imporcie.

**Kiedy NIE używać i czym zastąpić na tym serwerze:**
- **Wykrywanie duplikatów po treści dźwiękowej** — plugin `chroma` NIE działa (`ModuleNotFoundError:
  No module named 'acoustid'` — brak `pyacoustid` w środowisku, mimo że `fpcalc` jest w systemie).
  Użyj bezpośrednio `fpcalc` (skill `fpcalc`) i porównaj odciski ręcznie/skryptem.
- **Edycja/miks samego dźwięku** (głośność, efekty, cięcie) — `sox`/`ffmpeg`/`python-dzwiek`; `beets`
  operuje tylko na metadanych i organizacji plików, nie modyfikuje sygnału.
- **Transkodowanie formatu** — `ffmpeg`; plugin `convert` beets to i tak nakładka na `ffmpeg`.
- **Identyfikacja jednego nagrania bez budowania biblioteki** — `fpcalc` + zapytanie do AcoustID
  jest prostsze niż pełny import.

## 2. Ścieżki na serwerze

| Element | Ścieżka |
|---|---|
| Polecenie | `beet` → dowiązanie `/danaco-nexus/danaco-programs/bin/beet` → `/danaco-nexus/danaco-programs/dzwiek/beets/srodowisko/bin/beet` |
| Środowisko Python | `/danaco-nexus/danaco-programs/dzwiek/beets/srodowisko` (Python 3.12.14) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/dzwiek.json`, dział `dzwiek` (polecenie `beet`) |

`beet version` → `beets version 2.14.1`, `plugins: musicbrainz`. W pakiecie są też m.in. `duplicates`, `missing`, `ftintitle`, `scrub`, `zero`, `fetchart`, `embedart`, `replaygain`, `lastgenre`, `convert` (włączasz w `plugins:`). Praca bez okna, CPU; offline w trybie
`-A`, sieć tylko do MusicBrainz.

## 3. Pliki tymczasowe, cache i izolacja konfiguracji — KLUCZOWE

- **Nie polegaj na domyślnym configu `~/.config/beets/config.yaml`** — `~` jest zamknięty (0750 od
  29.09.2026), a różne zadania mieszałyby biblioteki. **Zawsze `-c ŚCIEŻKA`** z configiem w katalogu
  zadania/`$TMPDIR`, wskazującym `directory` (docelowe pliki) i `library` (baza) tam, nie w `~`.
- **`$TMPDIR` = `/danaco-nexus/danaco-cache/konta/admin/tmp`** na próby; wynik (uporządkowana biblioteka) do katalogu
  projektu.
- **`import: copy: yes`** kopiuje pliki do `directory` (nie przenosi oryginałów) — bezpieczne na
  próbach; `move` przeniósłby oryginały. Import tworzy też kopie zapasowe bazy przy migracjach schematu
  (widoczne w logu: `Created database backup ...`).
- Środowisko Python ma własne katalogi; nie kieruj ich do `~`. Jeśli w sesji brakuje zmiennych cache,
  `. /etc/profile.d/51-danaco-cache.sh`.

## 4. Przegląd poleceń i opcji

**Opcje globalne:** `-c CONFIG` (config), `-l LIBRARY` (baza), `-d DIRECTORY` (katalog docelowy),
`-p PLUGINS`/`-P DISABLED` (włącz/wyłącz wtyczki), `--format-item`/`--format-album` (własny format
wypisu), `-v`/`-vv` (więcej logu).

**Polecenia** (skróty w nawiasach): `import (imp, im)` — import nowej muzyki (`-A` as-is bez sieci);
`list (ls)` — zapytanie do biblioteki; `modify (mod)` — zmiana pól metadanych; `move (mv)` — przenieś/
kopiuj wg szablonu; `remove (rm)` — usuń z biblioteki; `update (upd, up)` — odśwież bazę po zmianach
plików; `write` — zapisz tagi z bazy do plików; `stats` — statystyki; `fields` — dostępne pola zapytań;
`config` — pokaż/edytuj konfigurację; `version`; `help COMMAND` — szczegóły.

## 5. Przepisy krok po kroku (przetestowane)

Przed pracą: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh; export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`.
Próby: `$TMPDIR/beets/`. Config testowy `beets.yaml` z `directory`/`library` w `$TMPDIR`.

### Przepis 1 — config izolowany per zadanie — ZWERYFIKOWANE (struktura)
```yaml
# beets.yaml
directory: /danaco-nexus/danaco-cache/konta/admin/tmp/beets/biblioteka
library:   /danaco-nexus/danaco-cache/konta/admin/tmp/beets/biblioteka.db
import:
  copy: yes       # kopiuj do directory, nie przenoś oryginałów
  write: yes      # zapisuj tagi też do plików, nie tylko do bazy
  autotag: no     # bez prób łączenia z MusicBrainz (offline)
```
Config wskazuje bazę i katalog docelowy w `$TMPDIR`, nie w `~`. `copy: yes` chroni oryginały;
`autotag: no` (równoważne `-A` przy imporcie) wyłącza sieć. Zweryfikowano, że taki config działa dla
importu offline. Zawsze podawaj go przez `-c beets.yaml` — bez tego beets szuka configu w `~`.

### Przepis 2 — import offline (`-A`, as-is) — ZWERYFIKOWANE
```bash
beet -c beets.yaml import -A zrodlo/
```
Zweryfikowano na pliku MP3 z tagami (title/artist/album): import bez sieci, plik trafił do
`biblioteka/Danaco/Test/00 Proba.mp3` (domyślny szablon `Wykonawca/Album/NumerTytuł`). W logu pojawiają
się `Created database backup ...` przy migracji schematu bazy — to normalne. `-A` całkowicie pomija
MusicBrainz, więc nadaje się do podkładów/nagrań własnych, których publiczna baza i tak nie zna.

### Przepis 3 — zapytanie do biblioteki (`list`) — ZWERYFIKOWANE
```bash
beet -c beets.yaml list                       # wszystko
beet -c beets.yaml list artist:Danaco         # filtr po wykonawcy
```
Zweryfikowano: `beet list` zwrócił `Danaco - Test - Proba`. Zapytania to pary `pole:wartość`
(patrz sekcja 5a); bez pola szuka we wszystkich polach tekstowych. To najczęstsze polecenie —
sprawdzenie, co jest w bibliotece i wybór podzbioru do dalszych operacji (`modify`/`move`/`remove`).

### Przepis 4 — statystyki kolekcji (`stats`) — ZWERYFIKOWANE
```bash
beet -c beets.yaml stats
```
Zweryfikowano: `Tracks: 1`, `Total time: 1.0 seconds`, `Artists: 1`, `Albums: 1`, przybliżony rozmiar.
Szybki przegląd rozmiaru kolekcji; z zapytaniem (`beet stats artist:X`) liczy statystyki podzbioru —
przydatne do raportu „ile mamy materiału danego wykonawcy/gatunku".

### Przepis 5 — masowa zmiana metadanych (`modify`) — SPRAWDZONE (4a)
```bash
beet -c beets.yaml modify album:Test genres="Podkład"     # pole „genres” w beets 2.14
beet -c beets.yaml modify -a albumartist="Danaco" album:Test   # -a: pole albumu, nie utworu
```
`modify` zmienia pola dla WSZYSTKICH pasujących do zapytania rekordów naraz i pyta o potwierdzenie
(chyba że `-y`). To siła beets: jedna komenda zamiast edycji tagu w każdym pliku. `-a` celuje w pola
albumu (albumartist, year), bez `-a` w pola utworu (title, track). Zawsze najpierw `list` z tym samym
zapytaniem, żeby zobaczyć, co zostanie zmienione.

### Przepis 6 — zapis tagów z bazy do plików (`write`) — WZORZEC
```bash
beet -c beets.yaml write album:Test
```
`beets` trzyma metadane w bazie SQLite; `write` wypisuje je do samych plików (ID3/Vorbis), by były
widoczne w innych odtwarzaczach. Przy `import: write: yes` (przepis 1) dzieje się to automatycznie
przy imporcie; `write` jawnie synchronizuje po `modify`. Odwrotność to `update` (czyta zmiany z plików
z powrotem do bazy).

### Przepis 7 — reorganizacja plików wg szablonu (`move`) — WZORZEC
```bash
beet -c beets.yaml move album:Test            # przenieś wg directory/paths z configu
beet -c beets.yaml move -c album:Test         # -c: kopiuj zamiast przenosić
```
`move` stosuje szablon ścieżki (`paths` w configu) do już zaimportowanych plików — użyteczne po zmianie
szablonu albo po `modify`, gdy nazwy katalogów powinny się zaktualizować. `-c` kopiuje (bezpieczniej na
próbach). Domyślny szablon to `$albumartist/$album/$track $title`.

### Przepis 8 — odświeżenie bazy po zewnętrznej zmianie plików (`update`) — WZORZEC
```bash
beet -c beets.yaml update
```
Gdy tagi plików zmieniono poza beets (innym edytorem), `update` wczytuje je z powrotem do bazy, żeby
zapytania i statystyki były aktualne. Przeciwieństwo `write`. Bez `update` baza i pliki mogą się
rozjechać po ręcznej edycji.

### Przepis 9 — import z dopasowaniem MusicBrainz (sieć) — WZORZEC
```bash
beet -c beets.yaml import zrodlo/             # BEZ -A: interaktywne dopasowanie do MusicBrainz
```
Bez `-A` beets pyta MusicBrainz o dopasowanie i proponuje poprawione metadane (interaktywnie: apply/
skip/…). Wymaga sieci przez pośrednika piaskownicy. Dla materiału publicznego (komercyjne albumy) daje
poprawną pisownię, rok, numery — dla podkładów/nagrań własnych nic nie znajdzie, więc wtedy `-A`.

### Przepis 10 — dostępne pola zapytań (`fields`) — WZORZEC
```bash
beet -c beets.yaml fields
```
Wypisuje wszystkie pola, po których można filtrować i formatować. Zweryfikowano, że lista zaczyna się
od `Item fields:` i zawiera m.in. `album`, `albumartist`, `albumartist_sort`, `added`, `acoustid_id`
oraz dalej `title`, `artist`, `year`, `genre`, `track`, `bitrate`, `format`, `path`. To słownik do
budowania zapytań (przepis 3) i formatów wypisu (`--format-item`). Sprawdź je, zanim napiszesz złożone
zapytanie — łatwo pomylić `artist` (utworu) z `albumartist` (albumu), a to różne pola dające różne
wyniki filtrowania. `beet -c beets.yaml config` (zweryfikowane) pokazuje scalony, efektywny config —
pierwsza rzecz do sprawdzenia, gdy pliki lądują nie tam, gdzie chcesz.

### Przepis 11 — własny format wypisu (`--format-item`) — WZORZEC
```bash
beet -c beets.yaml list --format-item '$year | $artist - $title [$format $bitrate]'
```
`--format-item` steruje tym, co i jak beets wypisuje — do raportu, eksportu do CSV (przez `|`), albo
szybkiego przeglądu wybranych pól. Zmienne to nazwy pól z `fields` (przepis 10). Analogicznie
`--format-album` dla poziomu albumów.

### Przepis 12 — wtyczki i brak `chroma` — WZORZEC
```bash
beet -c beets.yaml -p convert ...             # włącz wtyczkę doraźnie
# chroma (odcisk akustyczny) NIE działa: brak modułu 'acoustid'
```
Wtyczki włączasz w configu (`plugins:`) albo doraźnie `-p`. **`chroma` na tym serwerze pada**
(`ModuleNotFoundError: acoustid`) — do wykrywania duplikatów po dźwięku użyj `fpcalc` bezpośrednio.
`musicbrainz` jest domyślnie aktywna. Wyłączasz wtyczkę przez `-P`.

## 4a. Porządkowanie bałaganu – przepis sprawdzony end-to-end (02.10.2026)

Materiał: 6 plików z typowymi wadami – ten sam utwór dwa razy (MP3 + kopia) i trzeci raz w FLAC,
wykonawca raz małymi literami, „feat.” w polu wykonawcy, brak numeru, roku i gatunku, gatunek pisany
„folk”/„Folk”, dwa albumy wrzucone do jednego katalogu.

**Wiedza: co to jest „uporządkowana biblioteka”** (kryteria odbioru):
- jeden zapis `albumartist` na album (wielkość liter, „The”, polskie znaki) – inaczej album rozpada się
  na kilka katalogów;
- `artist` utworu bez „feat.” (gość w tytule lub osobnym polu) – inaczej każdy gość tworzy „nowego
  wykonawcę”;
- każdy utwór ma `track` i `tracktotal`, `year`, `genres`; brak pustych wartości `0`/`0000`;
- brak duplikatów (ten sam utwór w kilku plikach) – zostaje wersja najlepszej jakości (FLAC > MP3 320 >
  MP3 128);
- tagi zapisane w plikach (inne odtwarzacze, odtworzenie bazy), nazwy plików zgodne z szablonem.

**Krok 1 – źródło: jeden album = jeden katalog.** Import grupuje pliki **po katalogach**. Sprawdzone:
dwa albumy w jednym katalogu + `import -A -q` → „Podkład 1” (Studio Danaco) trafił do albumu
„Pieśni Mazowsza” jako utwór Kapeli Wiślanej. Opcja `-g` (dziel katalog wg tagów) podzieliła z kolei
jeden album na trzy katalogi (`kapela wiślana`, `Kapela Wiślana`, `Kapela Wiślana feat. Ola`) –
wielkość liter i „feat.” rozbijają grupowanie. Najpewniej: rozłóż pliki do katalogów albumów przed
importem (np. skryptem po tagu `album` z `ffprobe`), utwory luzem importuj z `-s` (singletony).

**Krok 2 – import z wtyczkami porządkującymi:**
```yaml
# beets.yaml (fragment)
plugins: duplicates missing info ftintitle scrub
import: { copy: yes, write: yes, autotag: no, log: /ścieżka/import.log }
paths:
  default: $albumartist/$album%aunique{}/$track $title
  singleton: Single/$artist - $title
```
```bash
beet -c beets.yaml import -A -q z2/            # -q: bez pytań (w trybie -A i tak nic nie pyta)
```
`ftintitle` przeniósł gościa przy imporcie: `artist="Kapela Wiślana feat. Ola"` → `artist="Kapela
Wiślana"`, `title="Trzeci feat. Ola"`. Nie dodawaj `zero` bez listy pól – każdy `modify` wypisuje wtedy
„zero: no fields list to remove”.

**Krok 3 – audyt zapytaniami:**
```bash
beet -c beets.yaml duplicates -k title -k album -k albumartist -f '$format $bitrate $path'   # 2 × MP3 „Zażółć”
beet -c beets.yaml ls -f '$path' track:0          # brak numeru
beet -c beets.yaml ls -f '$title' year:0           # brak roku
beet -c beets.yaml ls -f '$title' 'genres::^$'     # brak gatunku (regex: pole::wyrażenie)
beet -c beets.yaml ls -a -f '$albumartist - $album ($year)'   # poziom albumów
```
`duplicates` bez `-k` szuka po identyfikatorach MusicBrainz – po imporcie `-A` (bez nich) nie znajduje
nic. W beets 2.14 pole gatunku to **`genres`** (`$genre` wypisuje się dosłownie jako „$genre”).

**Krok 4 – naprawa (każde `modify` najpierw jako `ls` z tym samym zapytaniem):**
```bash
beet -c beets.yaml modify -y artist="Kapela Wiślana" artist:"kapela wiślana"   # zapytania nie rozróżniają wielkości liter
beet -c beets.yaml modify -y genres="Folk" album:"Pieśni Mazowsza"
beet -c beets.yaml modify -y year=2021 tracktotal=3 album:"Pieśni Mazowsza"   # pola UTWORU, bez -a
beet -c beets.yaml modify -y track=3 title:Trzeci
```
Pułapki sprawdzone: `modify -a year=2021` zmienia tylko pole albumu – gdy album miał już 2021,
kończy się „No changes to make”, a utwory z `year 0` zostają bez roku; poprawiaj na poziomie utworów.
Bez `tracktotal` tag numeru zapisuje się jako `3/0`; z nim – `3/3`. `year 0` trafia do pliku jako
`date=0000` – uzupełnij rok; wyczyścić się go nie da (`modify year!` ustawia znowu 0, w pliku zostaje `date=0000` – sprawdzone). **`modify` od razu
przenosi pliki** zgodnie z szablonem (zmiana numeru = zmiana nazwy pliku); `-M` wyłącza przenoszenie.

**Krok 5 – usunięcie duplikatu bez kasowania przez beets:**
```bash
ID=$(beet -c beets.yaml ls -f '$id|$path' title:Zażółć format:MP3 | awk -F'|' '$2 ~ /\.1\.mp3$/{print $1}')
[ -n "$ID" ] || { echo "pusty ID – przerywam"; exit 1; }
D=$(beet -c beets.yaml ls -f '$path' id:$ID)
beet -c beets.yaml remove -f id:$ID && rm "$D"        # beets usuwa z bazy, plik idzie do kosza przez rm
```
**Pułapka krytyczna (wydarzyła się w teście):** pusta zmienna w zapytaniu (`remove -f id:` gdy `$ID`
puste) = zapytanie bez warunku = **wszystkie** utwory. Baza została opróżniona w całości. Zawsze
sprawdzaj zmienną przed `remove`/`modify`. Nie używaj `remove -d` – kasuje pliki trwale, z pominięciem
kosza `/danaco-nexus/danaco-trash`.

**Odtworzenie bazy z plików** (dlatego `write: yes` jest obowiązkowe): po utracie bazy
```bash
beet -c beets.yaml import -A -q -C -W biblioteka/    # -C: nie kopiuj, -W: nie zapisuj tagów
```
przywróciło wszystkie 6 utworów z poprawionymi numerami, latami i ścieżkami.

**Krok 6 – kontrola:** `beet ls -f '$albumartist|$artist|$track/$tracktotal|$title|$year|$genres'`,
`ffprobe -show_entries format_tags=artist,album_artist,track,date,genre plik` (tag w pliku = baza),
`find biblioteka -type f | sort` (brak `.1.mp3`, `00 `, katalogów-bliźniaków). Zapytanie po bazie
(5 utworów) trwa 0,5 s.

**MusicBrainz:** z konta z siecią serwis odpowiada (`curl … musicbrainz.org/ws/2/…` → HTTP 200).
Dopasowanie ma sens dla wydanych płyt; serwis ogranicza tempo do ~1 zapytania/s – duże kolekcje
importuj w tle. Materiał własny (podkłady, nagrania klienta) – zawsze `-A`.

## 5a. Interpretacja: baza, biblioteka i język zapytań

Trzeba rozumieć dwoiste przechowywanie danych w beets, bo z niego wynikają najczęstsze nieporozumienia.
Metadane żyją w DWÓCH miejscach: w bazie SQLite (`library`) i w tagach samych plików (ID3 dla MP3,
Vorbis dla FLAC/OGG). Baza jest „prawdą" beets — zapytania, statystyki i `modify` działają na niej.
`write` przepisuje bazę → pliki, `update` przepisuje pliki → bazę. Jeśli po ręcznej edycji tagu poza
beets baza go nie „widzi", to nie błąd — trzeba `update`. Jeśli inny odtwarzacz nie widzi zmiany
zrobionej przez `modify`, brakuje `write` (albo `import: write: yes`).

Język zapytań: każdy argument po `list`/`modify`/`remove`/`move` to filtr. `pole:wartość` dopasowuje
pole (`artist:Danaco`), `pole:war1..war2` to zakres (`year:2020..2023`), sam tekst bez pola szuka we
wszystkich polach tekstowych, a wyrażenia można łączyć (kolejne argumenty to AND). Nazwy pól bierzesz
z `beet fields` (przepis 10). To ten sam język dla zapytań i dla formatów wypisu (`--format-item`),
więc raz nauczony działa wszędzie. Zapytanie zawsze najpierw przetestuj na `list`, zanim użyjesz go w
`modify`/`remove` — bo `modify album:Test` zmieni KAŻDY pasujący rekord, a `remove` usunie.

Struktura katalogów wyniku to szablon `paths`/`directory` z configu, wypełniany polami rekordu — stąd
`biblioteka/Danaco/Test/00 Proba.mp3` w teście (`$albumartist/$album/$track $title`). Zmiana szablonu
NIE przenosi automatycznie już zaimportowanych plików — do tego jest `move` (przepis 7). Numer `00`
bierze się z braku pola `track` w źródłowym pliku (tag numeru utworu pusty) — MusicBrainz albo ręczny
`modify track:1` by go uzupełnił.

## 5b. Szablony ścieżek i konfiguracja (rdzeń porządkowania)

Cała wartość beets jako „porządkowacza" bierze się z szablonów ścieżek. Klucz `directory` w configu to
korzeń biblioteki, a klucz `paths` mapuje typy rekordów na wzorce nazw względem tego korzenia.
Domyślnie `paths` to `default: $albumartist/$album/$track $title`, ale możesz go nadpisać, np.:
```yaml
directory: /danaco-nexus/danaco-cache/konta/admin/tmp/beets/biblioteka
paths:
  default: $albumartist/$album/$track $title
  singleton: Single/$artist - $title           # utwory bez albumu
  comp: Skladanki/$album/$track $title          # kompilacje (Various Artists)
```
Wzorce używają pól z `beet fields` poprzedzonych `$` (albo `${pole}` przy sklejaniu). beets ma też
funkcje szablonowe w składni `%funkcja{...}`: `%upper{}`, `%lower{}`, `%title{}` (kapitalizacja),
`%left{$title,20}` (przycięcie), `%if{warunek,tak,nie}`, `%aunique{}` (dopisek różnicujący albumy
o tej samej nazwie różnych wykonawców). Dzięki temu jednym wzorcem uzyskasz spójną, przewidywalną
strukturę dla całej kolekcji — i to jest właściwy powód, dla którego używa się beets zamiast ręcznego
przenoszenia plików: reguła nazewnictwa jest zapisana RAZ w configu i stosowana identycznie do każdego
importu.

Ważna zasada bezpieczeństwa nazw plików na tym serwerze: beets domyślnie „czyści" znaki niedozwolone
w nazwach (m.in. `/`, `:`) i potrafi zastępować spacje oraz obcinać zbyt długie ścieżki (opcje
`replace`, `asciify_paths`, `max_filename_length`). Dla polskich znaków w tagach zostaw je jako UTF-8
(nowoczesne systemy plików je obsługują); `asciify_paths: yes` włączaj tylko, gdy biblioteka ma trafić
na system nieradzący sobie z UTF-8 — inaczej niepotrzebnie zmieni „Kaczmarski" w „Kaczmarski" bez
diakrytyki. Sprawdzaj efekt szablonu na próbce PRZED masowym importem: zaimportuj kilka plików, obejrzyj
`find biblioteka -type f`, dostrój `paths`, a dopiero potem puść całość.

Konfigurację w każdej chwili zweryfikujesz poleceniem `beet -c beets.yaml config` (pokazuje scalony,
efektywny config — wartości z pliku plus domyślne). `beet config -d` pokazuje wartości domyślne, a
`beet config -p` — ścieżkę używanego pliku. To pierwszy krok diagnostyki „dlaczego pliki lądują nie
tam, gdzie chcę" — najczęściej odpowiedź jest w efektywnym `paths`/`directory`, nie w samym poleceniu
importu. Pamiętaj, że config podany przez `-c` NADPISUJE, ale i tak scala się z domyślnymi, więc nie
musisz przepisywać całości — wystarczą klucze, które zmieniasz.

## 6. Łączenie z innymi programami serwera

- **`fpcalc`** — odcisk akustyczny i wykrywanie duplikatów po dźwięku (zastępuje niedziałający plugin
  `chroma`).
- **`ffmpeg`/`sox`/`python-dzwiek`** — transkodowanie i edycja samego dźwięku (beets tego nie robi);
  plugin `convert` beets to nakładka na `ffmpeg`.
- **`sqlite3`** — bezpośredni wgląd w bazę `library` (zapytania SQL poza językiem beets), do audytu/
  eksportu; nie edytuj bazy ręcznie równolegle z beets.
- **`jq`/`--format-item`** — eksport metadanych do CSV/JSON dla raportu.
- **`bramka`** — beets to narzędzie do danych/plików, nie kod; ewentualny skrypt automatyzujący import
  (Python) przechodzi przez `bramka` jak każdy kod.
- **Weryfikacja wyniku:** `beet list`/`stats` po operacji, `find biblioteka -type f` (struktura), tagi
  w pliku wynikowym (`ffprobe`/`beet write` + odczyt).

## 7. Wydajność

- **Import `-A` (offline)** jest szybki (operacje na plikach + zapis do SQLite) — dla dużej kolekcji
  wąskim gardłem jest kopiowanie plików (`copy: yes`), nie sam beets.
- **Import z MusicBrainz** jest znacznie wolniejszy (zapytania sieciowe per album, z limitem tempa
  MusicBrainz) — planuj dużą kolekcję jako zadanie w tle; `-A` gdy dopasowanie niepotrzebne.
- **Zapytania/`modify`** są tanie (indeksowana baza SQLite) nawet dla dużych bibliotek.
- **`move`/`write`** na dużej kolekcji to I/O na wielu plikach — na dysku zajętym w 91–92% uważaj na
  `copy` (podwaja miejsce); rozważ `move` (przenosi) zamiast `copy`, gdy oryginały nie są potrzebne.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| import „wisi"/łączy się w nieskończoność offline | brak sieci, a `autotag` włączone (próba MusicBrainz) | `-A` albo `import: autotag: no` w configu |
| `ModuleNotFoundError: No module named 'acoustid'` (chroma) | brak `pyacoustid` w środowisku | użyj `fpcalc` bezpośrednio; nie licz na plugin chroma |
| beets pisze/czyta config z `~` → `Permission denied` | brak `-c`, domyślna lokalizacja w `~` (0750) | zawsze `-c ŚCIEŻKA` z configiem w `$TMPDIR`/projekcie |
| inny odtwarzacz nie widzi zmian z `modify` | zmiana tylko w bazie, nie w plikach | `beet write` (albo `import: write: yes`) |
| `list`/`stats` nie pokazują ręcznej zmiany tagu | plik zmieniony poza beets, baza nieodświeżona | `beet update` |
| pliki w złej strukturze po zmianie szablonu | szablon dotyczy nowych importów, nie starych | `beet move` (przepis 7) |
| numer utworu `00` w nazwie | puste pole `track` w źródle | `beet modify track:N` albo import z MusicBrainz |
| `modify`/`remove` zmieniło za dużo | zapytanie szersze niż zamierzone | najpierw `beet list` z tym samym zapytaniem; użyj węższych pól |

## 9. Checklista

1. Środowisko: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh; export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`.
2. **Config przez `-c`** z `directory`/`library` w `$TMPDIR`/projekcie, nie w `~`.
3. Import: `-A`/`autotag: no` offline; bez `-A` tylko z siecią (materiał publiczny).
4. `copy: yes` chroni oryginały na próbach; `move` gdy oryginały zbędne (miejsce na dysku).
5. Przed `modify`/`remove` — `list` z tym samym zapytaniem (co zostanie zmienione/usunięte).
6. Po `modify` — `write` (do plików); po ręcznej edycji plików — `update` (do bazy).
7. Duplikaty po dźwięku → `fpcalc` (chroma nie działa).
8. Zapytania i formaty: pola z `beet fields`; zakresy `year:a..b`.
9. Duża kolekcja z MusicBrainz → zadanie w tle (sieć, limit tempa).
10. Weryfikacja: `beet stats`/`list` + `find` struktury.

## 10. Ścieżka nauki

1. **Config i import offline.** Przepisy 1–2: izolowany `-c`, `-A`, struktura `Artist/Album/Track`.
   Zrozum `copy`/`write`/`autotag`.
2. **Baza vs pliki.** Sekcja 5a: dwoiste przechowywanie, `write` vs `update`. To źródło większości
   nieporozumień.
3. **Zapytania.** Przepisy 3, 10 i sekcja 5a: `pole:wartość`, zakresy, `fields`. Zawsze testuj na `list`.
4. **Masowa edycja.** Przepisy 5–7: `modify`, `write`, `move`. Siła beets to operacje na całym
   podzbiorze naraz — z zachowaniem ostrożności (najpierw `list`).
5. **MusicBrainz.** Przepis 9: kiedy warto (materiał publiczny), kiedy `-A` (własny). Koszt sieci.
6. **Format i eksport.** Przepis 11 (`--format-item`) do raportów/CSV.
7. **Granice i integracja.** Sekcja 1/6: `chroma` nie działa (→ `fpcalc`), dźwięk → `ffmpeg`/`sox`,
   baza → `sqlite3`. beets to metadane i organizacja, nie sygnał audio.

## Licencja

beets (polecenie `beet`): **MIT** — bez ograniczeń użycia komercyjnego. Dane z MusicBrainz są na licencji otwartej
(CC0 dla danych podstawowych); przy komercyjnym wykorzystaniu bazy sprawdź warunki MusicBrainz dla
danych rozszerzonych.
