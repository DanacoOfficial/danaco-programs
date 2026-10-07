# Użycie: python-biuro styl_ref.py reference.docx wynik.docx ["Krój"]
# Ustawia kroje i kolory stylów w szablonie referencyjnym pandoc (reference.docx).
import sys
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.style import WD_STYLE_TYPE
d = Document(sys.argv[1])
st = d.styles
KROJ = sys.argv[3] if len(sys.argv) > 3 else "DejaVu Sans"
for s in st:                      # krój we wszystkich stylach akapitu i znaku (tytuł, autor, tabela…)
    if s.type in (WD_STYLE_TYPE.PARAGRAPH, WD_STYLE_TYPE.CHARACTER) and s.name != "Source Code":
        s.font.name = KROJ
# Atrybuty *Theme (np. asciiTheme=minorHAnsi → Aptos) mają pierwszeństwo przed nazwą kroju – usuń je.
from docx.oxml.ns import qn
for rf in st.element.iter(qn("w:rFonts")):
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rf.attrib.pop(qn(a), None)
    rf.set(qn("w:ascii"), KROJ); rf.set(qn("w:hAnsi"), KROJ)
st["Normal"].font.size = Pt(10.5)
for nazwa, rozmiar in (("Heading 1", 16), ("Heading 2", 13)):
    st[nazwa].font.size = Pt(rozmiar)
    st[nazwa].font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
if "Ramka" not in [s.name for s in st]:
    r = st.add_style("Ramka", WD_STYLE_TYPE.PARAGRAPH); r.base_style = st["Body Text"]
    r.font.italic = True; r.paragraph_format.left_indent = Cm(1)
for s in d.sections:
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.5)
d.save(sys.argv[2])
