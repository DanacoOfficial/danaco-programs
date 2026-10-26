# skill: vsk · danaco-id: danaco-id-0624 · program: vsk · plik: assets/sketch_szablon.py
import vsketch


class KlasaSketch(vsketch.SketchClass):
    liczba = vsketch.Param(24, 1, 200)
    promien = vsketch.Param(3.0)

    def draw(self, vsk: vsketch.Vsketch) -> None:
        vsk.size("a5", landscape=False)
        vsk.scale("cm")
        for _ in range(self.liczba):
            vsk.pushMatrix()
            vsk.translate(vsk.random(-2, 2), vsk.random(-2, 2))
            vsk.circle(0, 0, self.promien, mode="radius")
            vsk.popMatrix()
            vsk.rotate(6.28318 / self.liczba)

    def finalize(self, vsk: vsketch.Vsketch) -> None:
        vsk.vpype("linemerge linesimplify reloop linesort")


if __name__ == "__main__":
    KlasaSketch.display()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
