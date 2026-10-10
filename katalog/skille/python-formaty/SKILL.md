---
name: python-formaty
description: "Środowisko Pythona 3.13 do formatów dokumentów i podpisów XML: signxml (XML-DSig i XAdES-BES: podpis, weryfikacja, wykrycie zmian), openpyxl (XLSX z formułami i formatami złotówek), formulas (przeliczenie formuł Excela bez Excela), python-calamine (szybki odczyt XLSX, ODS, XLS), python-redlines (porównanie dwóch DOCX jako śledzone zmiany), odfdo (ODT i ODS), zxing-cpp (tworzenie i odczyt QR i kodów kreskowych). Używaj zawsze, gdy pada: podpisz albo zweryfikuj XML, XAdES, Excel z formułami dla klienta, przelicz arkusz bez Excela, porównaj dwie wersje umowy i pokaż zmiany, arkusz ODS lub dokument ODT z Pythona, QR w skrypcie. Podpis PDF robi pyhanko, walidację XSD xmllint, konwersje formatów unoconvert."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-formaty (interpreter środowiska, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0439
  program: python-formaty
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "Python 3.13.15"
---

# python-formaty

`python-formaty` to interpreter środowiska `dokumenty/python-formaty/srodowisko` — wywołujesz go jak
`python3` (`python-formaty skrypt.py`, `python-formaty -c …`). Środowisko zbiera biblioteki do
formatów biurowych i podpisu XML, których nie ma w innych środowiskach.

| Pakiet (sprawdzone 10.10.2026) | Do czego | Gdzie indziej |
|---|---|---|
| `signxml 5.1.0`, `lxml 6.1.3`, `cryptography 50.0.1` | podpis i weryfikacja XML-DSig, XAdES-BES | walidacja kwalifikowana z listami zaufania: `dss-webapp`; podpis PDF: `pyhanko` |
| `openpyxl 3.1.5` | XLSX z formułami, formatami, zamrożonym nagłówkiem | analiza danych: `python-dane`, `duckdb` |
| `formulas 1.3.4` | przeliczenie formuł Excela w Pythonie | — |
| `python-calamine 0.8.2` | szybki odczyt XLSX, XLS, ODS (tylko wartości) | — |
| `python-redlines 1.0.0` | porównanie dwóch DOCX → DOCX ze śledzonymi zmianami | odczyt zmian: `pandoc --track-changes` |
| `odfdo 3.26.3` | tworzenie i odczyt ODT i ODS | konwersje formatów: `unoconvert` |
| `zxing-cpp 3.1.1`, `pillow 12.3.0` | tworzenie i odczyt QR oraz kodów kreskowych | wiersz poleceń: `zbarimg`, `qrencode`, `segno` |

Nie ma tu `pandas`, `xlsxwriter`, `xmlschema` ani `python-docx` — są w `python-dane` i `python-biuro`.
Pakiet `formulas` przy każdym starcie wypisuje `SyntaxWarning` z własnego kodu (katalog programów
jest tylko do odczytu, więc kompilacja się powtarza) — uruchamiaj z `-W ignore`.

## Podpis XML

- **Enveloped** (podpis wewnątrz dokumentu, typowy dla e-faktur i JPK), **enveloping** (dokument
  wewnątrz podpisu), **detached** (osobny plik). Wybór narzuca specyfikacja odbiorcy.
- **XAdES-BES** to XML-DSig z podpisanymi właściwościami: czas podpisu, skrót certyfikatu, rola,
  format danych. Gdy specyfikacja mówi „XAdES”, sam XML-DSig nie wystarczy.
- Algorytmy RSA-SHA256 albo ECDSA-SHA256; SHA-1 jest odrzucany.
- **Podpis obejmuje bajty po kanonikalizacji**: każda zmiana treści i każde przeformatowanie
  (wcięcia, `pretty_print`) po podpisie go unieważnia. Podpisuj ostatnią wersję i zapisuj bajty bez
  zmian; waliduj XSD (`xmllint --schema`) przed podpisem, nie po.
- Weryfikuj zawsze z jawnie podanym certyfikatem (`x509_cert=`) i przetwarzaj dalej tylko
  `signed_xml` z wyniku — chroni to przed podpięciem poprawnego podpisu pod inny fragment
  (XML Signature Wrapping).
- Zgodność techniczna to nie ważność prawna: podpis kwalifikowany wymaga certyfikatu z listy
  zaufania UE i kontroli unieważnienia (`dss-webapp`). Certyfikat testowy służy tylko do prób.

### Podpis, weryfikacja i wykrycie zmiany kwoty

```bash przepis
P="python-formaty -W ignore $SKILL_DIR/scripts/podpis_xml.py"
printf '<?xml version="1.0" encoding="UTF-8"?>\n<Faktura><Nabywca>Zakład Usług Łódź</Nabywca><Kwota>1234.56</Kwota></Faktura>\n' > faktura.xml
$P cert klucz.pem cert.pem
$P podpisz faktura.xml faktura-dsig.xml klucz.pem cert.pem
$P weryfikuj faktura-dsig.xml cert.pem
sed 's/1234.56/9234.56/' faktura-dsig.xml > zmieniona.xml
$P weryfikuj zmieniona.xml cert.pem || echo "kod=$?"
# oczekiwane: podpis zgodny; podpisany element: Faktura
# oczekiwane: InvalidDigest: Digest mismatch for reference 0
# oczekiwane: kod=2
```

### XAdES-BES

```bash przepis
P="python-formaty -W ignore $SKILL_DIR/scripts/podpis_xml.py"
printf '<?xml version="1.0" encoding="UTF-8"?>\n<JPK><Pozycja>Usługa doradcza</Pozycja></JPK>\n' > jpk.xml
$P cert klucz.pem cert.pem
$P podpisz jpk.xml jpk-xades.xml klucz.pem cert.pem --xades
$P weryfikuj jpk-xades.xml cert.pem --xades
grep -o 'xades:SigningTime\|xades:SignerRole' jpk-xades.xml | sort -u
# oczekiwane: XAdES-BES
# oczekiwane: podpis zgodny
# oczekiwane: xades:SigningTime
# oczekiwane: xades:SignerRole
```

Klucz prywatny powstaje z prawami 600; nie wypisuj go na ekran ani nie zapisuj w repozytorium.
Weryfikacja XAdES oczekuje trzech referencji (dokument, SignedProperties, certyfikat).

## Excel: formuły, formaty, przeliczenie

- **Formuły zapisuj w składni angielskiej z przecinkiem**: `=ROUND(C2*0.23,2)`. Polski Excel
  wyświetla `ZAOKR(…;…)`, ale w pliku zawsze jest składnia angielska; średnik daje `#VALUE!` w całym
  łańcuchu zależnych komórek.
- **openpyxl nie liczy formuł.** Plik ma formuły bez wyników: `python-calamine`, pandas i podglądy
  poczty widzą puste komórki, a Excel i LibreOffice przeliczą dopiero przy otwarciu. Gdy odbiorcą
  jest program, policz wartości w Pythonie albo przelicz plik pakietem `formulas`.
- Kwoty: format `'#,##0.00 "zł"'` (w polskim Excelu `1 000,50 zł`); daty jako `datetime.date`
  z formatem `DD.MM.YYYY`, nigdy tekst; procenty jako ułamek (0.23) z formatem `0.0%`.
- Nie oddawaj pliku „przeliczonego” konwersją XLSX→XLSX w LibreOffice: przy polskich ustawieniach
  format `#,##0.00 "zł"` zamienia się na `#,##0.00,"zł"`, a kwoty wyświetlają się 1000 razy mniejsze.
- Wydajność: 100 000 wierszy × 4 kolumny z formułą — zapis około 1,5 s, z `write_only=True` przy
  dużych plikach mniej pamięci (bez powrotu do zapisanych komórek); odczyt wartości: calamine.

### Zestawienie faktur z formułami i kontrola wyników

```bash przepis
A="python-formaty -W ignore $SKILL_DIR/scripts/arkusz.py"
$A utworz faktury.xlsx
python-formaty -W ignore -c "from python_calamine import CalamineWorkbook as W; print(W.from_path('faktury.xlsx').get_sheet_by_index(0).to_python()[1])"
$A przelicz faktury.xlsx D2 E5 2>/dev/null
# oczekiwane: 1000.5, '', '']
# oczekiwane: D2 = 230.12
# oczekiwane: E5 = 7382.29
```

Drugi wiersz pokazuje problem: calamine czyta formuły zapisane przez openpyxl jako puste. `formulas`
liczy je jak Excel (około 4 s na start pakietu) — porównaj sumy z wyliczeniem w Pythonie, zanim
oddasz plik klientowi.

## Porównanie dwóch wersji DOCX

```bash przepis
D="python-formaty -W ignore $SKILL_DIR/scripts/docx_proba.py"
$D umowa-v1.docx "Termin płatności: 14 dni." "Cena: 1000 zł netto."
$D umowa-v2.docx "Termin płatności: 30 dni." "Cena: 1200 zł netto." "Kara umowna: 0,5% dziennie."
python-formaty -W ignore -c "
from python_redlines.engines import DocxodusEngine
wynik, info, _ = DocxodusEngine().run_redline('Danaco', open('umowa-v1.docx','rb').read(), open('umowa-v2.docx','rb').read())
open('umowa-zmiany.docx','wb').write(wynik); print(info)"
unzip -p umowa-zmiany.docx word/document.xml | grep -c '<w:ins '
# oczekiwane: Redline complete: 5 revision(s) found
```

Zmiany są na poziomie słów (`14` usunięte, `30` wstawione). Pierwszy argument to autor poprawek
widoczny w Wordzie — podaj firmę albo osobę. Działa tylko silnik `DocxodusEngine`;
`XmlPowerToolsEngine` kończy się `EngineNotInstalledError`. Wierność wyniku sprawdzisz `pandoc`:
`pandoc umowa-zmiany.docx --track-changes=reject -t plain` ma być równy wersji pierwszej, a z
`accept` — drugiej.

## ODS i ODT

```bash przepis
python-formaty -W ignore -c "
from odfdo import Document, Table
ods = Document('spreadsheet'); t = Table('Klienci')
t.set_values([['Imię', 'Miasto'], ['Jan', 'Łódź'], ['Anna', 'Kraków']])
ods.body.append(t); ods.save('klienci.ods')
print(Document('klienci.ods').body.get_table(name='Klienci').get_values())"
# oczekiwane: ['Jan', 'Łódź']
```

W nowym dokumencie tekstowym (`Document('text')`) `body.paragraphs[0]` to pusty akapit szablonu —
szukaj akapitów po treści albo od końca. Styl akapitu: `odt.insert_style(Style('text',
name='Wyróżnienie', bold=True), automatic=True)`, potem `p.style = 'Wyróżnienie'`. Raport z
rozbudowanym składem lepiej zrobić `pandoc -o raport.odt --reference-doc szablon.odt`.

## Kody QR i kreskowe

```bash przepis
python-formaty -W ignore -c "
import zxingcpp
from PIL import Image
kod = zxingcpp.create_barcode('Zażółć gęślą jaźń 123', zxingcpp.BarcodeFormat.QRCode)
Image.fromarray(kod.to_image(scale=4)).save('qr.png')
for r in zxingcpp.read_barcodes(Image.open('qr.png')): print(r.format, r.text)"
# oczekiwane: QR Code Zażółć gęślą jaźń 123
```

`read_barcodes` przyjmuje obraz PIL albo tablicę numpy, nie ścieżkę. Polskie znaki przechodzą bez
zmian. Gotowy QR z wiersza poleceń daje `qrencode`, odczyt skanu — `zbarimg`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `#VALUE!` w całej kolumnie | średnik w formule zapisanej z Pythona | przecinek jako separator argumentów |
| puste wartości formuł przy odczycie | openpyxl nie zapisuje wyników | `scripts/arkusz.py przelicz` albo wartości z Pythona |
| kwoty 1000 razy za małe | plik przepuszczony przez konwersję XLSX→XLSX w LibreOffice | oddawaj plik z openpyxl |
| daty nie sortują się | zapisane jako tekst | `datetime.date` i `number_format` |
| `InvalidSignature` po drobnej edycji | zmiana treści lub wcięć po podpisie | podpis jako ostatni krok |
| `InvalidCertificate … missing required extension` | weryfikacja bez `x509_cert=` | podaj oczekiwany certyfikat |
| `EngineNotInstalledError` | `XmlPowerToolsEngine` | `DocxodusEngine` |
| `SyntaxWarning` z `formulas/functions/stat.py` | kod pakietu, katalog tylko do odczytu | `-W ignore` |
| `ModuleNotFoundError: pandas` | brak w tym środowisku | `python-dane`, `python-biuro` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/podpis_xml.py` | certyfikat testowy, podpis XML-DSig lub XAdES-BES i weryfikacja z kodem wyjścia |
| `scripts/arkusz.py` | wzorcowe zestawienie XLSX z formułami i przeliczenie formuł bez Excela |
| `scripts/docx_proba.py` | gdy do próby porównania wersji potrzebny jest prosty DOCX bez Worda |

Łańcuchy: `xmllint --schema` → `scripts/podpis_xml.py` → `dss-webapp`; e-faktura KSeF przed
wysyłką — `ksef-narzedzia`; DOCX z Markdownu — `pandoc`, porównanie wersji — `python-redlines`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-formaty` · danaco-id-0439 · plik `SKILL.md`
