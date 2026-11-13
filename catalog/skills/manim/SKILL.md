---
name: manim
description: "Renderuje animacje objaśniające z kodu Pythona (Manim Community 0.21): tekst z polskimi znakami, kształty, wykresy funkcji, przekształcenia, wzory LaTeX MathTex i Tex, sceny 3D, do MP4, GIF, PNG i MOV z przezroczystym tłem. Używaj zawsze, gdy zlecenie brzmi: animacja objaśniająca, animowany wykres albo wzór matematyczny, wizualizacja algorytmu lub procesu w ruchu, plansza z ruchem do wideo, napis z alfą do montażu, seria wariantów tej samej sceny z danych, także gdy użytkownik nie wymienia Manim. Montaż gotowych nagrań to ffmpeg albo melt, wideo z HTML i GSAP to hyperframes, z komponentów React to remotion."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1143
  program: manim
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "Manim Community v0.21.0"
---

# manim — animacje objaśniające z kodu Pythona

## 1. Do czego i kiedy

Manim Community buduje animację z klasy Pythona: scena (`Scene`) ma metodę `construct()`, w której
dodajesz obiekty (`Text`, `MathTex`, kształty, `Axes`) i animujesz je (`Write`, `Create`,
`Transform`, `FadeIn`). Render idzie bez okna przez Cairo i FFmpeg na CPU. Wynik jest powtarzalny:
ten sam kod daje ten sam film, więc łatwo tworzyć serie wariantów z danych.

Wybierz Manim, gdy widz ma zobaczyć przejście, a nie stan: jak zmienia się wykres przy zmianie
parametru, jak działa algorytm, jak jeden wzór przechodzi w drugi. Statyczny slajd szybciej
zrobisz w `typst` albo `matplotlib`.

| Potrzeba | Program |
|---|---|
| montaż nagrań, cięcie, dźwięk | `ffmpeg`, `melt`, `python-wideo` |
| własny skrypt Pythona z biblioteką manim, PyAV, moderngl | `python-animacja` (to samo środowisko) |
| plansza lub napisy z HTML, CSS i GSAP | `hyperframes` |
| wideo z komponentów React | `remotion` |
| animacja wektorowa do strony lub aplikacji (Lottie) | `python-lottie`, `glaxnimate` |
| fotorealistyczne 3D | `blender` |

## 2. Instalacja na serwerze

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/manim` (nakładka Pythona) |
| druga nazwa | `manimce` — to samo polecenie, ta sama nakładka |
| środowisko | `/danaco-nexus/danaco-programs/video/manim/srodowisko` (Python 3.13, manim 0.21.0, numpy 2.5) |
| LaTeX | systemowy TeX Live 2025 (`latex`, `dvisvgm`) + pakiety z CTAN w `/danaco-nexus/danaco-programs/video/manim/texmf` |
| zmienna | nakładka ustawia `TEXMFHOME` na katalog `texmf` programu — dzięki temu działa domyślny szablon `\documentclass[preview]{standalone}` |

Systemowy TeX Live nie ma klas `standalone` i `preview`, więc do 10.10.2026 `MathTex` i `Tex`
kończyły się błędem `standalone.cls not found`. Od 10.10.2026 brakujące pakiety (standalone,
preview, xkeyval, currfile, adjustbox, collectbox, gincltex, filemod, varwidth) leżą w `texmf`
programu, a nakładki `manim`, `manimce` i `python-animacja` ustawiają `TEXMFHOME`. Wywołanie
skryptu środowiska wprost (`…/srodowisko/bin/manim`) omija nakładkę i wzory znowu nie działają.

## 3. Szkielet sceny i wywołanie

```python
from manim import *
class MojaScena(Scene):
    def construct(self):
        napis = Text("Danaco", font_size=72)
        self.play(Write(napis))
        self.wait(0.5)
