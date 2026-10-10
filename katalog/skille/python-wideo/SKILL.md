---
name: python-wideo
description: "Środowisko Pythona 3.12 do wideo sterowanego kodem: MoviePy 2.1 (cięcie, skalowanie, sklejanie, podmiana dźwięku), PySceneDetect (cięcia scen), OpenTimelineIO (oś czasu), VapourSynth, stable-ts i ffsubsync (napisy), a tym samym interpreterem RIFE (interpolacja klatek, zwolnione tempo) i RVM (usuwanie tła z filmu z osobą bez zielonego ekranu), wszystko na CPU. Używaj zawsze, gdy montaż lub analiza wideo ma być skryptem, gdy trzeba wykryć sceny, wygładzić ruch do 50 klatek, zwolnić materiał, wyciąć osobę z tła, zsynchronizować napisy albo przetworzyć katalog filmów, także bez nazwy programu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-wideo (torch CPU, bez GPU); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1164
  program: python-wideo
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "Python 3.12, MoviePy 2.1.2"
---

# python-wideo — wideo sterowane kodem

`python-wideo` to uruchamiacz interpretera Pythona 3.12 środowiska `wideo`
(`/danaco-nexus/danaco-programs/wideo/python-wideo/srodowisko`). Zawiera MoviePy 2.1.2, PySceneDetect 0.7.1,
OpenTimelineIO 0.18.1, VapourSynth R80, stable-ts 2.19.1, ffsubsync 0.5.1 i torch 2.14 (CPU). Tym interpreterem
działają też dwa programy z katalogu `wideo`: RIFE (interpolacja klatek) i RVM (matting tła). Wołaj
`python-wideo` (skrypt `exec` interpretera) albo pełną ścieżkę interpretera; zwykłe dowiązanie do `bin/python`
uruchomiłoby interpreter bez pakietów środowiska.

## 1. Kiedy python-wideo, a kiedy inny program

| Zadanie | Program |
|---|---|
| operacja zależna od treści lub danych, wsad katalogu, plan montażu w kodzie | `python-wideo` |
| konwersja, jedno cięcie, zmiana rozdzielczości jednego pliku | `ffmpeg` |
| montaż wielościeżkowy z przejściami | `melt`, `kdenlive` |
| wycinanie ciszy | `auto-editor` (osobny program, nie pakiet środowiska) |
| transkrypcja bez dopasowania do montażu | `whisperx` |
| usunięcie tła ze zdjęcia | `rembg`, `transparent-background` |
| keying zielonego ekranu | `NatronRenderer` |
| napisy animowane na filmie | `pycaps` |

## 2. Koncepcja przed skryptem

1. **Zapisz regułę jednym zdaniem**, zanim napiszesz pętlę: „z każdego nagrania odciąć intro do pierwszego cięcia sceny
   i przeskalować do 1280 px”. Reguła wyznacza, co jest daną (próg, plik, czas), a co stałą.
2. **Próba na jednym pliku i wycinku.** RIFE i RVM liczą na CPU, więc każdy ciężki krok zaczyna się od 1–3 s
   materiału i obejrzenia wyniku, a dopiero potem wsad.
3. **Kontrola po każdym kroku** `ffprobe` i oglądaniem klatek: kod wyjścia i log narzędzia nie dowodzą dobrego obrazu.

Banały: spłynnianie RIFE przez cięcia scen (klatki pośrednie mieszają dwie sceny), matting bez obejrzenia maski,
wsad na stu plikach bez próby na jednym.

## 3. Pliki robocze i serwer

- Próby i wyniki w `$TMPDIR` albo katalogu projektu, nigdy w `~`. MoviePy zapisuje `*TEMP_MPY_*` w katalogu bieżącym.
- Modele RIFE i RVM leżą w `/danaco-nexus/danaco-programs/modele/wideo/{rife/v4.25/train_log,rvm}` (tylko do odczytu);
  Whisper dla stable-ts w `/danaco-nexus/danaco-programs/modele/mowa/openai-whisper` (tylko `turbo`).
- Serwer jest współdzielony: `nice -n 10`, `OMP_NUM_THREADS=4`, jeden ciężki krok naraz. Skrypty paczki to robią.
- Zmierzone na obciążonym serwerze (10.10.2026): MoviePy przycięcie i skalowanie 2 s, wykrycie scen < 2 s, RIFE 1 s
  materiału 320x180 kilkanaście sekund, RVM 25 klatek 320x180 ok. 20 s, stable-ts 6,9 s mowy ok. 60 s, ffsubsync 0,6 s.

## 4. Pułapki

- MoviePy 2.x: `subclipped`, `resized`, `with_audio` (starsze `subclip`, `resize`, `set_audio` dają `AttributeError`).
- RIFE: `--model` ma wskazywać katalog z `flownet.pkl` (`…/v4.25/train_log`); wynik ma `2n−1` klatek dla `--multi 2`.
- RVM zapisuje MP4 na zielonym tle (120,255,155); przezroczystość daje tylko maska `alfa.mp4` albo sekwencje PNG.
- `python-wideo -m ffsubsync` zawodzi; poprawne: `python-wideo -m ffsubsync.ffsubsync`.
- stable-ts bez dowiązania modelu w `$XDG_CACHE_HOME/whisper` próbuje pobrać go z sieci (skrypt paczki je tworzy).
- `python-wideo -m auto_editor` nie istnieje; wołaj polecenie `auto-editor`.
- `python-wideo -m scenedetect` zapisuje pliki w katalogu bieżącym; podaj `-o`.

