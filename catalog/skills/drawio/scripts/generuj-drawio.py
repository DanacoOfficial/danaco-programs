#!/usr/bin/env python3
# skill: drawio
# danaco-id: danaco-id-0547
# program: drawio
# plik: scripts/generuj-drawio.py
"""Generuje plik .drawio z prostego opisu JSON (węzły + krawędzie, bez współrzędnych).
Układ policzy draw.io: drawio -x --layout verticalFlow ...  (sprawdzone 02.10.2026, draw.io 31.4.5)

Użycie: python3 generuj_drawio.py opis.json > diagram.drawio [--html]
opis.json: {"wezly": [["id", "Tekst", "proces|decyzja|start"], ...],
            "krawedzie": [["z", "do", "etykieta"], ...]}
Domyślnie etykiety jako czysty tekst SVG (html=0): SVG bez <foreignObject>, przenośny do rsvg/Inkscape/PDF.
--html: etykiety HTML z zawijaniem (ładniejsze w przeglądarce, SVG z foreignObject).
Łamanie wiersza w trybie domyślnym: "\\n" w tekście (zamieniane na &#xa;)."""
import html, json, sys

opis = json.load(open(sys.argv[1]))
HTML = "--html" in sys.argv
baza = "html=1;whiteSpace=wrap;" if HTML else "html=0;"
KSZTALT = {  # styl, szerokość, wysokość
    "start":   ("ellipse;fillColor=#E8F0FE;strokeColor=#1A56DB;", 150, 60),
    "decyzja": ("rhombus;fillColor=#FFF4E5;strokeColor=#B45309;", 150, 90),
    "proces":  ("rounded=1;fillColor=#FFFFFF;strokeColor=#374151;", 190, 60),
}
FONT = "fontFamily=Helvetica;fontSize=14;fontColor=#111827;"
c = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
for id_, tekst, rodzaj in opis["wezly"]:
    styl, w, h = KSZTALT[rodzaj]
    t = html.escape(tekst).replace("\\n", "&#xa;").replace("\n", "&#xa;")
    c.append(f'<mxCell id="{id_}" value="{t}" style="{styl}{baza}{FONT}" vertex="1" parent="1">'
             f'<mxGeometry width="{w}" height="{h}" as="geometry"/></mxCell>')
for i, (a, b, etyk) in enumerate(opis["krawedzie"]):
    c.append(f'<mxCell id="k{i}" value="{html.escape(etyk)}" style="edgeStyle=orthogonalEdgeStyle;rounded=1;'
             f'{baza}fontSize=12;endArrow=block;endFill=1;strokeColor=#374151;labelBackgroundColor=#FFFFFF;" '
             f'edge="1" parent="1" source="{a}" target="{b}"><mxGeometry relative="1" as="geometry"/></mxCell>')
print('<mxfile><diagram id="s1" name="Strona 1"><mxGraphModel><root>' + "".join(c) +
      '</root></mxGraphModel></diagram></mxfile>')

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `drawio` · danaco-id-0547 · plik `scripts/generuj-drawio.py`
