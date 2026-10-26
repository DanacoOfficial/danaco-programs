---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/edycja-bezposrednia-ooxml.md
temat: "Edycja DOCX, XLSX, PPTX bez przepuszczania przez silnik: budowa pliku, python-docx, python-pptx, openpyxl, zamien-tekst.py, co każde narzędzie zachowuje i gubi"
---

# Edycja bezpośrednia plików OOXML

Kiedy czytać ten plik: gdy zmieniasz treść istniejącego pliku i reszta ma zostać nietknięta; gdy wybierasz między
python-docx, python-pptx, openpyxl, edycją XML i silnikiem LibreOffice; gdy po zapisie coś zniknęło z pliku.

## Spis treści

1. Budowa pliku
2. Model tekstu: akapit, przebieg, rozbity wzorzec
3. `zamien-tekst.py`
4. python-docx: wzorce
5. python-pptx
6. openpyxl i xlsxwriter
7. Co zachowuje, co gubi

## 1. Budowa pliku

DOCX, XLSX i PPTX to archiwa ZIP z plikami XML. Podgląd bez żadnego narzędzia: `unzip -l plik.docx`,
`unzip -p plik.docx word/document.xml`.

| Format | Treść | Style i ustawienia | Inne części |
|---|---|---|---|
| DOCX | `word/document.xml` | `word/styles.xml`, `numbering.xml`, `settings.xml` | `header*.xml`, `footer*.xml`, `footnotes.xml`, `comments.xml`, `media/` |
| XLSX | `xl/worksheets/sheetN.xml` | `xl/styles.xml` (formaty liczb, krój, wypełnienia) | `sharedStrings.xml` (teksty), `charts/`, `drawings/` |
| PPTX | `ppt/slides/slideN.xml` | `slideLayouts/`, `slideMasters/`, `theme/theme1.xml` | `notesSlides/`, `charts/`, `media/` |

Pierwszy wpis w archiwum to `[Content_Types].xml`; przy własnym przepisywaniu ZIP zachowaj kolejność i metodę
kompresji wpisów (`zamien-tekst.py` robi to przez `infolist()`).

## 2. Model tekstu: akapit, przebieg, rozbity wzorzec

Akapit (`w:p` w DOCX, `a:p` w PPTX, `si` w sharedStrings) składa się z przebiegów (`w:r`, `a:r`), z których
każdy ma własne formatowanie i tekst (`w:t`, `a:t`, `t`). Edytory dzielą tekst na przebiegi według
formatowania, sprawdzania pisowni i historii edycji, więc wzorzec `{{kwota}}` często leży w dwóch lub trzech
przebiegach. Wyszukiwanie w pojedynczym przebiegu go nie znajdzie.

Poprawna metoda: złóż tekst akapitu, znajdź wzorzec w złożonym tekście, wstaw zamiennik w przebiegu,
w którym wzorzec się zaczyna, a z kolejnych przebiegów wytnij tylko pasujący fragment. Formatowanie pierwszego
przebiegu zostaje.

## 3. `zamien-tekst.py`

```
python-dokumenty-2 zamien-tekst.py WE WY WZORZEC ZAMIENNIK [--regex]
python-dokumenty-2 zamien-tekst.py WE WY --mapa mapa.json [--regex]
```

- Działa na DOCX (treść, nagłówki, stopki, przypisy), PPTX (slajdy, notatki) i XLSX (teksty współdzielone).
- Reszta pliku jest kopiowana bez zmian; nie ma przepisywania przez edytor.
- Z `--regex` zamiennik może zawierać grupy (`\1`).
- Wypisuje liczbę zamian na wzorzec; kod 1, gdy żadnej. Zawsze sprawdź liczbę: zero oznacza zły wzorzec lub tekst
  w polu, którego skrypt nie widzi (pole formularza, obraz, WordArt, tekst w polu `instrText`).
- Zmierzone: `{{kwota}}` rozbity na dwa przebiegi (jeden pogrubiony) zamieniony na „1 234,00 zł”, pogrubienie zostaje.

Seria pism z listy: pętla powłoki, jedno wywołanie na rekord (poniżej sekundy każde), potem jedna konwersja
do PDF (`szablony-i-laczenie.md`).

## 4. python-docx: wzorce

Biblioteka zachowuje części pliku, których nie rozumie (przypisy, komentarze, pola), ale nie ma API do przypisów,
komentarzy i zmian śledzonych; sięgasz wtedy do `element` (lxml). Sprawdzone wzorce:

