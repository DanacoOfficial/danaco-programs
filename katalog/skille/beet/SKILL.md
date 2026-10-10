---
name: beet
description: "Porządkuje bibliotekę muzyki i podkładów poleceniem beet (beets 2.14): import plików audio do jednolitej struktury katalogów według szablonu, poprawa i masowa edycja znaczników ID3 i Vorbis (wykonawca, album, numer, rok, gatunek), wyszukiwanie zapytaniami w bazie SQLite, wykrywanie duplikatów po znacznikach i po odcisku akustycznym (wtyczka chroma z fpcalc). Używaj zawsze, gdy pada „uporządkuj muzykę”, „popraw tagi ID3 wielu plików”, „zmień nazwy plików audio według wzoru”, „znajdź duplikaty utworów”, „baza metadanych kolekcji”. Bez sieci import -A zachowuje istniejące znaczniki; dopasowanie do MusicBrainz wymaga internetu. Pojedyncze znaczniki FLAC zmieni metaflac, tytuł przy kodowaniu lame, sam odcisk jednego nagrania fpcalc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0488
  program: beet
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "beets 2.14.1"
---

# beet — biblioteka muzyki i znaczniki

beets trzyma metadane w **dwóch miejscach**: w bazie SQLite (`library`) i w znacznikach plików.
Zapytania, statystyki i `modify` działają na bazie; `write` przepisuje bazę do plików, `update` pliki
do bazy. Większość nieporozumień bierze się z rozjazdu tych dwóch miejsc.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `beet` → `/danaco-nexus/danaco-programs/dzwiek/beets/srodowisko/bin/beet` (Python 3.12) |
| wersja | beets 2.14.1; domyślnie wtyczka `musicbrainz` |
| wtyczki w pakiecie | `duplicates`, `missing`, `info`, `ftintitle`, `scrub`, `zero`, `fetchart`, `embedart`, `replaygain`, `lastgenre`, `convert`, `chroma` |
| `chroma` | działa od 10.10.2026 (doinstalowany `pyacoustid` 1.3.1, odciski przez `fpcalc`) |
| konfiguracja | zawsze `-c beets.yaml` z `directory` i `library` w katalogu zadania; bez `-c` beets sięga do `~/.config/beets` |

| Zadanie | Program |
|---|---|
| porządek kolekcji, masowe znaczniki, szablon nazw, duplikaty | `beet` |
| odcisk i porównanie pojedynczych nagrań | `fpcalc` |
| znaczniki jednego pliku FLAC | `metaflac` |
| tytuł i okładka przy kodowaniu MP3 | `lame` |
| transkodowanie, cięcie, głośność | `ffmpeg`, `sox`, `ffmpeg-normalize` |

## Konfiguracja zadania

```yaml
directory: /ścieżka/projektu/biblioteka
library: /ścieżka/projektu/biblioteka.db
plugins: duplicates chroma info
import:
  copy: yes      # kopiuj, oryginały zostają
  write: yes     # znaczniki także w plikach (odtworzenie bazy z plików)
  autotag: no    # bez MusicBrainz (offline)
paths:
  default: $albumartist/$album%aunique{}/$track $title
```

Polecenia: `import` (`-A` bez dopasowania, `-q` bez pytań, `-s` singletony), `list`/`ls`
(`-f` format, `-a` albumy), `modify` (`-y` bez pytania, `-a` pola albumu, `-M` bez przenoszenia),
`write`, `update`, `move`, `remove`, `stats`, `fields`, `config`, `fingerprint` (`chroma`),
`duplicates -k pole`. Zapytania: `pole:wartość`, zakres `year:2020..2023`, regex `pole::wyrażenie`,
kolejne argumenty łączy AND.

## Przepisy

Przepisy tworzą trzy nagrania z błędami (wykonawca małymi literami, kopia FLAC tego samego utworu)
i konfigurację skryptem `scripts/material-testowy.sh`.

### Przepis 1. Import offline do szablonu

```bash przepis
sh "$SKILL_DIR/scripts/material-testowy.sh" > /dev/null
beet -c beets.yaml import -A -q zrodlo/album > import.log 2>&1
beet -c beets.yaml ls -f '$artist|$title|$format'
find biblioteka -type f | sort
# oczekiwane: kapela wiślana|Drugi|MP3
# oczekiwane: biblioteka/Kapela Wiślana/Pieśni Mazowsza/01 Zażółć gęślą jaźń.flac
# oczekiwane: biblioteka/Kapela Wiślana/Pieśni Mazowsza/02 Drugi.mp3
```

