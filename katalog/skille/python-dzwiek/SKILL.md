---
name: python-dzwiek
description: "Środowisko Pythona do produkcji i analizy dźwięku (python-dzwiek): pomiar głośności LUFS/true peak/LRA i raport techniczny pliku, mastering do celu platformy z kontrolą true peak (pedalboard, pyloudnorm), mastering do utworu wzorcowego (matchering), tempo, uderzenia i takty (beat_this, librosa, essentia), tonacja (essentia), separacja wokalu modelem Mel-Band Roformer bez pobierania 900 MB (audio-separator), odszumianie (noisereduce), ocena jakości modelem Audiobox Aesthetics, MIDI i nuty (mido, pretty_midi, music21). Sięgaj, gdy trzeba programowo zmierzyć, wyrównać lub przetworzyć nagranie, sprawdzić je przed dostawą, wydzielić wokal albo zbadać rytm i tonację utworu. Pojedynczy efekt z wiersza poleceń → sox/ffmpeg-normalize/lv2apply; odszumianie mowy → deep-filter."
---

# python-dzwiek — produkcja i analiza dźwięku w Pythonie

Środowisko `/danaco-nexus/danaco-programs/dzwiek/python-dzwiek/srodowisko` (Python 3.12) z bibliotekami do pomiaru,
masteringu, analizy muzycznej, separacji źródeł i oceny jakości nagrań. Polecenie `python-dzwiek`
(nakładka `exec` na interpreter środowiska) uruchamia skrypty: `python-dzwiek skrypt.py`.
Gotowe, sprawdzone skrypty leżą w `references/` tego skilla.

Wszystkie liczby w tym skillu sprawdzono 01.10.2026 na danaco-nexus (CPU, bez GPU) na utworach
z `/danaco-nexus/danaco-programs/zasoby/media/muzyka/incompetech-kevin-macleod` (Cloud Dancer, Feather Waltz)
i zdaniu z Pipera (`pl_PL-gosia-medium`).

## 1. Co odróżnia dobre nagranie od przeciętnego

Nagranie oddane klientowi ocenia się kilkoma liczbami, nie „na ucho”. Każdą z nich mierzy
`references/raport_audio.py` (sekcja 4).

| Miara | Co znaczy | Dobry wynik | Typowy błąd |
|---|---|---|---|
| Głośność zintegrowana (LUFS, ITU-R BS.1770) | odczuwana głośność całości | cel platformy ±1 LU (tabela niżej) | normalizacja szczytowa (`sox norm`) zamiast LUFS: dwa pliki o tym samym szczycie różnią się głośnością o 10+ LU |
| True peak (dBTP) | szczyt sygnału między próbkami, po rekonstrukcji (nadpróbkowanie 4×) | ≤ −1 dBTP (≤ −2 przy MP3/AAC poniżej 128 kb/s) | szczyt próbkowy 0 dBFS wygląda „w normie”, a po dekodowaniu MP3 przester |
| Próbki obcięte | ile próbek ma |x| ≥ 0,999 | 0 | wzmocnienie bez limitera |
| LRA (LU) | rozpiętość dynamiki (percentyle 10–95 głośności 3 s) | mowa 3–8, pop 4–8, muzyka akustyczna/filmowa 8–15 | „dociśnięcie” dynamicznego utworu do −14 LUFS zjada dynamikę i obniża ocenę jakości |
| Składowa stała (DC) | przesunięcie średniej | < 0,005 | zły przetwornik, źle zrobiony filtr |
| Poziom tła (dBFS) | RMS najcichszych 10% okien 50 ms | mowa: < −60; muzyka: zależnie od gatunku | szum, przydźwięk 50 Hz, oddechy wzmocnione kompresją |
| Korelacja L/P | zgodność kanałów stereo | 0,2–0,9 muzyka; ~1 mono; ok. 0 = bardzo szeroko; < −0,1 = problem fazy | odwrócona faza kanału — przy odsłuchu mono instrument znika |

