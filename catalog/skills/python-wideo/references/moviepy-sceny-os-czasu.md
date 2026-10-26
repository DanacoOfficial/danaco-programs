---
skill: python-wideo
danaco-id: danaco-id-1164
program: python-wideo
plik: references/moviepy-sceny-os-czasu.md
temat: "Programowy montaż w MoviePy 2.x, wykrywanie scen PySceneDetect, oś czasu OpenTimelineIO, wsad katalogu, VapourSynth"
---

# MoviePy, sceny i oś czasu

## Kiedy czytać ten plik

Czytaj, gdy montaż lub analiza wideo ma być sterowana kodem: przycięcie, skalowanie, sklejenie, podmiana dźwięku,
zrzut klatek, podział na sceny, plan montażu w OTIO albo ta sama operacja na wielu plikach. Wszystko
sprawdzone 10.10.2026 (Python 3.12, MoviePy 2.1.2, PySceneDetect 0.7.1, OpenTimelineIO 0.18.1, VapourSynth R80).

## 1. Kiedy kod, a kiedy `ffmpeg`

Jedna prosta operacja na jednym pliku (konwersja, jedno cięcie) jest szybsza w `ffmpeg`. Kod wygrywa, gdy
decyzja zależy od treści lub danych: gdzie ciąć, jaki parametr, które pliki pominąć. Przykład: sto nagrań
produktowych, z każdego wykryć koniec intro, przyciąć, przeskalować i nałożyć logo — logikę daje PySceneDetect
i pętla, nie ręka. Pełny montaż wielościeżkowy z przejściami: `melt` albo `kdenlive`.

## 2. MoviePy 2.x

Nazwy metod zmieniły się względem 1.x: `subclipped`, `resized`, `with_audio` (nie `subclip`, `resize`, `set_audio`).
Przykłady z internetu zwykle używają starego API i kończą się `AttributeError`.

```python
from moviepy import VideoFileClip, AudioFileClip, concatenate_videoclips

klip = VideoFileClip("we.mp4")
klip.subclipped(0.5, 2.0).resized(0.5).write_videofile("przyciety.mp4", fps=25, logger=None)   # 1,5 s, połowa wymiarów
a = klip.subclipped(0, 1).resized(width=320)
concatenate_videoclips([a, a]).write_videofile("sklejony.mp4", logger=None)
klip.save_frame("klatka.png", t=1.0)
klip.with_audio(AudioFileClip("lektor.wav")).write_videofile("z-lektorem.mp4", logger=None)
```

- Przed sklejeniem ujednolić rozdzielczość i fps klipów; różne wymiary MoviePy dopasowuje po cichu.
- `CompositeVideoClip` nakłada warstwy (logo w rogu); do wielu warstw i przejść wybierz `melt`.
- Wynik zapisany z `logger=None` nie wypisuje paska postępu. Pliki pośrednie dźwięku `*TEMP_MPY_*` powstają w
  katalogu bieżącym, więc uruchamiaj z katalogu roboczego (`$TMPDIR`), nie z projektu.
- Po zapisie sprawdź `ffprobe` (długość, wymiary, ścieżka audio); `with_audio` dłuższego dźwięku wymaga
  `.subclipped(0, długość_wideo)`.
- Zrzut klatek co sekundę: pętla `save_frame(f"k_{t:03d}.png", t=t)`; do jednej klatki szybszy jest `ffmpeg -ss`.

## 3. Wykrywanie scen

```bash
# opcja-spoza-pomocy: --prog — skrypt scripts/sceny.py
# opcja-spoza-pomocy: --podziel — skrypt scripts/sceny.py
python-wideo $SKILL_DIR/scripts/sceny.py film.mp4 --prog 27 --podziel sceny
```

Skrypt wypisuje `numer początek koniec` w sekundach, a z `--podziel` zapisuje pliki scen z ponownym kodowaniem
(dokładne granice; `-c copy` zaczynałby scenę od poprzedniej klatki kluczowej). Próba: klip czerwony 1,5 s i niebieski
1,5 s dał 2 sceny z granicą 1,52 s.

- `ContentDetector` (`--prog`, domyślnie 27): niższa wartość = czulsze wykrywanie; `--adaptacyjny` lepiej
  znosi płynne przejścia i ruch kamery.
- `python-wideo -m scenedetect` zapisuje CSV i obrazy w katalogu bieżącym; podaj `-o` albo uruchamiaj w katalogu roboczym.
- Granice scen potem napędzają `ffmpeg`, MoviePy albo plan OTIO.

## 4. Oś czasu OTIO

```python
import opentimelineio as otio

os_czasu = otio.schema.Timeline(name="Projekt")
sciezka = otio.schema.Track(name="V1")
os_czasu.tracks.append(sciezka)
for nazwa, sekundy in [("intro", 2.0), ("glowna", 5.0), ("outro", 1.5)]:
    zakres = otio.opentime.TimeRange(otio.opentime.RationalTime(0, 25), otio.opentime.RationalTime(sekundy * 25, 25))
    sciezka.append(otio.schema.Clip(name=nazwa, source_range=zakres))
otio.adapters.write_to_file(os_czasu, "projekt.otio")
```

Odczyt: `otio.adapters.read_from_file("projekt.otio")`; próba dała 3 klipy i 8,5 s. OTIO to format wymiany z edytorami
(DaVinci Resolve, Kdenlive przez adaptery): plan montażu zbuduj z danych, a wykończenie zrób w edytorze.

## 5. Wsad katalogu

```python
import glob, os
from moviepy import VideoFileClip

os.makedirs("wyjscie", exist_ok=True)
for plik in sorted(glob.glob("wejscia/*.mp4")):
    klip = VideoFileClip(plik)
    if klip.duration < 2:
        continue                       # warunek z danych: pomiń zbyt krótkie
    klip.resized(width=1280).write_videofile(f"wyjscie/{os.path.basename(plik)}", logger=None)
```

Jeden proces ładuje biblioteki raz i stosuje tę samą logikę do całego katalogu. Przy jednakowym przekształceniu bez
warunków `ffmpeg` w pętli powłoki jest szybszy.

## 6. VapourSynth

`import vapoursynth as vs` działa (R80); wtyczki źródłowe zależą od instalacji, więc sprawdź `dir(vs.core)` przed
użyciem. To silnik do restauracji obrazu (odszumianie, deinterlace, skalowanie wysokiej jakości) sterowany skryptem;
dla zwykłego montażu wystarczy MoviePy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-wideo` · danaco-id-1164 · plik `references/moviepy-sceny-os-czasu.md`
