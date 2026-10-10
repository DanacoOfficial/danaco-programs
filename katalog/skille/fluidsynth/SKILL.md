---
name: fluidsynth
description: "Renderuje pliki MIDI (.mid, .midi) do WAV, FLAC albo Ogg bankiem brzmień SoundFont .sf2 (FluidSynth 2.4.8; GeneralUser GS w zasobach, FluidR3_GM w systemie): instrumenty General MIDI, perkusja, pogłos i chorus, bez okna i karty dźwiękowej, kilkadziesiąt razy szybciej niż czas utworu. Używaj zawsze, gdy trzeba zrobić podkład audio z pliku MIDI, odsłuchać aranżację z musescore, lilypond albo wygenerowaną kodem (mido, pretty_midi), wyrenderować osobne ścieżki instrumentów, wypisać instrumenty banku, wyciszyć kanał, przyciąć ciszę i wyrównać głośność podkładu do filmu. Nie tworzy nut ani MIDI (musescore, lilypond, mido), nie gra bibliotek SFZ (sfizz_render) ani wtyczek VST3 (python-dawdreamer) i nie generuje muzyki z opisu (acestep-ace-lm, python-stable-audio)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0498
  program: fluidsynth
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "2.4.8"
---

# fluidsynth — render MIDI bankiem SoundFont

FluidSynth odtwarza zdarzenia MIDI na próbkach banku `.sf2`. Numery programów General MIDI są wspólne
dla banków (0 fortepian, 40 skrzypce, 56 trąbka, 73 flet; perkusja na kanale 10, w kodzie indeks 9),
więc ten sam plik zagra na każdym banku inną barwą. Serwer nie ma karty dźwiękowej — jedyny sensowny
tryb to szybki render do pliku `-F`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `fluidsynth` → `/usr/bin/fluidsynth` (pakiet systemowy), runtime 2.4.8 |
| bank zalecany | `/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/GeneralUser-GS.sf2` (287 presetów) |
| bank domyślny | `/usr/share/sounds/sf2/FluidR3_GM.sf2` — także cichy zamiennik przy błędnej ścieżce banku |
| przykłady | `…/generaluser-gs/demo MIDIs/*.mid` (9 utworów, wzorce `audio/*.ogg`) |
| Python z MIDI | `python-dzwiek` (mido, pretty_midi, pyfluidsynth) |
| czas | `Dance.mid` (125 s wyniku) w 2,8–3,1 s; jeden wątek |

| Zadanie | Program |
|---|---|
| podkład z pliku MIDI bankiem GM | `fluidsynth` |
| realistyczny fortepian, orkiestra z bibliotek SFZ | `sfizz_render` |
| syntezator VST3 z MIDI | `python-dawdreamer` |
| nuty do druku, MusicXML | `musescore`, `lilypond` |
| muzyka z opisu | `acestep-ace-lm`, `python-stable-audio` |
| LUFS, przycięcie, kodowanie | `ffmpeg-normalize`, `sox`, `ffmpeg`, `lame` |

## Przepisy

### Przepis 1. MIDI z kodu i render do WAV 48 kHz

```bash przepis
GU=/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/GeneralUser-GS.sf2
python-dzwiek "$SKILL_DIR/scripts/generuj_midi.py" test.mid
fluidsynth -qni "$GU" test.mid -F test.wav -r 48000 2> render.log
grep -v -E 'GLib|meta event|^\s*$' render.log || echo "stderr bez błędów"
ffprobe -v error -show_entries stream=sample_rate,channels -of csv=p=0 test.wav
# oczekiwane: zapisano 4 ścieżki, długość 4.20 s
# oczekiwane: stderr bez błędów
# oczekiwane: 48000,2
```

Instrument wybiera `program_change` w pliku, nie opcja programu. Stderr zawiera nieszkodliwe
`GLib-GObject-CRITICAL` i `Ignoring unrecognized meta event` — odfiltruj, ale przejrzyj resztę.
Bez `-F` program próbuje grać na karcie (ALSA, kod 255). WAV jest dłuższy od utworu o wybrzmienie.

