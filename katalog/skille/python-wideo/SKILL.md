---
name: python-wideo
description: "Środowisko Pythona „wideo\" na serwerze Danaco (Python 3.12.14, MoviePy 2.1.2, PySceneDetect 0.7.1, OpenTimelineIO 0.18.1, auto-editor 31.6.0 (program katalogowy), stable-ts 2.19.1, ffsubsync 0.5.1, VapourSynth R80, torch 2.14.0+cpu) razem z Practical-RIFE (interpolacja klatek) i RobustVideoMatting/RVM (usuwanie tła z wideo) — programowy montaż: przycinanie/skalowanie klipów, wykrywanie cięć scen, budowa i odczyt osi czasu (OTIO), automatyczne wycinanie ciszy, transkrypcja z czasami słów, synchronizacja napisów, płynniejszy ruch/zwolnione tempo przez interpolację klatek, matting tła. Sięgaj po ten skill, gdy montaż/analiza wideo ma być sterowana kodem, przy „wykryj cięcia scen\", „wytnij ciszę\", „zsynchronizuj napisy\", „spłynnij/zwolnij materiał (RIFE)\", „usuń tło z wideo (RVM)\"."
---

# Środowisko „wideo" (python-wideo), RIFE i RVM

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Środowisko Pythona do **programowego, sterowanego kodem** montażu i analizy wideo. Zawiera **MoviePy**
(cięcie, skalowanie, kompozycja, audio), **PySceneDetect** (wykrywanie cięć scen), **OpenTimelineIO**
(wymiana osi czasu między edytorami), **auto-editor** (wycinanie ciszy), **stable-ts** (transkrypcja z
czasami słów) i **ffsubsync** (synchronizacja napisów), a także **VapourSynth** (klatkowe przetwarzanie
skryptami). Tym samym interpreterem uruchamiane są dwa programy spoza `pip`: **Practical-RIFE**
(interpolacja klatek) i **RobustVideoMatting/RVM** (usuwanie tła z nagrania). Cały `torch` jest w wersji
**CPU** (`2.14.0+cpu`) — serwer nie ma GPU, więc kroki oparte na sieci (RIFE, RVM, stable-ts) liczą na procesorze.

Sięgaj, gdy zadanie to: ta sama operacja na dziesiątkach plików sterowana danymi; automatyczne wykrycie
cięć scen; budowa/odczyt osi czasu OTIO z danych; wycięcie ciszy z podcastu/wykładu; transkrypcja z
precyzyjnymi znacznikami słów; synchronizacja napisów z nowym montażem; spowolnienie albo wygładzenie
ruchu (RIFE); wycięcie tła z wideo bez zielonego ekranu (RVM).

**Konkretny przykład, gdzie to wygrywa.** Portal ma sto nagrań produktowych i trzeba z każdego: wykryć
pierwsze cięcie sceny (koniec intro), przyciąć do niego, przeskalować do 1280 px i wstawić logo w rogu.
Ręcznie w edytorze to godziny; w `ffmpeg` w pętli — trudne, bo miejsce cięcia zależy od treści. Tutaj
jeden skrypt: PySceneDetect znajduje cięcie, MoviePy przycina/skalowuje/nakłada logo, pętla idzie po
katalogu. Logika (gdzie ciąć, jaki parametr) pochodzi z danych, nie z ręki — to jest właściwy przypadek
użycia tego środowiska.

### Kiedy NIE używać i czym zastąpić na serwerze

- **Prosta operacja na jednym pliku** (konwersja, jedno przycięcie, zmiana rozdzielczości) → `ffmpeg`
  bezpośrednio jest szybszy niż start interpretera Pythona.
- **Złożony montaż wielościeżkowy z przejściami i napisami wypalanymi** → `melt`/Shotcut (oś czasu MLT);
  MoviePy nadaje się do prostszych, programowych operacji i przygotowania materiału, nie do finalnego montażu.
- **Sama transkrypcja bez precyzyjnych czasów słów** → `whisperx` wystarczy, jeśli nie potrzeba
  dopasowania słowo-po-słowie do montażu.
