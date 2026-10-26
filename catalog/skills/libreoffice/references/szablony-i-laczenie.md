---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/szablony-i-laczenie.md
temat: "Szablony dokumentów, seria pism z danych, łączenie plików DOCX i PDF, przelewanie cudzej treści do wzorca"
---

# Szablony, seria dokumentów i łączenie plików

Kiedy czytać ten plik: gdy z jednego wzoru ma powstać wiele dokumentów (pisma, oferty, umowy), gdy trzeba
połączyć kilka plików w jeden (umowa z załącznikami, raport z rozdziałów) albo gdy cudzy plik trzeba wlać w wzorzec.

## Spis treści

1. Wybór metody
2. Pola w szablonie
3. Seria dokumentów z danych
4. Łączenie plików
5. Cudza treść do wzorca
6. Pułapki

## 1. Wybór metody

| Potrzeba | Narzędzie | Powód |
|---|---|---|
| płaskie pola (`{{adresat}}`, `{{termin}}`), seria pism | `zamien-tekst.py` w pętli | poniżej sekundy na plik, reszta pliku bez zmian, bez LibreOffice |
| pętle po pozycjach w tabeli, warunki | `docxtpl` (python-dokumenty-2): `{%tr for p in pozycje %}` | składnia szablonu Jinja2 w tabelach Worda |
| kwoty i daty w formatach polskich, faktury, PDF z szablonu | `carbone-render` | `formatC`, `formatD(LL)`, `lang: 'pl'` |
| zmiana wartości w pliku, który nie jest szablonem | `zamien-tekst.py` ze słownikiem | jak wyżej |
| treść z cudzego pliku do własnego wzorca | `przelej-do-szablonu.py` | klasyfikuje akapity, przenosi do stylów szablonu |
| łączenie DOCX | `docxcompose` | styl i numeracja z pierwszego pliku |
| łączenie PDF | `qpdf --empty --pages`, `pdfcpu merge` | bez układu |

Sumy, VAT i kwoty słownie licz w danych, nie w szablonie: szablon ma wyświetlać.

## 2. Pola w szablonie

- Nazwa pola opisowa i bez polskich znaków w nazwie: `{{adresat}}`, `{{termin_zlozenia}}`. Wpisuj pole jednym ciągiem,
  bez poprawek autokorekty w środku (autokorekta dzieli pole na przebiegi; `zamien-tekst.py` to znosi, `docxtpl` nie).
- Pole nie ma własnego formatowania: dziedziczy je z miejsca w akapicie, więc ustaw styl akapitu, a nie krój pola.
- Przygotuj szablon ze wzorca: `zamien-tekst.py wzorzec.docx szablon.docx --mapa pola.json`, gdzie mapa zamienia
  przykładowe wartości na pola. Liczba zamian w wyniku mówi, czy każde pole trafiło w tekst.
- Lista pól w szablonie (kontrola kompletności względem danych):

```python
import re
from docx import Document
tekst = "\n".join(p.text for p in Document("szablon.docx").paragraphs)
print(sorted(set(re.findall(r"{{(\w+)}}", tekst))))
```

Tabele i stopki przeglądaj osobno (`doc.tables`, `sekcja.footer`); `zamien-tekst.py` obejmuje je wszystkie.

## 3. Seria dokumentów z danych

Przepis (sprawdzony): szablon z trzema polami, plik CSV z dwoma odbiorcami, jedno wywołanie na rekord, jedna
konwersja wsadowa do PDF, kontrola, że w żadnym PDF nie została nierozwiązana klamra.

```bash
printf '{"Pani Katarzyna Nowak":"{{adresat}}","oferty nr 118/2026":"oferty nr {{numer}}"}' > pola.json
python-dokumenty-2 "$SKILL_DIR/scripts/zamien-tekst.py" "$SKILL_DIR/assets/szablon-pismo.docx" szablon.docx --mapa pola.json
mkdir -p docx
tail -n +2 dane.csv | while IFS=';' read -r adresat numer; do
  printf '{"{{adresat}}":"%s","{{numer}}":"%s"}' "$adresat" "$numer" > mapa.json
  python-dokumenty-2 "$SKILL_DIR/scripts/zamien-tekst.py" szablon.docx "docx/oferta-${numer%%/*}.docx" --mapa mapa.json
done
bash "$SKILL_DIR/scripts/konwertuj.sh" pdf pdf docx/*.docx
```

Zasady serii:

- Dane z CSV ujmuj w JSON ostrożnie: cudzysłowy i odwrotne ukośniki w wartościach psują `printf`. Przy
  prawdziwych danych zbuduj słownik w Pythonie (`json.dump`) zamiast powłoki.
- Nazwy plików wyników bez polskich znaków i spacji (numer, identyfikator).
- Jedna konwersja do PDF dla całej partii (`konwertuj.sh pdf pdf docx/*.docx`): start LibreOffice raz, nie na plik.
- Kontrola partii: liczba PDF równa liczbie rekordów; `pdftotext` każdego wyniku bez `{{`; wylosowane dwa pisma
  obejrzane jako PNG (`kontrola-wizualna.py`).
