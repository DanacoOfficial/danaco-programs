---
name: docxcompose
description: "Łączy kilka plików DOCX w jeden (docxcompose 2.2 na python-docx): pierwszy plik jest wzorcem stylów, marginesów, nagłówków i stopek, kolejne są dołączane z obrazami, tabelami i numeracją list. Używaj zawsze, gdy zadanie brzmi: połącz umowę z załącznikami w jeden plik Worda, scal rozdziały DOCX, dołącz aneks do dokumentu, złóż raport z kilku plików .docx, także gdy użytkownik nie wymienia docxcompose. Łączenie PDF to qpdf albo pdfcpu, DOC i ODT najpierw konwertuj do DOCX."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0394
  program: docxcompose
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "2.2.0"
---

# docxcompose

Scalanie DOCX bez utraty formatowania. Program nie wstawia podziałów stron i nie łączy liczników
list między plikami — o tym trzeba pamiętać przy umowach z załącznikami.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `docxcompose` → nakładka w `/danaco-nexus/danaco-programs/bin` → środowisko `python-biuro` |
| wersja | docxcompose 2.2.0, python-docx 1.2.0 |
| składnia | `docxcompose [-o WYNIK] [--preserve-styles] MASTER PLIK [PLIK ...]` |
| biblioteka | `python-biuro -c "from docxcompose.composer import Composer"` |

## Przepisy

### Umowa i załącznik w jednym pliku

```bash przepis
python-biuro -c "
from docx import Document
for n, t in [('umowa', 'Umowa'), ('zal', 'Załącznik nr 1')]:
    d = Document(); d.add_heading(t, 1); d.add_paragraph('Treść: ' + t); d.save(n + '.docx')"
docxcompose -o razem.docx umowa.docx zal.docx
python-biuro -c "from docx import Document; print([p.text for p in Document('razem.docx').paragraphs])"
# oczekiwane: successfully composed file at razem.docx
# oczekiwane: ['Umowa', 'Treść: Umowa', 'Załącznik nr 1', 'Treść: Załącznik nr 1']
```

Zawsze podawaj `-o`. Bez niego wynik trafia po cichu do `composed.docx` w bieżącym katalogu
i nadpisuje poprzedni.

### Podział strony przed każdym załącznikiem i kontrola kompletności

```bash przepis
python-biuro -c "
from docx import Document
for n in ['a', 'b', 'c']:
    d = Document(); d.add_paragraph('Część ' + n); d.save(n + '.docx')"
python-biuro "$SKILL_DIR/scripts/polacz_docx.py" -o calosc.docx a.docx b.docx c.docx
# oczekiwane: akapity źródeł 3 + podziały 2 = wynik 5
```

Polecenie `docxcompose` dokleja treść bez przerwy — załącznik zaczyna się w połowie strony.
Skrypt wstawia podział strony przed każdą częścią i kończy się kodem 1, gdy liczba akapitów
wyniku nie zgadza się ze źródłami.

### Style o tej samej nazwie: wygląd mastera albo `--preserve-styles`

```bash przepis
python-biuro -c "
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
for n, krój in [('m', 'Arial'), ('c', 'Courier New')]:
    d = Document(); s = d.styles.add_style('Wyroznienie', WD_STYLE_TYPE.PARAGRAPH)
    s.font.name = krój; d.add_paragraph(n, style='Wyroznienie'); d.save(n + '.docx')"
docxcompose -o y1.docx m.docx c.docx
docxcompose --preserve-styles -o y2.docx m.docx c.docx
python-biuro -c "
from docx import Document
for f in ['y1.docx', 'y2.docx']:
    p = Document(f).paragraphs[1]; print(f, p.style.name, p.style.font.name)"
# oczekiwane: y1.docx Wyroznienie Arial
# oczekiwane: y2.docx Wyroznienie_1 Courier New
```

Bez flagi dołączony tekst przyjmuje definicję stylu z mastera. `--preserve-styles` zachowuje
wygląd części, tworząc kopię stylu z przyrostkiem `_1`. Styl `Normal` zawsze pochodzi z mastera,
także z tą flagą.

### Numeracja list zaczyna się od nowa w każdej części

```bash przepis
python-biuro -c "
from docx import Document
for n in ['a', 'b']:
    d = Document(); d.add_paragraph('punkt ' + n, style='List Number'); d.save(n + '.docx')"
docxcompose -o r.docx a.docx b.docx
python-biuro -c "
from docx import Document
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
for p in Document('r.docx').paragraphs:
    print(p.text, 'nowa-lista' if p._p.find('.//' + W + 'numId') is not None else 'ciag')"
# oczekiwane: punkt a ciag
# oczekiwane: punkt b nowa-lista
```

docxcompose nadaje pierwszej liście dołączonej części własny `numId`, więc w Wordzie numeracja
startuje od 1. Ciągłą numerację paragrafów umowy ustawia się po scaleniu (Word: „Kontynuuj
numerację” albo usunięcie `numPr` z tego akapitu w python-docx).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik w `composed.docx` | brak `-o` | `-o wynik.docx` |
| załącznik bez nowej strony | program nie wstawia podziałów | `scripts/polacz_docx.py` |
| inny krój w części | styl o tej samej nazwie z mastera | `--preserve-styles` |
| lista od 1 w każdej części | nowy `numId` | popraw po scaleniu |
| `PackageNotFoundError` | plik DOC, ODT albo uszkodzony | `libreoffice --headless --convert-to docx` |
| marginesy i stopka części znikają | ustawienia sekcji pochodzą z mastera | wzorcem uczyń plik z właściwym układem |

Kontrola wizualna: `libreoffice --headless --convert-to pdf razem.docx` i `pdftotext -layout
razem.pdf -` (kolejność, numeracja, podziały stron).

Kiedy co innego: łączenie PDF — `qpdf --empty --pages a.pdf b.pdf -- wynik.pdf` albo `pdfcpu`;
dokument z danych i szablonu — `carbone-render`; DOCX z Markdown — `pandoc`.

## Pliki paczki

- `scripts/polacz_docx.py` — sięgnij, gdy części mają zaczynać się od nowej strony albo trzeba
  potwierdzić, że żaden akapit nie zginął; uruchamiaj przez `python-biuro`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docxcompose` · danaco-id-0394 · plik `SKILL.md`
