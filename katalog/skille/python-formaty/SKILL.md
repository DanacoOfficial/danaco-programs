---
name: python-formaty
description: "Środowisko Pythona do formatów dokumentów biurowych i podpisów XML: signxml 5.1 (XML-DSig i XAdES-BES – podpis, weryfikacja z certyfikatem, wykrycie zmian), openpyxl 3.1.5 (XLSX z formułami, formatami złotówek i dat, duże arkusze), python-redlines (porównanie dwóch DOCX → dokument ze śledzonymi zmianami), odfdo 3.26 (ODS/ODT), lxml. Polecenie python-formaty. Sięgaj po ten skill przy „podpisz XML (XAdES/XML-DSig)”, „sprawdź podpis dokumentu XML”, „wygeneruj Excel z formułami dla klienta”, „porównaj dwie wersje umowy i pokaż zmiany”, „arkusz ODS/dokument ODT z Pythona”. Podpis PDF (PAdES) – pyhanko; walidacja XSD – xmllint."
---

# python-formaty — podpis XML, Excel z formułami, porównanie DOCX, ODF

## 1. Co jest w środowisku i do czego

`python-formaty` → `/danaco-nexus/danaco-programs/dokumenty/python-formaty/srodowisko/bin/python` (Python 3.13).
Sprawdzone 01.10.2026: `signxml 5.1.0`, `lxml 6.1.3`, `cryptography 50.0.1`, `openpyxl 3.1.5`,
`odfdo 3.26.3`, `python-redlines 1.0.0` (silnik `DocxodusEngine`). Nie ma: `pandas`, `xlsxwriter`,
`xmlschema`, `pyhanko`, bibliotek QR.

| Zadanie | Narzędzie | Gdzie indziej |
|---|---|---|
| podpis XML (JPK, e-faktura, dokument B2B), weryfikacja podpisu | `signxml` (XML-DSig, XAdES-BES) | walidacja kwalifikowana z listami zaufania: `dss-webapp` |
| podpis PDF (PAdES) | – | `pyhanko` (skill `dokumenty-markdown-i-podpis`) |
| Excel z formułami i formatowaniem | `openpyxl` | analiza danych: `python-dane`, `qsv`, `duckdb` |
| „co się zmieniło w umowie” jako DOCX ze zmianami | `python_redlines` | odczyt zmian: `pandoc --track-changes` |
| ODS/ODT programowo | `odfdo` | konwersje formatów: `unoserver`/`soffice` |
| walidacja XML wobec XSD | `lxml.etree.XMLSchema` | `xmllint --schema` |

## 2. Podpis XML: wiedza, bez której podpis bywa bezwartościowy

- **Enveloped** (podpis wewnątrz dokumentu – typowy dla e-faktur, JPK), **enveloping** (dokument
  wewnątrz podpisu), **detached** (podpis w osobnym pliku). Wybór narzuca odbiorca – sprawdź jego
  specyfikację.
- **XAdES-BES** = XML-DSig + podpisane właściwości: czas podpisu, skrót certyfikatu podpisującego,
  rola, format danych. Polskie systemy administracji oczekują XAdES; sam XML-DSig to za mało, gdy
  specyfikacja mówi „XAdES”.
- Algorytmy: **RSA-SHA256** lub ECDSA-SHA256, skrót SHA-256. SHA-1 jest odrzucany.
- **Podpis obejmuje bajty po kanonikalizacji**: każda zmiana treści i każde przeformatowanie
  (wcięcia, `pretty_print`) po podpisie unieważnia podpis. Podpisuj **ostatnią** wersję pliku i
  zapisuj ją bez zmian.
- Weryfikacja techniczna (skrót i podpis zgodne) ≠ ważność prawna. Kwalifikowany podpis wymaga
  certyfikatu kwalifikowanego z listy zaufania UE i sprawdzenia unieważnienia – to robi `dss-webapp`.
  Certyfikat testowy (samopodpisany) nadaje się tylko do prób.

