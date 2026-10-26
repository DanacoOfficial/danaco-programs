---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi albo robi źle przy plikach Office i dokumentach: błąd, skutek zmierzony na serwerze, poprawna metoda"
---

# Błędy typowe agenta przy dokumentach Office

Kiedy czytać ten plik: przed oddaniem pracy, w której plik „się zapisał”, a nie masz dowodu, że wygląda i działa
dobrze; oraz gdy wynik odbiega od tego, co widziałeś w edytorze.

Wszystkie liczby poniżej zmierzono na tym serwerze (LibreOffice 26.2, python-docx 1.2, openpyxl 3.1, xlsxwriter 3.2).

## 1. Dokument budowany od zera z domyślnych ustawień biblioteki

Objaw: `Document()` z python-docx, nagłówki z `add_heading`, krój i rozmiar ustawiane w każdym akapicie.

| Słabo | Dobrze |
|---|---|
| strona Letter 216 × 279 mm (domyślna biblioteki), niebieskie nagłówki ze stylu Office, tekst w Normal | wzorzec `assets/szablon-raport.docx` (A4, style, krój i kolory z decyzji projektowej); treść wchodzi w istniejące style |
| `run.font.name = "Arial"` w 200 akapitach | zmiana stylu `Normal` raz |
| nowy styl na każdą zmianę („Tekst2”, „Nagłówek_nowy”) | istniejący styl z szablonu; styl dodajesz tylko, gdy rola jest nowa |

Skutek: dokument wygląda jak każdy dokument wygenerowany kodem, a zmiana jednego elementu (krój nagłówków)
wymaga przepisania całości. `kontrola-struktury.py` wskazuje tę klasę błędów (`brak-stylow`, `formatowanie-reczne`).

## 2. Zamiana tekstu w `run.text`

Objaw: `for r in paragraph.runs: r.text = r.text.replace("{{kwota}}", "1 234 zł")`. Wynik: zero zamian bez błędu.

Przyczyna: Word i edytory dzielą tekst na przebiegi według formatowania, sprawdzania pisowni i historii edycji.
`{{kwota}}` leży w dwóch przebiegach (`{{kw` i `ota}}`) i żaden z nich nie zawiera całego wzorca.

Dobrze: `scripts/zamien-tekst.py` (XML, łączy tekst akapitu, wstawia zamiennik w pierwszym przebiegu, resztę
zostawia) albo `lo.py zamien`. Oba zwracają liczbę zamian; zero oznacza zły wzorzec, nie sukces.

## 3. Założenie, że LibreOffice składa jak Word

Objaw: dokument z krojem Aptos (domyślnym w nowym Wordzie) przechodzi przez serwer, a odbiorca widzi inną liczbę stron.

Zmierzone: ten sam tekst (30 akapitów), ta sama strona.

| Krój w pliku | Użyty w PDF | Stron |
|---|---|---|
| Calibri | Carlito (zamiennik o tych samych wymiarach liter) | 6 |
| Aptos | Noto Serif (krój z szeryfami!) | 7 |
| Verdana, Georgia, Segoe UI | Noto Serif | 7 |

Dobrze: kroje z zamiennikiem metrycznym to Calibri, Cambria, Arial, Times New Roman, Courier New. Przy innych
w pliku edytowalnym ustaw jeden z nich albo zgłoś w raporcie, że układ może się różnić. W PDF-ie wynikowym
dowolny zainstalowany krój jest bezpieczny, bo PDF go osadza. `kontrola-wizualna.py` zgłasza `kroj-bez-zamiennika`.

## 4. Obliczenia: wartości z głowy albo formuły bez wyniku

| Słabo | Skutek | Dobrze |
|---|---|---|
| suma policzona w Pythonie i wpisana jako liczba | arkusz nie reaguje na zmianę danych | formuła `=SUM(...)` |
| openpyxl zapisuje formuły | plik bez wartości zbuforowanych: `pandas.read_excel` i `data_only=True` zwracają `None` | `lo.py przelicz` przed oddaniem |
| xlsxwriter `write_formula` bez argumentu `value` | LibreOffice pokazuje `0` (plik podpisany „Microsoft Excel” uchodzi za policzony) | podaj `value=` albo przelicz |
| formuła wpisana wprost ze stałą (`=B2*0.23`) | stawka ukryta w formule | stawka w osobnej komórce, formuła się do niej odwołuje |

## 5. Dokument oddany bez obejrzenia

