# skill: python-animacja
# danaco-id: danaco-id-1154
# program: python-animacja
# plik: scripts/scena-tytul.py
# Scena Manim z polskim tekstem i wzorem MathTex. Domyślny szablon LaTeX Manima wymaga klasy standalone, której nie ma
# w zainstalowanym TeX Live (błąd "File 'standalone.cls' not found"), więc skrypt używa szablonu z klasą article.
# Użycie: python-animacja scena-tytul.py KATALOG_MEDIA [TEKST] [WZOR_LATEX]
# Wynik: KATALOG_MEDIA/videos/480p15/tytul.mp4 (ścieżka wypisana na końcu).
import sys

from manim import MathTex, Scene, TexTemplate, Text, Write, FadeIn, DOWN, UP, tempconfig

SZABLON = TexTemplate(
    documentclass=r"\documentclass{article}",
    preamble=r"\usepackage{amsmath}\usepackage{amssymb}\pagestyle{empty}",
)


class Tytul(Scene):
    def __init__(self, tekst, wzor, **opcje):
        self.tekst = tekst
        self.wzor = wzor
        super().__init__(**opcje)

    def construct(self):
        napis = Text(self.tekst, font_size=48)
        wzor = MathTex(self.wzor, tex_template=SZABLON).next_to(napis, DOWN)
        self.play(Write(napis))
        self.play(FadeIn(wzor, shift=UP))
        self.wait(0.5)


def main():
    media = sys.argv[1]
    tekst = sys.argv[2] if len(sys.argv) > 2 else "Zażółć gęślą jaźń"
    wzor = sys.argv[3] if len(sys.argv) > 3 else r"\int_0^1 x^2\,dx = \tfrac{1}{3}"
    opcje = {"quality": "low_quality", "media_dir": media, "output_file": "tytul",
             "disable_caching": True, "verbosity": "WARNING", "progress_bar": "none"}
    with tempconfig(opcje):
        scena = Tytul(tekst, wzor)
        scena.render()
        print(scena.renderer.file_writer.movie_file_path)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-animacja` · danaco-id-1154 · plik `scripts/scena-tytul.py`
