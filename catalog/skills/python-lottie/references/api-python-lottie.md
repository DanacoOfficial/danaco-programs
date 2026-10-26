---
skill: python-lottie
danaco-id: danaco-id-1163
program: python-lottie
plik: references/api-python-lottie.md
temat: "API biblioteki lottie 0.7.2: szkielet animacji, klatki kluczowe, easing, pułapki anchor i Trim, eksport klatek"
---

# python-lottie – API do budowania i modyfikacji animacji kodem

## Kiedy czytać ten plik

Czytaj go, gdy budujesz albo modyfikujesz animację kodem: klatki kluczowe, wyhamowanie, grupy z SVG,
Trim Path, anchor, render klatek do PNG — i gdy element animacji ląduje w złym miejscu.

Interpreter: `python-lottie` (Python ze środowiskiem `/danaco-nexus/danaco-programs/video/python-lottie/srodowisko`,
biblioteka `lottie` 0.7.2). Skrypty pakietu mają shebang `#!/usr/bin/env python-lottie`.

## Szkielet

```python
from lottie import objects
from lottie.objects import easing
from lottie.nvector import NVector
from lottie.exporters.core import export_lottie
from lottie.importers.core import import_lottie            # JSON/TGS → Animation
from lottie.parsers.svg.importer import parse_svg_file     # SVG → Animation (grupy = id z SVG)

an = objects.Animation(96, 60)          # out_point (klatki), fps
w = objects.ShapeLayer(); an.add_layer(w)
g = w.add_shape(objects.Group())
g.add_shape(objects.Rect(NVector(100, 50), NVector(80, 80)))
g.add_shape(objects.Fill(NVector(0.18, 0.49, 0.31)))      # barwy 0–1, nie 0–255
g.transform.rotation.add_keyframe(0, 0, easing.EaseOut(0.6))
g.transform.rotation.add_keyframe(60, 90)
export_lottie(an, "wyj.json")
```

## Klatki kluczowe i wyhamowanie

`wlasciwosc.add_keyframe(klatka, wartość, interpolacja)` – interpolacja dotyczy odcinka OD tej
klatki do następnej. Dostępne: `easing.Linear()`, `EaseIn(s)`, `EaseOut(s)`, `Sigmoid(s)`
(ease-in-out), `Jump()`/`Hold()` (skok), `Bezier`/`KeyframeBezierHandle` (własna krzywa).
Siła 0,6 – wyraźne, ale nie przesadne wyhamowanie. Przestrzelenie: trzy klucze (60 → 104 → 100).

## Pułapki sprawdzone przy budowie `animuj-logo.py`

1. **`bounding_box()` grupy jest w układzie RODZICA, a `anchor_point` w lokalnym.** Import SVG
   z przesunięciem (np. po `--export-area-drawing`) daje grupom `position = (-37.98, -30)`.
   Ustawienie `anchor = position = środek` zgubiło przesunięcie – logo zjechało o 30 px i deskryptor
   wypadł poza płótno. Poprawnie: `anchor = środek − (position − anchor_stary)`, `position = środek`.
2. **Trim Path działa tylko na ścieżki w tej samej grupie.** Trim + Stroke dodane do grupy nadrzędnej
   przycinały wyłącznie ostatnią podgrupę – reszta rysowała się w całości od klatki 0 (tak samo
   w python-lottie i w lottie-web). Rozwiązanie: Trim + Stroke w każdej grupie, która bezpośrednio
   zawiera ścieżki.
3. **Okrągłe zakończenie linii przy długości 0 rysuje kropkę** – przy Trim 0% widać „kropki” na
   początku każdej ścieżki. `stroke.line_cap = objects.LineCap.Butt`.
4. **Gradient to `GradientFill`, nie `Fill`** – wyszukując wypełnienia do animacji krycia, szukaj
   `g.find_all((objects.Fill, objects.GradientFill, objects.Stroke))`.
5. **Kolejność kształtów**: Lottie trzyma je odwrotnie do kolejności malowania SVG; pierwsza grupa
   w `layer.shapes` to ostatnia w pliku SVG.
6. **`op` jest wyłączne** – klatki animacji to `range(ip, op)`.
7. Kody typów w JSON (gdy piszesz ręcznie): `gr` grupa, `sh` ścieżka, `rc` prostokąt, `el` elipsa,
   `fl` wypełnienie, `gf` gradient, `st` obrys, `tm` trim, `tr` transformacja – pełne słowa
   (`fill`) psują plik.

## Przydatne funkcje

- `g.find_all(Typ)` – rekurencyjnie wszystkie obiekty danego typu.
- `Animation.to_dict()` – słownik JSON (np. do własnego zapisu/gzip, jak w `naklejka-tgs.py`).
- `objects.NullLayer()` + `layer.parent_index` – rodzic do wspólnej skali/przesunięcia.
- `lottie.exporters.cairo.export_png(an, fp, klatka, dpi)` – render klatki (96 dpi = 1×) –
  podstawa `lottie-do-wideo.py` (96 klatek 1344 px + trzy kodowania ffmpeg: 5,2 s łącznie).
- Inspekcja bez biblioteki: zwykły `json` (`d['fr']`, `d['ip']`, `d['op']`, `d['layers']`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lottie` · danaco-id-1163 · plik `references/api-python-lottie.md`