Cele głośności dostawy (ustalenia platform i norm; rozbieżność ±1 LU jest akceptowana):

| Przeznaczenie | Cel | Sufit TP |
|---|---|---|
| YouTube, Spotify, Tidal, reklama w sieci | −14 LUFS | −1 dBTP |
| Apple Music, podcasty (stereo) | −16 LUFS | −1 dBTP |
| Podcast/lektor mono | −19 LUFS (≈ −16 stereo) | −1,5 dBTP |
| Telewizja EU (EBU R128) | −23 LUFS | −1 dBTP |
| Materiał „do dalszej obróbki” (stemy, lektor do montażu) | bez normalizacji, szczyt ≤ −3 dBFS | — |

Zasada decyzji: **cel wybiera przeznaczenie, ale dynamika materiału ogranicza, jak daleko wolno go
docisnąć.** Sprawdzone: walc o LRA 12,5 LU dociśnięty do −14 LUFS stracił dynamikę (LRA 9,2), a ocena
Audiobox PQ spadła z 7,99 do 7,24; do −18 LUFS zachował LRA 11,8. Dla muzyki dynamicznej wybierz −16…−18
i pozwól platformie ściszyć resztę, zamiast miażdżyć ją limiterem.

## 2. Kiedy NIE używać i czym zastąpić

| Zadanie | Narzędzie |
|---|---|
| Jedno wyrównanie głośności pliku lub katalogu bez kodu | `ffmpeg-normalize` (skill `airwindows`) — dwuprzebiegowy `loudnorm` |
| Odszumianie mowy | `deep-filter` (skill `deepfilternet`) — w próbie PQ 6,89 wobec 5,62–5,84 dla `noisereduce` |
| Konwersja, cięcie, sklejanie, fade | `sox` (zawsze `--single-threaded`), `ffmpeg` |
| Efekt LV2 jednym poleceniem | `lv2apply` |
| Synteza instrumentami VST3 (Surge XT) z MIDI | `python-dawdreamer` |
| Render MIDI bankiem SF2 / SFZ | `fluidsynth`, `sfizz_render` |
| Separacja na 4 ślady (perkusja, bas, wokal, reszta) | `demucs` |
| Transkrypcja mowy | `whisperx` |
| Nuty do druku | `lilypond`, `musescore` (music21 tylko generuje MusicXML) |

## 3. Środowisko i ścieżki

| Element | Wartość (sprawdzone 01.10.2026) |
|---|---|
| Polecenie | `python-dzwiek` → `exec /danaco-nexus/danaco-programs/dzwiek/python-dzwiek/srodowisko/bin/python "$@"` |
| Pomiar i mastering | `pyloudnorm` 0.2.0, `pedalboard` 0.9.25, `matchering` 2.0.6, `soundfile` 0.14, `scipy` 1.18, `soxr`, `samplerate` |
| Analiza muzyczna | `librosa` 1.0.0, `essentia` 2.1b6, `beat-this` 1.1.0, `music21` 10.5, `mido` 1.3.3, `pretty_midi` 0.2.11, `symusic`, `miditok` |
| Separacja, odszumianie | `audio-separator` 0.47.0 (CLI `…/srodowisko/bin/audio-separator`), `noisereduce` 3.0.3 |
| Ocena jakości | `audiobox_aesthetics` 0.0.4 (CLI `audio-aes`), model `/danaco-nexus/danaco-programs/modele/ocena/audiobox-aesthetics/checkpoint.pt` |
| Inne | `dawdreamer` 0.9.0, `audioseal` (znak wodny), `c2pa-python` (poświadczenia pochodzenia), `pyacoustid`, `pysubs2`, `mutagen` |
| torch | 2.14.0+cpu; `torchaudio.load` **nie działa** (wymaga brakującego `torchcodec`) — pliki czytaj `soundfile` |
| Model separacji | `/danaco-nexus/danaco-programs/modele/dzwiek/melbandroformer/MelBandRoformer.ckpt` (913 MB, wokal Kimberley Jensen, MIT) |
| Punkt kontrolny beat_this | `/danaco-nexus/danaco-cache/torch/hub/checkpoints/beat_this-final0.ckpt` (77 MB, pobrany 01.10.2026; `TORCH_HOME=/danaco-nexus/danaco-cache/torch`) |