```python
import copy
from docx import Document
from docx.table import _Row
from docx.text.paragraph import Paragraph
doc = Document("szablon-raport.docx")
wzor = next(p for p in doc.paragraphs if p.style.name == "List Bullet")
kopia = copy.deepcopy(wzor._p)                    # nowy akapit o tym samym stylu i numeracji
wzor._p.addnext(kopia)
Paragraph(kopia, wzor._parent).runs[0].text = "nowy punkt;"
akapit_do_usuniecia._p.getparent().remove(akapit_do_usuniecia._p)
wiersz = doc.tables[0].rows[-1]._tr               # nowy wiersz tabeli jako kopia ostatniego
nowy = copy.deepcopy(wiersz); wiersz.addnext(nowy)
for komorka, tekst in zip(_Row(nowy, doc.tables[0]).cells, ["Wsparcie", "1,2", "3%", "+1%"]):
    komorka.paragraphs[0].runs[0].text = tekst    # tekst w istniejącym przebiegu: styl komórki zostaje
doc.save("wynik.docx")
```

Zasady: kopiuj istniejący akapit lub wiersz (dziedziczą styl, numerację, formatowanie komórek), zamiast tworzyć
nowy od zera; ustawiaj `.text` istniejącego przebiegu, nie dodawaj przebiegu z domyślnym formatowaniem; nie
ustawiaj `font` w przebiegu, jeśli rolę niesie styl. `doc.paragraphs` nie zawiera akapitów z tabel: tabelę
przeglądaj osobno (`doc.tables[i].rows[j].cells[k].paragraphs`).

## 5. python-pptx

- Slajd tworzysz z układu (`prs.slide_layouts`), tekst wpisujesz w pola układu (`slide.placeholders[idx]`),
  nie w luźne pola tekstowe.
- Pola zastępcze niewypełnione zostają w pliku jako puste: usuń je (`pole._element.getparent().remove(pole._element)`),
  inaczej edytor pokazuje „Kliknij, aby dodać tekst”.
- Wykres natywny: `shapes.add_chart(XL_CHART_TYPE.…, x, y, cx, cy, CategoryChartData)`; wartości zmieniasz
  przez `chart.replace_data(dane)`.
- Zmiana rozmiaru slajdu nie przesuwa pól układów: pozycje poprawiasz w układach (patrz `prezentacje-pptx.md`).
- Czcionki i kolory motywu leżą w `ppt/theme/theme1.xml`, a stylowanie tekstu pól w `lstStyle` układu; `font` na
  poziomie akapitu pola układu nie dziedziczy się na slajdy.

## 6. openpyxl i xlsxwriter

| Narzędzie | Do czego | Pułapka (zmierzona) |
|---|---|---|
| openpyxl | odczyt i modyfikacja istniejącego pliku | nie liczy formuł; plik po zapisie nie ma wartości zbuforowanych; `load_workbook(data_only=True)` zapisany z powrotem zamienia formuły na wartości; ostrzega „Conditional Formatting extension is not supported and will be removed”: pasek danych o pełnym kolorze wrócił jako gradient |
| xlsxwriter | tworzenie nowego pliku od zera, z wykresami, paskami danych, ustawieniami druku | nie edytuje istniejących plików; `write_formula` bez `value` daje w LibreOffice `0` |

Po każdym zapisie formuł z kodu: `lo.py przelicz WE WY`, a potem odczyt `data_only=True` do kontroli. Szerzej:
`arkusze-xlsx.md`.

## 7. Co zachowuje, co gubi

| Operacja | Zachowuje | Gubi lub zmienia |
|---|---|---|
| `zamien-tekst.py` | wszystko poza zmienionym tekstem | nic poza tekstem w polach (`instrText`) |
| python-docx / python-pptx load + save | style, numerację, części nieznane | nic istotnego; metadane zapisu |
| openpyxl load + save | dane, formaty, wykresy (wizualnie), obrazy | rozszerzenia formatowania warunkowego, część formatowania wykresów, VBA bez `keep_vba` |
| LibreOffice zapis DOCX | style, tabele i ich styl, nagłówki, stopki, pola, spis | przepisuje pakiet; tytuł obrazu trafia do opisu; `document.xml` rośnie z 10 do 18 KB na tym samym dokumencie |
| LibreOffice zapis XLSX | formuły, formaty, wykresy, paski danych | przepisuje pakiet (style, motyw, układ plików) |
| LibreOffice zapis PPTX | slajdy, układy, wykresy | przepisuje pakiet; edycję treści rób w python-pptx |
| przepuszczenie tekstu przez model i zapis nowego pliku | tylko tekst | style, tabele, obrazy, pola, przypisy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/edycja-bezposrednia-ooxml.md`
