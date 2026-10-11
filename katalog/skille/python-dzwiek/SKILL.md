---
name: python-dzwiek
description: "Środowisko Pythona 3.12 do produkcji i analizy dźwięku (polecenie python-dzwiek): raport techniczny nagrania przed dostawą (LUFS, true peak, LRA, obcięte próbki, DC, tło, korelacja), mastering do celu platformy z sufitem true peak (pedalboard, pyloudnorm), mastering do utworu wzorcowego (matchering), tempo i takty (beat_this, librosa, essentia), tonacja (essentia), separacja wokalu lokalnym modelem Mel-Band Roformer (audio-separator), odszumianie spektralne (noisereduce), MIDI i nuty (pretty_midi, mido, music21), wtyczki VST3. Używaj zawsze, gdy trzeba programowo zmierzyć, wyrównać albo przetworzyć nagranie, sprawdzić je przed oddaniem klientowi, wydzielić wokal albo zbadać rytm i tonację. Jedno wyrównanie głośności bez kodu robi ffmpeg-normalize, odszumianie mowy deep-filter, prosta obróbka sox, ocena jakości audiobox-aesthetics."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0520
  program: python-dzwiek
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "Python 3.12, pedalboard 0.9.25, librosa 1.0.0"
---

# python-dzwiek — produkcja i analiza dźwięku w Pythonie

`python-dzwiek` (`/danaco-nexus/danaco-programs/bin/python-dzwiek`) uruchamia interpreter środowiska
`/danaco-nexus/danaco-programs/dzwiek/python-dzwiek/srodowisko`: `python-dzwiek skrypt.py` albo
`python-dzwiek - <<'EOF' … EOF`. Gotowe skrypty leżą w `scripts/` tej paczki.

## Co jest w środowisku (sprawdzone 01.10.2026 i 10.10.2026)

| Obszar | Pakiety |
|---|---|
| pomiar i mastering | `pyloudnorm` 0.2.0, `pedalboard` 0.9.25, `matchering` 2.0.6, `soundfile`, `scipy`, `soxr` |
| analiza muzyczna | `librosa` 1.0.0, `essentia` 2.1b6, `beat-this` 1.1.0, `music21` 10.5, `mido`, `pretty_midi` |
| separacja i odszumianie | `audio-separator` 0.47.0 (alias `audio-separator` w katalogu), `noisereduce` 3.0.3 |
| inne | `dawdreamer` 0.9.0, `audiobox_aesthetics` 0.0.4, `audioseal`, `c2pa-python`, `pysubs2`, `mutagen` |
| torch | 2.14.0+cpu; `torchaudio.load` nie działa (brak `torchcodec`) — pliki czytaj `soundfile` |

Lekkie operacje trwają sekundy. Modele (separacja, beat_this) uruchamiaj pojedynczo z
`OMP_NUM_THREADS=4 nice -n 10 timeout …`. Punkt kontrolny beat_this leży w
`/danaco-nexus/danaco-cache/models/torch/hub/checkpoints/beat_this-final0.ckpt` (`TORCH_HOME` ustawione).

## Kiedy `python-dzwiek`, a kiedy inny program

| Zadanie | Program |
|---|---|
| raport przed dostawą, mastering z kontrolą true peak, analiza w kodzie | `python-dzwiek` |
| jedno wyrównanie głośności pliku lub katalogu | `ffmpeg-normalize` |
| odszumianie mowy | `deep-filter` (w próbie PQ 6,89 wobec 5,62–5,84 dla `noisereduce`) |
| konwersja, cięcie, fade | `sox`, `ffmpeg` |
| ocena jakości bez odsłuchu | `audiobox-aesthetics` |
| separacja na 4 ślady | `demucs` |
| synteza VST3 z MIDI | `python-dawdreamer`; render SF2/SFZ — `fluidsynth`, `sfizz_render` |
| nuty do druku | `lilypond`, `musescore` |

## Miary nagrania i cele dostawy

