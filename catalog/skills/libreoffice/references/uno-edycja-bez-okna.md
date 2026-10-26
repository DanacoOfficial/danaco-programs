---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/uno-edycja-bez-okna.md
temat: "Edycja plików Office silnikiem LibreOffice bez okna przez UNO: lo.py, własne skrypty, style, pola, spis treści, formaty Calc, Impress, pułapki"
---

# Edycja bez okna przez UNO

Kiedy czytać ten plik: gdy zmiana wymaga silnika układu (numery stron, spis treści, pola, porównanie, zmiany
śledzone, eksport PDF z opcjami, formaty komórek Calca) albo gdy `lo.py` nie ma potrzebnej operacji i piszesz własny skrypt.

## Spis treści

1. Kiedy UNO, a kiedy XML
2. `scripts/lo.py`: podpolecenia
3. Własny skrypt: `lo.py wykonaj`
4. Wzorce sprawdzone na serwerze
5. Jednostki i konwencje
6. Pułapki
7. Jak znaleźć właściwość, której nie pamiętasz
8. Seria plików

## 1. Kiedy UNO, a kiedy XML

UNO to interfejs do żywego modelu dokumentu w LibreOffice: wszystko, co robi człowiek w oknie, można zrobić
kodem, a silnik układu liczy strony. Cena: start silnika (około 2 s), zapis całego pakietu przez LibreOffice
(plik się przepisuje) i API, którego nie wolno zgadywać.

| Potrzeba | UNO | XML i biblioteki |
|---|---|---|
| numery stron, spis treści, odsyłacze | tak, tylko silnik układu je zna | nie |
| porównanie wersji, zmiany śledzone | tak | tylko odczyt |
| przeliczenie formuł Calca | tak (`calculateAll`) | nie (openpyxl nie liczy) |
| format liczby, szerokości kolumn, stylowanie komórek | tak, wygodnie | openpyxl (gubi część rozszerzeń) |
| eksport PDF, PDF/A, PDF/UA | tak | nie |
| zmiana tekstu w miejscu, zachowanie reszty pliku co do bajta | nie (przepisuje plik) | tak: `zamien-tekst.py` |
| dopisanie akapitów, tabel, obrazów do wzorca | możliwe, rozwlekłe | python-docx, python-pptx |

## 2. `scripts/lo.py`: podpolecenia

Uruchamianie: `/usr/bin/python3 -I $SKILL_DIR/scripts/lo.py PODPOLECENIE …` (systemowy Python ma moduł `uno`;
środowiska `python-*` go nie mają). Każde wywołanie startuje własny LibreOffice na wolnym porcie z tymczasowym
profilem i zamyka go na końcu, także po błędzie (kończy grupę procesów, sprząta pliki blokad `.~lock.*#`).

| Podpolecenie | Działanie | Kod wyjścia |
|---|---|---|
| `info PLIK` | strony, słowa, tabele, obrazy bez opisu, spisy, zmiany śledzone, style i kroje akapitów (Writer); arkusze, wiersze, wykresy (Calc); slajdy (Impress) | 0 |
| `zamien WE WY WZORZEC ZAMIENNIK [--regex] [--wielkosc]` | zamiana z zachowaniem formatowania; `$1` jako grupa w trybie `--regex` | 1, gdy 0 zamian |
| `zamien WE WY --mapa mapa.json` | wiele zamian ze słownika JSON | j.w. |
| `aktualizuj WE WY` | odświeża pola, odsyłacze i spisy | 0 |
| `spis WE WY [--poziomy 2] [--tytul …]` | wstawia spis treści przed pierwszym nagłówkiem 1 i uzupełnia numery stron | 1, gdy brak nagłówka |
| `zmiany WE WY akceptuj\|odrzuc` | wszystkie zmiany śledzone | 1, gdy coś zostało |
| `lista-zmian PLIK [--json]` | typ, autor i tekst każdej zmiany | 0 |
| `porownaj STARY NOWY WYNIK` | WYNIK = NOWY ze zmianami śledzonymi względem STAREGO | 0 |
| `polacz WYNIK PLIK…` | kolejne pliki Writera doklejone do pierwszego, każdy od nowej strony | 1, gdy pierwszy plik kończy się tabelą |
| `przelicz WE WY` | pełne przeliczenie Calca, zapis z wartościami, lista błędów formuł | 1, gdy są błędy formuł |
| `eksport WE WY.pdf [--pdfa 1\|2\|3] [--tagi] [--ua] [--strony 1-3]` | PDF z opcjami | 0 |
| `wykonaj SKRYPT.py WE [WY]` | własny skrypt na otwartym dokumencie | kod skryptu |

