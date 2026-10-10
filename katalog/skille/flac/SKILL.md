---
name: flac
description: "Koduje dźwięk bezstratnie do FLAC i dekoduje z powrotem do WAV bit w bit (flac 1.5.0), sprawdza integralność plików wbudowaną sumą MD5 (-t), już przy kodowaniu zapisuje znaczniki, okładkę i ReplayGain, wycina fragment przy dekodowaniu. Używaj zawsze, gdy zadanie brzmi: archiwum nagrań bez straty jakości, zamień WAV na FLAC albo FLAC na WAV, zmniejsz WAV bez pogorszenia dźwięku, sprawdź, czy plik FLAC nie jest uszkodzony, przygotuj źródło do kodowania MP3, Opus i Ogg, także gdy użytkownik nie wymienia nazwy programu. Edycja znaczników gotowego FLAC to metaflac, pliki stratne do sieci to opusenc, lame i oggenc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0497
  program: flac
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "1.5.0"
---

# flac — bezstratne archiwum dźwięku

`flac` (Xiph.Org, wersja 1.5.0, `/danaco-nexus/danaco-programs/bin/flac` → `/usr/bin/flac`) zamienia
WAV, AIFF i surowy PCM na FLAC i z powrotem. Dekodowanie odtwarza próbki bit w bit, a każdy plik niesie
sumę MD5 próbek, więc `flac -t` wykrywa także ciche uszkodzenia. Dlatego FLAC jest właściwym formatem
archiwum i źródłem dla wszystkich wersji stratnych: `opusenc` i `oggenc` czytają FLAC wprost
i przenoszą jego znaczniki.

## Kiedy `flac`, a kiedy inny program

| Zadanie | Program | Dlaczego |
|---|---|---|
| archiwum nagrań, przekaz do dalszej obróbki | `flac -8` | bezstratnie, 50–75 % rozmiaru WAV, test MD5 |
| tytuł, okładka, ReplayGain w gotowym FLAC | `metaflac` | bez ponownego kodowania |
| dźwięk z filmu, MP3, M4A albo Opus do FLAC | `ffmpeg -c:a flac` | `flac` czyta tylko WAV, AIFF, RAW i FLAC |
| mały plik do sieci, podcast | `opusenc` | 10–20 razy mniejszy niż FLAC |
| najszersza zgodność odtwarzaczy | `lame` | MP3 |
| cięcie, efekty, zmiana częstotliwości | `sox`, `ffmpeg` | `flac` tylko koduje i dekoduje |

## Poziomy kompresji — pomiar na serwerze

Pomiar 10.10.2026 na danaco-nexus (obciążenie ok. 55, `nice -n 10`, czas procesora user+sys).
Muzyka: 30 s utworu „Cloud Dancer” (Kevin MacLeod) zdekodowane do WAV 44,1 kHz stereo 16 bit,
5,29 MB. Mowa: lektor `piper` (głos `pl_PL-gosia-medium`), 14,4 s, WAV 22,05 kHz mono, 634 kB.

| Polecenie | Rozmiar | Część WAV | Czas procesora |
|---|---|---|---|
| `flac -0` (muzyka) | 3,80 MB | 72 % | 0,02 s |
| `flac -5` (domyślny) | 3,67 MB | 69 % | 0,04 s |
| `flac -8` (= `--best`) | 3,65 MB | 69 % | 0,10 s |
| `ffmpeg -c:a flac -compression_level 8` | 3,68 MB | 70 % | 0,14 s |
| `flac -8` (mowa) | 372 kB | 59 % | 0,01 s |
| `flac -d` (dekodowanie muzyki) | — | — | 0,02 s |

Wnioski: `-8` daje tylko ok. 0,6 % mniej niż `-5` przy dwa razy dłuższym kodowaniu, ale i tak
koduje kilkaset razy szybciej niż czas rzeczywisty — do archiwum zawsze `-8`. `-0` używaj tylko przy
nagrywaniu na żywo na słabym sprzęcie. Muzyka z gęstym miksem schodzi do ok. 70 % WAV, mowa i nagrania
akustyczne do 50–60 %. `flac --best` i `flac -8` dają identyczny plik (sprawdzone `cmp`).

## Przepisy

### Przepis 1. WAV → FLAC → WAV bez utraty ani jednej próbki

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 3 sine 440 sine 660 vol 0.5
flac -s -8 we.wav -o archiwum.flac
flac -s -d archiwum.flac -o odtworzone.wav
cmp <(sox we.wav -t raw -) <(sox odtworzone.wav -t raw -) && echo "próbki identyczne"
metaflac --show-total-samples archiwum.flac
# oczekiwane: próbki identyczne
# oczekiwane: 132300
```

Porównuj próbki, nie całe pliki WAV: nagłówek WAV po dekodowaniu może się różnić od źródła (inne
bloki `LIST`), a dźwięk jest ten sam.

### Przepis 2. Znaczniki, okładka i ReplayGain w jednym kroku kodowania

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 3 sine 440 sine 660 vol 0.5
ffmpeg -v error -f lavfi -i color=c=0x2050a0:s=500x500 -frames:v 1 okladka.jpg
flac -s -8 --replay-gain -T "TITLE=Żółta łódź" -T ARTIST=Danaco -T DATE=2026 --picture=okladka.jpg we.wav -o utwor.flac
metaflac --show-tag=TITLE --show-tag=REPLAYGAIN_TRACK_GAIN utwor.flac
metaflac --list --block-type=PICTURE utwor.flac | grep -c 'MIME type: image/jpeg'
# oczekiwane: TITLE=Żółta łódź
# oczekiwane: REPLAYGAIN_TRACK_GAIN=
```