Objaw: „plik zapisany”, kod wyjścia 0, koniec. Nie wiadomo, czy tabela mieści się na stronie, czy nagłówek nie
stoi na dole strony, czy kolumna nie pokazuje `###`.

Dobrze: pętla z `przeplyw-pracy.md` (rozdz. 4): `kontrola-wizualna.py`, odczyt `arkusz.png` narzędziem Read,
poprawka, powtórzenie. Strona 1 zawsze w całości.

## 6. Ręczna typografia dokumentu

| Słabo | Dobrze |
|---|---|
| spacje do wyrównania, tabulatory jako kolumny tabeli | tabela ze stylem; wcięcia w stylu akapitu |
| Enter jako odstęp (puste akapity) | `spacing before/after` w stylu |
| numer wpisany ręcznie („1.”, „a)”) | lista numerowana ze stylu; numery uzupełniają się same |
| spis treści wpisany ręcznie, numery stron „na oko” | `lo.py spis`, odświeżany na końcu pracy |
| nagłówek jako pogrubiony akapit 14 pt | styl Heading 1, 2, 3 (nawigacja, spis, PDF/UA) |
| proste cudzysłowy, „ - ” jako myślnik, „w” i „z” na końcu wiersza | `typografia-dokumentu.py` |

## 7. Wejście przepuszczone przez model i zapisane od nowa

Objaw: odczyt tekstu dokumentu, poprawa „językowa”, zapis nowego pliku. Znikają style, tabele, obrazy, pola,
przypisy i numeracja.

Dobrze: zmiana w miejscu (`zamien-tekst.py`, python-docx na istniejących akapitach) albo przelanie do szablonu
(`przelej-do-szablonu.py`, który raportuje, czego nie przeniósł).

## 8. Pułapki konwersji i eksportu

| Pułapka | Skutek | Obrona |
|---|---|---|
| zmiany śledzone w DOCX zostają przy eksporcie | do PDF trafia tekst wstawiony i usunięty naraz („CB” zamiast „C”) | `lo.py zmiany … akceptuj` przed eksportem |
| `--convert-to txt:Text` dla DOCX | proces wisi, `lu*.tmp` rośnie do gigabajtów | `pandoc -t plain` |
| `docxcompose` bez `-o` | wynik ląduje w `composed.docx` i nadpisuje poprzedni | zawsze `-o` |
| wspólny profil przy pracy równoległej | gubione wyniki | własny `-env:UserInstallation` (`konwertuj.sh`, `lo.py`) |
| „PDF/A” z samej opcji eksportu przyjęte za dowód | brak pewności, że plik jest zgodny | `verapdf --flavour 2b`; dla dostępności `--ua` i `verapdf --flavour ua1` |
| obraz bez tekstu alternatywnego | PDF/UA kończy się błędem klauzuli 7.3-1 (zmierzone) | opis w źródle przed eksportem |
| wstawianie na końcu dokumentu kończącego się tabelą | treść wpada do ostatniej komórki tabeli (zmierzone) | `docxcompose` albo wstawianie przed konkretnym akapitem |

## 9. UNO: edycja, która po cichu nie działa

- Dokument otwarty tylko do odczytu: zapis właściwości komórek Calca (format liczby) jest ignorowany bez błędu,
  a porównanie dokumentów zwraca 0 zmian. `lo.py wykonaj` otwiera do zapisu; własny kod robi to samo, gdy nie
  podajesz `ReadOnly`.
- W Impressie `createReplaceDescriptor` ma strona (`doc.getDrawPages().getByIndex(i)`), nie dokument.
- Jednostki: UNO liczy w setnych częściach milimetra (A4 = 21000 × 29700), python-docx w EMU, XLSX w znakach.

## 10. Prezentacje

| Słabo | Dobrze |
|---|---|
| tytuł-temat („Wyniki”, „Podsumowanie”) | tytuł-wniosek („Sprzedaż wzrosła o 12%, ale spadł udział nowych klientów”) |
| 10–12 pt, żeby zmieścić akapit | jedna myśl na slajd, treść ≥ 18 pt; reszta do notatek prelegenta |
| kilka luźnych pól tekstowych | pola układu (zmiana układu przenosi je razem) |
| obraz wykresu wklejony z narzędzia | natywny wykres, wartości na słupkach |
| slajd 4:3 w nowej prezentacji | 16:9 (13,33 × 7,5 cala), układy dopasowane do rozmiaru |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/bledy-typowe-agenta.md`
