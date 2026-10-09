---
name: python-biuro
description: "Środowisko Pythona 3.13 z bibliotekami biurowymi na serwerze Danaco Nexus: `camelot` (wyciąganie tabel z PDF do CSV/Excel/JSON/Markdown), `docxcompose` (łączenie wielu plików DOCX z zachowaniem stylów i numeracji), `extract_msg` (odczyt wiadomości Outlook .msg — treść, nagłówki, załączniki) i `vobject` (wizytówki vCard i zdarzenia iCalendar). Sięgaj po ten skill, gdy zadanie mówi „wyciągnij tabelę z PDF do Excela/CSV”, „połącz te pliki Worda w jeden”, „otwórz/przeczytaj plik .msg z Outlooka”, „zaimportuj kontakty z pliku vCard/.vcf” albo „przeczytaj zdarzenie z pliku .ics”."
license: >
  camelot-py — MIT. docxcompose i python-docx (biblioteka pomocnicza) — MIT. vobject — Apache-2.0.
  extract-msg — GNU GPL-3.0, silny copyleft — zaznaczone wyraźnie w sekcji 6.
---

# python-biuro — tabele z PDF, łączenie DOCX, poczta .msg, vCard/iCalendar

`python-biuro` → `/danaco-nexus/danaco-programs/dokumenty/python-biuro/srodowisko/bin/python` (3.13.15).
Biblioteki: camelot-py 2.0.0 (+ opencv), docxcompose 2.2.0, python-docx 1.2.0, extract-msg 0.56.1,
vobject 0.9.9. Polecenia `camelot`, `docxcompose`, `extract_msg` są też w PATH. Brak `pip` —
wersje: `python-biuro -c "import importlib.metadata as m; print(m.version('camelot-py'))"`.
Sprawdzone 02.10.2026 na danaco-nexus (pliki próbne w `$TMPDIR`).

## 1. Tabele z PDF — camelot

### Wiedza: co decyduje o jakości wyniku

- **PDF musi mieć warstwę tekstową.** Skan → `page-1 is image-based`, `Found 0 tables`, **kod 0**.
  Najpierw OCR (`ocrmypdf -l pol`, skill `ocrmypdf`), diagnoza: `diagnoza_pdf.sh` ze skilla `pdftotext`.
- **Tryb według tabeli:** `lattice` — tabele z liniami siatki (faktury, zestawienia z Excela/Worda),
  najdokładniejszy; `network`/`stream` — tabele bez linii (wyrównanie tekstu); bez wskazania
  obszaru łapią sąsiedni tekst (tytuł, „Razem”, inne tabele) jako wiersze.
- **Tabela wielostronicowa** to dla camelot osobna tabela na każdej stronie, z powtórzonym
  nagłówkiem (jeśli dokument go powtarza) — trzeba skleić i usunąć powtórzenia.
- **Liczby w zapisie polskim** (`1 234,56`, twarde spacje) zostają tekstem — przed analizą zamiana.
- **Miara jakości** — `parsing_report`: `accuracy` (≥ 95 dobrze), `whitespace` (odsetek pustych
  komórek; wysoki = źle rozpoznane kolumny). Najmocniejsza kontrola: **suma kolumny = kwota „Razem”
  z dokumentu**.

### Przepis główny — `references/tabele_pdf.py`

```bash
R=/danaco-nexus/danaco-programs/katalog/skille/python-biuro/references
python-biuro $R/tabele_pdf.py zestawienie.pdf wynik.xlsx --suma "Wartość [zł]=1001608,37"
```
Czyta wszystkie strony (`--strony 1-end`), `lattice` z automatycznym przejściem na `network`, gdy 0
tabel; pierwszy wiersz = nagłówek; usuwa powtórzone nagłówki; skleja tabele o tym samym nagłówku;
zamienia liczby polskie na liczby (całkowite bez `.0`); wypisuje `accuracy/whitespace` każdej
strony i porównuje sumę. Kod 0 — OK, 1 — ostrzeżenia, 2 — brak tabel.