`-T` zapisuje znaczniki Vorbis w UTF-8 (polskie litery bez dodatkowych opcji). `--replay-gain`
liczy korektę głośności dla odtwarzacza; plik się nie zmienia. Przy kilku plikach podanych naraz
dopisuje też wartości albumu, a pliki muszą mieć tę samą częstotliwość. Okładkę i znaczniki
w istniejącym pliku zmienia `metaflac`.

### Przepis 3. Test integralności: plik dobry i uszkodzony

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 3 sine 440 sine 660 vol 0.5
flac -s -8 we.wav -o dobry.flac
cp dobry.flac zly.flac
printf '\xff\xff\xff\xff' | dd of=zly.flac bs=1 seek=20000 conv=notrunc 2>/dev/null
flac -s -t dobry.flac && echo "dobry: kod 0"
flac -s -t zly.flac 2>/dev/null || echo "uszkodzony: kod $?"
# oczekiwane: dobry: kod 0
# oczekiwane: uszkodzony: kod 1
```

Cztery zmienione bajty w środku pliku dają `LOST_SYNC` i kod 1. Do kontroli całego archiwum:
`find archiwum -name '*.flac' -print0 | xargs -0 -n 1 -P 8 flac -s -t` — każdy plik z błędem wypisze
swoją nazwę z `ERROR while decoding data`.

### Przepis 4. Fragment przy dekodowaniu i potok do kodera stratnego

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 3 sine 440 sine 660 vol 0.5
flac -s -8 we.wav -o a.flac
flac -s -d --skip=44100 --until=88200 a.flac -o fragment.wav
soxi -D fragment.wav
flac -s -d -c a.flac | lame --quiet -V 2 - a.mp3
ffprobe -v error -show_entries stream=codec_name -of csv=p=0 a.mp3
# oczekiwane: 1.000000
# oczekiwane: mp3
```

`--skip` i `--until` podawaj w próbkach (44100 = 1 s przy 44,1 kHz). Zapis czasu `mm:ss.ss` zależy
od ustawień regionalnych: na tym serwerze (`LANG=pl_PL.UTF-8`) `--skip=00:01.50` kończy się
`ERROR: invalid value for --skip`, działa `--skip=00:01,50` albo `LC_ALL=C`. `-c` wypisuje WAV na
standardowe wyjście — tak podasz archiwum do `lame`, `opusenc` czy `oggenc` bez pliku pośredniego.

### Przepis 5. 24 bity i nietypowe WAV

```bash przepis
sox -n -r 48000 -c 2 -b 24 studio.wav synth 2 sine 1000 vol 0.5
sox -n -r 48000 -c 1 int32.wav synth 1 sine 440
flac -s -8 studio.wav -o studio.flac
flac -s -8 int32.wav -o int32.flac
metaflac --show-bps studio.flac int32.flac
# oczekiwane: studio.flac:24
# oczekiwane: int32.flac:32
```

`flac` przyjmuje WAV 32-bit całkowity (domyślny wynik `sox -n … synth`), którego nie przyjmują
`opusenc` i `oggenc`. Ostrzeżenie `skipping unknown chunk 'fact'` albo `'LIST'` jest nieszkodliwe;
`--keep-foreign-metadata` zachowa te bloki, gdy WAV ma wrócić do stanu identycznego co do bajtu.

## Kiedy przez `ffmpeg` zamiast `flac`

- Źródłem jest film, MP3, M4A, Opus albo inny format niż WAV/AIFF: `flac` odrzuca MP3 komunikatem
  `for encoding a raw file you must specify a value for --endian…` (kod 1), więc
  `ffmpeg -i film.mp4 -vn -c:a flac -compression_level 8 dzwiek.flac`.
- W tym samym kroku potrzebna jest zmiana częstotliwości, kanałów albo filtr (`-ar 48000 -ac 1`).
- W każdym innym przypadku `flac`: mniejszy plik (3,65 wobec 3,68 MB), szybszy, ma `-t`, `--skip`,
  `--replay-gain` i znaczniki w jednym wywołaniu.

## Pułapki

- Istniejący plik wyjściowy: `ERROR: output file … already exists, use -f to override`, kod 1. W skryptach
  dodaj `-f`, gdy nadpisanie jest zamierzone.
- `-o` działa tylko z jednym plikiem wejściowym (`-o/--output-name cannot be used with multiple files`);
  przy wielu plikach `flac` sam tworzy nazwy `<plik>.flac` obok źródeł.
- Pasek postępu i statystyki idą na stderr; w skryptach `-s` i sprawdzanie kodu wyjścia.
- `--delete-input-file` usuwa źródło po udanym kodowaniu — nie używaj go w archiwizacji bez osobnego
  `flac -t`, bo usunięcia nie cofniesz.
- Podnoszenie parametrów nie poprawia jakości: WAV 16 bit/44,1 kHz zapisany jako 24 bit/96 kHz daje
  większy FLAC z tym samym dźwiękiem.
- Kodowanie to jeden rdzeń na plik; katalogi koduj równolegle (`xargs -P 8`), a nie jednym
  wywołaniem z wieloma plikami.

## Kontrola wyniku

1. `flac -s -t plik.flac` — kod 0.
2. `metaflac --show-total-samples --show-sample-rate --show-bps --show-channels plik.flac` — zgodne ze źródłem.
3. Znaczniki: `metaflac --export-tags-to=- plik.flac`.

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flac` · danaco-id-0497 · plik `SKILL.md`
