---
name: fluidsynth
description: "Renderuje plik MIDI (.mid, .midi) do dźwięku WAV, FLAC albo OGG przy użyciu banku brzmień SoundFont (.sf2) — zamienia zapis MIDI na realnie brzmiący plik audio z instrumentami General MIDI (fortepian, smyczki, dęte, perkusja), bez okna, bez karty dźwiękowej, kilkadziesiąt razy szybciej niż czas trwania utworu (FluidSynth 2.4.8; banki GeneralUser GS w zasobach i FluidR3_GM w /usr/share/sounds/sf2). Sięgaj po ten skill, gdy trzeba zrobić podkład audio z pliku MIDI, odsłuchać aranżację wyeksportowaną z musescore/lilypond albo wygenerowaną kodem (mido, pretty_midi w python-dzwiek), wyrenderować osobne ścieżki instrumentów (stemy), wypisać instrumenty banku SF2, wyciszyć kanał (np. perkusję), przyciąć ciszę i wyrównać głośność podkładu do filmu. Nie generuje MIDI ani nut (musescore, lilypond, mido), nie gra bibliotek SFZ (sfizz_render) i nie tworzy muzyki z opisu (acestep-ace-*, python-stable-audio)."
---

# fluidsynth — render MIDI bankiem SoundFont

## 1. Do czego służy, kiedy sięgać, a kiedy nie

FluidSynth to syntezator programowy zgodny ze specyfikacją SoundFont 2: odtwarza zdarzenia MIDI
(nuty, zmiany programu, kontrolery) na próbkach instrumentów zapisanych w banku `.sf2`. Numery
programów są wspólne dla wszystkich banków General MIDI (0 = fortepian, 40 = skrzypce, 56 = trąbka,
73 = flet; perkusja zawsze na kanale 10, w kodzie indeks 9), więc ten sam plik MIDI zagra na każdym
banku, tylko inną barwą.

Na tym serwerze nie ma karty dźwiękowej (ALSA: `cannot find card '0'`), więc jedyny sensowny tryb to
**szybki render do pliku `-F`**: program przetwarza cały utwór tak szybko, jak pozwala procesor,
i kończy działanie. Sprawdzone 29.09.2026 przy obciążeniu serwera 60–100: `Dance.mid` z przykładów
GeneralUser GS (93,7 s muzyki, 10 kanałów) renderuje się w 2,2–2,8 s.

Kiedy sięgać:
- podkład audio z gotowego pliku MIDI (do filmu, prezentacji, gry, demo aranżacji);
- odsłuch MIDI wyeksportowanego z `lilypond` (`.midi`) albo `musescore`, lub wygenerowanego kodem
  (`mido`, `pretty_midi` w `python-dzwiek`);
- osobne pliki audio dla kanałów MIDI (stemy do miksu), wyciszenie wybranego kanału;
- sprawdzenie, jakie instrumenty (presety) ma bank `.sf2` i jakie programy wybiera plik MIDI;
- wsadowy render wielu plików MIDI (równolegle, kilka sekund na utwór).

Kiedy NIE — i czym to zrobić na tym serwerze:

| Zadanie | Narzędzie zamiast fluidsynth |
|---|---|
| Realistyczny fortepian, orkiestra, perkusja z bibliotek SFZ (Salamander Grand, VSCO-2, VCSL, Virtuosity Drums, Sonatina) | `sfizz_render` (jeden instrument `.sfz` na wywołanie, skill `sfizz`) |
| Nuty do druku, partytura PDF/PNG, MusicXML | `lilypond`, `musescore` (z `xvfb-run -a`) |
| Brzmienie syntezatora VST3 (Surge XT) z pliku MIDI | `python-dawdreamer` |
| Render gotowego projektu LMMS | `lmms render projekt.mmpz -f wav -o podklad.wav` |
| Synteza dźwięku kodem (oscylatory, obwiednie, efekty proceduralne) | `csound`, `scsynth -N`, `tone-render` |
| Muzyka z opisu tekstowego | `acestep-ace-lm` + `acestep-ace-synth` (też z wokalem), `python-stable-audio` (instrumentalna); ACE-Step w PyTorch (`python-muzyka-ace`) wycofany 02.10.2026 |
| Efekty na gotowym pliku WAV (kompresor, pogłos Calf, zmiana wysokości) | `lv2apply` |
| Konwersja, przycinanie, fade | `sox`, `ffmpeg`; głośność w LUFS: `ffmpeg-normalize` |
| Odtwarzanie na żywo, wirtualny instrument MIDI, serwer `-s` | nie na tym serwerze: brak karty dźwiękowej; sterownik `-a file` pisze plik w czasie rzeczywistym |

Uwaga o MuseScore: dokumentacja GeneralUser GS (`documentation/README.md`) ocenia odtwarzanie tego
banku w MuseScore Studio 4 jako słabe (MuseScore wyłącza filtr dolnoprzepustowy), a FluidSynth jako
„Excellent”. Gdy partytura powstaje w MuseScore, a liczy się brzmienie, eksportuj MIDI i renderuj
fluidsynthem.

## 2. Ścieżki na serwerze

| Co | Ścieżka |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/fluidsynth` — dowiązanie do `/usr/bin/fluidsynth` (pakiet systemowy, bez nakładki) |
| Podręcznik | `man fluidsynth` (`/usr/share/man/man1/fluidsynth.1.gz`) — opcje i polecenia powłoki |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/dzwiek.json` (dział `dzwiek`, status `dziala`, zweryfikowano 2026-09-29) |
| Python z MIDI | `/danaco-nexus/danaco-programs/dzwiek/python-dzwiek/srodowisko/bin/python`: `mido` 1.3.3, `pretty_midi` 0.2.11.post0, `pyfluidsynth` 1.4.0 (moduł `fluidsynth`), `soundfile`, `numpy` |
| Inne biblioteki instrumentów (SFZ, dla `sfizz_render`) | `/danaco-nexus/danaco-programs/zasoby/media/instrumenty/` — `salamander-grand-piano`, `sfz-sso`, `vcsl`, `virtuosity-drums`, `vsco-2-ce` |
| Usługa systemd użytkownika | `/usr/lib/systemd/user/fluidsynth.service` + `/etc/default/fluidsynth` (`-r 48000 -z 512`) — do grania na karcie dźwiękowej, tu nieużywana |