### Przepis 1. XML-DSig i XAdES-BES: podpis, weryfikacja, wykrycie manipulacji

Certyfikat testowy (klucz w pliku 600, nigdy na ekran):
```bash
umask 077
openssl req -x509 -newkey rsa:2048 -keyout klucz.pem -out cert.pem -days 365 -nodes \
  -set_serial 1001 -subj "/CN=Danaco Test/O=Danaco/C=PL"
```
```python
from lxml import etree
from signxml import XMLSigner, XMLVerifier, methods
from signxml.xades import XAdESSigner, XAdESVerifier, XAdESDataObjectFormat
from signxml.exceptions import InvalidSignature, InvalidDigest
klucz, cert = open("klucz.pem", "rb").read(), open("cert.pem", "rb").read()
dok = etree.parse("faktura.xml").getroot()

# XML-DSig enveloped
podp = XMLSigner(method=methods.enveloped, signature_algorithm="rsa-sha256",
                 digest_algorithm="sha256").sign(dok, key=klucz, cert=cert)
open("faktura-dsig.xml", "wb").write(etree.tostring(podp, xml_declaration=True, encoding="UTF-8"))
XMLVerifier().verify(etree.parse("faktura-dsig.xml"), x509_cert=cert)

# XAdES-BES
xs = XAdESSigner(claimed_roles=["Wystawca"],
                 data_object_format=XAdESDataObjectFormat(Description="Faktura", MimeType="text/xml"))
xpodp = xs.sign(etree.parse("faktura.xml").getroot(), key=klucz, cert=cert)
open("faktura-xades.xml", "wb").write(etree.tostring(xpodp, xml_declaration=True, encoding="UTF-8"))
XAdESVerifier().verify(etree.parse("faktura-xades.xml"), x509_cert=cert, expect_references=3)
```
Sprawdzone 01.10.2026 (faktura z polskimi znakami): podpis 0,02 s; weryfikacja DSig OK; XAdES –
3 referencje (dokument, SignedProperties, certyfikat), elementy `xades:SigningTime`,
`xades:SigningCertificateV2`, `xades:SignerRole`, `xades:DataObjectFormat`. Skutki zmian po podpisie:

| Zmiana | Wynik weryfikacji |
|---|---|
| kwota `1234.56` → `9234.56` | `InvalidDigest: Digest mismatch for reference 0` |
| tylko `pretty_print` (wcięcia) | `InvalidSignature` |
| weryfikacja bez `x509_cert=` przy certyfikacie samopodpisanym | `InvalidCertificate … missing required extension` |

Zawsze weryfikuj z jawnie podanym certyfikatem (lub łańcuchem zaufania) i sprawdzaj, **co** zostało
podpisane: `wynik.signed_xml` (element) – atakujący może podpiąć poprawny podpis pod inny fragment
(XML Signature Wrapping). Przetwarzaj dalej tylko `signed_xml`, nie oryginalny plik. Bez
`-set_serial` OpenSSL może wygenerować numer seryjny, na który `cryptography` ostrzega
(`serial number which wasn't positive`).

### Przepis 2. Walidacja XML wobec schematu przed podpisem
```python
from lxml import etree
schemat = etree.XMLSchema(etree.parse("Schemat_JPK.xsd"))
dok = etree.parse("jpk.xml")
if not schemat.validate(dok):
    for b in schemat.error_log: print(b.line, b.message)
```
Podpisuj dopiero plik zgodny ze schematem – poprawka po podpisie wymaga nowego podpisu.

## 3. Excel (openpyxl): co decyduje o jakości arkusza dla klienta

- **Formuły zapisuj w składni angielskiej z przecinkiem**: `=ROUND(C2*0.23,2)`. Polski Excel
  wyświetla `ZAOKR(…;…)`, ale w pliku zawsze jest składnia angielska. Sprawdzone 01.10.2026:
  `=ROUND(C2*0.23;2)` (średnik) po przeliczeniu w LibreOffice → `#VALUE!` we wszystkich zależnych
  komórkach; z przecinkiem → `230.12`, `1230.62`, suma `7381.86`.
