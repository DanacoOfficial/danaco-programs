---
name: lame
description: "Koduje WAV do MP3 koderem LAME 3.101 (VBR -V 0–9, CBR, ABR, mono dla mowy), zapisuje znaczniki ID3v2 z polskimi literami i okładką, dekoduje MP3 do WAV bez zmiany długości i czyta surowy PCM z potoku. Używaj zawsze, gdy zadanie brzmi: zrób MP3 z nagrania, plik MP3 dla starego odtwarzacza, samochodu albo e-maila, podcast lub lektor w MP3, MP3 z tytułem, wykonawcą i okładką, zamień MP3 na WAV. Dźwięk na stronę i mowę w małym pliku daje opusenc, gry wolą oggenc, archiwum bez strat to flac, AAC i dźwięk w wideo to ffmpeg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0503
  program: lame
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "3.101"
---

# lame — koder MP3

`lame` (LAME 3.101 beta 3, `/danaco-nexus/danaco-programs/bin/lame` → `/usr/bin/lame`) koduje WAV,
AIFF i surowy PCM do MP3 oraz dekoduje MP3 do WAV (`--decode`). Jeden rdzeń na plik, ok. 150 razy
szybciej niż czas rzeczywisty (60 s muzyki stereo: 0,34–0,42 s).

## Kiedy `lame`, a kiedy inny program

| Zadanie | Program |
|---|---|
| MP3 dla każdego odtwarzacza, e-mail, samochód | `lame -V 2` (muzyka), `lame -V 7 -m m` (mowa) |
| dźwięk na stronę WWW, lektor w małym pliku | `opusenc` (mowa 24–32 kb/s, muzyka 96 kb/s) |
| gra lub silnik, który woli Vorbis | `oggenc` |
| archiwum bez strat | `flac` |
| AAC/M4A dla Safari, dźwięk w filmie, cięcie i filtry | `ffmpeg` |
| normalizacja głośności przed kodowaniem | `ffmpeg-normalize` |

Nigdy nie koduj MP3 z pliku już stratnego (Opus, AAC, inny MP3) — źródłem zawsze WAV albo FLAC.

## Dobór ustawień (zmierzone 01.10.2026)

Muzyka: 60 s, 44,1 kHz stereo, WAV 10,58 MB. Mowa: 13,5 s lektora 22 050 Hz mono, WAV 594 kB.

| Ustawienie | Wynik | Zastosowanie |
|---|---|---|
| `-V 0` | 1,97 MB, ok. 262 kb/s | archiwum stratne, najwyższa jakość |
| `-V 2` | 1,50 MB, ok. 200 kb/s | muzyka, domyślny wybór |
| `-V 5` | 1,09 MB, ok. 145 kb/s | zgodność jednym plikiem; obcina pasmo powyżej 16 kHz |
| `-b 128` | 0,96 MB, CBR | odtwarzacze i usługi wymagające stałej przepływności |
| `-V 7` (mowa) | 102 kB | podcast |
| `-b 48 -m m` (mowa) | 81 kB | lektor mono dla zgodności |

`-V` to VBR (0 najlepsza, 9 najmniejsza); `-b` CBR w kb/s; `-m m` wymusza mono, co przy mowie
oszczędza połowę przepływności. Pomiar energii powyżej 16 kHz: oryginał -39,3 dB, `-V 2` -41,7 dB,
CBR 128 -50,3 dB, `-V 5` -53,1 dB — do muzyki z blachami perkusji wybieraj `-V 2`.

## Przepisy

### Przepis 1. MP3 z polskimi znacznikami i okładką

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 3 sine 440 vol 0.5
ffmpeg -v error -f lavfi -i color=c=0x2050a0:s=500x500 -frames:v 1 okladka.jpg
lame --quiet -V 2 --id3v2-only --id3v2-utf16 --tt 'Zażółć gęślą jaźń' --ta 'Danaco' --tl 'Próby' --ti okladka.jpg we.wav utwor.mp3
ffprobe -v error -show_entries format_tags=title,album,track -of default=nw=1 utwor.mp3
ffprobe -v error -select_streams v -show_entries stream=codec_name -of csv=p=0 utwor.mp3
# oczekiwane: TAG:title=Zażółć gęślą jaźń
# oczekiwane: TAG:album=Próby
# oczekiwane: mjpeg
# opcja-spoza-pomocy: --id3v2-only — lame --longhelp
# opcja-spoza-pomocy: --id3v2-utf16 — lame --longhelp
# opcja-spoza-pomocy: --tt — lame --longhelp
# opcja-spoza-pomocy: --ta — lame --longhelp
# opcja-spoza-pomocy: --tl — lame --longhelp
# opcja-spoza-pomocy: --ti — lame --longhelp
# opcja-spoza-pomocy: --quiet — lame --longhelp
```

`--id3v2-utf16` działa tylko na opcje stojące **za nim** — postawione na końcu zostawia tytuł
w Latin-1 i polskie litery zamieniają się w krzaki. `--id3v2-only` pomija stary ID3v1 (128 bajtów,
bez UTF-8). Rok i numer utworu: `--ty 2026 --tn 1/10`. Okładka trafia jako strumień `mjpeg` z `attached_pic`; kwadrat 500–1400 px, JPEG.

### Przepis 2. Mowa w MP3 mono i porównanie rozmiarów

```bash przepis
sox -n -r 22050 -c 1 -b 16 mowa.wav synth 5 pinknoise vol 0.3
lame --quiet -V 7 -m m mowa.wav v7.mp3
lame --quiet -b 48 -m m mowa.wav cbr48.mp3
ffprobe -v error -show_entries stream=channels,bit_rate -of csv=p=0 cbr48.mp3
echo "v7=$(stat -c %s v7.mp3) cbr48=$(stat -c %s cbr48.mp3)"
# oczekiwane: 1,48000
# opcja-spoza-pomocy: --quiet — lame --longhelp
```

Przy mowie `-m m` ustaw zawsze, także gdy źródło jest stereo — lektor nagrany stereo to dwa takie
same kanały. Szum (jak w tym przepisie) to najtrudniejszy materiał dla VBR; prawdziwa mowa daje
mniejsze pliki.

### Przepis 3. Dekodowanie MP3 bez zmiany długości

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 2 sine 440 vol 0.5
lame --quiet -V 2 we.wav a.mp3
lame --quiet --decode a.mp3 z.wav
echo "zrodlo=$(soxi -s we.wav) dekod=$(soxi -s z.wav)"
# oczekiwane: zrodlo=88200 dekod=88200
# opcja-spoza-pomocy: --quiet — lame --longhelp
# opcja-spoza-pomocy: --decode — lame --longhelp
```