Banki SoundFont (liczba presetów policzona poleceniem `inst 1`, pamięć zmierzona `/usr/bin/time`):

| Bank | Rozmiar | Presety | RSS procesu | Uwagi |
|---|---|---|---|---|
| `/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/GeneralUser-GS.sf2` | 32 MB | 287 | 67 MB | GeneralUser GS v2.0.3: 261 instrumentów (128 programów GM w banku 0, warianty w bankach 1–26) i 13 zestawów perkusji w banku 128 (te same z dopiskiem „Kit” w banku 120); bank z rejestru |
| `/usr/share/sounds/sf2/FluidR3_GM.sf2` | 148 MB | 189 | 177 MB | 128 programów GM, warianty w banku 8, 31 zestawów perkusji; **bank domyślny** |
| `/usr/share/sounds/sf2/FluidR3_GS.sf2` | 3,2 MB | 33 | — | tylko uzupełnienie GS (banki od 1, np. `001-120 Gtr. Cut Noise`); ładuj **po** FluidR3_GM, sam nie wystarczy |
| `/usr/share/sounds/sf2/sf_GMbank.sf2` (też `/usr/share/samples/sf_GMbank.sf2`) | 4,2 MB | 329 | 32 MB | mały bank GM z pakietu `csound-soundfont` |
| `/usr/share/calf/sf2/*.sf2` | małe | po 1 | — | szumy do wtyczki Calf Vinyl (Crackle, Crinkle, Hum, Motor, Noise, Rumble, Static) — nie instrumenty |

Bank domyślny: ustawienie `synth.default-soundfont` = `/usr/share/sounds/sf3/default-GM.sf3`, które
przez `/etc/alternatives/default-GM.sf3` prowadzi do `FluidR3_GM.sf2`. Render bez podania banku daje
wynik bit w bit identyczny z renderem na FluidR3_GM (sprawdzone sumą MD5).

Materiały GeneralUser GS w `/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/`:
- `documentation/README.md` — zalecane ustawienia FluidSynth (rozdz. 3.0.2 i 3.2.1),
  `documentation/LICENSE.txt` — licencja, `documentation/percussion map.pdf` — mapa perkusji;
- `demo MIDIs/*.mid` — 9 utworów demonstracyjnych (94–238 s) i `demo MIDIs/audio/*.ogg` — ich
  wzorcowe nagrania do porównania na ucho;
- `support/MIDI timing test.mid` (64 s, 16 kanałów) i `support/Reset GS & SF2.mid` (1 s) — pliki testowe.

## 3. Pliki tymczasowe i cache

- FluidSynth nie tworzy pamięci podręcznej i niczego nie zapisuje w `~`. Jedyny plik, który pisze,
  to wynik z `-F`.