Lekkie operacje (pomiar, pedalboard, librosa) trwają sekundy. Modele (separacja, beat_this, Audiobox)
uruchamiaj z `OMP_NUM_THREADS=8 nice -n 19 timeout …` i najwyżej jeden naraz. Pliki robocze w
`$TMPDIR`, wynik w katalogu projektu.

## 4. Przepisy

### Przepis 1. Raport techniczny przed dostawą

```bash
python-dzwiek /danaco-nexus/danaco-programs/katalog/skille/python-dzwiek/references/raport_audio.py utwor.wav
python-dzwiek …/raport_audio.py --json *.wav > raport.jsonl     # wiele plików, JSON wierszami
```

Wynik dla „Cloud Dancer” (MP3 zdekodowany do WAV, 219,9 s, 7 s pracy):
`lufs -13.6`, `lra_lu 2.7`, `szczyt_dbfs 0.0`, `true_peak_dbtp 2.94`, `probki_obciete 78`,
`korelacja_lr 0.695` → ocena: true peak ponad −1 dBTP, 78 próbek obciętych. Kontrola niezależna
`ffmpeg -af ebur128=peak=true` dała I −13,6 LUFS, LRA 2,7 LU, true peak +3,0 dBFS — zgodnie.

Wniosek z pomiaru: **plik MP3 z „poprawnym” szczytem 0 dBFS ma true peak +3 dBTP** (dekoder
odtwarza przebieg między próbkami). Gotowy utwór z biblioteki przed użyciem w reklamie trzeba więc
zawsze przepuścić przez mastering z kontrolą true peak, nawet jeśli głośność jest „w sam raz”.

### Przepis 2. Mastering do celu platformy z sufitem true peak

```bash
R=/danaco-nexus/danaco-programs/katalog/skille/python-dzwiek/references
python-dzwiek $R/mastering.py we.wav wy.wav -14 -1      # cel LUFS, sufit dBTP
```

Łańcuch: filtr górnoprzepustowy 30 Hz → wzmocnienie → `Limiter` → wzmocnienie końcowe, które tylko
ścisza, gdy true peak przekracza sufit minus 0,3 dB → pomiar; do 12 iteracji, aż głośność trafi
w cel ±0,2 LU. Zapis 24 bit. (Wersja, w której wzmocnienie końcowe także podnosiło poziom do sufitu,
nie umiała ściszyć głośnego dżingla: −12,8 → −11,0 zamiast −14.)

| Wejście | Wynik | Czas |
|---|---|---|
| walc −38,3 LUFS, TP −15,9 → cel −14 | −14,0 LUFS, TP −1,30, LRA 12,5 → 9,2 | 2,2 s / 90 s audio |
| walc → cel −18 | −17,9 LUFS, TP −1,30, LRA 11,8 | — |
| Cloud Dancer −13,8 LUFS, TP +2,9 → cel −14 | −14,2 LUFS, TP −1,30, 0 próbek obciętych | 9 iteracji |
| zdanie Piper −16,9 LUFS, TP +0,2 → cel −16, sufit −1,5 | −15,8 LUFS, TP −1,80 | — |