- **Interpolacja/matting na długim materiale bez testu** → RIFE i RVM są kosztowne na CPU (sekcja 7);
  zawsze testuj na krótkim wycinku przed pełnym przebiegiem.

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/python-wideo` — **skrypt-uruchamiacz** (`exec` interpretera venv, nie dowiązanie) |
| Interpreter | `/danaco-nexus/danaco-programs/wideo/python-wideo/srodowisko/bin/python` (Python 3.12.14) |
| Narzędzia CLI venv | `stable-ts`, `ffsubsync`, `scenedetect` w `…/srodowisko/bin/`; `…/srodowisko/bin/auto-editor` to dowiązanie do programu katalogowego `/danaco-nexus/danaco-programs/wideo/auto-editor/program/auto-editor` (31.6.0) |
| RIFE | `/danaco-nexus/danaco-programs/wideo/rife/program/inference_video.py`; model `…/modele/wideo/rife/v4.25/train_log/` (flownet.pkl) |
| RVM | `/danaco-nexus/danaco-programs/wideo/rvm/program/inference.py` (`convert_video`); model `…/modele/wideo/rvm/rvm_mobilenetv3.pth` (15,2 MB) |

**Dlaczego uruchamiacz, nie dowiązanie:** Python szuka `pyvenv.cfg` obok wywołanego pliku; dowiązanie z
`bin/` uruchamiałoby bazowy interpreter bez pakietów środowiska. Dlatego `python-wideo` to `#!/bin/sh` +
`exec …/srodowisko/bin/python` (naprawione 28.09.2026). Obie formy (polecenie i pełna ścieżka) są równoważne.

Rejestr: `/danaco-nexus/danaco-programs/katalog/rejestr/wideo.json`. Próba zdrowia (przechodzi): `import moviepy,
scenedetect, torch` + obecność `flownet.pkl` i `rvm_mobilenetv3.pth`.

## 3. Pliki tymczasowe, cache i sieć

