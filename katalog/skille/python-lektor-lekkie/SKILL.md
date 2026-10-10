---
name: python-lektor-lekkie
description: "Środowisko najszybszych lektorów ONNX na CPU, bez sieci i bez klonu głosu: Supertonic 3 (31 języków z polskim, 10 głosów F1–F5 i M1–M5, 44,1 kHz, kilka razy szybciej niż czas rzeczywisty), biblioteka piper-tts z polskimi głosami gosia, darkman i mc_speech (22,05 kHz) oraz sherpa-onnx; skrypt paczki czyta tekst albo plik akapitów jednym wczytaniem modelu. Używaj zawsze, gdy pada: szybki szkic lektora po polsku, podgląd tempa i brzmienia tekstu, casting kilku gotowych głosów, setki krótkich komunikatów głosowych, powiadomienia i komunikaty systemowe. Finalny lektor z emocją i klonem głosu to python-lektor-chatterbox, lektor-audio8 albo lektor-moss-nano, polecenie Piper w wierszu poleceń to piper, transkrypcja whisperx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0524
  program: python-lektor-lekkie
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "supertonic 1.3.1, piper-tts 1.8.0, sherpa-onnx 1.13.8"
---

# python-lektor-lekkie

Interpreter Pythona ze środowiskiem lekkich silników mowy ONNX: optymalizowanych pod szybkość na CPU, nie pod
klonowanie. Służy do szkiców i masowych komunikatów; wynik dla klienta zawsze odsłuchuje człowiek.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-lektor-lekkie` → `/danaco-nexus/danaco-programs/dzwiek/lektor/lekkie/srodowisko/bin/python` (Python 3.12) |
| pakiety | `supertonic` 1.3.1, `piper-tts` 1.8.0, `sherpa-onnx` 1.13.8, `soundfile`, `numpy` |
| model Supertonic 3 | `/danaco-nexus/danaco-programs/modele/lektor/supertonic-3` (ok. 386 MB: `onnx/`, `voice_styles/`) |
| głosy Piper | `/danaco-nexus/danaco-programs/modele/piper/pl_PL-{gosia,darkman,mc_speech}-medium.onnx` |
| szybkość | Supertonic: model 1,7 s, zdanie 3,3 s audio w 2,8 s przy obciążeniu serwera ok. 70 (na wolnym RTF 0,13–0,21); Piper: 2 s audio w 0,5 s |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| finalny lektor z emocją, klon głosu z próbki | `python-lektor-chatterbox`, `lektor-audio8`, `lektor-moss-nano` |
| głos opisany słowami | `python-lektor-voxcpm`, `lektor-omnivoice` |
| Piper z wiersza poleceń (potok tekstu) | `piper` |
| transkrypcja i kontrola treści | `whisperx`; szybka transkrypcja ONNX — `parakeet` |
| normalizacja głośności | `ffmpeg-normalize` |

## Supertonic 3 przez API

```python
from supertonic import TTS
tts = TTS(model='supertonic-3', model_dir='/danaco-nexus/danaco-programs/modele/lektor/supertonic-3', auto_download=False)
wav, dur = tts.synthesize(tekst, voice_style=tts.get_voice_style('F1'), lang='pl', total_steps=8, speed=1.0)
# wav ma kształt (1, N) — przed zapisem reshape(-1); dur to tablica, długość = float(dur[0])
```

- Zawsze `model_dir` i `auto_download=False`: polecenie `supertonic` (CLI) i API bez `model_dir` pobierają
  własną kopię 386 MB do `~/.cache/supertonic3`.
- `total_steps`: 4 szybki podgląd, 8 domyślnie, 16 najlepsza jakość tego silnika.
- `speed` zmienia tempo w samej syntezie (bez zniekształcenia barwy); długi tekst `synthesize` sama dzieli
  (`max_chunk_length`, `silence_duration`).
- Języki: `en ko ja ar bg cs da de el es et fi fr hi hr hu id it lt lv nl pl pt ro ru sk sl sv tr uk vi`, `na`
  dla nieobsługiwanego.

## Przepisy

### Pakiety, głosy i brak pobierania

```bash przepis
python-lektor-lekkie -c "import importlib.metadata as m; print('supertonic', m.version('supertonic'), 'piper', m.version('piper-tts'))"
python-lektor-lekkie -c "
from supertonic import TTS
t = TTS(model='supertonic-3', model_dir='/danaco-nexus/danaco-programs/modele/lektor/supertonic-3', auto_download=False)
print(t.sample_rate, ' '.join(t.voice_style_names))" 2>/dev/null
# oczekiwane: supertonic 1.3.1 piper 1.8.0
# oczekiwane: 44100 F1 F2 F3 F4 F5 M1 M2 M3 M4 M5
```

### Szkic lektora Supertonic z pliku akapitów

```bash przepis
printf 'Dzień dobry. Zapraszamy do sklepu.\nPromocja trwa do końca miesiąca.\n' > tekst.txt
# opcja-spoza-pomocy: --plik — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --glos — pomoc skryptu scripts/lektor.py (argparse)
OMP_NUM_THREADS=4 python-lektor-lekkie "$SKILL_DIR/scripts/lektor.py" szkic.wav --plik tekst.txt --glos F1 2>/dev/null
soxi -D szkic.wav | awk '{print ($1 > 3) ? "mowa-jest" : "za-krotko"}'
# oczekiwane: silnik=supertonic glos=F1 czestotliwosc=44100
# oczekiwane: mowa-jest
```

### Casting: ten sam tekst czterema głosami

```bash przepis
# opcja-spoza-pomocy: --tekst — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --glos — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --kroki — pomoc skryptu scripts/lektor.py (argparse)
for g in F1 F3 M1 M4; do
  OMP_NUM_THREADS=4 python-lektor-lekkie "$SKILL_DIR/scripts/lektor.py" "proba-$g.wav" --tekst "Witamy w naszym studiu." --glos "$g" --kroki 4 > /dev/null 2>&1