| Miara | Dobry wynik | Typowy błąd |
|---|---|---|
| głośność zintegrowana (LUFS) | cel platformy ±1 LU | normalizacja szczytowa zamiast LUFS |
| true peak (dBTP, nadpróbkowanie 4×) | ≤ −1 (≤ −2 przy MP3/AAC poniżej 128 kb/s) | szczyt próbkowy 0 dBFS, a po dekodowaniu przester |
| próbki obcięte (\|x\| ≥ 0,999) | 0 | wzmocnienie bez limitera |
| LRA (LU) | mowa 3–8, pop 4–8, muzyka akustyczna 8–15 | dociśnięcie dynamicznego utworu do −14 LUFS |
| składowa stała | < 0,005 | zły przetwornik |
| korelacja L/P | 0,2–0,9 muzyka, ok. 1 mono, < −0,1 problem fazy | odwrócona faza kanału |

| Przeznaczenie | Cel | Sufit TP |
|---|---|---|
| YouTube, Spotify, reklama w sieci | −14 LUFS | −1 dBTP |
| Apple Music, podcast stereo | −16 LUFS | −1 dBTP |
| podcast i lektor mono | −19 LUFS | −1,5 dBTP |
| telewizja (EBU R128) | −23 LUFS | −1 dBTP |

Cel wybiera przeznaczenie, ale dynamika ogranicza, jak daleko wolno docisnąć: walc o LRA 12,5 LU
dociśnięty do −14 LUFS stracił dynamikę (LRA 9,2), a ocena Audiobox PQ spadła z 7,99 do 7,24;
do −18 LUFS zachował LRA 11,8. Muzykę dynamiczną oddawaj na −16…−18 LUFS.

## Przepisy

### Przepis 1. Raport techniczny przed dostawą

```bash przepis
sox -n -r 48000 -c 2 -b 16 utwor.wav synth 10 pinknoise vol -20dB 2>/dev/null
OMP_NUM_THREADS=4 python-dzwiek "$SKILL_DIR/scripts/raport_audio.py" utwor.wav | grep -E 'lufs|true_peak|ocena'
OMP_NUM_THREADS=4 python-dzwiek "$SKILL_DIR/scripts/raport_audio.py" --json utwor.wav | jq -r '.probki_obciete'
# oczekiwane: lufs
# oczekiwane: poza celem -14.0±1
# oczekiwane: 0
```

Skrypt czyta WAV i FLAC przez `soundfile`, inne formaty przez `librosa`. Ocena domyślnie dla −14 LUFS
i −1 dBTP. Wynik dla utworu MP3 z biblioteki („Cloud Dancer”): −13,6 LUFS, szczyt 0,0 dBFS, ale
**true peak +2,94 dBTP** i 78 obciętych próbek — gotowy utwór z sieci przed użyciem w reklamie zawsze
przepuść przez przepis 2. Kontrola `ffmpeg -af ebur128=peak=true` dała te same liczby.

### Przepis 2. Mastering do celu z sufitem true peak

```bash przepis
sox -n -r 48000 -c 2 -b 16 we.wav synth 10 pinknoise vol -20dB 2>/dev/null
OMP_NUM_THREADS=4 python-dzwiek "$SKILL_DIR/scripts/mastering.py" we.wav wy.wav -16 -1
OMP_NUM_THREADS=4 python-dzwiek "$SKILL_DIR/scripts/raport_audio.py" --json wy.wav | jq -r 'if (.lufs > -16.5 and .lufs < -15.5 and .true_peak_dbtp <= -1) then "w-celu" else "poza" end'
# oczekiwane: po -16.0 LUFS
# oczekiwane: w-celu
```

Dlaczego pomiar po limiterze, a nie „wzmocnienie + limiter”:
- `pedalboard.Limiter` (JUCE) sam podnosi poziom o wartość progu (sinus −20 dBFS, próg −6 → wyjście
  −10,25 dBFS), więc próg nie jest sufitem.
- Limitery bez nadpróbkowania pilnują szczytu próbkowego: LSP Limiter z progiem −1 dB dał szczyt
  −1,0 dBFS, ale true peak −0,24 dBTP.
- Spadek LRA o ponad 2–3 LU oznacza, że cel jest za wysoki dla tego materiału.

Zmierzone: walc −38,3 LUFS → −14,0 LUFS (TP −1,30) w 2,2 s na 90 s; „Cloud Dancer” TP +2,9 → −14,2
LUFS, TP −1,30, 0 obciętych próbek (9 iteracji); zdanie lektora → −16 LUFS przy sufice −1,5.

### Przepis 3. Tempo i uderzenia

