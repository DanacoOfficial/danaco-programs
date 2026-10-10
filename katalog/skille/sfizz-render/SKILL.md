---
name: sfizz-render
description: "Renderuje plik MIDI do WAV realnymi próbkami instrumentów z bibliotek SFZ (sfizz_render): fortepian koncertowy Salamander, smyczki, dęte i perkusja VSCO-2 i Sonatina, instrumenty świata VCSL, zestaw bębnów Virtuosity; częstotliwość wyjścia, limit polifonii, przycięcie na End-of-Track, diagnostyka liczby regionów i klatek. Używaj zawsze, gdy trzeba zamienić MIDI z musescore, lilypond, music21 albo sekwencera w realistycznie brzmiące nagranie: podkład fortepianowy, smyczki pod film, perkusja, orkiestra warstwowa renderowana partiami. Szybki szkic General MIDI z jednego SoundFontu daje fluidsynth, syntezę od zera csound i faust, muzykę z opisu acestep-ace-synth, miks i mastering sox i python-dzwiek."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0532
  program: sfizz_render
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "sfizz (bez numeru wersji w kompilacji)"
---

# sfizz_render — MIDI na nagranie z bibliotek SFZ

`sfizz_render` (`/danaco-nexus/danaco-programs/bin/sfizz_render`) odtwarza każdą nutę MIDI próbką
nagranego instrumentu według reguł pliku `.sfz` (warstwy dynamiki, round-robin, artykulacje) i zapisuje
WAV. Jeden plik SFZ to jeden instrument — wszystkie ścieżki MIDI zagrają tym instrumentem. Render jest
kilkanaście razy szybszy niż czas odtwarzania (utwór 1:43 w 5,8 s). Kompilacja nie ma `--version`.

## Biblioteki na serwerze

Katalog: `/danaco-nexus/danaco-programs/zasoby/media/instrumenty/`.

| Instrument | Plik SFZ |
|---|---|
| fortepian koncertowy (Yamaha C5) | `salamander-grand-piano/Salamander Grand Piano V3.sfz` (1121 regionów) |
| smyczki, dęte, klawisze, perkusja orkiestrowa | `vsco-2-ce/<Kategoria>/<Instrument>.sfz` |
| instrumenty świata | `vcsl/<Klasyfikacja>/<Instrument>.sfz` |
| zestaw bębnów (warianty mikrofonów) | `virtuosity-drums/Programs/01-basic-kit.sfz` … |
| orkiestra solo i sekcje | `sfz-sso/Sonatina Symphonic Orchestra/<Instrument>.sfz` |

`generaluser-gs/` to SoundFont `.sf2` dla `fluidsynth`, nie SFZ. Artykulacje
(legato, staccato) to osobne pliki: `find <katalog> -iname '*.sfz'`.

## Kiedy `sfizz_render`, a kiedy inny program

| Zadanie | Program |
|---|---|
| realistyczny render MIDI jednym instrumentem | `sfizz_render` |
| szybki szkic całej aranżacji General MIDI | `fluidsynth` z GeneralUser GS |
| zapis nutowy, eksport MIDI | `musescore`, `lilypond`, music21 w `python-dzwiek` |
| synteza bez próbek | `csound`, `faust` |
| muzyka z opisu | `acestep-ace-synth`, `python-stable-audio` |
| pogłos, miks, mastering | `sox`, `python-dzwiek`, `lv2apply` |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `--sfz`, `--midi`, `--wav` | instrument, wejście MIDI, wynik WAV (wszystkie wymagane) |
| `-s`, `--samplerate` | częstotliwość wyniku (domyślnie 48000) |
| `-p`, `--polyphony` | limit jednocześnie brzmiących głosów |
| `-q`, `--quality`, `-b`, `--blocksize` | jakość resamplingu, rozmiar bloku |
| `--use-eot` | koniec renderu na komunikacie End-of-Track (bez ciszy na końcu) |
| `-v`, `--log PLIK` | diagnostyka: liczba regionów SFZ, ścieżek MIDI, zapisanych klatek |

## Przepisy

### Przepis 1. Fortepian z diagnostyką

```bash przepis
python-dzwiek "$SKILL_DIR/scripts/midi_testowy.py" melodia.mid
F="/danaco-nexus/danaco-programs/zasoby/media/instrumenty/salamander-grand-piano/Salamander Grand Piano V3.sfz"
sfizz_render --sfz "$F" --midi melodia.mid --wav fortepian.wav -v 2>&1 | grep -E 'regions in the SFZ|tracks in the SMF'
soxi -r fortepian.wav
# oczekiwane: 1121 regions in the SFZ
# oczekiwane: 48000
# limit: 300
```

