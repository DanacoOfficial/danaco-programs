# MKVToolNix — formaty pomocnicze i diagnostyka

Materiał uzupełniający do `SKILL.md`. Sprawdzone z v97.0; obecna wersja w katalogu programów: 102.0.

## Format prostych rozdziałów (`--chapters plik.txt`)

```
CHAPTER01=00:00:00.000
CHAPTER01NAME=Intro
CHAPTER02=00:00:01.500
CHAPTER02NAME=Sekcja druga
CHAPTER03=00:00:04.000
CHAPTER03NAME=Zakończenie
```

Zasady: czas w formacie `GG:MM:SS.mss`, numeracja par `CHAPTERxx`/`CHAPTERxxNAME` musi być ciągła i dwucyfrowa (`01`, `02`, …), kodowanie pliku UTF-8 (polskie znaki w nazwach rozdziałów działają bez dodatkowych flag — sprawdzone). Do bardziej złożonych rozdziałów (zagnieżdżone edycje, wiele wersji językowych nazw) używaj pełnego XML — najprościej wygenerować go z prostego formatu przez `mkvmerge --chapters plik.txt -o tmp.mkv` a potem `mkvextract tmp.mkv chapters wynik.xml` i edytować ręcznie.

## Struktura XML rozdziałów (wynik `mkvextract chapters`)

```xml
<?xml version="1.0"?>
<Chapters>
  <EditionEntry>
    <EditionFlagHidden>0</EditionFlagHidden>
    <EditionFlagDefault>0</EditionFlagDefault>
    <EditionFlagOrdered>0</EditionFlagOrdered>
    <EditionUID>...</EditionUID>
    <ChapterAtom>
      <ChapterUID>...</ChapterUID>
      <ChapterTimeStart>00:00:00.000000000</ChapterTimeStart>
      <ChapterFlagHidden>0</ChapterFlagHidden>
      <ChapterFlagEnabled>1</ChapterFlagEnabled>
      <ChapterDisplay>
        <ChapterString>Intro</ChapterString>
        <ChapterLanguage>und</ChapterLanguage>
      </ChapterDisplay>
    </ChapterAtom>
  </EditionEntry>
</Chapters>
```

Do wielojęzycznych nazw rozdziałów dodaj kolejne `<ChapterDisplay>` z innym `<ChapterLanguage>` (kod ISO 639-2, np. `pol`, `eng`) wewnątrz tego samego `<ChapterAtom>` — odtwarzacz wybierze wersję zgodną z ustawieniem języka.

## `mkvpropedit` — pełna składnia edycji

```
mkvpropedit plik.mkv --edit info --set "title=Nowy tytuł"
mkvpropedit plik.mkv --edit track:1 --set "name=Nowa nazwa ścieżki" --set "language=pol"
mkvpropedit plik.mkv --edit track:a1 --set "flag-default=0"   # pierwsza ścieżka audio
mkvpropedit plik.mkv --edit track:s1 --set "flag-forced=1"    # pierwsza ścieżka napisów
mkvpropedit plik.mkv --delete title                            # usunięcie pola
mkvpropedit plik.mkv --add-track-statistics-tags               # dopisanie statystyk (bitrate, liczba klatek) do tagów
mkvpropedit plik.mkv --attachment-name "nowa.png" --replace-attachment name:cover.png:nowa-okladka.png
```

Selektor `track:N` liczy ścieżki w kolejności występowania w pliku (od 1), `track:vN`/`track:aN`/`track:sN` liczy N-tą ścieżkę danego typu (wideo/audio/napisy) niezależnie od pozostałych — zwykle wygodniejsze, bo nie trzeba znać globalnej kolejności.

## Kody błędów i ostrzeżeń — ściągawka

| Komunikat | Znaczenie | Co zrobić |
|---|---|---|
| `No append mapping was given for the file no. N` | append (`+`) bez jawnego `--append-to` przy wielu ścieżkach | podaj `--append-to A:B:C:D` jawnie albo zweryfikuj wynik przez `-J` |
| `Unrecognized command line option '--list-tracks'` | flaga nie istnieje w `mkvextract` | użyj `mkvmerge -i`/`-J` do listowania ścieżek, `mkvextract` samo w sobie nie ma trybu listowania |
| `Could not open the source file` | zła ścieżka albo plik uszkodzony na tyle, że demuxer go nie rozpoznaje | sprawdź `ffprobe9 -v error plik` — jeśli ffprobe też nie czyta, plik jest uszkodzony u źródła |
| Ostrzeżenie o `Cue entries` przy dużych plikach | normalny etap zapisu indeksu na końcu multipleksowania | nieszkodliwe, kończy proces |

## Porównanie z alternatywami

| Zadanie | Najlepsze narzędzie | Dlaczego nie MKVToolNix |
|---|---|---|
| Transkodowanie wideo/audio | `ffmpeg`/`ffmpeg9` | MKVToolNix nie koduje próbek |
| Docelowy plik MP4 | `ffmpeg -c copy` po muxie w MKV | MKVToolNix nie zapisuje wprost do MP4 |
| Precyzyjne cięcie z dokładnością klatkową i filtrami | `ffmpeg` | `--split` dzieli po timecode/keyframe, nie robi filtrów |
| Renderowanie projektu montażowego | `melt`/`kdenlive` | to wcześniejszy etap procesu |
| Konwersja formatu napisów (ASS→SRT) | `ffmpeg`/`srt` | mkvextract wyciąga napisy w oryginalnym formacie, nie konwertuje |
