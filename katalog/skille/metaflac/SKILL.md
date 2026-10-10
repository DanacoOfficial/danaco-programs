---
name: metaflac
description: "Czyta i zmienia metadane plików FLAC bez ponownego kodowania dźwięku (metaflac 1.5.0): znaczniki Vorbis z polskimi literami, import znaczników z pliku tekstowego, okładka (import i eksport), ReplayGain utworu i albumu, usuwanie znaczników i bloków, odczyt parametrów strumienia i sumy MD5. Używaj zawsze, gdy zadanie brzmi: ustaw tytuł, wykonawcę albo album w FLAC, dodaj lub wyciągnij okładkę, policz ReplayGain dla albumu, wyczyść metadane przed publikacją, sprawdź częstotliwość i liczbę próbek pliku FLAC. Znaczniki MP3 zapisuje lame przy kodowaniu, Ogg i Opus przenoszą je z FLAC same, masowa biblioteka muzyki to beet."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0512
  program: metaflac
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "1.5.0"
---

# metaflac — metadane FLAC bez ponownego kodowania

`metaflac` (pakiet flac 1.5.0, `/danaco-nexus/danaco-programs/bin/metaflac` → `/usr/bin/metaflac`)
zmienia wyłącznie bloki metadanych pliku FLAC: znaczniki Vorbis (`VORBIS_COMMENT`), okładki
(`PICTURE`), ReplayGain i dopełnienie. Dźwięk zostaje nietknięty, a suma MD5 próbek się nie zmienia,
więc po edycji `flac -t` nadal przechodzi. Dzięki dopełnieniu (`PADDING`) większość zmian nie
przepisuje całego pliku.

## Kiedy `metaflac`, a kiedy inny program

| Zadanie | Program |
|---|---|
| znaczniki, okładka, ReplayGain w gotowym FLAC | `metaflac` |
| znaczniki już przy kodowaniu WAV → FLAC | `flac -T … --picture=… --replay-gain` |
| znaczniki MP3 (ID3v2) | `lame --id3v2-utf16 --tt …` przy kodowaniu |
| znaczniki Ogg Vorbis i Opus | przenoszą się z FLAC przy kodowaniu `oggenc`/`opusenc` |
| biblioteka muzyki, pobieranie metadanych z MusicBrainz | `beet` |
| usunięcie metadanych z MP3, M4A, filmów | `ffmpeg -map_metadata -1 -c copy` |

## Zasada operacji: skróty i operacje główne

`metaflac` ma dwa rodzaje operacji, których nie wolno mieszać w jednym wywołaniu:

- **skróty** (`--set-tag`, `--remove-tag`, `--remove-all-tags`, `--import-tags-from`, `--export-tags-to`,
  `--import-picture-from`, `--export-picture-to`, `--add-replay-gain`, `--show-*`) — wiele naraz;
- **operacje główne** (`--list`, `--remove`, `--append`, `--merge-padding`) — jedna na wywołanie,
  zawężana przez `--block-type=…` albo `--block-number=…`.

Połączenie obu daje `ERROR: you may not mix shorthand and major operations` i kod 1 — rozbij na dwa
wywołania (przepis 4).

## Przepisy

### Przepis 1. Znaczniki z pliku tekstowego, potem podmiana tytułu

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 2 sine 440 vol 0.5
flac -s -8 we.wav -o utwor.flac
printf 'TITLE=Zażółć gęślą jaźń\nARTIST=Danaco\nALBUM=Próby\nDATE=2026\n' > znaczniki.txt
metaflac --import-tags-from=znaczniki.txt utwor.flac
metaflac --remove-tag=TITLE --set-tag="TITLE=Nowy tytuł" utwor.flac
metaflac --export-tags-to=- utwor.flac
# oczekiwane: TITLE=Nowy tytuł
# oczekiwane: ALBUM=Próby
```

`--set-tag` **dopisuje** kolejną wartość, nie podmienia: bez `--remove-tag=TITLE` plik miałby dwa
znaczniki `TITLE` (sprawdzone: `TITLE=Żółw` i `TITLE=Nowy`). Operacje w jednym wywołaniu wykonują się
w podanej kolejności, więc „usuń, potem ustaw” działa w jednym poleceniu. Plik znaczników: jeden
`POLE=wartość` w wierszu, UTF-8.

### Przepis 2. Okładka: dodanie i wyciągnięcie

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 2 sine 440 vol 0.5
flac -s -8 we.wav -o utwor.flac
ffmpeg -v error -f lavfi -i color=c=0x2050a0:s=600x600 -frames:v 1 okladka.jpg
metaflac --import-picture-from=okladka.jpg utwor.flac
metaflac --list --block-type=PICTURE utwor.flac | grep -E 'MIME type|width'
metaflac --export-picture-to=wyciagnieta.jpg utwor.flac
file wyciagnieta.jpg
# oczekiwane: MIME type: image/jpeg
# oczekiwane: JPEG image data
```