```bash przepis
OMP_NUM_THREADS=4 python-dzwiek - <<'EOF' 2>/dev/null
import numpy as np, librosa
sr = 22050
y = np.zeros(sr * 8)
for t in np.arange(0, 8, 0.5):
    y[int(t * sr):int(t * sr) + 200] = 0.9
tempo, uderzenia = librosa.beat.beat_track(y=y, sr=sr)
print("tempo-ok" if 110 < float(np.atleast_1d(tempo)[0]) < 130 else "tempo-zle", len(uderzenia))
EOF
# oczekiwane: tempo-ok
```

Kliki co 0,5 s to 120 BPM; librosa dała 117,5. Do cięć montażu na rytm używaj `beat_this`
(`from beat_this.inference import File2Beats; File2Beats(checkpoint_path='final0', device='cpu',
dbn=False)('utwor.wav')` zwraca uderzenia i początki taktów). Na 60 s utworu: beat_this 107,1 BPM,
108 uderzeń i 27 początków taktu w 4,1 s; librosa 107,7 BPM w 1,9 s, ale zgubiła pierwsze uderzenia;
essentia `RhythmExtractor2013` 107,0 BPM w 1,0 s. Tempo poza 60–200 BPM to zwykle pomyłka o połowę
albo podwojenie — sprawdź `60/np.median(np.diff(uderzenia))`.

### Przepis 4. Tonacja

```bash przepis
OMP_NUM_THREADS=4 python-dzwiek - <<'EOF' 2>/dev/null
import numpy as np, essentia.standard as es
sr = 44100
t = np.arange(sr * 5) / sr
akord = 0.2 * sum(np.sin(2 * np.pi * f * t) for f in (261.63, 329.63, 392.0))
klucz, skala, sila = es.KeyExtractor(profileType="edma", sampleRate=sr)(akord.astype(np.float32))
print(klucz, skala, round(sila, 2))
EOF
# oczekiwane: C major
```

Siła poniżej ok. 0,6 albo różne wyniki profili `edma`, `krumhansl`, `temperley` oznaczają materiał
atonalny lub modulujący — wtedy nie podawaj tonacji jako faktu. Utwór pliku czytaj
`es.MonoLoader(filename='utwor.wav', sampleRate=44100)()`. Transpozycja: `rubberband-r3 -p N`.

### Przepis 5. MIDI z kodu

```bash przepis
python-dzwiek - <<'EOF'
import pretty_midi
pm = pretty_midi.PrettyMIDI(initial_tempo=100)
fortepian = pretty_midi.Instrument(program=0)
for i, nuta in enumerate([60, 64, 67, 72]):
    fortepian.notes.append(pretty_midi.Note(velocity=88 + 4 * (i % 2), pitch=nuta, start=i * 0.6, end=i * 0.6 + 0.55))
pm.instruments.append(fortepian)
pm.write("akord.mid")
print("nuty", len(pretty_midi.PrettyMIDI("akord.mid").instruments[0].notes))
EOF
# oczekiwane: nuty 4
```

Render: `fluidsynth -ni -F akord.wav -r 48000 bank.sf2 akord.mid` albo Surge XT przez
`python-dawdreamer`. Zróżnicuj `velocity` i przesuń starty o kilka ms — równe nuty brzmią mechanicznie.
`music21` buduje zapis nutowy (`stream.write('musicxml')` → `musescore`, `lilypond`).

### Przepis 6. Łańcuch efektów pedalboard

```bash przepis
sox -n -r 48000 -c 2 -b 16 we.wav synth 3 pinknoise vol -20dB 2>/dev/null
python-dzwiek - <<'EOF'
import soundfile as sf
from pedalboard import Compressor, HighpassFilter, Pedalboard, Reverb
x, sr = sf.read("we.wav", dtype="float32")
plyta = Pedalboard([HighpassFilter(80), Compressor(threshold_db=-20, ratio=3), Reverb(room_size=0.3)])
y = plyta(x.T, sr)
sf.write("wy.wav", y.T, sr, subtype="PCM_24")
print("kanaly", y.shape[0], "probki", y.shape[1])
EOF
# oczekiwane: kanaly 2 probki 144000
```

Wtyczki VST3: `pedalboard.load_plugin(ścieżka, plugin_name='Limiter Stereo')` — LSP leży w
`/danaco-nexus/danaco-programs/dzwiek/wtyczki/lsp-plugins/program/*/VST3/lsp-plugins.vst3`
(wczytanie 8,3 s, rób raz na proces; `gain_boost=False`, bo inaczej wtyczka podnosi poziom).
Wtyczki LSP w LV2 kończą `lv2apply` błędem, w VST3 przez pedalboard działają.