### Przepis 2. Instrumenty banku

```bash przepis
GU=/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/GeneralUser-GS.sf2
printf 'inst 1\n' | fluidsynth -qn -a file -o audio.file.name=/dev/null "$GU" 2>/dev/null \
  | grep -E '^[0-9]{3}-[0-9]{3}' > presety.txt
wc -l < presety.txt; grep -c '^128-' presety.txt
# oczekiwane: 287
# oczekiwane: 13
```

Format wiersza: `bank-program nazwa`; bank 128 to zestawy perkusji. Powłoka poleceń działa tylko ze
sterownikiem audio, stąd `-a file` do `/dev/null`. Zdarzenia pliku MIDI (programy, kanały) wypisuje
`fluidsynth -qni -d "$GU" utwor.mid -F /dev/null -T raw`.

### Przepis 3. Głośność bez przesterowania: render w float

```bash przepis
# limit: 300
GU=/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/GeneralUser-GS.sf2
cp "/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/demo MIDIs/Dance.mid" dance.mid
nice -n 10 fluidsynth -qni -g 1.0 -O float "$GU" dance.mid -F dance-float.wav -r 48000 2>/dev/null
ffmpeg -hide_banner -nostats -i dance-float.wav -af astats=measure_perchannel=none:measure_overall=Peak_level -f null - 2>&1 \
  | awk '/Peak level/ {print ($NF > 0) ? "szczyt ponad 0 dB zachowany" : "bez nadmiaru"}'
ffmpeg -hide_banner -loglevel error -y -i dance-float.wav -af volume=-9dB -c:a pcm_s16le dance.wav
ffmpeg -hide_banner -nostats -i dance.wav -af volumedetect -f null - 2>&1 | awk '/max_volume/ {print ($5 < 0) ? "bez przesterowania" : "przester"}'
# oczekiwane: szczyt ponad 0 dB zachowany
# oczekiwane: bez przesterowania
```

Domyślne `-g 0.2` jest ciche przy rzadkich aranżacjach (szczyt −19,9 dB), a już `-g 0.5` w s16 obcina
szczyty gęstego utworu. Render w float zachowuje szczyty ponad 0 dB (+8,4 dB), potem jedno ściszenie
albo `ffmpeg-normalize`. Float mierz `ffmpeg`, nie `sox` (przycina do ±1).

### Przepis 4. Typ pliku wynikowego: `.ogg` to w środku WAV

```bash przepis
GU=/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/GeneralUser-GS.sf2
python-dzwiek "$SKILL_DIR/scripts/generuj_midi.py" t.mid > /dev/null
fluidsynth -qni "$GU" t.mid -F zly.ogg 2>/dev/null
fluidsynth -qni -T oga "$GU" t.mid -F dobry.ogg 2>/dev/null
fluidsynth -qni "$GU" t.mid -F t.flac -r 48000 2>/dev/null
for f in zly.ogg dobry.ogg t.flac; do ffprobe -v error -show_entries stream=codec_name -of csv=p=0 "$f"; done
# oczekiwane: pcm_s16le
# oczekiwane: vorbis
# oczekiwane: flac
```

Wykrywanie po rozszerzeniu zna `.wav`, `.flac`, `.oga`, nie `.ogg` ani `.mp3`. MP3 — potok `-T raw -F -`
do `ffmpeg` albo `lame` (`references/potoki-i-python.md`); typ wyniku zawsze sprawdzaj `ffprobe`.

### Przepis 5. Błędna ścieżka banku nie przerywa pracy

