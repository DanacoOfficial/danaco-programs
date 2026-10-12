---
name: python-animacja
description: "Interpreter Pythona 3.13 środowiska animacja (to samo co manim 0.21): Manim jako biblioteka, PyAV, numpy, Pillow, moderngl (OpenGL bez ekranu), pycairo, pydub, srt, svgelements, skia-pathops. Używaj zawsze, gdy zlecenie wymaga własnego skryptu animacji: sceny Manim w wariantach z danych, GIF i kadry z przezroczystym tłem, wzory MathTex i Tex (pakiety standalone i preview z texmf programu), wideo klatka po klatce z tablic numpy, odczyt klatek, render OpenGL do PNG, geometria ścieżek SVG, napisy .srt z danych, także gdy użytkownik nie wymienia Pythona. Pojedynczą scenę z wiersza poleceń renderuje program manim."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-animacja (CPU, bez GPU); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1154
  program: python-animacja
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "Python 3.13, manim 0.21.0"
---

# python-animacja — skrypty animacji w Pythonie

`python-animacja` to uruchamiacz interpretera Pythona 3.13 środowiska
`/danaco-nexus/danaco-programs/wideo/manim/srodowisko`, tego samego, z którego działa polecenie `manim`. Daje 33 pakiety
z własnego skryptu, gdy potrzeba więcej kontroli niż `manim render plik.py Klasa`: wiele wariantów tej samej sceny,
wideo kodowane z tablic numpy, render OpenGL bez ekranu, geometria ścieżek, napisy z danych. Wołaj `python-animacja` (skrypt
`exec` interpretera); dowiązanie do `bin/python` uruchomiłoby interpreter bez pakietów środowiska.

## 1. Kiedy python-animacja, a kiedy inny program

| Zadanie | Program |
|---|---|
| własny skrypt: warianty scen, klatki numpy, OpenGL, ścieżki | `python-animacja` |
| jedna scena Manim z wiersza poleceń, podgląd | `manim` |
| montaż, RIFE, RVM, sceny, MoviePy | `python-wideo` |
| konwersje i filtry plików wideo | `ffmpeg` |
| obsługa PyAV jako takiej (kodeki, strumienie, dźwięk) | `pyav` |
| obróbka gotowych napisów SRT | `srt` |
| wykresy statyczne | `python-dane` |
| animacja z HTML i CSS | `hyperframes` |
| grafika 3D | `blender`, `python-bpy` |

## 2. Koncepcja przed skryptem

1. **Jedna myśl na scenę i jeden bohater ruchu** (liczba rosnąca, ścieżka rysowana, wzór pojawiający się po ustaleniu
   wartości). Opisz scenę zdaniem i policz czasy, zanim napiszesz kod.
2. **Dane są parametrami, nie literałami.** Gdy scen ma być wiele, klasa przyjmuje dane przez konstruktor, a pętla w jednym
   procesie renderuje warianty (`references/manim-ze-skryptu.md`).
3. **Szkic w `low_quality`**, obejrzenie klatki końcowej i jednej pośredniej, dopiero potem jakość docelowa.

Banały: wszystko wjeżdża naraz, każdy element z tym samym `FadeIn`, brak pauzy po kulminacji, drobny tekst.

## 3. Zasady środowiska

- Manim zapisuje domyślnie do `./media`: ustaw `media_dir` w `$TMPDIR` albo katalogu projektu, nigdy w `~`.
- Brak `pip`, matplotlib, pandas i `requests` (inne środowiska: `python-dane`, `python-wiedza`).
- `ffmpeg` w `PATH` (9.0.2) dla pydub; PyAV ma własne biblioteki FFmpeg.
- LaTeX: `latex` i `dvisvgm` są systemowe, a klasy `standalone` i `preview` leżą w `wideo/manim/texmf`; nakładka `python-animacja` ustawia `TEXMFHOME`, więc `MathTex` działa z domyślnym szablonem.

## 4. Pułapki