Nagłówek LAME (Xing/Info) zapisuje opóźnienie kodera i dopełnienie, więc `lame --decode` i `ffmpeg`
zwracają dokładnie tyle próbek, ile miało źródło. Inne dekodery (stare przeglądarki, niektóre silniki
gier) dodają ciszę na początku — do pętli w grach wybieraj Ogg Vorbis albo Opus.

### Przepis 4. Potok: FLAC lub surowy PCM do MP3

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 2 sine 330 vol 0.5
flac -s -8 we.wav -o archiwum.flac
flac -s -d -c archiwum.flac | lame --quiet -V 2 - z-flac.mp3
ffmpeg -v error -i we.wav -f s16le -ac 2 -ar 44100 - | lame --quiet -r -s 44.1 --bitwidth 16 -V 2 - z-pcm.mp3 2>/dev/null
for f in z-flac.mp3 z-pcm.mp3; do ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"; done
# oczekiwane: 2.0
# opcja-spoza-pomocy: --quiet — lame --longhelp
# opcja-spoza-pomocy: --bitwidth — lame --longhelp
```

`-` oznacza standardowe wejście. Przy surowym PCM (`-r`) podaj częstotliwość w kHz (`-s 44.1`)
i głębię (`--bitwidth 16`) — bez nich `lame` przyjmie 44,1 kHz 16 bit i przy innym materiale da
przyspieszony albo zwolniony dźwięk. Ostrzeżenie o libsndfile przy `-r` jest nieszkodliwe.

### Przepis 5. Cały katalog równolegle

```bash przepis
mkdir -p we wy
for i in 1 2 3 4; do sox -n -r 44100 -c 2 -b 16 "we/utwór $i.wav" synth 1 sine $((200*i)) vol 0.5; done
find we -name '*.wav' -print0 | xargs -0 -P 4 -I{} sh -c 'b=$(basename "$1" .wav); lame --quiet -V 2 "$1" "wy/$b.mp3"' _ {}
ls wy | wc -l
# oczekiwane: 4
# opcja-spoza-pomocy: --quiet — lame --longhelp
```

Koder zajmuje jeden rdzeń na plik, więc `-P` to liczba rdzeni, które wolno zająć (na wspólnym
serwerze najwyżej 4–8). Próba 16 plików po 60 s: równolegle `-P 8` 0,82 s, kolejno 6,03 s.
Nazwę pliku przekazuj jako argument (`_ {}` i `"$1"`), a nie wklejaj w tekst skryptu — nazwy
z apostrofem psują wtedy polecenie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| krzaki w tytule | `--id3v2-utf16` za `--tt` albo brak | `--id3v2-utf16` przed opcjami znaczników |
| pasek postępu w dziennikach | tryb interaktywny | `--quiet` |
| dźwięk przyspieszony z potoku | `-r` bez `-s`/`--bitwidth` | podaj parametry PCM |
| ucięty MP3, a `ffmpeg` zwraca 0 | błędy dekodowania tylko na stderr | `[ -z "$(ffmpeg -v error -i f.mp3 -f null - 2>&1)" ]` |
| większy plik niż oczekiwany | `-V 0`/`-V 2` na trudnym materiale | `-V 5`, CBR `-b 128`, mowa `-V 7 -m m` |
| gorsza jakość po konwersji | stratne → stratne | źródłem WAV albo FLAC |

Głośność ustaw **przed** kodowaniem (`ffmpeg-normalize` albo filtr `loudnorm` w `ffmpeg`, podcast
-16 LUFS) — koder stratny jej nie zmienia, a ponowne kodowanie po normalizacji pogarsza dźwięk.

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lame` · danaco-id-0503 · plik `SKILL.md`
