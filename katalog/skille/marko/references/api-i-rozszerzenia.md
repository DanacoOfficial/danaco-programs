---
skill: marko
danaco-id: danaco-id-0418
program: marko
plik: references/api-i-rozszerzenia.md
temat: "API Pythona marko: klasa Markdown, rozszerzenia wbudowane, własny element składni, renderery AST i LaTeX"
---

# marko w kodzie Pythona

Kiedy czytać ten plik: gdy wiersz poleceń nie wystarcza — potrzebny jest spis treści, drzewo dokumentu
w JSON, wynik w LaTeX, własny znacznik składni albo zmiana sposobu renderowania. Przykłady sprawdzone
10.10.2026 interpreterem `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python` (marko 2.2.4).

## Podstawy

```python
import marko
html = marko.convert(tekst)                                   # CommonMark, bez rozszerzeń
md = marko.Markdown(extensions=["gfm", "toc", "footnote"])    # obiekt wielokrotnego użytku
html = md.convert(tekst)
spis = md.renderer.render_toc()                               # po convert(), z rozszerzeniem toc
dok = md.parse(tekst); html = md.render(dok)                  # osobno parsowanie i renderowanie
```

Obiekt `Markdown` trzymaj jeden na proces i używaj wielokrotnie — rozszerzenia składają klasy przy
pierwszym użyciu.

## Rozszerzenia wbudowane

| Nazwa | Co daje |
|---|---|
| `gfm` | tabele, `~~przekreślenie~~`, listy zadań `- [x]`, autolinki adresów |
| `toc` | identyfikatory nagłówków bez polskich znaków i `render_toc()`; zagnieżdżone `<ul>` bez `<li>` |
| `footnote` | `[^1]` i definicje przypisów, lista na końcu w `<div class="footnotes">` |
| `codehilite` | `<div class="highlight">` z klasami Pygments (style CSS dołącz sam) |
| `latex_renderer` | renderer `LatexRenderer` do dokumentu LaTeX (`\documentclass{article}` … `\end{document}`) |
| `pangu` | odstępy między pismem chińskim a łacińskim — dla polskich tekstów bez znaczenia |

## Własny element składni

Przykład: `==tekst==` jako `<mark>` (sprawdzony: „Cena ==tylko dziś== niższa.” → `<p>Cena
<mark>tylko dziś</mark> niższa.</p>`).

```python
import marko
from marko import inline
from marko.helpers import MarkoExtension

class Zaznaczenie(inline.InlineElement):
    pattern = r"==(.+?)=="
    parse_children = True            # treść między znacznikami parsowana dalej (pogrubienie itd.)

class RenderZaznaczenia:
    def render_zaznaczenie(self, element):   # nazwa: render_ + nazwa klasy małymi literami
        return f"<mark>{self.render_children(element)}</mark>"

md = marko.Markdown(extensions=["gfm", MarkoExtension(elements=[Zaznaczenie], renderer_mixins=[RenderZaznaczenia])])
```

Zmiany zachowania renderera (np. ucieczka surowego HTML w `scripts/strona-z-md.py`) też dodawaj jako
domieszkę w `MarkoExtension`, nie jako podklasę `HTMLRenderer` — domieszki `gfm` nadpisują metody
podklasy i zmiana nie zadziała bez komunikatu.

## Drzewo dokumentu i inne wyjścia

```python
import json
from marko.ast_renderer import ASTRenderer
from marko.ext.latex_renderer import LatexRenderer
from marko.md_renderer import MarkdownRenderer
drzewo = marko.Markdown(renderer=ASTRenderer).convert(tekst)   # słownik; json.dumps daje poprawny JSON
latex = marko.Markdown(renderer=LatexRenderer).convert(tekst)  # nagłówek 1. stopnia jako \part*{…}
md_czysty = marko.Markdown(renderer=MarkdownRenderer).convert(tekst)
```

Drzewo przydaje się do wyciągania nagłówków, linków i bloków kodu bez wyrażeń regularnych (pole
`element`: `heading`, `paragraph`, `link`, `fenced_code` itd., `source_span` — położenie w źródle).

## Bezpieczeństwo

Marko nie ma trybu bezpiecznego: surowy HTML (`<script>`, `<img onerror>`) i linki `javascript:`
przechodzą do wyniku. Tekst z formularzy, opinii i maili przepuść przez `strona-z-md.py --bez-html`
albo oczyść wynik osobnym narzędziem przed publikacją.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `marko` · danaco-id-0418 · plik `references/api-i-rozszerzenia.md`