- Próby renderuj w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp` (pliki nieużywane od 2 dni usuwa
  `systemd-tmpfiles`). W sesji, w której zmienna jest pusta albo stara:
  `export TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp; mkdir -p "$TMPDIR/midi-proba"`.
  Wynik końcowy zapisuj w katalogu projektu — nigdy w `~` ani w `$TMPDIR`.
- Rozmiary wyników (utwór 125 s, 48 kHz, stereo): WAV 16 bit 24 MB (ok. 11,5 MB na minutę),
  WAV 24 bit 36 MB, WAV float 48 MB, FLAC 16 bit 8,7 MB, FLAC 24 bit 18,3 MB, Ogg Vorbis 1,5 MB.
  9 utworów demonstracyjnych w WAV zajęło 294 MB — przy renderach wsadowych zapisuj FLAC albo sprzątaj
  pliki pośrednie.
- Próba bez zapisu (pomiar czasu, zrzut zdarzeń): `-F /dev/null -T raw`.
- Konfiguracji nie zapisuj w `~/.fluidsynth` (tak radzi dokumentacja GeneralUser GS, ale `~` jest
  zamknięty do zapisu). Tę samą treść trzymaj w pliku projektu i podawaj `-f plik.cfg` (przepis 7).

## 4. Przegląd opcji i ustawień

Składnia: `fluidsynth [opcje] [banki.sf2 ...] [pliki.mid ...]`. Typ pliku program rozpoznaje po
zawartości, nie po rozszerzeniu (przyjmuje `.midi` z lilypond). Kilka plików MIDI gra po kolei do
jednego wyniku (dwa razy `test.mid` 4,2 s → 10,97 s: pierwszy bez wybrzmienia, drugi z nim).

| Opcja | Znaczenie i zachowanie sprawdzone na serwerze |
|---|---|
| `-F plik` | szybki render do pliku; `-F -` pisze surowe próbki na stdout (do potoku) |
| `-r N` | częstotliwość próbkowania; domyślnie 44100, maksimum 96000 (`-r 192000` → błąd, kod 255) |
| `-g X` | wzmocnienie główne, domyślnie 0,2 (zakres 0–10) |
| `-T typ` | typ pliku: `auto` (domyślnie, po rozszerzeniu), `wav`, `flac`, `oga`, `aiff`, `w64`, `rf64`, `caf`, `raw` i inne z `-T help` |
| `-O format` | próbki: `s16` (domyślnie), `s24`, `s32`, `float`, `double`, `s8`, `u8` |
| `-E` | kolejność bajtów: `auto`, `little`, `big`, `cpu` (dla `-T raw`) |
| `-q` | bez powitania i komunikatu `Rendering audio to file ...` na stdout |
| `-n`, `-i` | bez sterownika wejścia MIDI i bez powłoki poleceń; przy `-F` wynik i tak identyczny, ale zostaw je (tak jest w rejestrze) |
| `-R 0/1`, `-C 0/1` | pogłos i chorus włącz/wyłącz |
| `-o nazwa=wartość` | dowolne ustawienie; `-o help` wypisuje wszystkie z wartościami domyślnymi |
| `-f plik.cfg` | wykonuje polecenia powłoki (`set`, `interp`, `router_*`) przed renderem |
| `-d` | zrzut zdarzeń MIDI na stdout (`event_post_prog 0 40`, `event_post_noteon 0 67 90`) |
| `-v` | komunikaty diagnostyczne (setki wierszy o próbkach banku) |
| `-a`, `-m`, `-z`, `-c`, `-s`, `-j`, `-p` | sterowniki audio/MIDI, bufory, serwer — do grania na żywo, tu bez użytku |

Ustawienia `-o` przydatne przy renderze (wartości domyślne z `-o help` w wersji 2.4.8):

| Ustawienie | Domyślnie | Kiedy zmieniać |
|---|---|---|
| `synth.gain` | 0.2 | to samo co `-g` |
| `synth.polyphony` | 256 | gęste aranżacje orkiestrowe; na `Dance.mid` 1024 dało wynik identyczny z 256 |
| `synth.reverb.damp` / `level` / `room-size` / `width` | 0.3 / 0.7 / 0.5 / 0.8 | już równe zaleceniom autora GeneralUser GS |
| `synth.chorus.depth` / `level` / `nr` / `speed` | 4.25 / 0.6 / 3 / 0.2 | GeneralUser GS zaleca 3.6 / 0.55 / 4 / 0.36 |
| `synth.dynamic-sample-loading` | False | `1` ładuje tylko używane próbki: FluidR3_GM 177 → 61 MB RSS, wynik identyczny |
| `synth.cpu-cores` | 1 | **nie zwiększaj** — przy obciążonym serwerze 2 rdzenie to 2,4× dłużej, 4 rdzenie 10–13× dłużej |
| `synth.default-soundfont` | `/usr/share/sounds/sf3/default-GM.sf3` | pusta wartość wyłącza cichy powrót do FluidR3 (przepis 15) |
| `synth.device-id`, `synth.midi-bank-select` | 16, `gs` | zgodność z komunikatami SysEx Roland GS |
| `player.reset-synth` | True | reset syntezatora między kolejnymi plikami MIDI |
| `audio.file.name` | `fluidsynth.wav` | nazwa wyniku sterownika `-a file` |

Polecenia powłoki przydatne w pliku `-f` albo na stdin: `set nazwa wartość`, `interp 7` (według
README GeneralUser GS najwyższa jakość interpolacji próbek; zmienia wynik względem domyślnego),
`fonts`, `inst ID` (lista presetów banku), `channels -verbose`, `router_clear`, `router_begin`,
`router_chan`, `router_end` (filtrowanie i przemapowanie zdarzeń), `gain`, `reverb`, `chorus`. Pełna
lista: `printf 'help all\n' | fluidsynth -qn -a file -o audio.file.name=/dev/null`.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Zmienne używane w przepisach:

```bash
export TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp PIPEWIRE_DEBUG=0   # PIPEWIRE_DEBUG=0 wycisza ostrzeżenia pw.conf
GU=/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/GeneralUser-GS.sf2
FR=/usr/share/sounds/sf2/FluidR3_GM.sf2
DEMO="/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/demo MIDIs"
PY=/danaco-nexus/danaco-programs/dzwiek/python-dzwiek/srodowisko/bin/python
```

### Przepis 1. Render MIDI do WAV 48 kHz z kontrolą wyniku

```bash
mkdir -p "$TMPDIR/midi-proba" && cd "$TMPDIR/midi-proba"
cp "$DEMO/Dance.mid" dance.mid
fluidsynth -qni "$GU" dance.mid -F dance.wav -r 48000 2> render.log; echo "kod=$?"
grep -v -E 'GLib|meta event|^\s*$' render.log          # prawdziwe błędy, bez szumu bibliotek
ffprobe -v error -show_entries format=duration,size:stream=sample_rate,channels -of default=nw=1 dance.wav
ffmpeg -hide_banner -nostats -i dance.wav -af volumedetect -f null - 2>&1 | grep -E 'mean_volume|max_volume'
```

Wynik: 2,8 s renderu, WAV 48 kHz stereo 16 bit, 125,2 s (24 MB), szczyt −5,6 dB, średnio −26,6 dB.
Stderr zawiera cztery nieszkodliwe komunikaty `GLib-GObject-CRITICAL` (nie wycisza ich nawet `-q`)
i 13 razy `Ignoring unrecognized meta event type 0x21` (zdarzenie „port MIDI”, bez znaczenia dla
dźwięku). Stdout przy `-q` jest pusty. Wynik jest powtarzalny: ten sam bank, plik i opcje dają
identyczną sumę MD5.

### Przepis 2. Jakie instrumenty ma bank SF2

```bash
printf 'inst 1\n' | fluidsynth -qn -a file -o audio.file.name=/dev/null "$GU" 2>/dev/null \
  | grep -E '^[0-9]{3}-[0-9]{3}' > presety-gu.txt
wc -l < presety-gu.txt                          # 287
grep -E '^000-(000|040|056|073)' presety-gu.txt # Grand Piano, Violin, Trumpet, Flute
grep '^128-' presety-gu.txt                     # zestawy perkusji: Standard 1, Room, Power, Jazz, Brush, Orchestral...
```

Format wiersza: `bank-program nazwa`. Sterownik `-a file` z nazwą `/dev/null` jest potrzebny, bo
powłoka poleceń uruchamia się tylko razem ze sterownikiem audio; bez `-a` program próbuje otworzyć
kartę dźwiękową, sypie błędami ALSA i kończy się kodem 255. Kilka banków naraz: `fonts` wypisze ich ID,
`inst 2` pokaże drugi.

### Przepis 3. Jakie programy i kanały wybiera plik MIDI

```bash
fluidsynth -qni -d "$GU" dance.mid -F /dev/null -T raw 2>/dev/null | grep event_post_prog | sort -u
fluidsynth -qni -d "$GU" dance.mid -F /dev/null -T raw 2>/dev/null | awk '{print $1}' | sort | uniq -c
```

`-d` wypisuje każde zdarzenie po przejściu przez router (`event_post_prog KANAŁ PROGRAM`,
`event_post_noteon KANAŁ NUTA GŁOŚNOŚĆ`). To samo z nazwami ścieżek, długością i kontrolerami daje mido:

```bash
$PY -c "
import mido; m = mido.MidiFile('dance.mid')
print('dlugosc', round(m.length, 1), 's, sciezek', len(m.tracks))
print(sorted({(x.channel, x.program) for t in m.tracks for x in t if x.type == 'program_change'}))
print('CC91 poglos:', sum(x.type == 'control_change' and x.control == 91 for t in m.tracks for x in t),
      'CC93 chorus:', sum(x.type == 'control_change' and x.control == 93 for t in m.tracks for x in t))"