Plik wejściowy otwierany jest do odczytu dla `info`, `eksport`, `lista-zmian`, a do zapisu dla pozostałych;
wynik idzie zawsze do osobnego pliku `WY`.

## 3. Własny skrypt: `lo.py wykonaj`

`wykonaj SKRYPT WE [WY]` wykonuje `SKRYPT` z przygotowanymi zmiennymi: `doc` (otwarty dokument), `uno`, `ctx`,
`desk`, `pv(nazwa, wartosc)` (tworzy `PropertyValue`), `polecenie(".uno:Komenda", Argument=wartosc)` (dispatcher
dla dokumentu), `zapisz(doc, sciezka)` i `WY`. Po skrypcie dokument jest zapisywany do `WY` (jeśli podano)
i zamykany.

## 4. Wzorce sprawdzone na serwerze

### Style, strona, stopka z numerem strony, właściwości

```python
rodziny = doc.getStyleFamilies()
h1 = rodziny.getByName("ParagraphStyles").getByName("Heading 1")
h1.CharFontName = "Calibri"; h1.CharHeight = 20; h1.CharColor = 0x17283B; h1.CharWeight = 150
strona = rodziny.getByName("PageStyles").getByName(doc.getText().createTextCursor().PageStyleName)
strona.LeftMargin = 2500; strona.RightMargin = 2500          # setne części mm
strona.Width = 21000; strona.Height = 29700; strona.FooterIsOn = True
numer = doc.createInstance("com.sun.star.text.TextField.PageNumber"); numer.NumberingType = 4
strona.FooterText.insertString(strona.FooterText.createTextCursor(), "Strona ", False)
strona.FooterText.insertTextContent(strona.FooterText.getEnd(), numer, False)
doc.getDocumentProperties().Title = "Umowa o dzieło"
```

Po zapisie do DOCX styl `Heading 1` ma Calibri 20 pt, lewy margines 25 mm, stopka „Strona 1”, a właściwość
Tytuł jest w `core.xml` (sprawdzone python-docx).

### Zamiana z grupami i zachowaniem formatowania

```python
opis = doc.createReplaceDescriptor(); opis.SearchRegularExpression = True
opis.SearchString = r"(Firm\S+) (A|B)"; opis.ReplaceString = "$2: $1"
print(doc.replaceAll(opis))
```

W Impressie deskryptor tworzysz na stronie: `slajd = doc.getDrawPages().getByIndex(i)`,
`slajd.createReplaceDescriptor()`, `slajd.replaceAll(opis)`; dokument nie ma tej metody.

### Calc: format liczby w języku polskim, szerokość kolumny, przeliczenie

```python
from com.sun.star.lang import Locale
ark = doc.getSheets().getByIndex(0)
formaty = doc.getNumberFormats(); pl = Locale("pl", "PL", "")
kod = '# ##0,00\\ "zł"'                                      # kod formatu w składni języka pl
klucz = formaty.queryKey(kod, pl, False)
if klucz == -1:
    klucz = formaty.addNew(kod, pl)
ark.getCellRangeByName("C2:D5").NumberFormat = klucz
ark.getCellRangeByName("A1:D1").CharWeight = 150
ark.getColumns().getByIndex(0).Width = 4000                 # setne części mm
ark.getCellRangeByName("D6").setFormula("=SUM(D2:D4)")
doc.calculateAll()
```

Kod formatu podajesz w składni języka, dla którego go zakładasz: w polskim przecinek dziesiętny i spacja jako
separator tysięcy. Po zapisie do XLSX openpyxl widzi `[$-415]#,##0.00" zł"`, czyli zapis zrozumiały dla Excela
w każdym języku.

### Zmiany śledzone przez dispatcher

