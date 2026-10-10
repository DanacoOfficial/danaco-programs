import vsketch


class Test1Sketch(vsketch.SketchClass):
    n = vsketch.Param(24, 1, 200)
    radius = vsketch.Param(3.0)

    def draw(self, vsk: vsketch.Vsketch) -> None:
        vsk.size("a5", landscape=False)
        vsk.scale("cm")

        for i in range(self.n):
            a = i / self.n * 6.28318
            vsk.circle(self.radius * 1.5 * (i % 5 + 1) / 5 * 0 + 6, 8, self.radius, mode="radius")
            vsk.rotate(a)
            vsk.line(0, 0, self.radius * 2, 0)
            vsk.rotate(-a)

    def finalize(self, vsk: vsketch.Vsketch) -> None:
        vsk.vpype("linemerge linesimplify reloop linesort")


if __name__ == "__main__":
    Test1Sketch.display()