```

`Dance.mid`: 93,7 s, 14 ścieżek, kanały 0–9, po 12 komunikatów CC91 i CC93. Brak CC93 w pliku oznacza,
że ustawienia chorusa nic nie zmienią (sprawdzone: na `test.mid` z przepisu 8 zmiana chorusa dała
wynik identyczny z domyślnym, na `Dance.mid` inny).

### Przepis 4. Głośność: wzmocnienie, przesterowanie, render w float

Domyślne `-g 0.2` jest bezpieczne dla gęstych aranżacji, ale ciche dla prostych. Pomiary na
`Dance.mid` (48 kHz):

| Wariant | Szczyt | RMS | Flat factor (obcięte szczyty) |
|---|---|---|---|
| `-g 0.2` (domyślnie), s16 | −5,6 dB | −26,6 dB | 0 |
| `-g 0.5`, s16 | 0,0 dB | −18,7 dB | 23,9 — przesterowane |
| `-g 1.0`, s16 | 0,0 dB | −12,8 dB | 29,3 — ok. 27,9 tys. obciętych próbek |
| `-g 1.0 -O float` | +8,4 dBFS | — | brak obcięcia, szczyty ponad 0 dB zachowane w pliku |

Bezpieczna droga do głośnego wyniku: render w float, potem jedno ściszenie albo normalizacja.

```bash
fluidsynth -qni -g 1.0 -O float "$GU" dance.mid -F dance-float.wav -r 48000 2>/dev/null
ffmpeg -hide_banner -nostats -i dance-float.wav -af astats=measure_perchannel=none:measure_overall=Peak_level \
  -f null - 2>&1 | grep 'Peak level'                              # 8.39 dB
ffmpeg -hide_banner -loglevel error -y -i dance-float.wav -af volume=-9dB -c:a pcm_s16le dance-glosny.wav
ffmpeg -hide_banner -nostats -i dance-glosny.wav \
  -af astats=measure_perchannel=none:measure_overall=Peak_level+RMS_level+Flat_factor -f null - 2>&1 \
  | grep -E 'Peak level|RMS level|Flat factor'                    # -0.61 dB, -21.7 dB, 0
```

Pomiar rób `ffmpeg` (`volumedetect`, `astats`). `sox ... stats` przycina próbki float do ±1
(pokaże 0 dB zamiast +8,4 dB), a bez `OMP_NUM_THREADS=1` przy obciążonym serwerze liczy kilkadziesiąt
sekund (zmierzone 25,7 s zamiast 0,07 s).

### Przepis 5. Przycięcie ciszy na początku i końcu

Wynik jest dłuższy niż utwór: FluidSynth renderuje, aż wybrzmią wszystkie głosy. `Dance.mid` trwa
93,7 s, dźwięk powyżej −60 dB kończy się w 96,4 s, a plik ma 125,2 s — ostatnie 29 s to ogon kanału
perkusji na poziomie −62 dB (średnio −81 dB). Wyłączenie pogłosu i chorusa (`-R0 -C0`) nie skraca
pliku. Na FluidR3_GM ten sam utwór ma 101,6 s. Na początku jest też 0,92 s ciszy z pliku MIDI.

```bash
OMP_NUM_THREADS=1 sox dance.wav dance-przyciety.wav silence 1 0.01 -60d reverse silence 1 0.01 -60d reverse
ffprobe -v error -show_entries format=duration -of csv=p=0 dance-przyciety.wav      # 94.21
# to samo w ffmpeg (94,56 s):
ffmpeg -hide_banner -loglevel error -y -i dance.wav -af \
  "silenceremove=start_periods=1:start_threshold=-60dB,areverse,silenceremove=start_periods=1:start_threshold=-60dB,areverse" \
  dance-przyciety-ff.wav
```

Obie wersje trwają ok. 0,2 s. Gdy utwór ma się kończyć łagodnie, dołóż wyciszenie, np. w sox
`fade 0 -0 0.5` na końcu łańcucha.

### Przepis 6. FLAC, OGG, 24 bity i MP3 przez potok

```bash
fluidsynth -qni "$GU" dance.mid -F dance.flac -r 48000               # FLAC 16 bit z rozszerzenia, 8,7 MB
fluidsynth -qni -T flac -O s24 "$GU" dance.mid -F dance24.flac -r 48000   # FLAC 24 bit, 18,3 MB
fluidsynth -qni "$GU" dance.mid -F dance.oga -r 48000                # Ogg Vorbis, 1,5 MB
fluidsynth -qni -T oga "$GU" dance.mid -F dance.ogg -r 48000         # .ogg tylko z jawnym -T oga
# MP3: surowe próbki na stdout, kodowanie ffmpeg (tu od razu z przycięciem ciszy):
fluidsynth -qni -T raw -O s16 -E little -r 48000 "$GU" dance.mid -F - 2>/dev/null \
  | ffmpeg -hide_banner -loglevel error -y -f s16le -ar 48000 -ac 2 -i - \
      -af "silenceremove=start_periods=1:start_threshold=-60dB,areverse,silenceremove=start_periods=1:start_threshold=-60dB,areverse" \
      -c:a libmp3lame -q:a 2 dance.mp3                            # 94,6 s, 2,3 MB