done
ls proba-*.wav | wc -l
# oczekiwane: 4
```

### Głosy Piper przez bibliotekę piper-tts

```bash przepis
# opcja-spoza-pomocy: --silnik — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --tekst — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --glos — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --tempo — pomoc skryptu scripts/lektor.py (argparse)
python-lektor-lekkie "$SKILL_DIR/scripts/lektor.py" p.wav --tekst "Dzień dobry. Zapraszamy do sklepu." --silnik piper --glos darkman --tempo 1.2 2>/dev/null
k=0; python-lektor-lekkie "$SKILL_DIR/scripts/lektor.py" x.wav --tekst x --glos X1 2> blad.txt || k=$?; echo "zly-glos=$k"; cat blad.txt
# oczekiwane: silnik=piper glos=darkman czestotliwosc=22050
# oczekiwane: zly-glos=1
# oczekiwane: Nieznany głos X1
```

`--tempo` dla Piper przelicza się na `length_scale = 1 / tempo`. Piper w tym środowisku jest szybszy od
Supertonic, ale ma 22,05 kHz i trzy polskie głosy.

## Procedura

1. Tekst: liczby, daty i skróty słownie (model czyta „FV/1/2026” nieprzewidywalnie).
2. Casting na krótkim zdaniu (przepis z czterema głosami), potem cały tekst jednym wywołaniem z `--plik`.
3. Kontrola: `soxi`, `ffmpeg -af volumedetect` (brak wyjątku nie gwarantuje mowy), transkrypcja `whisperx`.
4. Głośność: Supertonic ok. −25 LUFS, Piper ok. −22 LUFS — przed sklejeniem i publikacją normalizacja
   (`ffmpeg-normalize -t -16 -ar 48000`).
5. Wersja finalna dla klienta cięższym lektorem z rodziny (`python-lektor-chatterbox`, `lektor-audio8`).

## Pułapki

- `soundfile.write` z `wav` o kształcie (1, N) zapisuje plik 0 B (`Format not recognised`) — zawsze `reshape(-1)`.
- Literówka w `model_dir` po cichu przełącza na pobieranie — sprawdź, czy nie powstał `~/.cache/supertonic3`.
- Tylko stałe głosy, bez klonowania z próbki.
- Wczytuj model raz na wiele zdań; nowa instancja `TTS` przy każdym zdaniu kilkakrotnie wydłuża pracę.
- `sherpa-onnx` nie czyta plików Piper bez metadanych (`'sample_rate' does not exist in the metadata`) — do Pipera używaj `piper-tts`.

## Pliki paczki

- `scripts/lektor.py` — synteza `--tekst` albo `--plik` silnikiem `--silnik supertonic|piper` z `--glos`, `--jezyk`, `--kroki`, `--tempo`; jedno wczytanie modelu, akapity łączone ciszą 0,3 s; kod 1 przy nieznanym głosie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-lekkie` · danaco-id-0524 · plik `SKILL.md`
