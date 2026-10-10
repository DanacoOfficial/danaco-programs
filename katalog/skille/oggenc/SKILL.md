---
name: oggenc
description: "Koduje WAV, FLAC i surowy PCM do Ogg Vorbis (oggenc z vorbis-tools 1.4.3): jakość -q -1…10, przepływność zarządzana, mono i zmiana częstotliwości przy kodowaniu, znaczniki Vorbis z polskimi literami, przeniesienie znaczników z FLAC, nazwy plików z szablonu. Używaj zawsze, gdy zadanie brzmi: zrób plik OGG, dźwięki do gry (Godot, Unity), pętla muzyczna bez przerwy, efekty dźwiękowe w małych plikach, muzyka w Ogg Vorbis ze znacznikami. Mowa i dźwięk na stronę w mniejszym pliku to opusenc, MP3 dla zgodności to lame, archiwum bez strat to flac."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0514
  program: oggenc
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "1.4.3"
---

# oggenc — koder Ogg Vorbis

`oggenc` (vorbis-tools 1.4.3, `/danaco-nexus/danaco-programs/bin/oggenc` → `/usr/bin/oggenc`)
koduje WAV (8/16/24 bit całkowite i 32 bit zmiennoprzecinkowe), FLAC i surowy PCM do Ogg Vorbis.
Komunikaty wypisuje po polsku. W pakiecie są też `oggdec` (dekoder), `vorbiscomment` (znaczniki bez
kodowania) i `ogginfo` (kontrola pliku).

## Kiedy `oggenc`, a kiedy inny program

| Zadanie | Program |
|---|---|
| dźwięki i muzyka do gry, silnik wymaga Vorbis | `oggenc -q 4…6` |
| pętla muzyczna bez kliknięć | `oggenc` albo `opusenc` (oba bezprzerwowe) |
| mowa, podcast, dźwięk na stronę w najmniejszym pliku | `opusenc` (24–32 kb/s mowa) |
| zgodność ze starymi odtwarzaczami | `lame` |
| archiwum bez strat | `flac` |
| cięcie, filtry, AAC, dźwięk w filmie | `ffmpeg` |

Vorbis przy niskich przepływnościach jest słabszy od Opus (mowa: `oggenc -q 0` 54 kB wobec
`opusenc --bitrate 24` 43 kB przy lepszej jakości Opus). Wybieraj go wtedy, gdy odbiorca wymaga
Vorbis albo potrzebna jest zgodność ze starszymi silnikami.

## Jakość i rozmiar (zmierzone 01.10.2026, 60 s muzyki 44,1 kHz stereo, WAV 10,58 MB)

| Ustawienie | Rozmiar | Przepływność | Czas |
|---|---|---|---|
| `-q 3` (domyślne) | 0,83 MB | ok. 111 kb/s | 0,42 s |
| `-q 6` | 1,57 MB | ok. 209 kb/s | 0,36 s |

`-q` przyjmuje też ułamki (`-q 4.5`). `-b`, `-m`, `-M` ustawiają przepływność średnią, minimalną
i maksymalną — używaj ich tylko wtedy, gdy odbiorca narzuca przepływność, bo VBR z `-q` daje lepszą
jakość na bajt. Energia powyżej 16 kHz przy `-q 3`: -44,5 dB wobec -39,3 dB oryginału — do muzyki
z wysokimi tonami `-q 5` lub wyżej.

## Przepisy