`-v` pozwala sprawdzić bez odsłuchu, że biblioteka się wczytała (liczba regionów) i że plik MIDI ma
ścieżki. Wynik jest suchy (bez pogłosu sali) — przestrzeń dodaj osobno (`sox … reverb`, pedalboard).

### Przepis 2. 44,1 kHz i przycięcie ciszy na końcu

```bash przepis
python-dzwiek "$SKILL_DIR/scripts/midi_testowy.py" melodia.mid
F="/danaco-nexus/danaco-programs/zasoby/media/instrumenty/salamander-grand-piano/Salamander Grand Piano V3.sfz"
sfizz_render --sfz "$F" --midi melodia.mid --wav cd.wav -s 44100 --use-eot >/dev/null 2>&1
echo "sr=$(soxi -r cd.wav) kanaly=$(soxi -c cd.wav)"
awk -v d="$(soxi -D cd.wav)" 'BEGIN { print (d > 3.5 && d < 6) ? "dlugosc-ok" : "dlugosc-zla" }'
# oczekiwane: sr=44100 kanaly=2
# oczekiwane: dlugosc-ok
# limit: 300
```

Domyślne 48 kHz to standard wideo; muzyka na płytę i do streamingu — `-s 44100` bez dodatkowego
resamplingu w `sox`.

### Przepis 3. Perkusja według mapy General MIDI

```bash przepis
python-dzwiek "$SKILL_DIR/scripts/midi_testowy.py" rytm.mid perkusja
sfizz_render --sfz /danaco-nexus/danaco-programs/zasoby/media/instrumenty/virtuosity-drums/Programs/01-basic-kit.sfz --midi rytm.mid --wav perkusja.wav >/dev/null 2>&1
sox perkusja.wav -n stat 2>&1 | awk '/Maximum amplitude/ { print ($3 > 0.05) ? "slychac-perkusje" : "cisza" }'
# oczekiwane: slychac-perkusje
# limit: 300
```

Zestaw mapuje nuty według General MIDI Percussion: 36 stopa, 38 werbel, 42 zamknięty hi-hat. Partię
perkusji generowaną programowo trzymaj tej mapy, inaczej zagrają przypadkowe elementy zestawu.

### Przepis 4. Błąd brakującej biblioteki

```bash przepis
python-dzwiek "$SKILL_DIR/scripts/midi_testowy.py" melodia.mid
kod=0; sfizz_render --sfz brak.sfz --midi melodia.mid --wav x.wav 2>&1 || kod=$?
echo "kod=$kod"
# oczekiwane: does not exist or is not a regular file
# oczekiwane: kod=255
```

Kod 255 przy brakującym albo błędnym pliku — sprawdzaj go w skrypcie przed dalszą obróbką.

## Orkiestra partiami i dostawa

```bash
sfizz_render --sfz smyczki.sfz --midi smyczki.mid --wav smyczki.wav --polyphony 64
sfizz_render --sfz waltornia.sfz --midi waltornia.mid --wav waltornia.wav
sox -m -v 0.7 smyczki.wav -v 0.5 waltornia.wav miks.wav
ffmpeg-normalize miks.wav -o final.wav -t -16 -tp -1.5 -ar 48000
```

Każdą partię renderuj osobnym plikiem MIDI przez właściwy instrument i zmiksuj z kontrolą poziomów.
Przy gęstej fakturze podnieś `--polyphony` (64–128), żeby nuty nie były ucinane. Typowy przepływ:
szkic całości w `fluidsynth`, akceptacja aranżacji, finalny render partii w `sfizz_render`, miks,
głośność, kodowanie (`lame`, `opusenc`) na końcu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wszystkie ścieżki grają fortepianem | jeden SFZ = jeden instrument | partie osobno i miks |
| przypadkowe dźwięki zestawu | perkusja poza mapą GM | nuty 36, 38, 42… |
| ucięte nuty w gęstej fakturze | limit polifonii | `--polyphony 64` |
| sucho brzmiący render | SFZ nie dodaje pogłosu | `sox reverb`, pedalboard, `lv2apply` |
| cisza na końcu pliku | marker końca za daleko | `--use-eot` |
| `.sf2` nie działa | to SoundFont, nie SFZ | `fluidsynth` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/midi_testowy.py` | gdy potrzebny jest krótki plik MIDI (melodia albo perkusja GM) do prób albo wzór budowy MIDI w pretty_midi (przepisy 1–4) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sfizz-render` · danaco-id-0532 · plik `SKILL.md`
