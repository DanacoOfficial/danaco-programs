---
skill: beet
danaco-id: danaco-id-0488
program: beet
plik: references/porzadkowanie-biblioteki.md
temat: "Porządkowanie bałaganu w kolekcji: kryteria odbioru, grupowanie albumów, wtyczki, audyt zapytaniami, naprawa, odtworzenie bazy, szablony ścieżek"
---

# Porządkowanie biblioteki krok po kroku

## Kiedy czytać ten plik

Gdy kolekcja klienta ma typowe wady: różna pisownia wykonawcy, „feat.” w polu wykonawcy, brak numerów,
roku i gatunku, duplikaty w kilku formatach, kilka albumów w jednym katalogu — i trzeba ją doprowadzić
do stanu odbioru. Także przy projektowaniu szablonu ścieżek i po utracie bazy.

## Kryteria uporządkowanej biblioteki

- jeden zapis `albumartist` na album (wielkość liter, „The”, polskie znaki) — inaczej album rozpada się
  na kilka katalogów;
- `artist` utworu bez „feat.” — gość w tytule (wtyczka `ftintitle`);
- każdy utwór ma `track`, `tracktotal`, `year`, `genres`; brak wartości `0` i `0000`;
- brak duplikatów — zostaje wersja najlepszej jakości (FLAC > MP3 320 > MP3 128);
- tagi zapisane w plikach (`write: yes`), nazwy plików zgodne z szablonem.

## Krok 1 — jeden album, jeden katalog

Import grupuje pliki po katalogach. Dwa albumy w jednym katalogu trafiły do jednego albumu; `-g`
(podział według tagów) rozbił z kolei jeden album na trzy katalogi przez wielkość liter i „feat.”.
Rozłóż pliki do katalogów albumów przed importem (np. skryptem po tagu `album` z `ffprobe`), utwory
luzem importuj jako singletony (`-s`).

## Krok 2 — import z wtyczkami

```yaml
plugins: duplicates missing info ftintitle scrub chroma
import: { copy: yes, write: yes, autotag: no, log: /ścieżka/import.log }
paths:
  default: $albumartist/$album%aunique{}/$track $title
  singleton: Single/$artist - $title
```

`ftintitle` przenosi gościa przy imporcie (`Kapela Wiślana feat. Ola` → wykonawca `Kapela Wiślana`,
tytuł `Trzeci feat. Ola`). Nie dodawaj `zero` bez listy pól.

## Krok 3 — audyt zapytaniami

```bash
beet -c beets.yaml duplicates -k title -k album -k albumartist -f '$format $bitrate $path'
beet -c beets.yaml fingerprint && beet -c beets.yaml duplicates -k acoustid_fingerprint -f '$format $path'
beet -c beets.yaml ls -f '$path' track:0
beet -c beets.yaml ls -f '$title' year:0
beet -c beets.yaml ls -f '$title' 'genres::^$'
beet -c beets.yaml ls -a -f '$albumartist - $album ($year)'
```

`duplicates` bez `-k` szuka po identyfikatorach MusicBrainz — po imporcie `-A` nic nie znajdzie.
Odcisk akustyczny (`chroma`, `fpcalc`) łapie ten sam utwór w innym formacie i pod inną nazwą.
Zapytania nie rozróżniają wielkości liter; `pole::wyrażenie` to wyrażenie regularne.

## Krok 4 — naprawa

```bash
beet -c beets.yaml modify -y artist="Kapela Wiślana" artist:"kapela wiślana"
beet -c beets.yaml modify -y genres="Folk" album:"Pieśni Mazowsza"
beet -c beets.yaml modify -y year=2021 tracktotal=3 album:"Pieśni Mazowsza"
beet -c beets.yaml modify -y track=3 title:Trzeci
```

- `modify -a year=…` zmienia tylko pole albumu — utwory z `year 0` zostają bez roku; poprawiaj utwory.
- Bez `tracktotal` numer w pliku to `3/0`.
- `modify` od razu przenosi pliki według szablonu (`-M` wyłącza) i przy `write: yes` zapisuje tagi.

## Krok 5 — usunięcie duplikatu

```bash
ID=$(beet -c beets.yaml ls -f '$id|$path' title:Zażółć format:MP3 | awk -F'|' 'NR==1{print $1}')
[ -n "$ID" ] || { echo "pusty ID — przerywam"; exit 1; }
D=$(beet -c beets.yaml ls -f '$path' id:$ID)
beet -c beets.yaml remove -f id:$ID && rm "$D"
```

Pusta zmienna w zapytaniu (`remove -f id:`) = zapytanie bez warunku = **wszystkie** utwory; w teście
z 02.10.2026 baza została opróżniona. `remove -d` kasuje pliki z pominięciem kosza — nie używaj.

## Odtworzenie bazy z plików

```bash
beet -c beets.yaml import -A -q -C -W biblioteka/
```

`-C` nie kopiuje, `-W` nie zapisuje tagów; przywraca utwory z tagów plików — dlatego `write: yes`
jest obowiązkowe.

## Szablony ścieżek

`directory` to korzeń, `paths` mapuje typy rekordów na wzorce (`default`, `singleton`, `comp`). Funkcje:
`%upper{}`, `%lower{}`, `%title{}`, `%left{$title,20}`, `%if{warunek,tak,nie}`, `%aunique{}`. Zmiana
szablonu nie przenosi już zaimportowanych plików — `beet move`. Polskie znaki zostaw w UTF-8;
`asciify_paths: yes` tylko dla systemów bez UTF-8. Efektywną konfigurację pokazuje
`beet -c beets.yaml config`, plik konfiguracji `beet config -p`.

## MusicBrainz

Dopasowanie (import bez `-A`) ma sens dla wydanych płyt; serwis przyjmuje ok. 1 zapytanie na sekundę,
więc dużą kolekcję importuj w tle. Materiał własny (podkłady, nagrania klienta) — zawsze `-A`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `beet` · danaco-id-0488 · plik `references/porzadkowanie-biblioteki.md`