Sprawdzone (PDF z WeasyPrint, 90 pozycji na 3 stronach, nagłówek powtarzany na każdej stronie):
```
strona 1: 44x4, accuracy 100.0, whitespace 0.0
strona 2: 47x4, accuracy 100.0, whitespace 0.0
strona 3: 2x4, accuracy 100.0, whitespace 0.0
suma Wartość [zł]: 1001608.37 vs 1001608.37 -> ZGODNA
zapisano wynik.csv: 90 wierszy, kolumny: ['Lp.', 'Produkt', 'Ilość', 'Wartość [zł]']
```
Czas 3 s.

**Tabela bez linii** — wskaż obszar. Współrzędne słów weź z `pdftotext -tsv` (`left`, `top` w pt od
**góry**), camelot liczy od **dołu**: `y = wysokość_strony − top`.
```bash
pdftotext -f 3 -l 3 -tsv plik.pdf - | awk -F'\t' '$12=="Miasto"||$12=="Łódź"{print $12,$7,$8,$10}'
#  Miasto 65.69 153.73 …  Łódź 65.69 197.65 11.64    → obszar x1=60, y1=842−150, x2=540, y2=842−212
python-biuro $R/tabele_pdf.py plik.pdf tab.csv --strony 3 --tryb network --obszar 60,692,540,630
```
Sprawdzone: bez `--obszar` network złapał 8 × 3 z końcówką poprzedniej tabeli, „Razem” i tytułem
(accuracy 95, whitespace 25); z obszarem — czyste 3 wiersze × 3 kolumny, accuracy 100.

CLI camelot (szybki podgląd): `camelot lattice -p 1-end -o wynik.csv plik.pdf` (każda tabela w
osobnym pliku `wynik-page-1-table-1.csv`), `camelot network -T x1,y1,x2,y2 …`. W CLI nagłówek nie
jest promowany — w pandas: `df.columns = df.iloc[0]; df = df[1:]`.

## 2. Łączenie DOCX — docxcompose

```bash
docxcompose -o razem.docx umowa.docx zalacznik1.docx zalacznik2.docx   # pierwszy = master (style)
```
Sprawdzone 0,14 s; style nagłówków i numeracja list z każdego pliku zachowane. Czego **nie** robi:
- numeracja list **nie jest ciągła** między plikami (druga lista zaczyna od 1.) — sprawdzone
  `soffice → pdftotext`; ciągłość trzeba ustawić po scaleniu (Word: „Kontynuuj numerację” albo
  `python-docx` — ten sam `w:numId`);
- nie wstawia podziału strony — użyj API:
```python
from docx import Document; from docx.enum.text import WD_BREAK; from docxcompose.composer import Composer
m = Document("umowa.docx"); c = Composer(m)
for p in ["zalacznik1.docx", "zalacznik2.docx"]:
    m.add_paragraph().add_run().add_break(WD_BREAK.PAGE); c.append(Document(p))
c.save("razem.docx")
```
- style o tej samej nazwie, a innej definicji (np. „Normal” z innym krojem) przyjmują wygląd
  mastera; `--preserve-styles` zachowuje wygląd dołączanych (kosztem mieszanych krojów).
Bez `-o` pierwszy argument jest masterem — `docxcompose razem.docx a.docx` szuka nieistniejącego
`razem.docx`.

**Kontrola:** `soffice --headless --convert-to pdf razem.docx` + `pdftotext -layout razem.pdf -`
(kolejność, numeracja, podziały stron), `python-docx`: liczba akapitów ≈ suma źródeł.

## 3. Poczta Outlook .msg — extract_msg (tylko odczyt)

```bash
extract_msg --use-filename --out wynik wiadomosc.msg          # treść, nagłówki, załączniki do wynik/wiadomosc/
extract_msg --json --out wynik wiadomosc.msg                   # treść i nagłówki jako JSON
extract_msg --attachments-only --out zal wiadomosc.msg         # tylko załączniki
extract_msg --dump-stdout wiadomosc.msg                        # treść na ekran
```
```python
import extract_msg
with extract_msg.openMsg("wiadomosc.msg") as m:
    print(m.subject, m.sender, m.date)
    typ = {1: "Do", 2: "DW", 3: "UDW"}
    odbiorcy = {(r.email, typ.get(r.type)) for r in m.recipients}   # deduplikacja — próbka testowa miała 5 wpisów dla 3 osób
    for a in m.attachments: a.save(customPath="zalaczniki")
```
- Bez `--use-filename` katalog wyniku nazywa się od daty i tematu (dla wiadomości bez daty:
  `00-00-00_0000 MSG Test File`) — przy wielu plikach zawsze `--use-filename`.