```

Pułapki wykryte próbami: `-F utwor.ogg` i `-F utwor.mp3` bez `-T` zapisują **WAV** z mylącym
rozszerzeniem (wykrywanie po rozszerzeniu zna `.oga`, nie `.ogg`); `-T m1a` kończy się komunikatem
`Failed to open audio file ... for writing`, kodem 0 i plikiem o rozmiarze 0 B. MP3 rób przez `ffmpeg`
albo `lame`, a typ wyniku zawsze sprawdzaj `ffprobe`.

### Przepis 7. Zalecane ustawienia GeneralUser GS w pliku konfiguracji

```bash
cat > gu-zalecane.cfg <<'EOF'
# GeneralUser GS, documentation/README.md, rozdz. 3.0.2 i 3.2.1
set synth.polyphony 512
set synth.chorus.depth 3.6
set synth.chorus.level 0.55
set synth.chorus.nr 4
set synth.chorus.speed 0.36
interp 7
EOF
fluidsynth -qni -f gu-zalecane.cfg "$GU" dance.mid -F dance-gu-cfg.wav -r 48000 2>/dev/null
```

Plik `-f` jest wykonywany przed renderem: `set synth.gain 0.05` w pliku dał szczyt −17,6 dB zamiast
−5,6 dB. Te same ustawienia podane jako `-o synth.chorus.depth=3.6 -o ...` dały plik identyczny
(MD5) z wersją z pliku — wybierz jedną formę. Pogłos w wersji 2.4 ma już domyślnie wartości zalecane
przez autora banku (0.3/0.7/0.5/0.8), a `synth.device-id` = 16 też jest domyślne. Nie przepisuj
z README `set synth.gain 0.5` bez pomiaru: na `Dance.mid` daje przesterowanie (flat factor 23,7).

### Przepis 8. MIDI wygenerowane kodem (mido) i render

`generuj_midi.py` (przechodzi `ruff check` i `ruff format --check`):

```python
"""Krótki utwór testowy: skrzypce (kanał 0), fortepian (kanał 1), perkusja (kanał 9)."""

import sys

import mido

TPB = 480  # tyknięć na ćwierćnutę
mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
tempo = mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(100))  # 100 BPM
mid.tracks.append(mido.MidiTrack([tempo]))


def sciezka(nazwa, kanal, program, nuty):
    """nuty: lista (wysokości, długość w ćwierćnutach, głośność 1-127)."""
    t = mido.MidiTrack([mido.MetaMessage("track_name", name=nazwa)])
    if kanal != 9:  # kanał 10 (indeks 9) to perkusja GM - bez program_change
        t.append(mido.Message("program_change", channel=kanal, program=program))
    for wysokosci, dl, vel in nuty:
        for n in wysokosci:
            t.append(mido.Message("note_on", channel=kanal, note=n, velocity=vel))
        for i, n in enumerate(wysokosci):
            czas = int(dl * TPB) if i == 0 else 0
            t.append(mido.Message("note_off", channel=kanal, note=n, time=czas))
    mid.tracks.append(t)


melodia = [([67], 1, 90), ([64], 0.5, 80), ([64], 0.5, 80), ([65], 1, 90)]
melodia += [([62], 0.5, 80), ([62], 0.5, 80), ([60], 0.5, 80), ([64], 0.5, 80)]
melodia += [([67], 2, 100)]
sciezka("Skrzypce", 0, 40, melodia)  # program 40 = Violin (GM 41, numeracja od 0)
akordy = [([48, 52, 55], 2, 70), ([43, 47, 50, 53], 2, 70), ([48, 52, 55], 2, 70)]
sciezka("Fortepian", 1, 0, akordy)  # program 0 = Acoustic Grand Piano
sciezka("Perkusja", 9, 0, [([36, 42], 1, 100), ([38, 42], 1, 100)] * 3)  # stopa, werbel
mid.save(sys.argv[1] if len(sys.argv) > 1 else "test.mid")
print(f"zapisano {len(mid.tracks)} ścieżki, długość {mid.length:.2f} s")
```

```bash
$PY generuj_midi.py test.mid                 # zapisano 4 ścieżki, długość 4.20 s
fluidsynth -qni "$GU" test.mid -F test.wav -r 48000 2>/dev/null
ffprobe -v error -show_entries format=duration -of csv=p=0 test.wav     # 6.77 (4,2 s + wybrzmienie)
```

Instrument wybiera `program_change` w pliku, nie opcja fluidsynth. Przy trzech instrumentach
i `-g 0.2` szczyt to tylko −19,9 dB — rzadkie aranżacje zawsze mierz i podgłaśniaj (przepis 4 albo 13).

### Przepis 9. Stemy: osobny plik audio dla każdego kanału

`rozdziel_kanaly.py` zostawia w każdej kopii wszystkie zdarzenia (tempo, programy, kontrolery,
SysEx), a usuwa nuty innych kanałów, przenosząc ich czas delta na następne zdarzenie:

```python
"""Dzieli plik MIDI na pliki po jednym kanale: nuty z kanału N, reszta zdarzeń bez zmian."""

import sys
from pathlib import Path

import mido

wej, katalog = Path(sys.argv[1]), Path(sys.argv[2])
katalog.mkdir(parents=True, exist_ok=True)
mid = mido.MidiFile(wej)
kanaly = sorted(
    {m.channel for t in mid.tracks for m in t if m.type in ("note_on", "note_off")}
)
for k in kanaly:
    nowy = mido.MidiFile(type=mid.type, ticks_per_beat=mid.ticks_per_beat)
    for t in mid.tracks:
        nt, zalegle = mido.MidiTrack(), 0
        for m in t:
            if m.type in ("note_on", "note_off") and m.channel != k:
                zalegle += m.time  # usuwamy nutę, ale zachowujemy jej czas delta
                continue
            nt.append(m.copy(time=m.time + zalegle))
            zalegle = 0
        nowy.tracks.append(nt)
    cel = katalog / f"{wej.stem}-k{k:02d}.mid"
    nowy.save(cel)
    print(cel)