Dlaczego taki łańcuch, a nie „gain + limiter” z dokumentacji:
- **`pedalboard.Limiter` (JUCE) sam podnosi poziom.** Sprawdzone na sinusie −20 dBFS: próg 0 dB →
  wyjście −16,25 dBFS, próg −6 → −10,25, próg −12 → −4,25. Próg działa jak wzmocnienie wejściowe,
  a nie jak sufit, więc poziom końcowy ustawia się dopiero wzmocnieniem po limiterze i pomiarem.
- **Limitery bez nadpróbkowania pilnują szczytu próbkowego.** LSP Limiter Stereo (VST3) z progiem
  −1 dB i `gain_boost=False` dał szczyt próbkowy −1,0 dBFS, ale true peak −0,24 dBTP. Dlatego skrypt
  mierzy true peak po limiterze i dopiero wtedy ustawia poziom.
- Cel nieosiągalny bez zniszczenia dynamiki (dużo wzmocnienia przy wysokim LRA) poznasz po spadku LRA
  o ponad 2–3 LU — wtedy obniż cel (sekcja 1).

### Przepis 3. Mastering do utworu wzorcowego (matchering) — i jego granice

```python
import matchering as mg
mg.log(print)
mg.process(target='walc.wav', reference='wzorzec.wav', results=[mg.pcm24('walc_match.wav')])
```

3 s na 90 s utworu. Matchering dopasowuje **widmo i średni poziom RMS** do wzorca, nie LUFS, a jego
limiter celuje w 0 dBFS. Wynik walca dopasowanego do tanecznego „Cloud Dancer”: −16,1 LUFS (wzorzec
−13,6), true peak +0,06 dBTP, LRA wzrosło do 16,2, Audiobox PQ 6,74 (oryginał 7,99, przepis 2: 7,24).

Kiedy używać: wzorzec z **tego samego gatunku i składu** (seria podkładów ma brzmieć jak pierwszy,
zaakceptowany przez klienta). Wzorzec z innego gatunku psuje barwę. Wynik matchering zawsze przepuść
przez `mastering.py`, bo nie spełnia celu LUFS ani sufitu true peak.

### Przepis 4. Tempo, uderzenia i początki taktów

```python
from beat_this.inference import File2Beats
f2b = File2Beats(checkpoint_path='final0', device='cpu', dbn=False)
uderzenia, takty = f2b('utwor.wav')          # czasy w sekundach (numpy)
```

| Narzędzie (60 s „Cloud Dancer”) | Tempo | Uderzenia | Pierwsze uderzenie | Czas |
|---|---|---|---|---|
| `beat_this` | 107,1 BPM (z mediany odstępów) | 108 + 27 początków taktu | 0,02 s | 4,1 s |
| `librosa.beat.beat_track` | 107,7 BPM | 97 | 0,60 s (pominął początek) | 1,9 s |
| `essentia RhythmExtractor2013` | 107,0 BPM | — | — | 1,0 s |

Decyzje:
- **Cięcia montażu „na rytm”, zmiana sceny na początek taktu** → `beat_this`: daje też początki
  taktów (`takty`), a 108/27 = 4 potwierdza metrum 4/4. librosa gubi pierwsze uderzenia.
- **Samo BPM do katalogu podkładów** → essentia albo librosa (szybciej, bez modelu).
- Kontrola sensowności: odstępy między uderzeniami powinny mieć odchylenie < 5% mediany; tempo poza
  60–200 BPM to zwykle pomyłka o połowę/podwojenie — sprawdź `60/np.median(np.diff(uderzenia))`.
- Pierwsze uruchomienie `beat_this` pobiera punkt kontrolny (77 MB) z serwera JKU do `TORCH_HOME`;
  jest już w `/danaco-nexus/danaco-cache/torch/hub/checkpoints/`, więc kolejne działają bez sieci.

Znaczniki do montażu: zapisz `uderzenia` jako listę czasów i przekaż do `ffmpeg`/`melt`
(cięcia), albo do napisów (`pysubs2`).

### Przepis 5. Tonacja utworu

