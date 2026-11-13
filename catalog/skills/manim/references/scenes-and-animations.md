---
skill: manim
danaco-id: danaco-id-1143
program: manim
plik: references/scenes-and-animations.md
temat: "Budowa sceny: pozycjonowanie, wykresy z Axes, ValueTracker i aktualizatory, Transform, sceny 3D, manim.cfg, wydajność"
---

# manim — sceny i animacje

Kiedy czytać ten plik: przy budowie własnej sceny — rozmieszczenie obiektów, animowany wykres
sterowany parametrem, przejście jednego obiektu w drugi, scena 3D z ruchem kamery, wspólne
ustawienia projektu w `manim.cfg` albo gdy render trwa za długo.

## Pozycjonowanie

| Metoda | Działanie |
|---|---|
| `.to_edge(UP)`, `.to_corner(UL)` | przy krawędzi albo rogu kadru (margines domyślny 0,5) |
| `.next_to(obiekt, RIGHT, buff=0.3)` | obok innego obiektu |
| `.move_to(ORIGIN)`, `.shift(2 * LEFT)` | w punkt, przesunięcie |
| `.align_to(obiekt, LEFT)` | wyrównanie krawędzi |
| `VGroup(a, b, c).arrange(DOWN, buff=0.4)` | układ w kolumnę albo wiersz |
| `.scale(0.8)`, `.set_width(6)` | rozmiar |

Kadr ma szerokość ok. 14,2 i wysokość 8 jednostek; obiekt poza kadrem renderuje się bez błędu,
ale nie widać go — sprawdzaj układ szybkim `-s` (ostatnia klatka).

## Wykres sterowany parametrem (ValueTracker i aktualizatory)

```python
from manim import *

class Tracker(Scene):
    def construct(self):
        osie = Axes(x_range=[0, 4, 1], y_range=[0, 16, 4], x_length=6, y_length=4).to_edge(LEFT)
        k = ValueTracker(1)
        krzywa = always_redraw(lambda: osie.plot(lambda x: k.get_value() * x ** 2 / 4, color=YELLOW))
        etykieta = always_redraw(lambda: DecimalNumber(k.get_value(), num_decimal_places=2).next_to(osie, RIGHT))
        self.add(osie, krzywa, etykieta)
        self.play(k.animate.set_value(4), run_time=1)
```

`always_redraw` przebudowuje obiekt w każdej klatce na podstawie bieżącej wartości trackera;
`k.animate.set_value(…)` animuje sam parametr. Sprawdzone: render 480p15 w ok. 7 s przy obciążeniu.
Aktualizator na istniejącym obiekcie: `obiekt.add_updater(lambda m: m.next_to(punkt, UP))`.

## Przejścia między obiektami

| Animacja | Kiedy |
|---|---|
| `Transform(a, b)` | `a` przyjmuje kształt `b`; w scenie zostaje `a` |
| `ReplacementTransform(a, b)` | `a` zastąpione przez `b` (potem animuj `b`) |
| `TransformMatchingTex(w1, w2)` | wzory dzielące części — wspólne fragmenty przesuwają się na miejsce |
| `FadeIn`, `FadeOut`, `Write`, `Create`, `GrowFromCenter` | pojawianie i znikanie |
| `Indicate`, `Circumscribe` | wskazanie fragmentu |
| `LaggedStart(*animacje, lag_ratio=0.2)` | kaskada animacji |

`self.play(a, b)` gra animacje równolegle; `run_time=` ustawia czas, `rate_func=smooth` przebieg.

## Sceny 3D

```python
class Bryla(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=70 * DEGREES, theta=30 * DEGREES)
        self.add(ThreeDAxes(), Cube(side_length=2, fill_opacity=0.6))
        self.begin_ambient_camera_rotation(rate=0.5)
        self.wait(1)
```

Sprawdzone: 15 klatek 480p15 w 2,5 s. Render Cairo jest programowy — duże powierzchnie
(`Surface` z gęstą siatką) w 1080p60 liczą się minutami; obniż `resolution` powierzchni.

## Plik manim.cfg

Plik `manim.cfg` w katalogu bieżącym ustawia domyślne opcje dla wszystkich renderów projektu:

```ini
[CLI]
media_dir = wyniki
quality = low_quality
progress_bar = none
verbosity = WARNING
```

Opcje z wiersza poleceń mają pierwszeństwo przed plikiem. W Pythonie te same klucze ustawia
`with tempconfig({"quality": "high_quality", "media_dir": "wyniki"}): Scena().render()`
(wzorzec dla serii wariantów — `python-animacja`).

## Wydajność

| Jakość | Rozdzielczość | Względny czas |
|---|---|---|
| `-ql` | 854×480, 15 kl./s | 1× (iteracje) |
| `-qm` | 1280×720, 30 kl./s | ok. 3–4× |
| `-qh` | 1920×1080, 60 kl./s | ok. 8–10× (1,6 s animacji: 13 s przy obciążeniu, ok. 3 s na wolnym serwerze) |
| `-qk` | 3840×2160, 60 kl./s | kilkadziesiąt razy |

- Iteruj na `-ql -s`, finał renderuj raz.
- Pamięć fragmentów (`partial_movie_files`) pomija niezmienione animacje; zmieniaj sceny od końca.
- Długie serie uruchamiaj z `nice -n 10`; render jest jednowątkowy w Pythonie, więc kilka scen
  można renderować równolegle (najwyżej 4 procesy na współdzielonym serwerze).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `manim` · danaco-id-1143 · plik `references/scenes-and-animations.md`