```

```bash
$PY rozdziel_kanaly.py dance.mid stemy                    # 10 plików dance-k00.mid ... dance-k09.mid
export GU
ls stemy/*.mid | xargs -P 4 -I{} sh -c 'fluidsynth -qni "$GU" "$1" -F "${1%.mid}.wav" -r 48000 2>/dev/null' _ {}
```

10 stemów wyrenderowało się w 1,9 s. Stemy mają różne długości (wybrzmienie), więc przy miksie
wyrównuj je do najdłuższego (`sox -m -v 1 a.wav -v 1 b.wav ...` dopełnia ciszą; bez `-v 1` sox dzieli
każde wejście przez liczbę wejść). Suma stemów nie jest bit w bit równa pełnemu renderowi: różnica
ma RMS −67,6 dB, ale lokalne szczyty do −25 dB (to samo bez efektów i w float, a zwiększenie polifonii
nic nie zmienia) — do miksu wystarczy, do testów „zerowych” nie.

### Przepis 10. Wyciszenie kanału routerem, bez edycji pliku

```bash
cat > bez-perkusji.cfg <<'EOF'
# Router: nuty tylko z kanałów 0-8 i 10-15; pozostałe typy zdarzeń przechodzą bez zmian
router_clear
router_begin note
router_chan 0 8 1 0
router_end
router_begin note
router_chan 10 15 1 0
router_end
router_begin cc
router_end
router_begin prog
router_end
router_begin pbend
router_end
router_begin cpress
router_end
router_begin kpress
router_end
EOF
fluidsynth -qni -f bez-perkusji.cfg "$GU" test.mid -F test-bez-perkusji.wav -r 48000 2>/dev/null
```

`router_clear` usuwa **wszystkie** reguły, więc trzeba dodać reguły przepuszczające kontrolery,
programy i pitch bend — inaczej instrumenty dostaną domyślny program i głośność. Wynik na
`test.mid`: szczyt spadł z −19,9 do −23,8 dB, plik różni się od pełnego (perkusja zniknęła). Do
trwałej zmiany aranżacji wygodniejsze jest mido (przepis 9).

### Przepis 11. Wsadowy render katalogu MIDI

```bash
export GU; mkdir -p wsad
find "$DEMO" -maxdepth 1 -name '*.mid' -print0 \
  | xargs -0 -P 8 -I{} sh -c 'b=$(basename "$1" .mid); fluidsynth -qni "$GU" "$1" -F "wsad/$b.flac" -r 48000 2>/dev/null' _ {}
ls wsad | wc -l
```

9 utworów (razem ok. 26 min muzyki): po kolei 36,8 s, z `-P 8` 8,0 s. `find -print0` z `xargs -0`
znosi spacje i apostrofy w nazwach (`Santa Claus is Comin' to Town.mid`). Równoległość rób na poziomie
plików, nie przez `synth.cpu-cores` (pomiary w sekcji 7).

### Przepis 12. Nuty z lilypond jako MIDI do odsłuchu

```bash
cat > kotek.ly <<'EOF'
\version "2.24.0"
\score {
  \new Staff \with { midiInstrument = "flute" } \relative c'' {
    \tempo 4 = 96
    g4 e e f d d c8 e g2
  }
  \layout { }
  \midi { }
}
EOF
lilypond -dbackend=cairo -s -o kotek kotek.ly          # kotek.pdf i kotek.midi, 1,5 s
fluidsynth -qni "$GU" kotek.midi -F kotek.wav -r 48000 2>/dev/null
```

Bez bloku `\midi { }` lilypond nie zapisze MIDI. `midiInstrument = "flute"` trafia do pliku jako
program 73 (flet). Plik MIDI trwa 5,6 s, WAV 7,9 s (wybrzmienie).

### Przepis 13. Podkład do filmu: przycięcie, głośność w LUFS, zszycie z obrazem

```bash
OMP_NUM_THREADS=1 sox dance.wav podklad.wav silence 1 0.01 -60d reverse silence 1 0.01 -60d reverse
ffmpeg-normalize podklad.wav -o podklad-16lufs.wav -t -16 -tp -1.5 -ar 48000 -f
ffmpeg -hide_banner -nostats -i podklad-16lufs.wav -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I:|Peak:)' | tail -2
ffmpeg -hide_banner -loglevel error -y -i film.mp4 -i podklad-16lufs.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 192k -shortest -af "afade=t=out:st=8:d=2" film-z-podkladem.mp4
```

Wynik: −15,9 LUFS, szczyt −1,5 dBFS, 48 kHz (normalizacja 4 s). Bez `-ar 48000` `ffmpeg-normalize`
zapisał WAV **192 kHz**. Ostrzeżenie o przejściu w tryb dynamiczny oznacza, że liniowe podgłośnienie
przekroczyłoby limit szczytu — do podkładu muzycznego to zwykle w porządku; gdy dynamika ma zostać
nietknięta, obniż cel (`-t`) zgodnie z podpowiedzią w ostrzeżeniu. W przykładzie `afade` wycisza
ostatnie 2 s 10-sekundowego filmu (`st` = długość filmu − 2).

### Przepis 14. Render w Pythonie bez wywoływania programu

```python
import numpy as np
import pretty_midi
import soundfile as sf

GU = "/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/GeneralUser-GS.sf2"
pm = pretty_midi.PrettyMIDI("test.mid")
print([(i.name, i.program, i.is_drum, len(i.notes)) for i in pm.instruments])
audio = pm.fluidsynth(fs=48000, synthesizer=GU)  # mono float64, znormalizowane do szczytu 1.0
sf.write("pretty.wav", audio, 48000, subtype="PCM_16")
print(audio.shape, float(np.abs(audio).max()))  # (249600,) 1.0
```

`pretty_midi.fluidsynth` zwraca **mono** i domyślnie normalizuje do szczytu 1,0 (`normalize=False`
wyłącza); parametr `sf2_path` jest przestarzały (DeprecationWarning), używaj `synthesizer=`. Bez
banku użyje dołączonego do pretty_midi TimGM6mb.sf2. Niższy poziom (`pyfluidsynth`) daje stereo:

```python
# dalszy ciąg tego samego skryptu (np, sf i GU jak wyżej)
import fluidsynth

fs = fluidsynth.Synth(samplerate=48000.0, gain=0.5)
sfid = fs.sfload(GU)
fs.program_select(0, sfid, 0, 73)  # kanał 0, bank 0, program 73 = flet
fs.noteon(0, 72, 100)
a = fs.get_samples(48000)  # 1 s, int16 przeplatane L/R
fs.noteoff(0, 72)
b = fs.get_samples(24000)  # 0,5 s wybrzmienia
fs.delete()
sf.write("flet.wav", np.concatenate([a, b]).reshape(-1, 2), 48000, subtype="PCM_16")
```

Uruchamiaj przez `$PY`. Ostrzeżenia `SDL3 not initialized` i `GLib-GObject-CRITICAL` są nieszkodliwe.
Do renderu całych plików MIDI polecenie `fluidsynth -F` jest prostsze i daje stereo z efektami.

### Przepis 15. Porównanie banków i kolejność ładowania

```bash
for b in "$GU" "$FR" /usr/share/sounds/sf2/sf_GMbank.sf2; do
  n=$(basename "$b" .sf2)
  /usr/bin/time -f "$n: %e s, RSS %M KB" fluidsynth -qni "$b" dance.mid -F "dance-$n.wav" -r 48000 2>&1 | grep RSS
done
fluidsynth -qni "$FR" /usr/share/sounds/sf2/FluidR3_GS.sf2 dance.mid -F dance-fr-gs.wav -r 48000 2>/dev/null
test -r "$BANK" || echo "BRAK BANKU: $BANK"                 # przed renderem na banku ze zmiennej
```

Przy kilku bankach pierwszeństwo ma **ostatni** podany: `GU FR` dało plik identyczny z samym FR,
a `FR GU` — z samym GU. Dlatego uzupełnienie GS (`FluidR3_GS.sf2`) podawaj po `FluidR3_GM.sf2`.
Błędna ścieżka banku nie przerywa pracy: pojawia się `Parameter '...' not a SoundFont or MIDI file`,
program po cichu bierze bank domyślny (FluidR3_GM) i kończy się kodem 0 — stąd `test -r` przed
renderem albo `grep -q 'not a SoundFont' render.log`. Z `-o synth.default-soundfont=` zamiast
tego powstaje cisza (−90 dB) z ostrzeżeniami `No preset found on channel`.

## 6. Integracja z innymi programami serwera

- **Źródła MIDI**: `lilypond` (blok `\midi`, plik `.midi`), `musescore` (eksport do `.mid`,
  wymaga `xvfb-run -a`), kod w `python-dzwiek` (`mido`, `pretty_midi`, `music21`), `csound` i inne
  narzędzia zapisujące SMF.
- **Inne silniki dla tego samego MIDI**: `sfizz_render --sfz ... --midi utwor.mid --wav ... --use-eot`
  dla realistycznego fortepianu/orkiestry z SFZ (jeden instrument na wywołanie — połącz ze stemami
  z przepisu 9: np. fortepian z sfizz, reszta z fluidsynth, miks w `sox -m`), `python-dawdreamer` dla
  VST3 (Surge XT).
- **Obróbka wyniku**: `lv2apply` (np. Calf Reverb, x42 darc) na suchym renderze `-R0 -C0`,
  `sox` (przycinanie, fade), `ffmpeg-normalize` (LUFS), `rubberband` (tempo/wysokość audio).
- **Kodowanie**: `flac` / `-T flac`, `oggenc` lub `-T oga`, `opusenc`, `lame` albo `ffmpeg` do MP3
  (fluidsynth sam MP3 nie zapisze).
- **Wideo**: `ffmpeg -map 0:v -map 1:a -c:v copy -shortest` (przepis 13).
- **Kod w projekcie**: skrypty generujące MIDI to zwykły Python — trzymaj je w repozytorium projektu;
  w projektach Pythona `bramka` uruchamia na zmienionych plikach `ruff check` (skrypty z przepisów 8
  i 9 przechodzą `ruff check` i `ruff format --check`). Sam render nie jest kodem i bramka go nie
  sprawdza — kontrolę wyniku (czas, poziom, typ pliku) wpisz do skryptu budującego.

## 7. Wydajność

Pomiary z 29.09.2026, obciążenie serwera 60–110 (inne zadania na 32 rdzeniach):

| Zadanie | Czas | Pamięć |
|---|---|---|
| Start + krótki MIDI (4 s): GU / FluidR3_GM / sf_GMbank | 0,11 / 0,19 / 0,09 s | 67 / 177 / 32 MB |
| `Dance.mid` → 125 s WAV 48 kHz, GU | 2,8 s (ok. 45× szybciej niż czas utworu) | 67 MB |
| `Dance.mid`, FluidR3_GM | 2,2 s | 177 MB |
| `Dance.mid`, FluidR3_GM + `synth.dynamic-sample-loading=1` | 2,6 s | 61 MB |
| `Earth Day...mid` (16 kanałów, 190 s WAV), `cpu-cores` 1 / 2 / 4 | 3,0 / 7,3 / 29–41 s | — |
| 9 utworów demo: po kolei / `xargs -P 8` | 36,8 / 8,0 s | — |
| `-a file` zamiast `-F` (utwór 6,8 s) | 6,9 s — czas rzeczywisty | — |

Wnioski:
- Render jest jednowątkowy i lekki; zwiększanie `synth.cpu-cores` na obciążonym serwerze
  wielokrotnie spowalnia (wynik bez zmian, MD5 identyczne). Równoleglij całe pliki (`xargs -P`).
  FluidSynth nie należy do ciężkich programów AI — kilka procesów naraz jest w porządku.
- Wczytanie banku to ułamek sekundy (pliki są w pamięci podręcznej systemu), więc osobny proces na
  plik nie jest problemem. Pamięć ogranicza `synth.dynamic-sample-loading=1`.
- Najwięcej czasu w potoku zajmują narzędzia dookoła: `ffmpeg-normalize` (4 s na utwór),
  `sox stats` bez `OMP_NUM_THREADS=1` (25 s zamiast 0,07 s).
- Dysk: WAV 48 kHz/16 bit to ok. 11,5 MB na minutę; przy seriach zapisuj FLAC (ok. 3× mniej).

## 8. Typowe błędy: objaw → przyczyna → naprawa

- **`[W] pw.conf ... can't load config client.conf`** na stderr → biblioteka PipeWire bez
  konfiguracji klienta → nieszkodliwe; `PIPEWIRE_DEBUG=0` wycisza.
- **`GLib-GObject-CRITICAL ... g_param_spec_enum`** (4 wiersze, także z `-q`) → inicjalizacja bibliotek
  GLib → nieszkodliwe; odfiltruj `grep -v GLib` albo `2>/dev/null` po sprawdzeniu, że render działa.
- **`Ignoring unrecognized meta event type 0x21`** → zdarzenie „port MIDI” w pliku → bez wpływu na dźwięk.
- **`ALSA lib ... cannot find card '0'`, kod 255** → brak `-F`, program próbuje grać na karcie
  dźwiękowej → dodaj `-F plik.wav` (do listowania presetów: `-a file -o audio.file.name=/dev/null`).
- **Render trwa tyle, co utwór, `Failed to set thread to high priority`** → użyto `-a file` → `-F`.
- **Brzmi jak FluidR3 zamiast wybranego banku, `not a SoundFont or MIDI file`, kod 0** → literówka
  w ścieżce banku, cichy powrót do banku domyślnego → `test -r "$BANK"` przed renderem (przepis 15).
- **`No midi file specified!`, kod 255, brak wyniku** → zła ścieżka MIDI (ta sama wiadomość
  `not a SoundFont or MIDI file` wskazuje, który argument).
- **`requested set value for 'synth.sample-rate' out of range`** → `-r` powyżej 96000 → 48000 albo 96000.
- **Plik `.ogg` lub `.mp3` jest w środku WAV-em** → typ po rozszerzeniu zna `.oga`, nie `.ogg`
  i nie ma MP3 → `-T oga`, `.oga` albo kodowanie `ffmpeg`/`lame` (przepis 6).
- **Plik 0 B po `-T m1a`, kod 0** → brak zapisu MPEG w tej budowie → nie używaj `m1a`; sprawdzaj
  rozmiar i `ffprobe`.
- **WAV dłuższy od utworu nawet o 30 s** → wybrzmiewanie cichych głosów (ogon −62 dB) → przytnij ciszę
  (przepis 5); `-R0 -C0` nie pomaga.
- **Za cicho** → domyślne `-g 0.2` przy rzadkiej aranżacji (szczyt −19,9 dB) → zmierz i podgłośnij,
  najlepiej `ffmpeg-normalize` do LUFS.
- **Przesterowanie (szczyt 0,0 dB, flat factor > 0)** → za duże `-g` (już 0.5 na gęstym utworze) →
  mniejsze `-g` albo `-O float` i ściszenie (przepis 4).
- **Zmiana chorusa (albo pogłosu) nic nie daje** → plik nie wysyła CC93 (albo CC91) → sprawdź mido
  (przepis 3); poziom wysyłki ustawia plik MIDI, nie bank.
- **`synth.cpu-cores=4` wydłuża render z 3 s do 30–40 s** → synchronizacja wątków na obciążonym serwerze →
  zostaw 1, równoleglij pliki.
- **`sox stats` liczy kilkadziesiąt sekund, CPU kilkaset procent** → OpenMP w SoX_ng przy obciążonym
  serwerze → `OMP_NUM_THREADS=1 sox ...`.
- **`sox` pokazuje szczyt 0 dB w pliku float, a ffmpeg +8,4 dB** → sox przycina float do ±1 →
  mierz `ffmpeg -af astats`.
- **`ffmpeg-normalize` dał 192 kHz** → domyślny resampling filtra loudnorm → dodaj `-ar 48000`.
- **`DeprecationWarning: The parameter 'sf2_path' is deprecated`** (pretty_midi) → użyj
  `synthesizer=ścieżka`; pamiętaj, że wynik jest mono i znormalizowany.
- **Nie da się zapisać `~/.fluidsynth` (Permission denied)** → `~` zamknięty do zapisu (decyzja
  właściciela serwera) → plik konfiguracji w projekcie i `-f plik.cfg`.

## 9. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp PIPEWIRE_DEBUG=0`; próby w `$TMPDIR`, wynik w projekcie.
2. Bank istnieje (`test -r`) i jest świadomie wybrany (GU z rejestru, FluidR3_GM, ewentualnie + FluidR3_GS).
3. Polecenie ma `-qni`, `-F plik` i `-r 48000` (albo częstotliwość projektu, maks. 96000).
4. Typ wyniku zgodny z rozszerzeniem: `.wav`, `.flac`, `.oga` albo `-T`; MP3 przez ffmpeg/lame.
5. Stderr przejrzany bez szumu (`grep -v -E 'GLib|meta event'`): brak `not a SoundFont`, `No preset found`.
6. `ffprobe`: długość, częstotliwość, kanały; `volumedetect`/`astats`: brak przesterowania (flat factor 0).
7. Cisza na początku i ogon na końcu przycięte, jeśli wynik idzie do filmu albo ma być zapętlony.
8. Głośność docelowa ustawiona (`ffmpeg-normalize -t ... -ar 48000`) i zmierzona `ebur128`.
9. Przy serii: równolegle `xargs -P`, `synth.cpu-cores` = 1, FLAC zamiast WAV, pliki pośrednie usunięte.
10. Licencja banku sprawdzona przed publikacją (GeneralUser GS: `documentation/LICENSE.txt`, FluidR3: MIT).

## 10. Ścieżka nauki

1. Wyrenderuj `Dance.mid` (przepis 1) i porównaj ze wzorcem `demo MIDIs/audio/Dance.ogg` — słuchem
   i czasem trwania (wzorzec 96,0 s, render 125,2 s, po przycięciu 94,2 s).
2. Wypisz presety GU i FluidR3 (przepis 2) i zrzut zdarzeń `-d` jednego utworu (przepis 3); znajdź
   w pliku MIDI program, kanał perkusji i kontrolery CC91/CC93.
3. Zmierz poziomy przy `-g 0.2`, `0.5`, `1.0` i w float (przepis 4) — naucz się rozpoznawać
   przesterowanie po `Flat factor`.
4. Wygeneruj własny plik mido (przepis 8), zmień programy i tempo, wyrenderuj na trzech bankach
   (przepis 15).
5. Przećwicz konfigurację `-f` i odpowiedniki `-o` (przepis 7) oraz router (przepis 10).
6. Zrób stemy (przepis 9), zmiksuj je w `sox -m -v 1 ...` i porównaj z pełnym renderem.
7. Złóż pełny potok podkładu: lilypond lub mido → fluidsynth → przycięcie → LUFS → ffmpeg z obrazem
   (przepisy 12 i 13).
8. Dla porównania wyrenderuj ten sam MIDI fortepianu w `sfizz_render` (Salamander Grand) i oceń, kiedy
   warto sięgać po SFZ zamiast SoundFontu.

Licencje: FluidSynth — LGPL (`fluidsynth --version`). GeneralUser GS v2.0.3 — licencja autora
(`documentation/LICENSE.txt`): swobodne użycie do własnej muzyki, prywatnie i komercyjnie, także
w projektach programistycznych; autor zastrzega, że nie może na 100% potwierdzić pochodzenia
wszystkich próbek. FluidR3 (Frank Wen, pakiety `fluid-soundfont-gm` i `fluid-soundfont-gs`) — licencja
MIT według `/usr/share/doc/fluid-soundfont-gm/copyright`.