### Przepis 1. Ogg Vorbis z polskimi znacznikami

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 2 sine 440 vol 0.5
oggenc -Q -q 4 -t 'Żółw' -a 'Danaco' -l 'Próby' -N 3 -c 'COMMENT=zażółć' we.wav -o utwor.ogg
vorbiscomment -l utwor.ogg
ogginfo utwor.ogg | grep -c 'Playback length'
# oczekiwane: title=Żółw
# oczekiwane: COMMENT=zażółć
# oczekiwane: 1
```

`-t`, `-a`, `-l`, `-N`, `-G`, `-d` to tytuł, wykonawca, album, numer, gatunek i data; dowolne pole
dodaje `-c 'POLE=wartość'`. `-o` działa tylko przy jednym pliku wejściowym — przy wielu plikach
nazwy buduje `-n` (przepis 5).

### Przepis 2. WAV 32-bit całkowity: wykrycie i naprawa

```bash przepis
sox -n -r 44100 -c 2 w32.wav synth 1 sine 440
soxi -b w32.wav
kod=0; (oggenc -Q w32.wav -o zly.ogg) 2>/dev/null || kod=$?; echo "kod=$kod"
sox w32.wav -b 16 w16.wav
oggenc -Q w16.wav -o dobry.ogg && echo "kod=$?"
# oczekiwane: kod=139
# oczekiwane: kod=0
```

`sox -n … synth` bez `-b` zapisuje WAV 32 bit całkowity. `oggenc` wypisuje wtedy błąd formatu
i **pada z naruszeniem ochrony pamięci (kod 139)** — w skryptach sprawdzaj kod wyjścia, nie tylko
istnienie pliku. Naprawa: `sox we.wav -b 16 we16.wav` (albo `-b 24`, albo `-e floating-point`).

### Przepis 3. Źródło FLAC: znaczniki przechodzą same

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 2 sine 440 vol 0.5
flac -s -8 -T 'TITLE=Żółta łódź' -T 'ARTIST=Danaco' we.wav -o archiwum.flac
oggenc -Q -q 5 archiwum.flac -o z-flac.ogg
oggenc -Q -q 5 --discard-comments archiwum.flac -o bez.ogg
echo "z-flac: $(vorbiscomment -l z-flac.ogg | grep -c TITLE), bez: $(vorbiscomment -l bez.ogg | grep -c TITLE)"
# oczekiwane: z-flac: 1, bez: 0
```

Archiwum FLAC z kompletem znaczników to najlepsze źródło wszystkich wersji stratnych. Okładka
z FLAC do Vorbis nie przechodzi — tylko znaczniki tekstowe.

### Przepis 4. Efekty do gry: mono, mniejsza częstotliwość, bez przerw

```bash przepis
sox -n -r 48000 -c 2 -b 16 klik.wav synth 0.3 square 880 vol 0.3 fade 0 0.3 0.2
oggenc -Q -q 2 --downmix --resample 22050 klik.wav -o klik.ogg
ogginfo klik.ogg | grep -E 'Kanały|Channels|Rate|Częst' | head -2
oggdec -Q klik.ogg -o z.wav
echo "probki=$(soxi -s z.wav)"
# oczekiwane: probki=6615
```

`--downmix` (tylko stereo → mono) i `--resample` zmniejszają plik krótkich efektów kilkukrotnie.
Dekodowanie daje dokładnie tyle próbek, ile wejście (0,3 s × 22 050 Hz = 6615), więc pętle
w silnikach grają bez kliknięć — tego MP3 nie gwarantuje.

### Przepis 5. Cały katalog z nazwami z szablonu

```bash przepis
mkdir -p we wy
for i in 1 2 3; do sox -n -r 44100 -c 2 -b 16 "we/efekt $i.wav" synth 0.5 sine $((300*i)) vol 0.4; done
find we -name '*.wav' -print0 | xargs -0 -P 3 -n 1 sh -c 'b=$(basename "$1" .wav); oggenc -Q -q 4 "$1" -o "wy/$b.ogg"' _
ls wy
# oczekiwane: efekt 1.ogg
```

Jeden proces koduje na jednym rdzeniu; równolegle uruchamiaj najwyżej 4–8 procesów na wspólnym
serwerze. Alternatywa bez pętli: `oggenc -Q -q 4 -n 'wy/%t.ogg' -t A -t B a.wav b.wav` (`%a`, `%t`,
`%l`, `%n` = wykonawca, tytuł, album, numer).

## Zmiana znaczników bez kodowania

`vorbiscomment -a -t 'TITLE=Nowy' plik.ogg` dopisuje znacznik. `-w` **zastępuje wszystkie**:
po `vorbiscomment -w -t 'TITLE=Nowy'` zostaje tylko `TITLE` (wykonawca i data znikają).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 139, „nieobsługiwany podformat” | WAV 32 bit całkowity | `sox we.wav -b 16 we16.wav` |
| wejście MP3 odrzucone | `oggenc` nie czyta MP3 | dekoduj `lame --decode`, ale lepiej koduj ze źródła bezstratnego |
| `-o` zignorowane przy wielu plikach | `-o` tylko dla jednego pliku | pętla albo `-n` |
| pasek postępu w dziennikach | tryb interaktywny | `-Q` |
| „Pominięto fragment typu fact/LIST” | dodatkowe bloki WAV z `sox`/`ffmpeg` | nieszkodliwe |
| znaczniki zniknęły po edycji | `vorbiscomment -w` | `-a` |

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oggenc` · danaco-id-0514 · plik `SKILL.md`