- **Próby i wyniki w `$TMPDIR`** (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nigdy w projekcie ani `~`. MoviePy
  zapisuje pliki pośrednie audio (`*TEMP_MPY_*`) w katalogu roboczym — uruchamiaj z `$TMPDIR`.
- **`auto-editor` niczego nie pobiera.** Od 08.10.2026 środowisko nie ma pakietu `auto_editor` (wersja 29.x
  z PyPI była tylko zaślepką pobierającą binarium z GitHuba); polecenie `auto-editor` to natywny program
  katalogowy 31.6.0 (`bin/auto-editor` i dowiązanie w `…/srodowisko/bin/`).
- **stable-ts** korzysta z modeli Whisper — jeśli nie ma ich w cache (`HF_HOME`/`~/.cache/whisper`),
  spróbuje pobrać. Wskaż lokalny model albo współdziel cache z `whisperx`, żeby uniknąć pobierania.
- **RIFE i RVM** czytają wagi z katalogów modeli (tylko do odczytu) — nic nie pobierają, jeśli `--model`/
  ścieżka wskazuje istniejący plik. Wynik zapisuj do `$TMPDIR` lub projektu.
- `torch` trzyma swój cache jądra w standardowym miejscu środowiska; nie wymaga konfiguracji na CPU.

## 4. Pakiety i uruchamianie

| Pakiet / narzędzie | Wersja | Rola |
|---|---|---|
| moviepy | 2.1.2 | cięcie, skalowanie, kompozycja, audio (API 2.x: `subclipped`/`resized`) |
| scenedetect | 0.7.1 | wykrywanie cięć scen (`ContentDetector`, `AdaptiveDetector`) |
| opentimelineio | 0.18.1 | oś czasu wymienna (OTIO) między edytorami |
| auto-editor (program katalogowy, nie pakiet) | 31.6.0 | automatyczne wycinanie ciszy/martwych fragmentów |
| stable_whisper (stable-ts) | 2.19.1 | transkrypcja z czasami słów |
| ffsubsync | 0.5.1 | synchronizacja napisów do ścieżki dźwiękowej |
| vapoursynth | R80 | klatkowe przetwarzanie skryptami (zaawansowane) |
| torch | 2.14.0+cpu | silnik RIFE/RVM (CPU!) |
| numpy / PIL | 2.5.2 / 11.3.0 | operacje na klatkach |

Uruchamianie skryptu: `python-wideo skrypt.py` (albo pełna ścieżka interpretera). Jednolinijkowiec:
`python-wideo -c 'import moviepy; print(moviepy.__version__)'`. Wycinanie ciszy: polecenie `auto-editor …`
(`python-wideo -m auto_editor` już nie działa — pakietu nie ma w środowisku).

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Materiał testowy: krótkie klipy z `ffmpeg` (`color`, `testsrc`, sinus) — bez zależności zewnętrznych.

### Przepis 1. Przycięcie i przeskalowanie klipu (MoviePy)
```python
from moviepy import VideoFileClip
clip = VideoFileClip("wejscie.mp4")
clip.subclipped(0.5, 2.0).resized(0.5).write_videofile("wynik.mp4", fps=25, logger=None)
```
Sprawdzono: **0,20 s** dla klipu 3 s → wynik 1,5 s, rozmiar (640,360)→**(320,180)**. **MoviePy 2.x
zmieniło nazwy metod** względem 1.x: `subclipped`/`resized` (z `-ed`), nie `subclip`/`resize` ze starszych
tutoriali — najczęstsze źródło błędów przy kopiowaniu przykładów z internetu.

### Przepis 2. Wykrycie cięć scen (PySceneDetect)
```python
from scenedetect import detect, ContentDetector
for a, b in detect("wejscie.mp4", ContentDetector()):
    print(a.get_timecode(), "->", b.get_timecode())
```
Sprawdzono na klipie czerwony→niebieski: **0,165 s**, dokładnie **2 sceny**, granica na **00:00:01.520**.
Do automatycznego podziału długiego nagrania na segmenty przed dalszą obróbką bez ręcznego przeglądania.
`AdaptiveDetector` lepiej znosi płynne przejścia niż `ContentDetector`.

### Przepis 3. Oś czasu wymienna OTIO
```python
import opentimelineio as otio
tl = otio.schema.Timeline(name="Projekt"); tr = otio.schema.Track(name="V1"); tl.tracks.append(tr)
for nazwa, dl in [("intro",2.0),("glowna",5.0),("outro",1.5)]:
    tr.append(otio.schema.Clip(name=nazwa, source_range=otio.opentime.TimeRange(
        otio.opentime.RationalTime(0,25), otio.opentime.RationalTime(dl*25,25))))
otio.adapters.write_to_file(tl, "projekt.otio")
```
Sprawdzono: zapis/odczyt `.otio` z 3 klipami, suma długości **8,5 s** (2,0+5,0+1,5). OTIO to format wymiany
z DaVinci Resolve, Premiere (wtyczki), Kdenlive — buduj oś czasu programowo, gdy plan montażu pochodzi z
danych, a finał ma powstać w pełnym edytorze.

### Przepis 4. Automatyczne wycięcie ciszy (auto-editor)
```bash
auto-editor wejscie.mp4 --edit audio:threshold=4% -o wynik.mp4 --no-open
```
Sprawdzono 08.10.2026 (auto-editor 31.6.0): **0,13 s** analizy, z 4,5 s nagrania (dźwięk i cisza) do
**1,72 s**. Próg `threshold` dostrój do szumu tła (studio niżej, teren wyżej).

### Przepis 5. Interpolacja klatek 2× (RIFE)
```bash
python-wideo /danaco-nexus/danaco-programs/wideo/rife/program/inference_video.py \
  --video=wejscie.mp4 --output=wynik.mp4 \
  --model=/danaco-nexus/danaco-programs/modele/wideo/rife/v4.25/train_log --multi=2
```
Sprawdzono: **6,70 s** dla 76 klatek (25→**50 kl/s**, długość 3,02 s), ~14–15 klatek/s. **Pułapka:**
`--model` musi wskazywać katalog z `flownet.pkl` bezpośrednio — `…/v4.25` bez `/train_log` daje
`FileNotFoundError`. `--multi=2` podwaja klatki; do slow motion eksportuj przy oryginalnym `fps`
(więcej klatek przy tej samej prędkości = wolniejszy ruch).

### Przepis 6. Usunięcie tła z wideo (RVM) — matting bez zielonego ekranu
```python
import sys; sys.path.insert(0, "/danaco-nexus/danaco-programs/wideo/rvm/program")
import torch
from model import MattingNetwork
from inference import convert_video
m = MattingNetwork("mobilenetv3").eval()
m.load_state_dict(torch.load("/danaco-nexus/danaco-programs/modele/wideo/rvm/rvm_mobilenetv3.pth", map_location="cpu"))
convert_video(m, input_source="osoba.mp4", output_type="video",
              output_composition="wynik.mp4", output_alpha=None, seq_chunk=1)
```
RVM (RobustVideoMatting) wycina człowieka/obiekt z tła w nagraniu **bez zielonego ekranu**, generując
alfę lub kompozycję na nowym tle. Wagi `rvm_mobilenetv3.pth` (15,2 MB) są na dysku, `torch` jest CPU —
uruchamiaj z katalogu programu RVM (import `from model import …`) i testuj na krótkim wycinku (matting
per klatka jest kosztowny na CPU). Do pojedynczego obrazu lepsze są `rembg`/`transparent-background`.

### Przepis 7. Transkrypcja z czasami słów (stable-ts)
```bash
python-wideo -m stable_whisper nagranie.wav --model small --language pl --output napisy.srt
```
stable-ts zwraca transkrypcję z **precyzyjnymi znacznikami czasu słów** (dokładniejszymi niż zwykły
Whisper), gotową do dopasowania napisów do montażu klatka-po-klatce. Model Whisper (`--model`) współdziel
z `whisperx`, żeby nie pobierać go ponownie. Do samej treści bez precyzyjnych czasów wystarczy `whisperx`.

### Przepis 8. Synchronizacja gotowych napisów (ffsubsync)
```bash
python-wideo -m ffsubsync wideo.mp4 -i napisy_przesuniete.srt -o napisy_zsync.srt
```
ffsubsync przesuwa/rozciąga istniejące napisy, dopasowując je do ścieżki mowy w wideo — naprawia napisy,
które „uciekają" po zmianie montażu albo pochodzą z innej wersji materiału. Działa na dźwięku, nie na treści napisów.

### Przepis 9. Sklejenie klipów i kompozycja (MoviePy)
```python
from moviepy import VideoFileClip, concatenate_videoclips
a = VideoFileClip("a.mp4"); b = VideoFileClip("b.mp4")
concatenate_videoclips([a.resized(0.5), b.resized(0.5)]).write_videofile("polaczone.mp4", logger=None)
```
`concatenate_videoclips` łączy sekwencyjnie, `CompositeVideoClip` nakłada warstwy (np. logo w rogu).
Ujednolić rozdzielczość i fps klipów przed sklejeniem, inaczej MoviePy dopasowuje je w sposób, który
łatwo przeoczyć. Do wielu warstw/przejść rozważ `melt`.

### Przepis 10. Ścieżka dźwiękowa i podmiana audio (MoviePy)
```python
from moviepy import VideoFileClip, AudioFileClip
klip = VideoFileClip("wideo.mp4").with_audio(AudioFileClip("lektor.wav"))
klip.write_videofile("z_lektorem.mp4", logger=None)
```
`with_audio` podmienia ścieżkę (API 2.x — dawniej `set_audio`). Naturalne połączenie z potokiem dźwięku
serwera: `deepfilternet` odszumia lektor, `python-wideo` wkłada go pod obraz. Sprawdź `ffprobe`, czy audio jest w wyniku.

### Przepis 11. Ekstrakcja klatek co N sekund (MoviePy)
```python
from moviepy import VideoFileClip
clip = VideoFileClip("wejscie.mp4")
for t in range(0, int(clip.duration)):
    clip.save_frame(f"klatka_{t:03d}.png", t=t)
```
Zrzut klatek do miniatur, analizy albo dalszej obróbki obrazu (`sd-cpp` img2img, `realesrgan`). Do samego
zrzutu jednej klatki `ffmpeg -ss` jest szybszy; MoviePy wygrywa, gdy zrzut jest częścią większego skryptu.

### Przepis 12. Wykrywanie scen z zapisem listy do podziału
```python
from scenedetect import detect, ContentDetector
sceny = detect("dlugi.mp4", ContentDetector(threshold=27))
open("sceny.txt","w").write("\n".join(f"{a.get_seconds():.2f} {b.get_seconds():.2f}" for a,b in sceny))
```
Zapisuje granice scen do pliku, którym potem steruje `ffmpeg` (podział bez rekompresji: `-ss`/`-to -c copy`)
albo MoviePy. `threshold` (domyślnie 27) niżej = czulsze wykrywanie, wyżej = tylko wyraźne cięcia.

### Przepis 13. RIFE do zwolnionego tempa (slow motion)
```bash
python-wideo /danaco-nexus/danaco-programs/wideo/rife/program/inference_video.py \
  --video=wejscie.mp4 --output=slow.mp4 --multi=4 --fps=25
```
`--multi=4` czterokrotnie zwiększa liczbę klatek, a wymuszenie `--fps=25` (oryginalne) zamiast 100 daje
płynne **spowolnienie 4×** zamiast wyższej płynności. Baza pod ujęcia slow-motion z materiału nagranego w normalnym tempie.

### Przepis 14. VapourSynth — skryptowe przetwarzanie klatek
```python
import vapoursynth as vs
core = vs.core
clip = core.ffms2.Source("wejscie.mp4") if hasattr(core, "ffms2") else None
print("VapourSynth", vs.__version__, "rdzeń gotowy")
```
VapourSynth (R80) to klatkowy silnik do zaawansowanego przetwarzania (odszumianie, deinterlace, resize
wysokiej jakości) sterowany skryptem Pythona. Wtyczki źródłowe (`ffms2`, `lsmas`) zależą od instalacji —
sprawdź `dir(core)`. Dla typowego montażu MoviePy wystarcza; VapourSynth wybieraj do wymagającej restauracji obrazu.

### Przepis 15. Wsadowe przetworzenie katalogu (rdzeń wartości środowiska)
```python
import glob, os
from moviepy import VideoFileClip
os.makedirs("wyj", exist_ok=True)
for f in sorted(glob.glob("wejscia/*.mp4")):
    VideoFileClip(f).resized(width=1280).write_videofile(f"wyj/{os.path.basename(f)}", logger=None)
```
To jest powód, dla którego sięga się po środowisko zamiast po `ffmpeg` w pętli powłoki: jeden proces
Pythona wczytuje biblioteki raz i stosuje **tę samą, sterowaną danymi logikę** (tu skalowanie do 1280 px)
do całego katalogu, z pełną kontrolą warunków (pomiń pliki krótsze niż X, dobierz parametr z bazy
materiałów portalu). Przy prostym, jednakowym przekształceniu bez logiki `ffmpeg` w pętli jest szybszy.

### Przepis 16. Wykrywanie ruchu zamiast dźwięku (auto-editor)
```bash
auto-editor wejscie.mp4 --edit motion:threshold=2% -o wynik.mp4 --no-open
```
`--edit motion` tnie według ruchu w obrazie zamiast głośności (`audio`) — przydatne dla nagrań bez
dźwięku (kamera monitoringu, zrzut ekranu), gdzie chodzi o wycięcie statycznych fragmentów. Tryby można
łączyć (`--edit audio:threshold=4% or motion:threshold=2%`). Próg dobierz do materiału.

### Przepis 17. Weryfikacja wyniku każdego kroku (ffprobe)
```bash
ffprobe -v error -show_entries format=duration:stream=r_frame_rate,width,height -of default=nk=1 wynik.mp4
```
Po każdym kroku sprawdź długość, klatkaż i rozdzielczość niezależnie od logów samego narzędzia — MoviePy/
RIFE/auto-editor delegują do `ffmpeg`, więc `ffprobe` jest wspólnym, wiarygodnym punktem kontroli.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `ffmpeg`/`ffprobe` | wewnętrzny silnik MoviePy/RIFE/auto-editor; `ffprobe` do weryfikacji wyniku (przepis 17) |
| `melt`/Kdenlive | pełny montaż wielościeżkowy na bazie osi czasu OTIO (przepis 3) |
| `whisperx` | transkrypcja, gdy nie trzeba czasów słów; współdzielony cache modeli Whisper ze stable-ts |
| `deepfilternet` | odszumianie lektora przed wstawieniem pod obraz (przepis 10) |
| `sd-cpp`/`realesrgan` | obróbka/powiększenie klatek zrzuconych przepisem 11 (img2img, upscale) |
| `srt` | dalsza obróbka plików napisów po ffsubsync/stable-ts |
| `bramka` | jeśli skrypty montażowe są projektem Pythona z testami — `bramka` uruchamia pytest+ruff na zmienionych plikach; sam montaż wideo nie jest testem, ale logika doboru cięć/parametrów już tak |

## 7. Wydajność

- MoviePy/PySceneDetect/OTIO na krótkich klipach: ułamki sekundy (0,20 s trim, 0,165 s scenedetect).
  Dla długiego materiału czas rośnie w przybliżeniu liniowo z liczbą klatek — testuj na wycinku.
- **RIFE i RVM liczą na CPU** (torch bez GPU): RIFE ~14–15 klatek/s przy `multi=2` (6,70 s na 76 klatek);
  RVM matting per klatka jest kosztowny. Budżet czasu planuj proporcjonalnie do liczby klatek i mnożnika.
- stable-ts na CPU jest wolniejsze niż na GPU — dobierz najmniejszy model Whisper dający akceptowalną
  jakość (`tiny`/`base`/`small`), zwłaszcza przy długich nagraniach.
- `auto-editor` jest szybki (0,13 s analizy na 4,5 s nagrania), bo operuje na obwiedni głośności, nie na sieci neuronowej.
- Jeden proces ciężkiego kroku (RIFE/RVM/stable-ts) naraz; sprawdź `free -g` przed startem długiego przebiegu.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `AttributeError: 'VideoFileClip' object has no attribute 'subclip'` | API MoviePy 1.x w kodzie | `subclipped`/`resized`/`with_audio` (2.x) |
| `python-wideo` uruchamia bazowego Pythona bez pakietów | użyto dowiązania zamiast uruchamiacza | wołaj `python-wideo` (skrypt) lub pełną ścieżkę interpretera |
| RIFE `FileNotFoundError: …/v4.25/flownet.pkl` | `--model` bez podkatalogu `train_log` | `--model=…/v4.25/train_log` (przepis 5) |
| `python-wideo -m auto_editor`: „No module named auto_editor” | pakietu z PyPI (zaślepki) nie ma w środowisku od 08.10.2026 | wołaj polecenie `auto-editor` (program katalogowy 31.6.0) |
| stable-ts próbuje pobrać model | brak modelu Whisper w cache | wskaż lokalny model / współdziel cache z whisperx |
| RVM `ModuleNotFoundError: model` | uruchomienie spoza katalogu programu RVM | `sys.path.insert(0, "…/rvm/program")` (przepis 6) |
| bardzo wolno na RIFE/RVM/stable-ts | torch CPU, brak GPU | mniejszy model/rozdzielczość, wycinek testowy, budżet czasu |
| `no audio stream, nothing to merge` (RIFE) | materiał bez ścieżki dźwięku | informacyjne, nie błąd — sprawdź, czy zamierzone |
| pliki `*TEMP_MPY_*` w projekcie | MoviePy pisze temp w CWD | uruchamiaj z `$TMPDIR` |

## 9. Checklista

- [ ] Uruchamiasz przez `python-wideo` (lub pełną ścieżkę interpretera), nie przez dowiązanie.
- [ ] Kod MoviePy w składni 2.x (`subclipped`/`resized`/`with_audio`).
- [ ] RIFE `--model` wskazuje katalog z `flownet.pkl` (`…/train_log`).
- [ ] RVM uruchamiany z `sys.path` do katalogu programu; model `rvm_mobilenetv3.pth` istnieje.
- [ ] stable-ts: sieć/model sprawdzone zawczasu (pobieranie przy pierwszym użyciu).
- [ ] Ciężki krok (RIFE/RVM/stable-ts) — jeden naraz, wycinek testowy, `free -g`.
- [ ] Wynik zweryfikowany `ffprobe` (długość, klatkaż, audio), nie tylko logiem narzędzia.
- [ ] Próby i pliki `TEMP_MPY` w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **MoviePy (15 min).** Przepisy 1, 9–11: trim/resize, concat/composite, audio, zrzut klatek; API 2.x.
2. **Analiza.** Przepisy 2, 12: wykrywanie scen i zapis listy granic do dalszego podziału.
3. **Wymiana i automatyzacja.** Przepisy 3–4: OTIO do edytorów, auto-editor do wycinania ciszy.
4. **Sieci neuronowe na CPU.** Przepisy 5–6, 13: RIFE (interpolacja, slow motion), RVM (matting tła).
5. **Napisy.** Przepisy 7–8: stable-ts (czasy słów), ffsubsync (synchronizacja).
6. **Zaawansowane i potok.** Przepisy 14–17, sekcja 6: VapourSynth, wsad katalogu, wykrywanie ruchu, weryfikacja `ffprobe`, integracja z
   `deepfilternet`, `whisperx`, `melt`, `sd-cpp`, `realesrgan`.

## 11. Licencja

MoviePy — **MIT**. PySceneDetect — **BSD-3-Clause**. OpenTimelineIO — **Apache-2.0** (Academy Software
Foundation). auto-editor — **Unlicense**. stable-ts — **MIT**. ffsubsync — **MIT**. VapourSynth — **LGPL**.
Practical-RIFE — plik `LICENSE` w katalogu programu to **MIT**. RobustVideoMatting (RVM) — **GPL-3.0** (plik `LICENSE` w katalogu
programu).
