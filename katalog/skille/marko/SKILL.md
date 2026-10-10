---
name: marko
description: "Marko 2.2.4: parser Markdownu (CommonMark) w Pythonie, który zamienia Markdown na fragment HTML z pliku albo stdin; rozszerzenia gfm (tabele, przekreślenia, listy zadań, autolinki), toc (identyfikatory nagłówków i spis treści), footnote (przypisy), codehilite (kolorowanie kodu), latex_renderer (LaTeX), oraz renderery Markdown (normalizacja) i AST. Paczka daje skrypt pełnej strony HTML5 ze spisem treści, stylem i ucieczką surowego HTML z niezaufanego tekstu. Używaj, gdy trzeba szybko zamienić README albo notatkę Markdown na HTML w skrypcie, dodać spis treści, przypisy albo zbudować własne rozszerzenie w Pythonie. Dokument z szablonem, DOCX, PDF i EPUB robi pandoc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0418
  program: marko
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "2.2.4"
---

# marko

Marko parsuje Markdown zgodnie z CommonMark i renderuje go klasą renderera. Wiersz poleceń daje
fragment HTML (bez `<html>`, `<head>`, `<meta charset>`); rozszerzenia włącza się po nazwie modułu,
a pełną stronę i własne zachowanie daje API Pythona.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `marko` → `bin/marko` → `dzwiek/glos/srodowisko/bin/marko` |
| Python z biblioteką | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python` (w paczce: `PY`) |
| wersja | `marko -v` → 2.2.4 |
| rozszerzenia | `gfm`, `toc`, `footnote`, `codehilite`, `latex_renderer`, `pangu` (moduły `marko.ext.*`) |
| renderery | `marko.html_renderer.HTMLRenderer` (domyślny), `marko.md_renderer.MarkdownRenderer`, `marko.ast_renderer.ASTRenderer` |

Kiedy co innego: dokument HTML z szablonem, DOCX, PDF, EPUB, cytowania — `pandoc`; Markdown dla
aplikacji Node.js i wtyczki — `markdown-it`; dokument do druku — `typst`, `weasyprint`; czytelny
Markdown z PDF albo DOCX — `markitdown`, `docling`.

## Opcje

| Opcja | Działanie |
|---|---|
| `DOKUMENT` | plik wejściowy; bez niego stdin |
| `-e NAZWA` | rozszerzenie (`gfm` albo pełna ścieżka modułu); powtarzalne |
| `-r KLASA` | renderer, np. `marko.md_renderer.MarkdownRenderer` |
| `-p KLASA` | inny parser |
| `-o PLIK` | zapis do pliku |

## Przepisy

### Bez gfm tabele zostają tekstem

```bash przepis
printf '# Cennik\n\n| usługa | cena |\n|---|---|\n| przegląd | 200 zł |\n\n~~stara cena~~\n\n- [x] gotowe\n' > c.md
marko c.md > bez.html; marko -e gfm c.md > gfm.html
grep -c '<table>' bez.html || true
grep -o -E '<table>|<del>stara cena</del>|type="checkbox"' gfm.html
# oczekiwane: 0
# oczekiwane: <table>
# oczekiwane: <del>stara cena</del>
# oczekiwane: type="checkbox"
```

CommonMark nie zna tabel, przekreśleń ani list zadań — bez `-e gfm` trafiają do `<p>` jako zwykły
tekst, bez komunikatu o błędzie.

### Spis treści i przypisy

```bash przepis
printf '# Wstęp\n\nTekst[^1].\n\n## Żółty rozdział\n\n[^1]: Przypis.\n' > n.md
marko -e gfm -e toc -e footnote n.md > n.html
grep -o -E 'id="[a-z0-9-]+"' n.html | sort -u | tr '\n' ' '; echo
PY=/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
"$PY" -c "
import marko
md = marko.Markdown(extensions=['gfm', 'toc'])
md.convert(open('n.md', encoding='utf-8').read())
print(md.renderer.render_toc())" > spis.html
grep -c '<a href="#zolty-rozdzial">' spis.html
# oczekiwane: id="wstep"
# oczekiwane: id="zolty-rozdzial"
# oczekiwane: id="fn-1"
# oczekiwane: 1
```

`toc` nadaje nagłówkom identyfikatory bez polskich znaków (`zolty-rozdzial`), ale sam spis daje
tylko API (`render_toc()`). Zagnieżdżony spis ma `<ul>` bezpośrednio w `<ul>` — przeglądarki go
pokazują, walidator HTML zgłasza błąd.

### Pełna strona z ucieczką niezaufanego HTML

```bash przepis
PY=/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
printf '# Opinia klienta\n\nŚwietna obsługa <img src=x onerror=alert(1)>\n\n<script>alert(2)</script>\n' > o.md
marko o.md | grep -c '<script>'
"$PY" "$SKILL_DIR/scripts/strona-z-md.py" o.md strona.html --bez-html --css "$SKILL_DIR/assets/styl.css"
grep -c -E '<script>|<img' strona.html || true
grep -o -E '<meta charset="utf-8">|<title>Opinia klienta</title>|&lt;script&gt;' strona.html
# oczekiwane: 1
# oczekiwane: 0
# oczekiwane: <meta charset="utf-8">
# oczekiwane: <title>Opinia klienta</title>
# oczekiwane: &lt;script&gt;
```

Marko przepuszcza surowy HTML z Markdownu bez zmian — tekst od klienta albo z formularza może wnieść
`<script>`. Skrypt paczki z `--bez-html` zamienia go na tekst, dokłada `<!doctype>`, `<meta charset>`,
tytuł z pierwszego `# nagłówka`, opcjonalny spis (`--spis`) i styl.

