# skill: python-animacja
# danaco-id: danaco-id-1154
# program: python-animacja
# plik: scripts/warianty-sceny.py
# Warianty tej samej sceny Manim w jednym procesie: licznik rosnący do kwoty, wynik MP4 dla każdej kwoty, jeden GIF
# i kadr końcowy z przezroczystym tłem. tempconfig przywraca konfigurację po każdym bloku, więc warianty się nie mieszają.
# Użycie: python-animacja warianty-sceny.py KATALOG_MEDIA KWOTA [KWOTA ...]
import sys

from manim import Scene, Text, ValueTracker, always_redraw, tempconfig


class Licznik(Scene):
    def __init__(self, kwota, **opcje):
        self.kwota = kwota
        super().__init__(**opcje)

    def construct(self):
        wartosc = ValueTracker(0)
        napis = always_redraw(lambda: Text(f"{wartosc.get_value():,.0f} zł".replace(",", " "), font_size=72))
        self.add(napis)
        self.play(wartosc.animate.set_value(self.kwota), run_time=1.5)
        self.wait(0.3)


def main():
    media = sys.argv[1]
    kwoty = [int(k) for k in sys.argv[2:]]
    wspolne = {"quality": "low_quality", "media_dir": media, "disable_caching": True,
               "verbosity": "ERROR", "progress_bar": "none"}
    for kwota in kwoty:
        with tempconfig({**wspolne, "output_file": f"licznik_{kwota}"}):
            Licznik(kwota).render()
    with tempconfig({**wspolne, "output_file": "licznik_gif", "format": "gif"}):
        Licznik(kwoty[0]).render()
    with tempconfig({**wspolne, "output_file": "kadr", "save_last_frame": True, "transparent": True}):
        Licznik(kwoty[-1]).render()
    print(f"gotowe: {len(kwoty)} wariantów MP4, GIF i kadr PNG w {media}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-animacja` · danaco-id-1154 · plik `scripts/warianty-sceny.py`