- `.msg` z treścią RTF/HTML: `m.body` (tekst), `m.htmlBody`; załączniki osadzone `.msg` to
  zagnieżdżone wiadomości.
- Dane osobowe (RODO): wyniki w katalogu zadania, nie w `~`; usuń po pracy.
- `.eml` (standard MIME) czytaj modułem `email` z biblioteki standardowej, nie tą biblioteką.

## 4. vCard i iCalendar — vobject

```python
import vobject
karty = list(vobject.readComponents(open("kontakty.vcf", encoding="utf-8").read()))   # wiele wizytówek
k = karty[0]
k.fn.value                      # 'Jan Kowalski' — pole proste: str
k.org.value                     # ['Danaco Sp. z o.o.'] — pole strukturalne: lista
k.n.value.family, k.n.value.given
c = vobject.vCard()             # nowa wizytówka → VERSION:3.0 (sprawdzone)
c.add("fn").value = "Anna Nowak"
c.add("n").value = vobject.vcard.Name(family="Nowak", given="Anna")
t = c.add("tel"); t.value = "+48601111222"; t.type_param = "CELL"
open("anna.vcf", "w", encoding="utf-8").write(c.serialize())
ev = vobject.readOne(open("spotkanie.ics", encoding="utf-8").read()).vevent
ev.summary.value, ev.dtstart.value, ev.location.value           # data ze strefą czasową
```
Dobra wizytówka do importu (Google, Outlook, telefony): vCard 3.0, UTF-8, `FN` **i** `N` (bez `N`
część klientów pokazuje pustą nazwę), telefon w formacie E.164 (`+48…` bez spacji), typ
(`CELL`, `WORK`), e-mail z `type_param="WORK"`. Kontrola: odczytaj zapisany plik z powrotem
(`vobject.readOne`) i porównaj pola. Wydarzenie `.ics` dla klienta: `DTSTART` ze strefą
(`Europe/Warsaw`), `UID` unikalny, `SUMMARY`, `LOCATION`.

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Found 0 tables`, kod 0 | skan bez tekstu albo tabela bez linii | OCR / `--tryb network --obszar` |
| tytuł, „Razem” w tabeli | `network` bez obszaru | `--obszar` |
| 3 tabele zamiast jednej | tabela wielostronicowa | `tabele_pdf.py` (skleja) |
| kolumna liczb jako tekst | zapis `1 234,56` | `tabele_pdf.py` albo `str.replace` przed `to_numeric` |
| suma ≠ „Razem” | zgubiony/zdublowany wiersz, zła kolumna | `parsing_report`, podgląd strony `pdftoppm` |
| numeracja w scalonym DOCX od 1 | docxcompose nie łączy liczników | popraw po scaleniu |
| `file not found razem.docx` | brak `-o` | `docxcompose -o WYNIK MASTER …` |
| dziwne nazwy katalogów z `.msg` | domyślne nazewnictwo po dacie i temacie | `--use-filename` |
| `AttributeError` na `org.value.lower()` | pole strukturalne to lista | `k.org.value[0]` |

## 6. Łączenie z innymi programami i licencje

`pdftotext` (diagnoza PDF, współrzędne `-tsv`), `ocrmypdf`/`tesseract` (OCR przed camelot),
`python-dokumenty` (docling — tabele w dokumentach o złożonym układzie), `duckdb`/`python-dane`
(analiza wyniku), `soffice` (konwersje DOCX↔PDF), `pandoc` (DOCX z Markdown).

Licencje: camelot-py, docxcompose, python-docx — MIT; vobject — Apache-2.0; **extract-msg —
GPL-3.0**: używanie jako narzędzia do odczytu jest swobodne, ale kodu, który importuje
`extract_msg`, nie wolno rozpowszechniać w zamkniętym produkcie klienta (wtedy tylko jako osobny
proces albo inna biblioteka).