- **openpyxl nie liczy formuł.** Plik zapisany przez openpyxl nie ma wyników: `load_workbook(…,
  data_only=True)` zwraca `None` (sprawdzone). Excel i LibreOffice przeliczą przy otwarciu; programy
  czytające tylko wartości (pandas, podglądy w poczcie) zobaczą puste komórki. Gdy odbiorca to nie
  człowiek z Excelem – zapisz wartości wyliczone w Pythonie.
- **Kontrola wyników formuł**: eksport do CSV z wartościami sformatowanymi (przepis 4). **Nie
  oddawaj pliku „przeliczonego” przez `soffice --convert-to xlsx`**: sprawdzone 01.10.2026 – format
  `#,##0.00 "zł"` po tej konwersji (locale pl) zamienił się na `#,##0.00,"zł"` i kwota `1000,50` była
  wyświetlana jako `1,00zł` (dzielenie przez 1000).
- Formaty: kwoty `'#,##0.00 "zł"'` (wyświetla `1 000,50 zł` w polskim Excelu), daty – wartość
  `datetime.date` + format `DD.MM.YYYY` (nie tekst!), procenty `0.0%` z wartością ułamkową (0.23).
- Czytelność: pogrubiony nagłówek, `ws.freeze_panes = "A2"`, szerokości kolumn, `ws.auto_filter.ref =
  ws.dimensions`.
- Wydajność (sprawdzone): 100 000 wierszy × 4 kolumny z formułą – zapis 1,7 s (zwykły) / 1,3 s
  (`write_only=True`), plik 2,76 MB; odczyt `read_only=True` 1,8 s. `write_only` przy > 50 tys. wierszy
  lub ograniczonej pamięci; nie pozwala wracać do zapisanych komórek.

### Przepis 3. Zestawienie faktur z formułami
```python
import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
wb = Workbook(); ws = wb.active; ws.title = "Faktury"
ws.append(["Nr", "Data", "Netto", "VAT 23%", "Brutto"])
for i, (nr, data, netto) in enumerate(dane, start=2):
    ws.append([nr, data, netto, f"=ROUND(C{i}*0.23,2)", f"=C{i}+D{i}"])
ws.append(["Razem", None, f"=SUM(C2:C{i})", f"=SUM(D2:D{i})", f"=SUM(E2:E{i})"])
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3A5F")
for w in ws.iter_rows(min_row=2, min_col=3, max_col=5):
    for c in w: c.number_format = '#,##0.00 "zł"'
for w in ws.iter_rows(min_row=2, min_col=2, max_col=2):
    for c in w: c.number_format = "DD.MM.YYYY"
ws.freeze_panes = "A2"
wb.save("faktury.xlsx")
```

### Przepis 4. Sprawdzenie, co zobaczy klient (wartości po przeliczeniu, sformatowane)
```bash
timeout -k 3 90 soffice --headless \
  --convert-to 'csv:Text - txt - csv (StarCalc):44,34,76,1,,0,false,true,true' --outdir kontrola faktury.xlsx
cat kontrola/faktury.csv
```
Sprawdzone: `FV/1/10/2026,01.10.2026,"1 000,50 zł","230,12 zł","1 230,62 zł"`, suma `"7 381,86 zł"`.
Kryteria: brak `#VALUE!`, `#REF!`, `#NAME?`, `#DIV/0!`; sumy zgodne z wyliczeniem w Pythonie; daty i
kwoty w polskim formacie. CSV eksportuje pierwszy arkusz – pozostałe sprawdzaj osobno.

## 4. Porównanie dwóch wersji DOCX (redlines)