## 5. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/moviepy-sceny-os-czasu.md` | montaż w MoviePy 2.x, sceny, plan OTIO, wsad katalogu, VapourSynth |
| `references/rife-i-rvm.md` | interpolacja klatek, zwolnione tempo, usuwanie tła z filmu, czasy i kontrola jakości |
| `references/napisy-stable-ts-ffsubsync.md` | transkrypcja z czasami słów i dopasowanie gotowych napisów |
| `scripts/sceny.py` | wykrycie scen i podział filmu na pliki scen |
| `scripts/rife.sh` | RIFE z ustawieniami serwera i kontrolą liczby klatek |
| `scripts/rvm.sh` | RVM z maską alfa i kompozycją, tryb wideo lub sekwencje PNG |
| `scripts/slowa-stable-ts.sh` | stable-ts z lokalnym modelem, napisy słowo po słowie lub zdaniami |
| `scripts/materialy-probne.sh` | materiał do prób: krótkie wideo, dwie sceny, lektor Piper |

## 6. Przepisy

### Przepis 1: wersje pakietów

```bash przepis
python-wideo -c 'import moviepy, scenedetect, opentimelineio, stable_whisper, torch; print(moviepy.__version__, scenedetect.__version__, opentimelineio.__version__, torch.__version__)' 2>/dev/null
# oczekiwane: 2.1.2 0.7.1 0.18.1 2.14.0+cpu
```

### Przepis 2: przycięcie, skalowanie i podmiana dźwięku w MoviePy

```bash przepis
bash $SKILL_DIR/scripts/materialy-probne.sh > /dev/null
python-wideo - <<'EOF' 2>&1 | tail -1
from moviepy import AudioFileClip, VideoFileClip
klip = VideoFileClip("mowa.mp4")
klip.subclipped(0.5, 2.0).resized(0.5).write_videofile("przyciety.mp4", fps=25, logger=None)
klip.with_audio(AudioFileClip("mowa.wav").subclipped(0, klip.duration)).write_videofile("dzwiek.mp4", logger=None)
print("zapisano")
EOF
ffprobe -v error -show_entries stream=width,height,duration -of compact przyciety.mp4
# oczekiwane: zapisano
# oczekiwane: width=160|height=90
```

### Przepis 3: wykrycie scen i podział na pliki

```bash przepis
bash $SKILL_DIR/scripts/materialy-probne.sh > /dev/null
# opcja-spoza-pomocy: --podziel — skrypt scripts/sceny.py
python-wideo $SKILL_DIR/scripts/sceny.py dwie-sceny.mp4 --podziel sceny
ls sceny
# oczekiwane: 2 1.520 3.040
# oczekiwane: scena-002.mp4
```

### Przepis 4: RIFE podwaja klatki

```bash przepis
bash $SKILL_DIR/scripts/materialy-probne.sh > /dev/null
bash $SKILL_DIR/scripts/rife.sh krotki.mp4 plynny.mp4 2
# oczekiwane: klatki: wejście 25, wynik 49 (mnożnik 2); fps wyniku 50/1
# limit: 400
```

### Przepis 5: RVM daje maskę alfa i kompozycję

```bash przepis
bash $SKILL_DIR/scripts/materialy-probne.sh > /dev/null
bash $SKILL_DIR/scripts/rvm.sh krotki.mp4 tlo video
# oczekiwane: wynik: tlo/alfa.mp4, tlo/kompozycja.mp4
# limit: 400
```

### Przepis 6: ffsubsync przesuwa napisy do mowy

```bash przepis
bash $SKILL_DIR/scripts/materialy-probne.sh > /dev/null
printf '1\n00:00:02,000 --> 00:00:03,500\nDzień dobry\n\n2\n00:00:04,000 --> 00:00:06,500\nPrzestrzeń pracy pamięta kontekst\n\n3\n00:00:07,500 --> 00:00:10,000\nZapraszamy na prezentację\n' > przesuniete.srt
python-wideo -m ffsubsync.ffsubsync mowa.mp4 -i przesuniete.srt -o zsynchronizowane.srt > ffsubsync.log 2>&1
grep -c -- '-->' zsynchronizowane.srt
python-wideo -m ffsubsync mowa.mp4 -i przesuniete.srt -o x.srt > blad.txt 2>&1 || true
tail -1 blad.txt
# oczekiwane: 2
# oczekiwane: cannot be directly executed
```

### Przepis 7: napisy z czasami słów z lokalnego modelu

```bash przepis
# limit: 600
bash $SKILL_DIR/scripts/materialy-probne.sh > /dev/null
bash $SKILL_DIR/scripts/slowa-stable-ts.sh mowa.wav napisy.srt pl segmenty
grep -c 'Zapraszamy' napisy.srt
# oczekiwane: zapisano napisy.srt:
# oczekiwane: 1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-wideo` · danaco-id-1164 · plik `SKILL.md`
