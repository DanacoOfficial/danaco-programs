---
name: mkvinfo
description: "Pokazuje budowę pliku Matroska (MKV, WebM, MKA) jako drzewo elementów EBML: nagłówek, informacje segmentu, ścieżki z identyfikatorami dla mkvmerge i mkvextract, kodeki, języki, flagi, rozdziały, tagi, załączniki, a w trybach -s i -t podsumowanie klatek i statystyki ścieżek (MKVToolNix 102.0). Używaj, gdy trzeba zdiagnozować podejrzany lub ucięty plik MKV, zobaczyć elementy niewidoczne w ffprobe (UID, kolejność, tagi statystyk, aplikacja zapisująca), policzyć bloki i bitrate każdej ścieżki albo ustalić, którym numerem ścieżki posłużyć się w mkvextract i mkvpropedit. Zwięzły opis do skryptu w JSON daje mkvmerge -J, pliki MP4 bada ffprobe albo MP4Box -info."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1147
  program: mkvinfo
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "v102.0 ('Little Houses')"
---

# mkvinfo

Narzędzie do czytania przez człowieka i do diagnozy. Do skryptów służy `mkvmerge -J` (JSON); mkvinfo
pokazuje to, czego JSON nie ma: surowe elementy, rozmiary, pozycje i klatki.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mkvinfo` → dowiązanie do `/danaco-nexus/danaco-programs/wideo/mkvtoolnix/program/app/usr/bin/mkvinfo` |
| wersja | `mkvinfo v102.0 ('Little Houses') 64-bit` |
| język wyjścia | polski („Nagłówek EBML”); etykiety angielskie: `--ui-language en_US` |

## Tryby

| Opcja | Wynik |
|---|---|
| (brak) | drzewo do pierwszego klastra: nagłówek, segment, ścieżki, rozdziały, tagi |
| `-a` | wszystkie elementy, także cue i seek head, bez zatrzymania na pierwszym klastrze |
| `-s` | jedna linia na ścieżkę i na klatkę (typ I/P/B, czas, rozmiar) |
| `-t` | statystyki każdej ścieżki: bloki, bajty, czas, bitrate |
| `-c`, `-C` | sumy kontrolne klatek (porównanie dwóch plików) |
| `-p`, `-z` | pozycje i rozmiary elementów (szukanie miejsca uszkodzenia) |

## Przepisy

### Numer ścieżki a ID dla mkvextract

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -f lavfi -i sine=d=2 -c:v libx264 -pix_fmt yuv420p -c:a aac a.mp4
mkvmerge -q -o film.mkv --language 1:pl a.mp4
mkvinfo --ui-language en_US film.mkv | grep -E 'Track number|Codec ID|Language:'
# oczekiwane: Track number: 2 (track ID for mkvmerge & mkvextract: 1)
# oczekiwane: Codec ID: A_AAC
```

„Track number” liczy od 1 i tego numeru używa `mkvpropedit --edit track:N`; `mkvextract` i opcje
`mkvmerge` używają ID od 0 (w nawiasie).

### Statystyki ścieżek

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -f lavfi -i sine=d=2 -c:v libx264 -pix_fmt yuv420p -c:a aac a.mp4
mkvmerge -q -o film.mkv a.mp4
mkvinfo --ui-language en_US -t film.mkv | grep '^Statistics'
# oczekiwane: Statistics for track number 1: number of blocks: 50
```

### Podsumowanie klatek i klatki kluczowe

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=4 -c:v libx264 -g 25 -pix_fmt yuv420p a.mp4
mkvmerge -q -o film.mkv a.mp4
mkvinfo --ui-language en_US -s film.mkv | grep -c '^I frame, track 1'
# oczekiwane: 4
```

Liczba klatek `I` mówi, gdzie `mkvmerge --split` może ciąć bez przekodowania.

### Diagnoza uciętego pliku

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=6 -c:v libx264 -pix_fmt yuv420p a.mp4
mkvmerge -q -o pelny.mkv a.mp4
head -c 60000 pelny.mkv > uciety.mkv
mkvinfo --ui-language en_US -s uciety.mkv | tail -1 | cut -d, -f1-3
mkvmerge -q -o odzyskany.mkv uciety.mkv && ffprobe -v error -show_entries format=duration -of csv=p=0 odzyskany.mkv
# oczekiwane: frame, track 1, timestamp
```

Ostatnia klatka w `-s` pokazuje, do którego momentu plik jest czytelny; `mkvmerge` przepakowuje
czytelną część do poprawnego pliku z indeksem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `grep` po angielsku nic nie znajduje | wyjście po polsku | `--ui-language en_US` |
| brak rozdziałów i cue w drzewie | domyślnie stop na pierwszym klastrze | `-a` |
| zła ścieżka w mkvextract | pomylony numer z ID | ID z nawiasu „track ID for mkvmerge & mkvextract” |
| długie wyjście przy `-s` na filmie | linia na każdą klatkę | `grep`, `head` albo `-t` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mkvinfo` · danaco-id-1147 · plik `SKILL.md`