```python
import essentia.standard as es
a = es.MonoLoader(filename='utwor.wav', sampleRate=44100)()
klucz, skala, sila = es.KeyExtractor(profileType='edma')(a)     # 'E', 'major', 0.89
```

Wynik dla „Cloud Dancer”: E-dur we wszystkich trzech profilach (`edma` 0,89, `krumhansl` 0,92,
`temperley` 0,86). Siła poniżej ok. 0,6 albo rozbieżne profile oznaczają materiał atonalny lub
modulujący — wtedy nie podawaj tonacji jako faktu. Do dopasowania lektora/dżingla: transpozycja
`rubberband-r3 -p N` (skill `rubberband`).

### Przepis 6. Wydzielenie wokalu lokalnym modelem (bez pobierania 900 MB)

`audio-separator` rozpoznaje model po nazwie pliku z własnego rejestru, a lokalny plik nazywa się
`MelBandRoformer.ckpt`. To ten sam model co pozycja rejestru `vocals_mel_band_roformer.ckpt`
(„MelBand Roformer | Vocals by Kimberley Jensen”, SDR wokalu 12,6). Wystarczy dowiązanie pod
właściwą nazwą i plik konfiguracji (944 B, kopia w `references/`):

```bash
mkdir -p "$TMPDIR/sep_modele"
ln -sf /danaco-nexus/danaco-programs/modele/dzwiek/melbandroformer/MelBandRoformer.ckpt "$TMPDIR/sep_modele/vocals_mel_band_roformer.ckpt"
cp /danaco-nexus/danaco-programs/katalog/skille/python-dzwiek/references/vocals_mel_band_roformer.yaml "$TMPDIR/sep_modele/"
OMP_NUM_THREADS=8 nice -n 19 timeout 1800 /danaco-nexus/danaco-programs/dzwiek/python-dzwiek/srodowisko/bin/audio-separator \
  utwor.wav -m vocals_mel_band_roformer.ckpt --model_file_dir "$TMPDIR/sep_modele" \
  --output_dir sep --output_format WAV --normalization 1.0
# sep/utwor_(vocals)_vocals_mel_band_roformer.wav, sep/utwor_(other)_vocals_mel_band_roformer.wav
```

Pomiary: 20 s utworu w 31 s (ok. 1,6× czasu nagrania przy 8 wątkach). Na miksie podkładu z mową
(Piper) wydzielony wokal ma **SDR 25,3 dB** względem czystej mowy (sam miks jako „wokal”: 0,4 dB).
Na utworze instrumentalnym ślad wokalu jest ciszą (−inf LUFS) — dobry test „czy w podkładzie jest głos”.

Pułapki:
- Domyślnie wyniki są **normalizowane szczytowo do 0,9** (`--normalization 0.9`): ślad „other”
  wyszedł 0,9 LU ciszej niż oryginał, a suma śladów różniła się od oryginału o −20 dB. Do ponownego
  miksowania śladów podawaj `--normalization 1.0`.
- `-m MelBandRoformer.ckpt` kończy się `ValueError: Model file … not found in supported model files`
  — nazwa musi pochodzić z rejestru (`audio-separator --list_models --list_filter vocals`).
- Inne modele z rejestru pobierają się przy pierwszym użyciu (setki MB) — przy dysku zajętym
  w ponad 90% najpierw zapytaj, czy wystarczy model lokalny.

Kontrola: `sdr = 10*log10(Σref² / Σ(ref−est)²)` gdy masz czysty wzorzec; bez wzorca — głośność śladu
wokalu w miejscach bez śpiewu (powinna być < −50 LUFS) i odsłuch fragmentów z perkusją (przecieki).

### Przepis 7. Ocena jakości bez odsłuchu (Audiobox Aesthetics)

```bash
OMP_NUM_THREADS=8 python-dzwiek /danaco-nexus/danaco-programs/katalog/skille/python-dzwiek/references/ocena_aes.py a.wav b.wav
```