Domyślny typ obrazu to 3 (okładka przednia). Inny typ albo opis podaj w pełnej postaci
`--import-picture-from="4||Tył okładki||tyl.jpg"` (typ|MIME|opis|wymiary|plik). Okładka: kwadrat
500–1400 px, JPEG — większe pliki niepotrzebnie powiększają każdy utwór albumu.

### Przepis 3. ReplayGain albumu i odczyt bez zapisu

```bash przepis
sox -n -r 44100 -c 2 -b 16 a.wav synth 2 sine 440 vol 0.5
sox -n -r 44100 -c 2 -b 16 b.wav synth 2 sine 880 vol 0.2
flac -s -8 a.wav b.wav
metaflac --scan-replay-gain a.flac b.flac
metaflac --add-replay-gain a.flac b.flac
metaflac --show-tag=REPLAYGAIN_TRACK_GAIN --show-tag=REPLAYGAIN_ALBUM_GAIN b.flac
# oczekiwane: REPLAYGAIN_ALBUM_GAIN=
```

`--add-replay-gain` liczy korektę utworu i wspólną dla wszystkich podanych plików (album) i zapisuje
ją jako znaczniki; odtwarzacz stosuje ją przy odtwarzaniu, dźwięk się nie zmienia. `--scan-replay-gain`
tylko wypisuje wartości — z przecinkiem dziesiętnym przy `LANG=pl_PL.UTF-8` (`-8,690002`), więc w
skryptach czytaj znaczniki, nie ten wydruk. Pliki o różnych częstotliwościach dają
`ERROR: sample rate of 22050 Hz does not match previous files' 44100 Hz` (kod 1) — licz je osobno.
To nie jest normalizacja do LUFS: plik do publikacji wyrównuj `ffmpeg-normalize`.

### Przepis 4. Wyczyszczenie metadanych przed publikacją

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 2 sine 440 vol 0.5
ffmpeg -v error -f lavfi -i color=c=red:s=300x300 -frames:v 1 o.jpg
flac -s -8 -T "COMMENT=nagrane telefonem" --picture=o.jpg we.wav -o plik.flac
metaflac --remove-all-tags --remove --block-type=PICTURE plik.flac 2>&1 | head -n 1 || true
metaflac --remove-all-tags plik.flac
metaflac --remove --block-type=PICTURE plik.flac
echo "znaczniki: $(metaflac --export-tags-to=- plik.flac | wc -l), okładki: $(metaflac --list --block-type=PICTURE plik.flac | wc -l)"
# oczekiwane: ERROR: you may not mix shorthand and major operations
# oczekiwane: znaczniki: 0, okładki: 0
```

Nagrania od klientów i z dyktafonów niosą nazwę urządzenia, datę i opisy — usuń je przed publikacją.
`--remove-all-tags` zostawia znacznik producenta (`reference libFLAC …`), który nie zawiera danych
osobowych.

### Przepis 5. Parametry strumienia bez dekodowania i zapis do nowego pliku

```bash przepis
sox -n -r 48000 -c 2 -b 24 we.wav synth 2 sine 1000 vol 0.5
flac -s -8 we.wav -o plik.flac
metaflac --show-sample-rate --show-channels --show-bps --show-total-samples plik.flac
metaflac --output-name=kopia.flac --set-tag=ARTIST=Danaco plik.flac
echo "oryginał: $(metaflac --show-tag=ARTIST plik.flac | wc -l), kopia: $(metaflac --show-tag=ARTIST kopia.flac)"
# oczekiwane: 96000
# oczekiwane: oryginał: 0, kopia: ARTIST=Danaco
```

Długość w sekundach to `total samples / sample rate` (tu 96000 / 48000 = 2 s). `--output-name`
(nowość 1.5) zapisuje zmiany do nowego pliku, a źródło zostaje bez zmian — wygodne, gdy archiwum ma
być tylko do odczytu.

## Pułapki

- `--set-tag` dopisuje kolejną wartość; do podmiany zawsze `--remove-tag=POLE --set-tag=POLE=…`.
- Mieszanie skrótów z `--list`/`--remove` kończy się kodem 1 — dwa wywołania.
- Działa wyłącznie na FLAC: na MP3 `NOT_A_FLAC_FILE`, kod 1.
- Wydruk `--scan-replay-gain` ma przecinek dziesiętny w polskich ustawieniach regionalnych.
- Edycja zmienia czas modyfikacji pliku; gdy narzędzie synchronizujące patrzy na daty, dodaj
  `--preserve-modtime`.
- `flac` zostawia 8192 bajty dopełnienia; okładka albo znaczniki większe od niego wymuszają
  przepisanie całego pliku. Przy dużym archiwum zmieniaj metadane wsadowo na kopiach
  (`--output-name`), nie na plikach, z których ktoś właśnie korzysta.

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `metaflac` · danaco-id-0512 · plik `SKILL.md`