```python
from python_redlines.engines import DocxodusEngine
wynik, stdout, stderr = DocxodusEngine().run_redline(
    "Danaco", open("umowa-v1.docx", "rb").read(), open("umowa-v2.docx", "rb").read())
open("umowa-zmiany.docx", "wb").write(wynik)
```
Sprawdzone 01.10.2026 (umowa: zmiana daty, ceny, nowy akapit kar umownych): `Redline complete: 5
revision(s) found`; zmiany na poziomie słów (`1000` usunięte, `1200` wstawione). Kontrola poprawności
dokumentu ze zmianami pandoc-iem:
```bash
diff <(pandoc umowa-zmiany.docx --track-changes=reject -t plain) <(pandoc umowa-v1.docx -t plain)   # musi być pusto
diff <(pandoc umowa-zmiany.docx --track-changes=accept -t plain) <(pandoc umowa-v2.docx -t plain)   # musi być pusto
```
Oba porównania puste (sprawdzone) = dokument ze zmianami wiernie odtwarza obie wersje. Silnik
`XmlPowerToolsEngine` nie działa (`EngineNotInstalledError … python_redlines_ooxmlpowertools`).
Autor zmian (pierwszy argument) pojawia się w Wordzie przy każdej poprawce – podaj nazwę firmy lub
osoby, nie „Author”.

## 5. ODS i ODT (odfdo)

```python
from odfdo import Document, Table, Header, Paragraph, Style
ods = Document("spreadsheet"); t = Table("Klienci")
t.set_values([["Imię", "Miasto"], ["Jan", "Warszawa"], ["Anna", "Kraków"]])
ods.body.append(t); ods.save("klienci.ods")
print(Document("klienci.ods").body.get_table(name="Klienci").get_values())

odt = Document("text")
odt.insert_style(Style("text", name="Wyróżnienie", bold=True, color="#1a2b6d"), automatic=True)
odt.body.append(Header(1, "Raport"))
p = Paragraph("Ważny tekst"); p.style = "Wyróżnienie"; odt.body.append(p)
odt.save("raport.odt")
```
Sprawdzone wcześniej: zapis i odczyt bez strat; w nowym dokumencie tekstowym `body.paragraphs[0]` to
pusty akapit szablonu – szukaj akapitów po treści albo od końca (`paragraphs[-1]`). Do raportów z
rozbudowanym składem lepiej `pandoc -o raport.odt --reference-doc szablon.odt`.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `#VALUE!` w całej kolumnie | średnik w formule zapisanej z Pythona | `,` jako separator argumentów |
| puste wartości przy odczycie wyników | openpyxl nie liczy formuł | wartości z Pythona albo kontrola przez CSV (przepis 4) |
| kwoty 1000× za małe po „przeliczeniu” | konwersja xlsx→xlsx przez `soffice` zmieniła format | nie oddawaj tak przetworzonego pliku |
| daty jako tekst, nie sortują się | zapisano `"01.10.2026"` zamiast `date` | `datetime.date` + `number_format` |
| `InvalidSignature` po drobnej edycji | zmiana treści lub formatowania po podpisie | podpis jako ostatni krok, zapis bajtów bez przeformatowania |
| `InvalidCertificate … missing required extension` | weryfikacja certyfikatu testowego wobec magazynu zaufania | `x509_cert=` z oczekiwanym certyfikatem |
| `EngineNotInstalledError` | `XmlPowerToolsEngine` | `DocxodusEngine` |
| `ModuleNotFoundError: pandas/xlsxwriter` | brak w tym środowisku | `python-dane` / `python-biuro` |

## 7. Łączenie z innymi programami

- `xmllint --schema` lub przepis 2 → `signxml` (podpis) → `dss-webapp` (walidacja kwalifikowana).
- `docling`/`pandoc` (treść) → `openpyxl` (arkusz dla klienta) → przepis 4 (kontrola).
- `pandoc` (DOCX z Markdownu) → `python_redlines` (porównanie wersji) → klient akceptuje zmiany w Wordzie.
- `ksef-narzedzia waliduj` – walidacja e-faktury KSeF przed wysyłką (skill `ksef`).

## 8. Licencje

signxml – Apache-2.0; openpyxl – MIT; odfdo – Apache-2.0; python-redlines – MIT; lxml – BSD;
cryptography – Apache-2.0/BSD.