Cztery osie w skali ok. 1–10: **PQ** — jakość produkcji (szum, zniekształcenia, pasmo), **PC** —
złożoność, **CE** — przyjemność odbioru, **CU** — użyteczność. Wyniki z tej sesji (15 s na 6 plików):

| Plik | PQ | CE | CU |
|---|---|---|---|
| Cloud Dancer (60 s) | 7,87 | 7,01 | 7,78 |
| walc oryginał / −14 LUFS / matchering | 7,99 / 7,24 / 6,74 | 7,01 / 6,98 / 6,40 | 7,95 / 7,57 / 7,23 |
| mowa Piper czysta | 7,44 | 5,95 | 6,48 |
| ta sama mowa + szum biały | 5,15 | 4,30 | 3,38 |
| po `noisereduce` (stacjonarny / niestacjonarny) | 5,62 / 5,84 | 4,66 / 4,77 | 4,19 / 4,41 |
| po `deep-filter` | 6,89 | 5,50 | 5,99 |

Jak używać: porównuj **warianty tego samego materiału** (przed/po obróbce, kilka ustawień) — spadek PQ
o ponad 0,3 to sygnał, że obróbka szkodzi. Wartości bezwzględne między różnymi gatunkami nie są
porównywalne. `torchaudio.load` w tym środowisku nie działa, dlatego skrypt podaje modelowi tensor
z `soundfile` (`{'path': tensor, 'sample_rate': sr}`); polecenie `audio-aes` ze ścieżkami plików padnie
na `ImportError: TorchCodec is required`.

### Przepis 8. Odszumianie spektralne (noisereduce) — kiedy ma sens

```python
import noisereduce as nr, soundfile as sf
x, sr = sf.read('nagranie.wav')
y = nr.reduce_noise(y=x, sr=sr, stationary=False, prop_decrease=0.9)
sf.write('nagranie_nr.wav', y, sr)
```

Na mowie przegrywa z `deep-filter` (tabela w przepisie 7). Ma sens dla materiału, którego sieć
mowy nie zna: szum taśmy pod muzyką, przydźwięk w nagraniu terenowym, efekty dźwiękowe. Ustawienie
`prop_decrease` 0,7–0,9 zostawia odrobinę tła i mniej „bulgocze”; oceniaj przepisem 7 i odsłuchem.

### Przepis 9. MIDI z kodu i render

```python
import pretty_midi
pm = pretty_midi.PrettyMIDI(initial_tempo=100)
pf = pretty_midi.Instrument(program=0)                  # 0 = fortepian GM
for i, nuta in enumerate([60, 64, 67, 72]):
    pf.notes.append(pretty_midi.Note(velocity=90, pitch=nuta, start=i*0.6, end=i*0.6+0.55))
pm.instruments.append(pf); pm.write('akord.mid')
```

Render: `fluidsynth -ni -F akord.wav -r 48000 bank.sf2 akord.mid` (skill `fluidsynth`) albo Surge XT
przez `python-dawdreamer`. Zróżnicuj `velocity` (±10) i przesuń starty o kilka ms — idealnie równe
nuty brzmią mechanicznie. `music21` służy do analizy i budowy zapisu nutowego (`stream.write('musicxml')`
→ `musescore`/`lilypond`).

### Przepis 10. Wtyczka VST3 w łańcuchu pedalboard

```python
import glob
from pedalboard import load_plugin
p = glob.glob('/danaco-nexus/danaco-programs/dzwiek/wtyczki/lsp-plugins/program/*/VST3/lsp-plugins.vst3')[0]
lim = load_plugin(p, plugin_name='Limiter Stereo')   # wczytanie 8,3 s (cały pakiet LSP)
lim.threshold_db = -1.0; lim.gain_boost = False         # bez gain_boost wtyczka podnosi poziom
print(list(lim.parameters))                            # 33 parametry; wartości wyliczane: .valid_values
```