`-A` pomija MusicBrainz — właściwe dla podkładów i nagrań własnych. Wiersze `Created database
backup` przy pierwszym imporcie to migracja schematu bazy.

### Przepis 2. Masowa poprawa znaczników zapisana w plikach

```bash przepis
sh "$SKILL_DIR/scripts/material-testowy.sh" > /dev/null
beet -c beets.yaml import -A -q zrodlo/album > import.log 2>&1
beet -c beets.yaml ls artist:"kapela wiślana" | wc -l
beet -c beets.yaml modify -y artist="Kapela Wiślana" genres="Folk" year=2021 album:"Pieśni Mazowsza" > modify.log 2>&1
ffprobe -v error -show_entries format_tags=artist,genre,date -of default=nw=1 "biblioteka/Kapela Wiślana/Pieśni Mazowsza/02 Drugi.mp3"
# oczekiwane: 3
# oczekiwane: TAG:artist=Kapela Wiślana
# oczekiwane: TAG:genre=Folk
# oczekiwane: TAG:date=2021
```

Zapytania nie rozróżniają wielkości liter, więc najpierw `ls` z tym samym zapytaniem pokazuje, co się
zmieni. Przy `write: yes` `modify` od razu zapisuje znaczniki i przenosi pliki według szablonu. Pole
gatunku w beets 2.14 to `genres` (`$genre` wypisuje się dosłownie).

### Przepis 3. Duplikaty po odcisku akustycznym

```bash przepis
sh "$SKILL_DIR/scripts/material-testowy.sh" > /dev/null
beet -c beets.yaml import -A -q zrodlo/album > import.log 2>&1
beet -c beets.yaml fingerprint > odciski.log 2>&1
beet -c beets.yaml duplicates -k acoustid_fingerprint -f '$format $title'
# oczekiwane: MP3 Zażółć gęślą jaźń
```

Wtyczka `chroma` liczy odcisk `fpcalc` i zapisuje go w polu `acoustid_fingerprint`; `duplicates -k`
wypisuje kopie poza pierwszą — tu MP3 tego samego utworu co FLAC (zostaw wyższą jakość).
`duplicates` bez `-k` po imporcie `-A` nie znajduje nic (szuka po identyfikatorach MusicBrainz).

### Przepis 4. Puste zapytanie obejmuje wszystko

```bash przepis
sh "$SKILL_DIR/scripts/material-testowy.sh" > /dev/null
beet -c beets.yaml import -A -q zrodlo/album > import.log 2>&1
ID=""
echo "id:$ID pasuje do $(beet -c beets.yaml ls id:$ID | wc -l) utworów"
# oczekiwane: id: pasuje do 3 utworów
```

Przed `remove` i `modify` ze zmienną zawsze `[ -n "$ID" ] || exit 1` — puste `id:` to zapytanie bez
warunku; w teście z 02.10.2026 `remove -f id:` opróżnił całą bazę. Pliki usuwaj `rm` (kosz), nie
`remove -d`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| import „wisi” bez sieci | dopasowanie MusicBrainz | `-A` albo `autotag: no` |
| baza i katalog w `~` albo `Permission denied` | brak `-c` | `-c beets.yaml` zadania |
| inny odtwarzacz nie widzi zmian | zmiana tylko w bazie | `write: yes` albo `beet write` |
| `ls` nie widzi ręcznej zmiany tagu | baza nieodświeżona | `beet update` |
| pliki w starej strukturze po zmianie szablonu | szablon dotyczy nowych importów | `beet move` |
| numer `00` w nazwie | puste pole `track` | `modify track=N` |
| `modify -a year=…` nie zmienia utworów | pole albumu | pola utworu bez `-a` |
| album rozbity na kilka katalogów | różna pisownia `albumartist` | jedna pisownia, `ftintitle` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/material-testowy.sh` | próbna kolekcja z błędami i konfiguracja zadania do przećwiczenia poleceń |
| `references/porzadkowanie-biblioteki.md` | pełne porządkowanie kolekcji klienta: kryteria odbioru, grupowanie albumów, audyt, naprawa, usunięcie duplikatu, odtworzenie bazy, szablony ścieżek, MusicBrainz |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `beet` · danaco-id-0488 · plik `SKILL.md`