```python
polecenie(".uno:CompareDocuments", URL=uno.systemPathToFileUrl("/ścieżka/stary.docx"), NoAcceptDialog=True)
print(doc.getRedlines().getCount())
polecenie(".uno:AcceptAllTrackedChanges")
```

Porównanie działa na dokumencie otwartym do zapisu (przy odczycie daje 0 zmian). Zmiany są na poziomie znaków:
zamiana „B” na „C” to dwie zmiany (wstawienie i usunięcie).

## 5. Jednostki i konwencje

| Wielkość | Jednostka w UNO |
|---|---|
| długości (marginesy, szerokości, rozmiary stron) | setne części milimetra (A4 = 21000 × 29700) |
| kolor | liczba `0xRRGGBB` |
| pogrubienie | `CharWeight = 150` (100 = normalna) |
| rozmiar pisma | punkty, `CharHeight = 11` |
| wyliczenia | `uno.Enum("com.sun.star.style.BreakType", "PAGE_BEFORE")` |
| struktury z polami | `PropertyValue` przez `pv("Nazwa", wartosc)` |
| adres pliku | `uno.systemPathToFileUrl(ścieżka bezwzględna)` |

Dla porównania: python-docx liczy w EMU (1 mm = 36000), OOXML w dwudziestych częściach punktu (twips),
szerokość kolumny XLSX w znakach.

## 6. Pułapki

| Pułapka | Skutek | Obrona |
|---|---|---|
| dokument otwarty z `ReadOnly` | zapis właściwości komórek Calca bez błędu i bez skutku; porównanie daje 0 zmian | do zmian otwieraj do zapisu (`lo.py wykonaj` robi to domyślnie) |
| wstawianie na końcu dokumentu kończącego się tabelą | `gotoEnd` ląduje w ostatniej komórce, treść wpada do tabeli | wstawiaj przed konkretnym akapitem; `lo.py polacz` odmawia i odsyła do docxcompose |
| wyjątek UNO wewnątrz `with contextlib.contextmanager` | wtórny błąd konwersji śladu stosu zasłania przyczynę | w `lo.py` sesja jest klasą z `__exit__`; własny kod łap wyjątek wprost |
| proces nie kończy się po `terminate()` | wiszący `oosplash` i `soffice.bin` | po `terminate` zabij grupę procesów (`os.killpg`), jak robi `Sesja.zamknij` |
| wspólny profil | gubione wyniki przy pracy równoległej | osobny `-env:UserInstallation` na zadanie |
| plik blokady `.~lock.nazwa#` | kolejne otwarcie do zapisu kończy się odmową | `Sesja.zamknij` usuwa blokady otwartych plików |
| tytuł i opis obrazu | po zapisie przez LibreOffice tytuł trafia do `descr` razem z opisem | opis wpisz w jednym polu |

## 7. Jak znaleźć właściwość, której nie pamiętasz

Nie zgaduj nazw: sprawdź je na żywym obiekcie, w skrypcie `wykonaj`.

```python
print([p.Name for p in obiekt.getPropertySetInfo().getProperties()])   # właściwości
print(obiekt.getSupportedServiceNames())                               # usługi
print([m for m in dir(obiekt) if "Replace" in m])                      # metody
```

Typowe usługi: `com.sun.star.text.Paragraph` (akapit), `com.sun.star.text.TextTable`, `…TextField.PageNumber`,
`…ContentIndex` (spis treści: `CreateFromOutline`, `Level`, `Title`), `com.sun.star.sheet.SpreadsheetDocument`.

## 8. Seria plików

- Wiele plików, ta sama operacja: jedna sesja LibreOffice i pętla w skrypcie `wykonaj`, albo `unoserver` z
  `unoconvert` (konwersja około 0,2 s zamiast 1,3–2 s na start). Pomiar tutaj: `lo.py info` 2,0 s, `konwertuj.sh`
  1,3 s na jeden plik.
- Seria pism z danych: `zamien-tekst.py` w pętli (poniżej sekundy na plik, bez LibreOffice), potem jedna konwersja
  wsadowa do PDF (`konwertuj.sh pdf pdf *.docx`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/uno-edycja-bez-okna.md`