- `MathTex` kończy się `latex error converting to dvi` (brak `standalone.cls`), gdy skrypt uruchomiono wprost z `srodowisko/bin/python`, bez nakładki i `TEXMFHOME`; wołaj `python-animacja`.
- `moderngl.create_standalone_context()` bez `backend="egl"` szuka X11 i kończy się błędem.
- Import skia-pathops to `pathops`, nie `skia_pathops`.
- PyAV: wymiary parzyste dla `yuv420p`, koder opróżniony `encode()` bez argumentu, inaczej brak końcówki klipu.
- Obraz z bufora OpenGL ma wiersze od dołu; odwróć w pionie.
- `.srt` zapisuj z `encoding="utf-8"`.
- `tempconfig` zamiast zmiany globalnej `config`, inaczej warianty dziedziczą ustawienia.
- Brak `libaom-av1` w PyAV; kodery: x264, x265, SVT-AV1, VP9, ProRes, GIF, AAC, Opus, MP3.

## 5. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/manim-ze-skryptu.md` | `tempconfig`, jakości, MathTex, warianty, GIF, przezroczysty kadr, ponowny render, koncepcja |
| `references/klatki-grafika-dzwiek.md` | PyAV z numpy, OpenGL bez ekranu, ścieżki, `.srt` z danych, pydub |
| `scripts/scena-tytul.py` | scena z polskim tekstem i wzorem LaTeX na szablonie `article` |
| `scripts/warianty-sceny.py` | warianty sceny w pętli, GIF i kadr przezroczysty |
| `scripts/klatki-numpy.py` | wideo z klatek numpy przez PyAV i odczyt z powrotem |
| `scripts/render-egl.py` | render OpenGL bez ekranu do PNG |

## 6. Przepisy

### Przepis 1: wersje pakietów

```bash przepis
python-animacja -c 'import manim, av, moderngl, pydub, srt, numpy, PIL; print("manim", manim.__version__, "av", av.__version__, "moderngl", moderngl.__version__)'
# oczekiwane: manim 0.21.0 av 18.1.0 moderngl 5.12.0
```

### Przepis 2: scena z polskim tekstem i wzorem

```bash przepis
python-animacja $SKILL_DIR/scripts/scena-tytul.py "$PWD/media" > sciezka.txt
ffprobe -v error -show_entries stream=codec_name,width,height -of compact "$(tail -1 sciezka.txt)"
# oczekiwane: codec_name=h264|width=854|height=480
```

### Przepis 3: warianty sceny, GIF i kadr przezroczysty

```bash przepis
python-animacja $SKILL_DIR/scripts/warianty-sceny.py "$PWD/media" 12500 98000
ls media/videos/480p15 media/images
# oczekiwane: gotowe: 2 wariantów MP4
# oczekiwane: licznik_98000.mp4
# oczekiwane: kadr.png
```

### Przepis 4: wideo z klatek numpy

```bash przepis
python-animacja $SKILL_DIR/scripts/klatki-numpy.py klip.mp4 50
# oczekiwane: h264 640 360 25 klatek odczytanych: 50 czas: 2.00 s
```

### Przepis 5: OpenGL bez ekranu

```bash przepis
python-animacja $SKILL_DIR/scripts/render-egl.py trojkat.png
# oczekiwane: llvmpipe
# oczekiwane: zapisano trojkat.png (320, 240)
```

### Przepis 6: geometria ścieżek

```bash przepis
python-animacja - <<'EOF'
import pathops as po
from svgelements import Path

a = po.Path(); a.moveTo(0, 0); a.lineTo(10, 0); a.lineTo(10, 10); a.lineTo(0, 10); a.close()
b = po.Path(); b.moveTo(5, 5); b.lineTo(15, 5); b.lineTo(15, 15); b.lineTo(5, 15); b.close()
print(po.op(a, b, po.PathOp.UNION).bounds)
print(round(Path("M0,0 L100,0 L100,50 Z").length(), 2))
EOF
# oczekiwane: (0.0, 0.0, 15.0, 15.0)
# oczekiwane: 261.8
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-animacja` · danaco-id-1154 · plik `SKILL.md`