## Separacja wokalu lokalnym modelem

`audio-separator` rozpoznaje model po nazwie z własnego rejestru, a lokalny plik nazywa się
`MelBandRoformer.ckpt` (913 MB, wokal Kimberley Jensen, SDR wokalu 12,6). Dowiązanie pod nazwą
z rejestru i plik konfiguracji z `assets/` wystarczą, bez pobierania:

```bash
mkdir -p "$TMPDIR/sep_modele"
ln -sf /danaco-nexus/danaco-programs/modele/dzwiek/melbandroformer/MelBandRoformer.ckpt "$TMPDIR/sep_modele/vocals_mel_band_roformer.ckpt"
cp "$SKILL_DIR/assets/vocals_mel_band_roformer.yaml" "$TMPDIR/sep_modele/"
OMP_NUM_THREADS=4 nice -n 10 timeout 1800 audio-separator utwor.wav -m vocals_mel_band_roformer.ckpt \
  --model_file_dir "$TMPDIR/sep_modele" --output_dir sep --output_format WAV --normalization 1.0
```

20 s utworu w 31 s przy 8 wątkach; na miksie podkładu z mową wydzielony wokal ma SDR 25,3 dB.
Na utworze instrumentalnym ślad wokalu jest ciszą — test „czy w podkładzie jest głos”. Domyślne
`--normalization 0.9` ścisza ślady (suma różni się od oryginału o −20 dB); do ponownego miksu podaj
`1.0`. Nazwa spoza rejestru (`-m MelBandRoformer.ckpt`) kończy się `ValueError: Model file … not found
in supported model files`; inne modele rejestru pobierają się przy pierwszym użyciu (setki MB).

## Matchering i noisereduce

- `matchering.process(target='walc.wav', reference='wzorzec.wav', results=[matchering.pcm24('wynik.wav')])`
  dopasowuje widmo i RMS do wzorca w 3 s na 90 s, ale celuje w 0 dBFS i nie trzyma LUFS: walc
  dopasowany do tanecznego utworu dał −16,1 LUFS, true peak +0,06, PQ 6,74 (oryginał 7,99). Używaj
  tylko ze wzorcem z tego samego gatunku i zawsze przepuść wynik przez przepis 2.
- `noisereduce.reduce_noise(y=x, sr=sr, stationary=False, prop_decrease=0.9)` ma sens dla szumu
  taśmy pod muzyką, przydźwięku i efektów; mowę lepiej odszumia `deep-filter`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik cichszy od innych mimo szczytu 0 dBFS | normalizacja szczytowa | przepis 2 |
| przester po wgraniu na platformę | true peak > 0 dBTP | sufit −1 dBTP mierzony po limiterze |
| po limiterze głośniej niż zakładano | `Limiter` dodaje wzmocnienie o −próg | pomiar i wzmocnienie końcowe |
| `ImportError: TorchCodec is required` | `torchaudio.load` albo `audio-aes` ze ścieżką | `soundfile`; ocena — `audiobox-aesthetics` |
| ślady separacji nie sumują się | normalizacja 0,9 | `--normalization 1.0` |
| `ModuleNotFoundError` | wywołany interpreter systemowy | `python-dzwiek …` |
| serwer obciążony | torch i numba biorą wszystkie rdzenie | `OMP_NUM_THREADS=4`, `nice -n 10` |

Przed oddaniem: raport (LUFS w celu ±1, TP ≤ sufit, 0 obciętych, DC < 0,005), LRA nie spadło o więcej
niż 2–3 LU, `audiobox-aesthetics` przed i po obróbce (PQ nie spadło o więcej niż 0,3), odsłuch
początku, końca i najgłośniejszego miejsca.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/raport_audio.py` | gdy trzeba zmierzyć nagranie przed dostawą (przepis 1) |
| `scripts/mastering.py` | gdy nagranie ma trafić w cel LUFS z sufitem true peak (przepis 2) |
| `assets/vocals_mel_band_roformer.yaml` | gdy wydzielasz wokal lokalnym modelem (sekcja separacji) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-dzwiek` · danaco-id-0520 · plik `SKILL.md`
