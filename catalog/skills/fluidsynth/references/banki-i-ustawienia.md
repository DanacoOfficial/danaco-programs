---
skill: fluidsynth
danaco-id: danaco-id-0498
program: fluidsynth
plik: references/banki-i-ustawienia.md
temat: "Banki SoundFont na serwerze, opcje i ustawienia -o, plik konfiguracji -f, router kanałów"
---

# Banki, opcje i ustawienia

## Kiedy czytać ten plik

Gdy wybierasz bank brzmień, stroisz efekty i polifonię, chcesz zapisać ustawienia zalecane przez
autora banku, wyciszyć kanał bez edycji pliku MIDI albo potrzebujesz opcji spoza `SKILL.md`.

## Banki SoundFont

| Bank | Rozmiar | Presety | RSS | Uwagi |
|---|---|---|---|---|
| `/danaco-nexus/danaco-programs/assets/media/instrumenty/generaluser-gs/GeneralUser-GS.sf2` | 32 MB | 287 | 67 MB | GeneralUser GS 2.0.3: 128 programów GM w banku 0, warianty w bankach 1–26, 13 zestawów perkusji w banku 128 |
| `/usr/share/sounds/sf2/FluidR3_GM.sf2` | 148 MB | 189 | 177 MB | bank domyślny (`synth.default-soundfont` przez `/etc/alternatives`) |
| `/usr/share/sounds/sf2/FluidR3_GS.sf2` | 3,2 MB | 33 | — | tylko uzupełnienie GS; ładuj **po** FluidR3_GM |
| `/usr/share/sounds/sf2/sf_GMbank.sf2` | 4,2 MB | 329 | 32 MB | mały bank GM |

Materiały GeneralUser GS obok banku: `documentation/README.md` (zalecane ustawienia FluidSynth),
`documentation/LICENSE.txt`, `documentation/percussion map.pdf`, `demo MIDIs/*.mid` z wzorcowymi
nagraniami `demo MIDIs/audio/*.ogg`.

Przy kilku bankach pierwszeństwo ma **ostatni** podany (`GU FR` brzmi jak sam FR). Błędna ścieżka
banku daje `not a SoundFont or MIDI file`, cichy powrót do FluidR3_GM i kod 0. Z
`-o synth.default-soundfont=` zamiast powrotu powstaje cisza z `No preset found on channel`.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-F plik` | szybki render do pliku; `-F -` surowe próbki na stdout |
| `-r N` | częstotliwość, domyślnie 44100, maksimum 96000 |
| `-g X` | wzmocnienie, domyślnie 0,2 |
| `-T typ` | `wav`, `flac`, `oga`, `aiff`, `w64`, `raw`…; bez `-T` po rozszerzeniu (zna `.oga`, nie `.ogg`) |
| `-O format` | `s16` (domyślnie), `s24`, `s32`, `float`, `double` |
| `-q`, `-n`, `-i` | bez komunikatów, bez wejścia MIDI, bez powłoki |
| `-R 0/1`, `-C 0/1` | pogłos, chorus |
| `-o nazwa=wartość` | ustawienie; `-o help` wypisuje wszystkie |
| `-f plik.cfg` | polecenia powłoki (`set`, `interp`, `router_*`) przed renderem |
| `-d` | zrzut zdarzeń MIDI (`event_post_prog 0 40`, `event_post_noteon …`) |

`-T m1a` kończy się `Failed to open audio file`, kodem 0 i plikiem 0 B — MP3 rób przez `ffmpeg` lub `lame`.

## Ustawienia `-o`

| Ustawienie | Domyślnie | Kiedy zmieniać |
|---|---|---|
| `synth.polyphony` | 256 | gęste aranżacje orkiestrowe |
| `synth.reverb.damp/level/room-size/width` | 0.3/0.7/0.5/0.8 | już równe zaleceniom GeneralUser GS |
| `synth.chorus.depth/level/nr/speed` | 4.25/0.6/3/0.2 | GeneralUser GS zaleca 3.6/0.55/4/0.36 |
| `synth.dynamic-sample-loading` | False | `1`: FluidR3_GM 177 → 61 MB RSS, wynik identyczny |
| `synth.cpu-cores` | 1 | **nie zwiększaj** — przy obciążonym serwerze 4 rdzenie to 10–13× dłużej |

Chorus i pogłos działają tylko wtedy, gdy plik MIDI wysyła CC93 i CC91 — sprawdź zrzutem `-d`.

## Plik konfiguracji

`~/.fluidsynth` nie da się zapisać (`~` zamknięty) — trzymaj plik w projekcie i podawaj `-f`:

```
# GeneralUser GS, documentation/README.md, rozdz. 3.0.2 i 3.2.1
set synth.polyphony 512
set synth.chorus.depth 3.6
set synth.chorus.level 0.55
set synth.chorus.nr 4
set synth.chorus.speed 0.36
interp 7
```

`-o` z tymi samymi wartościami daje plik identyczny. Nie przepisuj z README `set synth.gain 0.5` bez
pomiaru — na gęstym utworze przesterowuje.

## Router: wyciszenie kanału perkusji

```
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
```

`router_clear` usuwa **wszystkie** reguły — bez reguł `cc`, `prog`, `pbend` instrumenty dostaną
domyślny program i głośność. Trwałą zmianę aranżacji wygodniej zrobić w mido (`scripts/rozdziel_kanaly.py`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fluidsynth` · danaco-id-0498 · plik `references/banki-i-ustawienia.md`
