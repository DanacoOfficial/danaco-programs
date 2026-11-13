---
skill: python-animacja
danaco-id: danaco-id-1154
program: python-animacja
plik: references/manim-from-script.md
temat: "Manim 0.21 jako biblioteka we własnym skrypcie: tempconfig, katalog mediów, jakości, wzory MathTex i Tex, warianty, GIF, kadr przezroczysty, ponowny render przy zapisie"
---

# Manim ze skryptu

## Kiedy czytać ten plik

Czytaj, gdy scena Manim ma powstać z kodu w wielu wariantach (liczby, nazwy, języki), gdy `MathTex` kończy się błędem
LaTeX-a, gdy trzeba GIF-a albo kadru z przezroczystym tłem, albo gdy `media/` ląduje w projekcie. Pojedynczą scenę z
wiersza poleceń renderuje program `manim`. Sprawdzone 10.10.2026 (Manim 0.21.0, Python 3.13).

## 1. Katalog mediów i konfiguracja

Manim domyślnie zapisuje do `./media` w katalogu bieżącym: `videos/480p15/nazwa.mp4` (z podkatalogiem
`partial_movie_files/`), `images/`, `Tex/`, `texts/`. W skryptach zawsze ustawiaj `media_dir` w `$TMPDIR` (lub
katalogu projektu wskazanym przez zlecenie) i do projektu kopiuj tylko gotowy plik. Konfigurację podawaj w kodzie
przez `with tempconfig({...}):` — blok przywraca stan po wyjściu, więc warianty się nie mieszają; plik `~/.config/manim`
nie istnieje, a pisanie do `~` jest zamknięte.

Opcje, które stosujemy: `quality`, `media_dir`, `output_file`, `disable_caching` (`True`), `verbosity` (`ERROR` albo
`WARNING`), `progress_bar` (`none`), `format` (`gif`), `save_last_frame`, `transparent`.

## 2. Jakości i czas

`quality`: `low_quality` (480p15), `medium_quality` (720p30), `high_quality` (1080p60), `production_quality` (1440p60),
`fourk_quality` (2160p60). Scena z jednym napisem: 480p15 oraz 1080p60 razem ok. 3,9 s. Szkicuj w `low_quality`, finał renderuj raz;
renderer Cairo skaluje się z liczbą pikseli i klatek. `always_redraw` z `Text` buduje tekst przez Pango w każdej klatce,
więc przy długich scenach użyj `DecimalNumber`.

## 3. Wzory MathTex i polski tekst

`Text("Zażółć gęślą jaźń")` renderuje polskie znaki poprawnie (Pango). `MathTex` z domyślnym szablonem kończy się
`ValueError: latex error converting to dvi` tylko wtedy, gdy skrypt uruchomiono bez nakładki `python-animacja`: szablon zaczyna
się od `\documentclass[preview]{standalone}`, a klasy `standalone` i `preview.sty` nie ma w systemowym TeX Live. Nakładka
ustawia `TEXMFHOME` na `wideo/manim/texmf`, gdzie te pakiety leżą, więc `MathTex` i `Tex` działają z domyślnym szablonem.
Własny szablon z klasą `article`, jak w `scripts/scena-tytul.py`, jest potrzebny tylko poza nakładką:

```python
szablon = TexTemplate(documentclass=r"\documentclass{article}",
                      preamble=r"\usepackage{amsmath}\usepackage{amssymb}\pagestyle{empty}")
wzor = MathTex(r"\int_0^1 x^2\,dx", tex_template=szablon)
```

Szablon można ustawić globalnie: `config.tex_template = szablon` przed utworzeniem obiektów. Inne pakiety sprawdzaj
`kpsewhich nazwa.sty`. Wzór bez LaTeX-a: `typst` albo `tectonic` do SVG, potem `SVGMobject`.

## 4. Warianty, GIF i przezroczysty kadr

`scripts/warianty-sceny.py KATALOG 12500 98000` renderuje scenę-licznik dla każdej kwoty, GIF (`format: gif`) i kadr
końcowy PNG z `save_last_frame` i `transparent` (RGBA, tło przezroczyste). Klasa sceny przyjmuje dane przez konstruktor,
a `tempconfig` ustawia `output_file` dla każdego wariantu. Jeden proces zamiast wielu wywołań CLI oszczędza start i importy.

## 5. Ponowny render przy zapisie pliku

```bash
watchmedo shell-command -p '*.py' -c 'python-animacja scena.py "$TMPDIR/anim"' -W .
```

`-W` ignoruje zapisy w trakcie renderu, `-R` obserwuje podkatalogi. To praca interaktywna, nie wsad.

## 6. Koncepcja animacji

Animacja wyjaśniająca ma jeden bohater ruchu i jedną myśl na scenę. Opisz scenę zdaniem („liczba rośnie, a wzór
pojawia się dopiero, gdy wartość się ustali”), policz czasy (`run_time`, `wait`) i dopiero potem pisz kod. Banały:
wszystko wjeżdża jednocześnie, `FadeIn` na każdym elemencie, brak pauzy po kulminacji, tekst drobniejszy niż 36 punktów
w kadrze 480p. Sprawdź klatkę końcową i jedną pośrednią (`ffmpeg -ss … -frames:v 1`) przed pełnym renderem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-animacja` · danaco-id-1154 · plik `references/manim-from-script.md`
