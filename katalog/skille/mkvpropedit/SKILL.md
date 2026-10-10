---
name: mkvpropedit
description: "Zmienia w miejscu właściwości istniejącego pliku Matroska (MKV, WebM, MKA) bez przepisywania całości i w ułamku sekundy (MKVToolNix 102.0): tytuł, język i nazwę ścieżki, flagi domyślna, wymuszona, oryginalna i dla niesłyszących, rozdziały, tagi globalne i ścieżek, tagi statystyk, dodawanie, podmiana i usuwanie załączników (okładka, czcionki). Używaj zawsze, gdy trzeba poprawić język albo flagę ścieżki w gotowym filmie, ustawić domyślną wersję językową, dodać tytuł lub okładkę, wymienić rozdziały albo usunąć tagi bez remuksu wielogigabajtowego pliku. Dodanie lub usunięcie ścieżek wymaga mkvmerge, metadane MP4 zmienia ffmpeg -c copy albo MP4Box."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1149
  program: mkvpropedit
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "v102.0 ('Little Houses')"
---

# mkvpropedit

Edytuje nagłówki pliku na miejscu: czas nie zależy od rozmiaru filmu. Plik zmienia się od razu, bez
kopii — przy jedynym egzemplarzu materiału klienta najpierw zrób kopię.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mkvpropedit` → dowiązanie do `/danaco-nexus/danaco-programs/wideo/mkvtoolnix/program/app/usr/bin/mkvpropedit` |
| wersja | `mkvpropedit v102.0 ('Little Houses') 64-bit` |
| komunikaty | po polsku („Zrobione.”); `--ui-language en_US` w skryptach |

## Selektory i właściwości

| Selektor `--edit` | Co wskazuje |
|---|---|
| `info` | informacje segmentu (`title`) |
| `track:N` | N-ta ścieżka w pliku, od 1 („Track number” z `mkvinfo`) |
| `track:a1`, `track:v1`, `track:s2` | pierwsza ścieżka audio, wideo, druga napisów |
| `track:=UID`, `track:@N` | ścieżka po UID albo po numerze ścieżki z nagłówka |

Właściwości ścieżki: `language`, `name`, `flag-default`, `flag-forced`, `flag-original`,
`flag-hearing-impaired`, `flag-commentary`, `flag-enabled`. `--set` ustawia, `--delete` usuwa.

Inne operacje: `--chapters PLIK` (pusty napis `''` usuwa rozdziały), `--tags all:` (usuwa wszystkie
tagi), `--add-track-statistics-tags`, `--delete-track-statistics-tags`, `--add-attachment`,
`--replace-attachment`, `--delete-attachment`. Opcje `--attachment-mime-type` i `--attachment-name`
podaje się **przed** `--add-attachment`.

## Przepisy

### Tytuł, język i flagi ścieżek

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -f lavfi -i sine=d=2 -c:v libx264 -pix_fmt yuv420p -c:a aac a.mp4
printf '1\n00:00:00,500 --> 00:00:01,500\nTest\n' > n.srt
mkvmerge -q -o film.mkv a.mp4 n.srt
mkvpropedit film.mkv --edit info --set "title=Film próbny" --edit track:a1 --set language=en --set flag-default=0 \
  --edit track:s1 --set language=pl --set flag-forced=1 >/dev/null
mkvmerge -J film.mkv | jq -c '[.container.properties.title, (.tracks[1:][] | [.properties.language_ietf, .properties.default_track, .properties.forced_track])]'
# oczekiwane: ["Film próbny",["en",false,false],["pl",true,true]]
```

Napisy zostały `default=true`, bo mkvmerge nadał im to automatycznie — ustaw `flag-default=0`
jawnie, jeśli mają się nie włączać same.

### Okładka jako załącznik i jej podmiana

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -pix_fmt yuv420p a.mp4
mkvmerge -q -o film.mkv a.mp4
ffmpeg -nostdin -v error -f lavfi -i color=c=red:s=600x600 -frames:v 1 cover.jpg
ffmpeg -nostdin -v error -f lavfi -i color=c=blue:s=600x600 -frames:v 1 nowa.jpg
mkvpropedit film.mkv --attachment-mime-type image/jpeg --attachment-name cover.jpg --add-attachment cover.jpg >/dev/null
mkvpropedit film.mkv --attachment-name cover.jpg --replace-attachment name:cover.jpg:nowa.jpg >/dev/null
mkvextract film.mkv attachments 1:spr.jpg >/dev/null; cmp spr.jpg nowa.jpg && mkvmerge -J film.mkv | jq -c '[.attachments[] | .file_name]'
# oczekiwane: ["cover.jpg"]
```

### Rozdziały: dodanie i usunięcie

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=4 -c:v libx264 -pix_fmt yuv420p a.mp4
mkvmerge -q -o film.mkv a.mp4
printf 'CHAPTER01=00:00:00.000\nCHAPTER01NAME=Wstęp\nCHAPTER02=00:00:02.000\nCHAPTER02NAME=Koniec\n' > rozdz.txt
mkvpropedit film.mkv --chapters rozdz.txt >/dev/null
mkvmerge -J film.mkv | jq -c '[.chapters[].num_entries]'
mkvpropedit film.mkv --chapters '' >/dev/null
mkvmerge -J film.mkv | jq -c '.chapters'
# oczekiwane: [2]
# oczekiwane: []
```

### Tagi statystyk po ręcznej edycji

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -pix_fmt yuv420p a.mp4
mkvmerge -q -o film.mkv a.mp4
mkvpropedit film.mkv --tags all: >/dev/null
mkvmerge -J film.mkv | jq -r '.tracks[0].properties.tag_number_of_frames // "brak"'
mkvpropedit film.mkv --add-track-statistics-tags >/dev/null
mkvmerge -J film.mkv | jq -r '.tracks[0].properties.tag_number_of_frames'
# oczekiwane: brak
# oczekiwane: 50
```

Tagi statystyk (`BPS`, `DURATION`, `NUMBER_OF_FRAMES`) wyświetlają odtwarzacze i menedżery mediów;
po zmianach zawartości przelicz je, żeby nie pokazywały starych wartości.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zmieniona nie ta ścieżka | `track:2` liczy wszystkie ścieżki, od 1 | `track:a1`, `track:s1` albo numer z `mkvinfo` |
| `--attachment-mime-type` zignorowane | opcja po `--add-attachment` | podaj ją przed |
| brak miejsca na nowy tytuł, plik przepisany | element nie mieścił się w zarezerwowanym miejscu | normalne; mkvpropedit przenosi element na koniec |
| zmiany nieodwracalne | edycja w miejscu | kopia przed edycją materiału klienta |
| plik MP4 | mkvpropedit obsługuje tylko Matroska | `ffmpeg -c copy -metadata`, `MP4Box` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mkvpropedit` · danaco-id-1149 · plik `SKILL.md`