```bash przepis
python-dzwiek "$SKILL_DIR/scripts/generuj_midi.py" t.mid > /dev/null
BANK=/danaco-nexus/danaco-programs/zasoby/media/instrumenty/brak.sf2
kod=0; fluidsynth -qni "$BANK" t.mid -F t.wav 2> render.log || kod=$?
grep -o 'not a SoundFont or MIDI file' render.log | head -1; echo "kod=$kod"
test -r "$BANK" || echo "BRAK BANKU"
# oczekiwane: not a SoundFont or MIDI file
# oczekiwane: kod=0
# oczekiwane: BRAK BANKU
```

Program po cichu bierze FluidR3_GM i kończy się sukcesem — przed renderem `test -r "$BANK"`, po renderze
`grep -q 'not a SoundFont' render.log`.

### Przepis 6. Stemy: osobny plik na kanał i przycięcie ciszy

```bash przepis
GU=/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/GeneralUser-GS.sf2
python-dzwiek "$SKILL_DIR/scripts/generuj_midi.py" test.mid > /dev/null
python-dzwiek "$SKILL_DIR/scripts/rozdziel_kanaly.py" test.mid stemy
for m in stemy/*.mid; do fluidsynth -qni "$GU" "$m" -F "${m%.mid}.wav" -r 48000 2>/dev/null; done
OMP_NUM_THREADS=1 sox stemy/test-k00.wav skrzypce.wav silence 1 0.01 -60d reverse silence 1 0.01 -60d reverse
ls stemy/*.wav | wc -l; soxi -D skrzypce.wav | cut -c1-1
# oczekiwane: stemy/test-k09.mid
# oczekiwane: 3
# oczekiwane: 4
```

Każdy stem zachowuje tempo, programy i kontrolery; różne długości wyrównuje miks `sox -m -v 1 …`.
Przycięcie ciszy ścina ciszę z pliku MIDI na początku i ogon wybrzmienia (w `Dance.mid` 29 s ogona
na −62 dB); `-R0 -C0` nie skraca pliku.

### Wsad katalogu

```bash
export GU
find wejscie -maxdepth 1 -name '*.mid' -print0 \
  | xargs -0 -P 4 -I{} sh -c 'b=$(basename "$1" .mid); fluidsynth -qni "$GU" "$1" -F "wynik/$b.flac" -r 48000 2>/dev/null' _ {}
```

Równoleglij pliki, nie `synth.cpu-cores` — na obciążonym serwerze więcej rdzeni na jeden render
wydłuża go kilkunastokrotnie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ALSA … cannot find card '0'`, kod 255 | brak `-F` | `-F plik.wav` |
| brzmi jak FluidR3, kod 0 | błędna ścieżka banku | `test -r`, `grep 'not a SoundFont'` |
| `.ogg`/`.mp3` z WAV w środku | typ po rozszerzeniu | `-T oga`, MP3 przez `ffmpeg` |
| plik 0 B po `-T m1a` | brak zapisu MPEG | nie używaj `m1a` |
| za cicho | `-g 0.2` | pomiar i `ffmpeg-normalize` |
| przester | `-g` ≥ 0.5 w s16 | `-O float` i ściszenie |
| WAV o 30 s dłuższy | ogon cichych głosów | przycięcie ciszy (przepis 6) |
| render trwa tyle, co utwór | `-a file` zamiast `-F` | `-F` |
| `-r 192000` błąd | maksimum 96000 | 48000 |
| `~/.fluidsynth` nie zapisuje się | `~` zamknięty | `-f plik.cfg` w projekcie |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/generuj_midi.py` | krótki MIDI testowy (skrzypce, fortepian, perkusja) albo wzór generowania MIDI w mido |
| `scripts/rozdziel_kanaly.py` | stemy: plik MIDI po jednym kanale z zachowaniem tempa i kontrolerów |
| `references/banki-i-ustawienia.md` | wybór banku, kolejność banków, opcje i `-o`, plik `-f` z zaleceniami GeneralUser GS, router kanałów |
| `references/potoki-i-python.md` | MP3, nuty z lilypond, podkład do filmu w LUFS, render w Pythonie, wydajność wsadu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fluidsynth` · danaco-id-0498 · plik `SKILL.md`