### Normalizacja Markdownu i drzewo dokumentu

```bash przepis
printf 'Tytuł\n=====\n\n* punkt\n* punkt drugi\n' > s.md
marko -r marko.md_renderer.MarkdownRenderer s.md
marko -r marko.ast_renderer.ASTRenderer s.md | head -c 60; echo
# oczekiwane: # Tytuł
# oczekiwane: * punkt drugi
# oczekiwane: {'children': [
```

`MarkdownRenderer` przepisuje dokument do jednolitego zapisu (nagłówek podkreślony `=====` staje się `#`,
znaczniki list zostają takie jak w źródle). `ASTRenderer`
w wierszu poleceń wypisuje słownik Pythona (pojedyncze cudzysłowy), nie JSON — do JSON użyj API
(`json.dumps(marko.Markdown(renderer=ASTRenderer).convert(t))`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tabela jako `<p>` z kreskami | brak `-e gfm` | `-e gfm` |
| polskie litery zepsute w przeglądarce | fragment bez `<meta charset>` | `scripts/strona-z-md.py` albo własny szablon |
| `<script>` z treści na stronie | marko nie oczyszcza HTML | `--bez-html` w skrypcie albo oczyszczanie przed publikacją |
| własny renderer nie działa razem z gfm | domieszki rozszerzeń nadpisują metody podklasy | dodaj zmianę jako rozszerzenie (`MarkoExtension(renderer_mixins=[…])`) |
| spis treści nie pojawia się | `-e toc` dodaje tylko identyfikatory | `render_toc()` z API |
| `ModuleNotFoundError: marko` | inny interpreter | `PY` środowiska `dzwiek/glos` |

Więcej o API, rozszerzeniach i własnych elementach: `references/api-i-rozszerzenia.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/strona-z-md.py` | pełna strona HTML5 z Markdownu: tytuł, `<meta charset>`, spis, styl, ucieczka HTML |
| `assets/styl.css` | prosty styl dokumentu (szerokość, tabele, kod, spis) dla `--css` |
| `references/api-i-rozszerzenia.md` | gdy piszesz kod Pythona: klasa Markdown, rozszerzenia, własny element składni, renderer LaTeX |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `marko` · danaco-id-0418 · plik `SKILL.md`
