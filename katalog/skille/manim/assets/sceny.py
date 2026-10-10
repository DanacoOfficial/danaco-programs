# skill: manim
# danaco-id: danaco-id-1143
# program: manim
# plik: assets/sceny.py
# Sceny wzorcowe do przepisów: tekst i kształt, wykres funkcji, wzór MathTex, tekst Tex z polskimi znakami.
from manim import *

POLSKI = TexTemplate()
POLSKI.add_to_preamble(r"\usepackage[T1]{fontenc}\usepackage{lmodern}")


class Kwadrat(Scene):
    def construct(self):
        tytul = Text("Zażółć gęślą jaźń", font_size=40).to_edge(UP)
        kwadrat = Square(side_length=2, color=BLUE, fill_opacity=0.5)
        self.play(Write(tytul), run_time=0.5)
        self.play(Create(kwadrat), run_time=0.5)
        self.play(Transform(kwadrat, Circle(radius=1, color=ORANGE)), run_time=0.5)


class Wykres(Scene):
    def construct(self):
        osie = Axes(x_range=[-3, 3, 1], y_range=[-1.5, 1.5, 0.5], x_length=8, y_length=4)
        krzywa = osie.plot(lambda x: np.sin(x), color=YELLOW)
        self.play(Create(osie), run_time=0.5)
        self.play(Create(krzywa), run_time=0.8)


class Wzor(Scene):
    def construct(self):
        wzor = MathTex(r"\int_0^1 x^2\,dx = \tfrac13")
        opis = Tex(r"Area under the parabola").next_to(wzor, UP)
        self.play(Write(wzor), run_time=0.6)
        self.play(FadeIn(opis), run_time=0.4)


class WzorPL(Scene):
    def construct(self):
        wzor = MathTex(r"\int_0^1 x^2\,dx = \tfrac13", tex_template=POLSKI)
        opis = Tex(r"Pole pod parabolą: zażółć gęślą jaźń", tex_template=POLSKI).next_to(wzor, UP)
        self.add(wzor, opis)

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `manim` · danaco-id-1143 · plik `assets/sceny.py`
