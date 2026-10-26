---
skill: melt
danaco-id: danaco-id-1145
program: melt
plik: references/przepisy-dodatkowe.md
temat: "Logo i kod czasowy, SRT, lektor, klatki i WAV, PNG i Lottie, XML i .melt, pokaz slajdów z Pythona"
---

# melt — przepisy dodatkowe

Kiedy czytać ten plik: gdy zlecenie wymaga warstw (logo, napisy z pliku, lektor), eksportu klatek
albo samego dźwięku, obrazów lub animacji Lottie jako klipów, zapisu osi czasu do pliku albo
budowania pokazu slajdów skryptem.

Wszystkie przykłady sprawdzono na melt 7.41.0 (29.09–10.10.2026). Zawsze z `-profile` i `threads=2`.

## Logo w rogu i kod czasowy naraz

```bash
melt -profile atsc_720p_25 klip.mp4 -attach-clip watermark:logo.png composite.rect="1020 610 240 90" \
  -attach-clip dynamictext:"#timecode#" fgcolour="#FFFFFFFF" bgcolour="#80000000" size=48 halign=center valign=bottom \
  -consumer avformat:logo-i-czas.mp4 vcodec=libx264 preset=veryfast crf=20 threads=2
```

`composite.rect` to `x y szerokość wysokość` w pikselach profilu. `-attach dynamictext … -attach
watermark …` gubi logo: drugi filtr ląduje wewnątrz pierwszego, a `dynamictext` nie wykonuje
zagnieżdżonych filtrów.

## Napisy SRT wypalone w obraz

```bash
melt -profile atsc_720p_25 klip.mp4 -attach-clip subtitle resource=napisy.srt fgcolour="#FFFFFFFF" \
  olcolour="#FF000000" outline=3 size=56 -consumer avformat:z-napisami.mp4 vcodec=libx264 preset=veryfast threads=2 acodec=aac
```

Polskie znaki poprawne. Domyślne pole `geometry` to `20%/80%:60%x20%`; `fgcolour` podawaj zawsze.

## Lektor albo muzyka na drugiej ścieżce

```bash
melt -profile atsc_720p_25 klip.mp4 -audio-track lektor.wav -transition mix a_track=0 b_track=1 sum=1 always_active=1 \
  -consumer avformat:z-lektorem.mp4 vcodec=libx264 preset=veryfast threads=2 acodec=aac
```

Długość = dłuższa ścieżka. `sum=1` dodaje próbki bez ściszenia obu źródeł o połowę — pilnuj
przesterowania przy głośnych nagraniach.

## Klatka PNG, sekwencja, sam dźwięk, sam obraz

```bash
melt -profile atsc_720p_25 klip.mp4 in=50 out=50 -consumer avformat:kadr.png vcodec=png update=1
mkdir -p klatki && melt -profile atsc_720p_25 klip.mp4 in=0 out=9 -consumer avformat:klatki/k%04d.png vcodec=png
melt a.mp4 b.mp4 -consumer avformat:tylko-audio.wav vn=1 acodec=pcm_s16le
melt a.mp4 out=49 -consumer avformat:tylko-obraz.mp4 an=1 vcodec=libx264 preset=veryfast
```

## Obraz PNG i animacja Lottie jako klipy

```bash
melt -profile atsc_720p_25 logo.png out=49 -consumer avformat:plansza.mp4 vcodec=libx264 preset=veryfast
lottie-convert znak.svg znak.json --svg-n-frames 50 --svg-framerate 25
melt -profile atsc_720p_25 glaxnimate:znak.json -consumer avformat:animacja.mp4 vcodec=libx264 preset=veryfast threads=2
```

Obraz jest skalowany do kadru z zachowaniem proporcji. Platformę Qt (offscreen) ustawia nakładka;
bez niej PNG wczytuje się awaryjnie z przekłamanymi kolorami, a Lottie kończy się kodem 1.

## Oś czasu jako XML i plik .melt

```bash
melt -profile atsc_720p_25 a.mp4 in=25 out=74 b.mp4 in=0 out=49 -mix 25 -mixer luma -consumer xml:os.mlt
melt color:red out=24 color:blue out=24 -mix 10 -mixer luma -serialise os.melt
melt -quiet os.melt -consumer avformat:z-pliku-melt.mp4
```

XML dostaje `root` równy katalogowi bieżącemu i ścieżki względne. Konsument `xml` ma `no_root=1`,
`no_meta=1`, `root=KATALOG`. Projekt dla człowieka w Shotcut wymaga dodatkowych znaczników —
skill `shotcut`.

## Pokaz slajdów z Pythona

```python
import subprocess
slajdy = ["media/slajd1.png", "media/slajd2.png", "media/slajd3.png"]
args = ["melt", "-quiet", "-profile", "atsc_720p_25"]
for i, plik in enumerate(slajdy):
    args += [plik, "out=74"] + (["-mix", "12", "-mixer", "luma"] if i else [])
subprocess.run(args + ["-consumer", "xml:pokaz.mlt"], check=True)
subprocess.run(["melt", "-quiet", "pokaz.mlt", "-consumer", "avformat:pokaz.mp4",
                "vcodec=libx264", "preset=veryfast", "crf=20", "threads=2", "an=1"], check=True)
```

Trzy slajdy po 75 klatek z `-mix 12` dają 201 klatek.

## Projekty z auto-editor

`auto-editor wejscie.mp4 --export kdenlive -o os --no-open` (albo `--export shotcut`) zapisuje oś
z wyciętą ciszą. Wejście podawaj ścieżką bezwzględną (`$PWD/…`) — ze względną melt renderuje czarny
obraz, bo ścieżki liczą się od katalogu pliku projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `melt` · danaco-id-1145 · plik `references/przepisy-dodatkowe.md`