Wtyczki LSP w formacie LV2 kończą `lv2apply` segfaultem, w VST3 przez pedalboard działają. Wczytuj
wtyczkę raz na proces. Surge XT (syntezator) — `python-dawdreamer`.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik „cichszy” od innych mimo szczytu 0 dBFS | normalizacja szczytowa | przepis 2 (LUFS) |
| przester po wgraniu na platformę | true peak > 0 dBTP (dekodowanie stratne) | sufit −1 dBTP, mierzony po limiterze |
| po limiterze głośniej niż zakładano | `pedalboard.Limiter` dodaje wzmocnienie o −próg | wzmocnienie końcowe po pomiarze (przepis 2) |
| `ImportError: TorchCodec is required…` | `torchaudio.load` / `audio-aes` ze ścieżką | czytaj `soundfile`, podawaj tensor (przepis 7) |
| `ValueError: Model file … not found in supported model files` | nazwa spoza rejestru audio-separator | dowiązanie pod nazwą z rejestru (przepis 6) |
| ślady separacji nie sumują się do oryginału | normalizacja 0,9 | `--normalization 1.0` |
| `librosa` tempo 0 albo połowa/podwojenie | brak rytmu w materiale / pomyłka oktawy metrum | `beat_this`, kontrola 60–200 BPM |
| `ModuleNotFoundError` mimo polecenia w PATH | wywołano interpreter bazowy | `python-dzwiek …` albo pełna ścieżka `…/srodowisko/bin/python` |
| skrypt wolny, serwer obciążony | torch/numba bierze wszystkie rdzenie | `OMP_NUM_THREADS=8`, `nice -n 19` |

## 6. Kontrola przed oddaniem pracy

1. `raport_audio.py` na pliku końcowym: LUFS w celu ±1, true peak ≤ sufit, 0 próbek obciętych,
   DC < 0,005, korelacja > 0 (stereo).
2. LRA po obróbce nie spadło o więcej niż 2–3 LU, chyba że kompresja była zamierzona.
3. `ocena_aes.py` przed i po obróbce: PQ nie spadło o więcej niż 0,3.
4. Długość i częstotliwość zgodne z zamówieniem (`ffprobe`); 48 kHz dla wideo, 44,1 kHz dla muzyki.
5. Odsłuch początku, końca i najgłośniejszego miejsca — liczby nie wykryją ucięcia pierwszej sylaby
   ani kliknięcia na sklejeniu.

## 7. Łączenie z innymi programami

- Lektor (`piper`, `chatterbox`, `python-lektor-*`) → `deep-filter` (gdy nagranie, nie synteza)
  → przepis 2 (−16 lub −19 mono) → `raport_audio.py`.
- Podkład z biblioteki → przepis 4 (tempo, takty) → `rubberband-r3 -D` do długości ujęcia → przepis 2.
- Muzyka z `acestep`/`stable-audio` → przepis 1 (generatory często dają true peak > 0) → przepis 2.
- Utwór z wokalem pod lektora → przepis 6 (wydziel „other”) → miks z lektorem w `ffmpeg`
  (`sidechaincompress`) → przepis 2.

## 8. Licencje

librosa ISC; pedalboard GPL-3.0; pyloudnorm MIT; matchering GPL-3.0; essentia AGPL-3.0 (używanie
na serwerze bez rozpowszechniania kodu nie nakłada obowiązków na wynik); beat_this MIT (metadane pakietu;
punkt kontrolny z repozytorium CPJKU); audio-separator MIT, model wokalu Kimberley Jensen MIT; Audiobox Aesthetics
CC-BY 4.0 (Meta); noisereduce MIT; music21 BSD; mido MIT. Wynikowy dźwięk nie podlega licencjom
narzędzi — sprawdź za to licencję materiału źródłowego (np. Kevin MacLeod: CC BY, wymaga atrybucji).