- Dokument z jednym rekordem sprawdź przed całą serią; pole, które nie zostało zamienione, zostanie w setce plików.

## 4. Łączenie plików

### DOCX

`docxcompose -o razem.docx umowa.docx zalacznik1.docx` (zawsze `-o`: bez niego wynik trafia po cichu do
`composed.docx`). Pierwszy plik jest wzorcem: z niego pochodzą style `Normal`, marginesy, nagłówki i stopki.

| Zagadnienie | Zachowanie | Działanie |
|---|---|---|
| podział strony między częściami | brak | `lo.py polacz` wstawia podział; w docxcompose dodaj podział w pliku części |
| style o tej samej nazwie | wygląd mastera | zbuduj wszystkie części z jednego wzorca z `assets/`, wtedy style są identyczne |
| style o różnych nazwach | każdy zachowuje swój wygląd | uważaj na zdublowane odpowiedniki; ujednolić przed łączeniem |
| numeracja list | każda część zaczyna od 1 | ciągłą numerację ustaw po scaleniu |
| nagłówek i stopka części | giną | wzorcem ma być plik z właściwym układem |

`lo.py polacz WYNIK PLIK…` łączy silnikiem LibreOffice (każdy plik od nowej strony, spisy i pola potem
`lo.py aktualizuj`), ale odmawia, gdy pierwszy plik kończy się tabelą: wstawianie na końcu trafiłoby do ostatniej
komórki (zmierzone). Wtedy użyj docxcompose.

### PDF

`qpdf --empty --pages a.pdf b.pdf -- wynik.pdf` albo `pdfcpu merge`. Zakładki i metadane po łączeniu ustaw
osobno; PDF/A po łączeniu waliduj od nowa (`verapdf`).

### XLSX i PPTX

Nie ma niezawodnego prostego łączenia plików. Arkusze: przepisz dane do jednego skoroszytu (UNO lub openpyxl
i `lo.py przelicz`). Prezentacje: buduj slajdy z jednego wzorca (`prezentacje-pptx.md`) zamiast sklejać pliki,
bo każdy plik ma własny wzorzec układów.

## 5. Cudza treść do wzorca

Plik od klienta z formatowaniem ręcznym przelewasz do wzorca ze stylami:

```
python-dokumenty-2 przelej-do-szablonu.py zrodlo.docx szablon-raport.docx wynik.docx --plan
python-dokumenty-2 przelej-do-szablonu.py zrodlo.docx szablon-raport.docx wynik.docx
```

`--plan` wypisuje klasyfikację każdego akapitu (tytuł, nagłówek 1–3, lista, lista numerowana, podpis tabeli lub
rysunku, zwykły, obraz, tabela, pusty) bez zapisu. Przejrzyj ją i w razie błędnej klasyfikacji podaj `--mapa` z własnymi
nazwami stylów. Skrypt:

- rozpoznaje nagłówki po stylu albo po cechach (krótki akapit w całości pogrubiony, bez kropki), poziom według
  rozmiaru (największy rozmiar = poziom 1), usuwa wpisany numer nagłówka;
- tytuł to pierwszy akapit o rozmiarze ≥ 1,7× tekstu, podtytuł drugi krótki niepogrubiony;
- listy rozpoznaje po definicji numeracji albo po wpisanym punktorze i numerze i zdejmuje go;
- tabelę buduje od nowa w stylu „Tabela dane”, wiersz pierwszy jako nagłówek, kolumny liczbowe do prawej;
- obrazy przenosi z opisem; puste akapity pomija;
- **zgłasza, czego nie przeniósł**: przypisy, pola (spis treści, numery), pola formularza, komentarze.

Po przelaniu: `typografia-dokumentu.py`, `kontrola-struktury.py`, `kontrola-wizualna.py`. Obrazy bez opisu uzupełnij ręcznie
(`wp:docPr` atrybut `descr`).

## 6. Pułapki

| Pułapka | Skutek | Obrona |
|---|---|---|
| twarda spacja w tekście po typografii | wzorzec z zwykłą spacją nie znajduje „nr 118/2026” (po poprawce jest „nr 118/2026”) | `zamien-tekst.py` i `lo.py zamien` traktują spację we wzorcu jako zwykłą lub twardą; własny kod używa `\s` |
| pole rozbite autokorektą | `docxtpl` zostawia `{{ pole }}` w dokumencie | wpisz pole jednym ciągiem; `zamien-tekst.py` radzi sobie z rozbiciem |
| pusty rekord | puste miejsce w dokumencie bez błędu | sprawdź dane przed renderem |
| zły JSON z powłoki | błąd lub ucięta wartość | buduj słownik w Pythonie |
| docxcompose bez `-o` | nadpisanie `composed.docx` | zawsze `-o` |
| seria konwertowana plik po pliku | minuty zamiast sekund | jedna konwersja wsadowa |
| szablon z danymi osobowymi z poprzedniej serii | wyciek | szablon czysty, dane tylko w serii |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/szablony-i-laczenie.md`
