# skill: marko
# danaco-id: danaco-id-0418
# program: marko
# plik: scripts/strona-z-md.py
"""Markdown → pełna strona HTML5 (marko z gfm): <meta charset>, tytuł z pierwszego nagłówka, opcjonalny spis
treści, styl i ucieczka surowego HTML z niezaufanego Markdownu.

Użycie: python strona-z-md.py WEJŚCIE.md WYJŚCIE.html [--spis] [--css PLIK] [--bez-html] [--lang pl]
Uruchamiaj interpreterem środowiska marko: /danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
"""

import argparse
import html
import pathlib

import marko
from marko.helpers import MarkoExtension


class UcieczkaHtml:
    """Zamienia surowe bloki i wstawki HTML na tekst, żeby <script> z Markdownu nie trafił na stronę.

    Domieszka idzie jako rozszerzenie (ostatnie na liście), bo domieszki gfm nadpisują metody zwykłej
    podklasy renderera."""

    def render_html_block(self, element):
        return "<p>" + html.escape(element.body) + "</p>\n"

    def render_inline_html(self, element):
        return html.escape(element.children)


def tytul(tekst):
    for wiersz in tekst.splitlines():
        if wiersz.startswith("# "):
            return wiersz[2:].strip()
    return "Dokument"


parser = argparse.ArgumentParser()
parser.add_argument("wejscie")
parser.add_argument("wyjscie")
parser.add_argument("--spis", action="store_true", help="spis treści z nagłówków (rozszerzenie toc)")
parser.add_argument("--css", help="plik CSS wstawiany do <style>")
parser.add_argument("--bez-html", action="store_true", help="surowy HTML z Markdownu jako tekst")
parser.add_argument("--lang", default="pl")
arg = parser.parse_args()

zrodlo = pathlib.Path(arg.wejscie).read_text(encoding="utf-8")
rozszerzenia = ["gfm", "footnote"] + (["toc"] if arg.spis else [])
if arg.bez_html:
    rozszerzenia.append(MarkoExtension(renderer_mixins=[UcieczkaHtml]))
md = marko.Markdown(extensions=rozszerzenia)
tresc = md.convert(zrodlo)
spis = f'<nav class="spis">\n{md.renderer.render_toc()}</nav>\n' if arg.spis else ""
styl = f"<style>\n{pathlib.Path(arg.css).read_text(encoding='utf-8')}</style>\n" if arg.css else ""
strona = (
    f'<!doctype html>\n<html lang="{arg.lang}">\n<head>\n<meta charset="utf-8">\n'
    f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
    f"<title>{html.escape(tytul(zrodlo))}</title>\n{styl}</head>\n<body>\n{spis}<main>\n{tresc}</main>\n</body>\n</html>\n"
)
pathlib.Path(arg.wyjscie).write_text(strona, encoding="utf-8")
print(f"zapisano {arg.wyjscie}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `marko` · danaco-id-0418 · plik `scripts/strona-z-md.py`