```

```bash
manim render -ql --media_dir media scena.py MojaScena
```

Zawsze podawaj nazwę sceny (albo `-a` dla wszystkich): bez niej Manim pyta interaktywnie o wybór
i w zadaniu wsadowym czeka w nieskończoność. Wyniki trafiają do `--media_dir` (domyślnie `./media`
w bieżącym katalogu): `videos/<plik>/<jakość>/<Scena>.mp4`, `images/<plik>/<Scena>_ManimCE_v0.21.0.png`.

## 4. Najważniejsze opcje `manim render`

| Opcja | Działanie |
|---|---|
| `-ql`, `-qm`, `-qh`, `-qp`, `-qk` | jakość: 480p15, 720p30, 1080p60, 1440p60, 2160p60 |
| `-s`, `--save_last_frame` | tylko ostatnia klatka do PNG — najszybszy podgląd układu |
| `-t`, `--transparent` | przezroczyste tło: MOV `qtrle` z `argb` albo PNG RGBA |
| `--format png\|gif\|mp4\|webm\|mov` | format wyjścia |
| `-r SZER,WYS`, `--fps N` | własna rozdzielczość (przecinek, bez spacji) i liczba klatek |
| `-n START[,END]` | tylko animacje o numerach START–END |
| `-a`, `--write_all` | wszystkie sceny z pliku |
| `--media_dir KAT` | katalog wyników, plików Tex i fragmentów |
| `-o`, `--output_file NAZWA` | nazwa pliku wyniku |
| `--disable_caching` | bez pamięci fragmentów (przy losowości) |
| `--tex_template PLIK` | własny szablon LaTeX dla całego renderu |
| `--silent` | bez sprawdzania nowszej wersji w PyPI (oszczędza ok. 1–8 s i zapytanie sieciowe) |
| `--progress_bar none`, `-v WARNING` | cichy log w zadaniach wsadowych |
| `-p` | podgląd w odtwarzaczu — nie używaj na serwerze bez ekranu |

## 5. Przepisy (sprawdzone 10.10.2026)

Pliki scen leżą w `assets/sceny.py` (`Kwadrat`, `Wykres`, `Wzor`, `WzorPL`). Czasy zmierzone przy
obciążeniu serwera ok. 250 (load average), `nice -n 10`.

**Przepis 1. Wersja i stan instalacji**

```bash przepis
manim --version
echo n | manim checkhealth 2>&1 | grep -c PASSED
# oczekiwane: Manim Community v0.21.0
# oczekiwane: 4
```

`checkhealth` po testach pyta, czy wyrenderować scenę próbną — bez `echo n |` czeka na klawiaturę.

**Przepis 2. Tekst, kształt i przekształcenie do MP4 480p**

```bash przepis
nice -n 10 manim render -ql --silent --media_dir media --progress_bar none -v WARNING "$SKILL_DIR/assets/sceny.py" Kwadrat
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -of compact media/videos/sceny/480p15/Kwadrat.mp4
# oczekiwane: codec_name=h264|width=854|height=480|r_frame_rate=15/1|nb_frames=24
```

Render 1,6 s animacji trwa 1,5–7 s (zależnie od obciążenia). `Text` rysuje polskie znaki przez
Pango bez LaTeX-a.

**Przepis 3. Wzór MathTex i tekst Tex — ostatnia klatka do PNG**

```bash przepis
nice -n 10 manim render -ql -s --silent --media_dir media -v WARNING "$SKILL_DIR/assets/sceny.py" Wzor
ls media/images/sceny/
# oczekiwane: Wzor_ManimCE_v0.21.0.png
```

Domyślny szablon (`standalone` + `babel` english + `amsmath`, `amssymb`). Pierwszy render wzoru
ok. 2 s (latex + dvisvgm), kolejne biorą SVG z `media/Tex`.

**Przepis 4. Polskie znaki w `Tex` — szablon T1 i Latin Modern**

```bash przepis
nice -n 10 manim render -ql -s --silent --media_dir media -v WARNING "$SKILL_DIR/assets/sceny.py" WzorPL
magick identify -format "%w %h\n" media/images/sceny/WzorPL_ManimCE_v0.21.0.png
# oczekiwane: 854 480
```

Domyślny szablon ma kodowanie OT1, więc `Tex("parabolą")` kończy się
`LaTeX Error: Command \k unavailable in encoding OT1`. Szablon z `\usepackage[T1]{fontenc}` i
`\usepackage{lmodern}` (w `assets/sceny.py` jako `POLSKI`) renderuje ą, ę, ł, ż, ź, ć, ń, ó, ś
poprawnie (sprawdzone wzrokowo). Szczegóły: `references/latex-formulas.md`.

**Przepis 5. Przezroczyste tło do montażu**

```bash przepis
nice -n 10 manim render -ql -t --silent --media_dir media --progress_bar none -v WARNING "$SKILL_DIR/assets/sceny.py" Kwadrat
ffprobe -v error -show_entries stream=codec_name,pix_fmt -of compact media/videos/sceny/480p15/Kwadrat.mov
# oczekiwane: codec_name=qtrle|pix_fmt=argb
```

`-t` zmienia kontener na MOV z prawdziwą alfą (nie czarne tło). Nakładkę na film zrobisz w
`ffmpeg` (`overlay`); do przeglądarki przekoduj na WebM VP9 z alfą.

**Przepis 6. GIF i wykres funkcji**

```bash przepis
nice -n 10 manim render -ql --format gif --silent --media_dir media --progress_bar none -v WARNING "$SKILL_DIR/assets/sceny.py" Wykres
ls media/videos/sceny/480p15/
# oczekiwane: Wykres_ManimCE_v0.21.0.gif
```

GIF ma paletę 256 kolorów; przy gradientach lepszy MP4 albo WebM.

**Przepis 7. Pakiety LaTeX-a widoczne dla Manima**

```bash przepis
TEXMFHOME=/danaco-nexus/danaco-programs/video/manim/texmf kpsewhich standalone.cls preview.sty
# oczekiwane: /danaco-nexus/danaco-programs/video/manim/texmf/tex/latex/standalone/standalone.cls
# oczekiwane: /danaco-nexus/danaco-programs/video/manim/texmf/tex/latex/preview/preview.sty
```

Gdy wzór wymaga innego pakietu, sprawdź go tak samo (`kpsewhich nazwa.sty`); pusty wynik oznacza
brak w systemie i w `texmf` programu.

## 6. Zasady pracy

- Iteruj w `-ql -s` (sekundy), finał renderuj raz w `-qh` (1080p60 tej samej sceny: 13 s przy
  obciążeniu, ok. 3 s na wolnym serwerze).
- Uruchamiaj w katalogu roboczym zadania albo z `--media_dir` w `$TMPDIR`; `media/` zawiera też
  pliki `Tex/`, `texts/` i `partial_movie_files/`. Do projektu kopiuj tylko gotowy plik.
- Pamięć fragmentów: drugi render niezmienionej sceny wypisuje `Using cached`. Nowe animacje dopisuj
  na końcu `construct()`. Przy losowości użyj `--seed N` albo `--disable_caching`.
- Wynik sprawdzaj `ffprobe` (wymiary, kl/s, kodek, dla `-t` `argb`), nie samym kodem wyjścia:
  scena z obiektami poza kadrem renderuje się bez błędu jako czarny film.
- Ciężkie rendery (4K, setki wariantów) uruchamiaj z `nice -n 10`.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `LaTeX Error: File 'standalone.cls' not found` | wywołano skrypt środowiska wprost, bez nakładki | wołaj `manim` z `bin/` albo ustaw `TEXMFHOME` (przepis 7) |
| `Command \k unavailable in encoding OT1` | polskie litery w `Tex` przy domyślnym szablonie | szablon T1 + lmodern (przepis 4) |
| `ValueError: latex error converting to dvi` | błąd w kodzie LaTeX | log w `media/Tex/<hash>.log`, wiersze od `!` |
| Manim pyta o scenę | brak nazwy klasy | podaj nazwę albo `-a` |
| `checkhealth` wisi | pytanie o scenę próbną | `echo n \| manim checkhealth` |
| `You are using manim version v0.21.0, but version v0.22.0 is available` | sprawdzanie PyPI | `--silent`; nie aktualizuj środowiska samodzielnie |
| plik `.mov` zamiast `.mp4` | użyto `-t` | zamierzone; bez alfy pomiń `-t` |
| zmiana nie widać w wyniku | pamięć fragmentów | `--disable_caching` albo `--flush_cache` |

## 8. Łączenie z innymi programami

- `ffmpeg`/`ffprobe`: kontrola wyniku, nakładanie MOV z alfą, dźwięk, napisy, kodowanie do sieci
  (`-c:v libx264 -pix_fmt yuv420p -movflags +faststart`).
- `python-animacja`: ta sama scena renderowana w pętli z `tempconfig` (warianty z danych).
- `piper`, `python-lektor-*`: lektor dodany przez `self.add_sound("glos.wav")` albo w `ffmpeg`.
- `typst`: tabele i wzory, których LaTeX systemu nie złoży, jako SVG do `SVGMobject`.
- `gifski`: lepszy GIF z sekwencji PNG (`manim render --format png`).

## 9. Pliki paczki

- `assets/sceny.py` — sceny wzorcowe używane w przepisach (tekst z kształtem, wykres, wzór, polski `Tex`); skopiuj i zmień, zamiast pisać scenę od zera.
- `references/latex-formulas.md` — czytaj przy wzorach `MathTex`/`Tex`: szablony, polskie znaki, pakiety z `texmf`, diagnoza błędów LaTeX-a, kolorowanie części wzoru.
- `references/scenes-and-animations.md` — czytaj przy budowie sceny: pozycjonowanie, wykresy z `Axes`, `ValueTracker` i aktualizatory, `Transform`, sceny 3D, plik `manim.cfg`, wydajność.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `manim` · danaco-id-1143 · plik `SKILL.md`
