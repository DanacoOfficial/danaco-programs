---
name: dokumenty-markdown-i-podpis
description: "Zamiana dokumentów biurowych (PDF, DOCX, XLSX, PPTX, HTML, CSV) na Markdown dla modeli językowych (`markitdown`), podpis elektroniczny PDF w standardzie PAdES (B-B, B-T ze znacznikiem czasu, kolejne podpisy, widoczne pole) i walidacja podpisów z oceną zmian po podpisie (`pyhanko`), oraz środowisko `python-dokumenty-2` z `pypdf`, `pdfplumber` i `docxtpl` (szablony DOCX), a także `marko` (Markdown → HTML). Sięgaj po ten skill, gdy trzeba podpisać ofertę/umowę PDF, sprawdzić, czy podpis w PDF jest ważny i czy dokument nie był zmieniany, przygotować treść dokumentu jako kontekst dla modelu, wygenerować serię umów z szablonu DOCX."
license: MarkItDown — MIT. pyHanko i pyhanko-certvalidator — MIT. pypdf — BSD-3-Clause. pdfplumber — MIT. docxtpl — BSD-2-Clause (python-docx — MIT). Marko — MIT.
---

# dokumenty-markdown-i-podpis — Markdown z dokumentów i podpis PAdES

## 1. Co jest w paczce

| Polecenie | Wersja | Do czego |
|---|---|---|
| `markitdown` | 0.1.8 | PDF/DOCX/XLSX/PPTX/HTML/CSV → Markdown (szybko, bez modeli układu) |
| `pyhanko` | 0.37.0 (CLI 0.5.0) | podpis PAdES, walidacja podpisów, pola podpisu |
| `python-dokumenty-2` | Python 3.13 | `pypdf`, `pdfplumber`, `docxtpl` |
| `marko` | 2.2.4 | Markdown → fragment HTML (`-e gfm` dla tabel) |

## 2. Markdown z dokumentów – który konwerter

Sprawdzone 01.10.2026 na tych samych plikach:

| Wejście | `markitdown` | Alternatywa |
|---|---|---|
| PDF z tabelą ze scalonymi nagłówkami | **kolumny przesunięte**: wiersz „Północ” dostał wartości pod złymi kwartałami, komórka dwuwierszowa rozbita na dwa wiersze, tabela pocięta na dwie; 1,4 s | `docling` – tabela poprawna (skill `python-dokumenty`); `pdfplumber.extract_tables()` – poprawne wartości `['Północ', '10 500', '11 200', '9 800', '12 100']`, nagłówki scalone jako `None` (przepis 5) |
| PDF z tabelą bez linii | wykryta jako tabela (z pustymi kolumnami) | `docling` jej nie wykrył |
| XLSX z formułami zapisany przez openpyxl | `NaN` w kolumnach z formułami (brak zapisanych wyników) | przelicz w LibreOffice albo czytaj wartości w Pythonie |
| DOCX | nagłówki, przypisy (`[[1]](#footnote-9)`), tabela; cudzysłowy bez zmian | `pandoc -t gfm` (też śledzone zmiany) |

Wniosek: `markitdown` nadaje się do szybkiego wsadu tekstu do modelu językowego, gdy dokładność
tabel nie jest krytyczna. **Liczby z tabel PDF do dalszych obliczeń lub dla klienta – nie z
markitdown**; użyj `docling` albo `camelot`/`pdfplumber` i sprawdź sumy kontrolne.

```bash
markitdown dokument.docx > dokument.md
markitdown raport.pdf -o raport.md
```
Skany bez warstwy tekstu: najpierw `ocrmypdf`, potem konwersja.

## 3. Podpis PAdES – wiedza

- **Poziomy**: **B-B** (podpis + certyfikat), **B-T** (+ znacznik czasu z zaufanego serwera TSA –
  dowód, że podpis istniał w danej chwili, niezależny od zegara podpisującego), **B-LT** (+ dane do
  weryfikacji unieważnienia, OCSP/CRL – podpis da się sprawdzić po latach), **B-LTA** (+ znacznik
  archiwalny). Dla umów i dokumentów archiwalnych celuj w B-LT/B-LTA z certyfikatem kwalifikowanym.
- **Moc prawna** = certyfikat kwalifikowany (karta/podpis w chmurze dostawcy z listy zaufania UE).
  Certyfikat samopodpisany lub firmowy daje podpis zaawansowany technicznie, nie kwalifikowany.
- **Podpis chroni bajty pliku.** Każda późniejsza zmiana musi być dopisana przyrostowo; przepisanie
  pliku (gs, qpdf, pdfcpu, mutool clean, „zapisz jako”) niszczy podpis. Podpisuj ostatnią wersję, a
  numerację stron, znaki wodne i kompresję rób **przed** podpisem.
- **Kolejne podpisy** (np. zamawiający po wykonawcy) dopisują się przyrostowo i nie unieważniają
  wcześniejszych. Certyfikacja (`--certify`, DocMDP) określa, jakie zmiany po pierwszym podpisie są
  dopuszczalne.
- Hasła i klucze: plik PKCS#12 i hasło w plikach z prawami 600; nigdy w poleceniu na ekranie.

## 4. Przepisy – podpis i walidacja (sprawdzone 01.10.2026)

### Przepis 1. Certyfikat testowy (tylko do prób)
```bash
umask 077; openssl rand -hex 12 > haslo.txt; H=$(<haslo.txt)
openssl req -x509 -newkey rsa:2048 -keyout k.pem -out c.pem -days 365 -nodes -set_serial 2001 \
  -subj "/CN=Jan Testowy/O=Danaco/C=PL" -addext "keyUsage=critical,digitalSignature,nonRepudiation"
openssl pkcs12 -export -inkey k.pem -in c.pem -out podpis.p12 -passout pass:$H
```

### Przepis 2. Podpis z widocznym polem (B-B) i ze znacznikiem czasu (B-T)
Skrypt `references/podpisz.sh` (hasło z pliku przez `--passfile`):
```bash
pyhanko sign addsig --use-pades --field 1/400,40,560,90/PodpisWykonawcy --name "Jan Testowy" \
  --reason "Akceptacja umowy" --location "Warszawa" [--timestamp-url http://timestamp.digicert.com] \
  pkcs12 --passfile haslo.txt umowa.pdf umowa-podp.pdf podpis.p12
```
Sprawdzone: B-B 0,65 s; B-T z serwerem DigiCert – w raporcie `Signature timestamp token:
2026-10-02T00:07:31+00:00 … backed by a time stamping authority … cryptographically sound`.
`--field STRONA/X1,Y1,X2,Y2/NAZWA` tworzy widoczne pole (punkty od lewego dolnego rogu; A4 = 595×842);
bez współrzędnych podpis jest niewidoczny. Ponowne użycie nazwy wypełnionego pola kończy się
`Signature field with name … appears to be filled already`.

### Przepis 3. Walidacja i ocena zmian po podpisie
```bash
pyhanko sign validate --pretty-print --trust c.pem --trust-replace umowa-podp.pdf
pyhanko sign list umowa-podp.pdf
```
Czytaj cztery sekcje raportu: **Signer info** (kto, czy certyfikat zaufany), **Integrity** (`The
signature is cryptographically sound`), **Modifications**, **Bottom line** (`VALID`/`INVALID`). Bez
`--trust-replace` pyhanko łączy podany certyfikat z magazynem systemu (ostrzeżenie o przestarzałym
zachowaniu); certyfikat kwalifikowany sprawdzaj z listą zaufania UE w `dss-webapp`.

Sprawdzone skutki zmian po podpisaniu:

| Zmiana | Modifications | Wynik |
|---|---|---|
| brak | `The signature covers the entire file.` | VALID |
| przyrostowo: komentarz FreeText na stronie (pypdf `incremental=True`) | `Some modifications may be illegitimate…` | **INVALID** |
| przyrostowo: zmiana tytułu w metadanych | `All modifications relate to signature maintenance…` | VALID |
| drugi podpis w nowym polu | `…signing and form filling operations…` | oba VALID |
| `qpdf` przepisał plik | – | **INVALID** |

Wniosek: VALID nie znaczy „plik identyczny jak w chwili podpisu” – pyhanko dopuszcza zmiany
techniczne (metadane). Gdy liczy się pełna nienaruszalność, wymagaj `covers the entire file` dla
ostatniego podpisu.

## 5. Przepisy – python-dokumenty-2

### Przepis 4. Seria umów z szablonu DOCX
```python
from docxtpl import DocxTemplate
for klient in klienci:                      # lista słowników
    tpl = DocxTemplate("szablon-umowy.docx")   # pola {{ numer }}, {{ klient }}, {% for p in pozycje %}…
    tpl.render(klient)
    tpl.save(f"umowy/umowa-{klient['numer'].replace('/', '-')}.docx")
```
Szablon przygotowuje się w Wordzie (pola `{{ }}` jako zwykły tekst; formatowanie pola = formatowanie
wyniku). Sprawdzone wcześniej: pola podstawione z zachowaniem nagłówków. Dalej: `unoserver` (PDF) →
przepis 2 (podpis). Pętle po wierszach tabeli: `{%tr for p in pozycje %}` w wierszu tabeli Worda.

### Przepis 5. Tabele i tekst z PDF (pdfplumber)
```python
import pdfplumber
with pdfplumber.open("faktura.pdf") as pdf:
    s = pdf.pages[0]
    print(s.extract_text())
    tabele = s.extract_tables()                                            # tabele z liniami
    bez_linii = s.extract_tables({"vertical_strategy": "text", "horizontal_strategy": "text"})
```
Domyślnie wykrywa tabele po liniach siatki; tabele bez linii wymagają strategii `text`.

### Przepis 6. pypdf – strony i metadane
```python
from pypdf import PdfReader, PdfWriter
r = PdfReader("dokument.pdf"); print(len(r.pages), r.metadata)
w = PdfWriter(); w.add_page(r.pages[0]); w.write("strona1.pdf")
w = PdfWriter("podpisany.pdf", incremental=True)    # zmiana przyrostowa podpisanego pliku
```

### Przepis 7. Markdown → HTML (marko)
```bash
marko -e gfm -o README.html README.md
```
Wynik to fragment HTML bez `<html>` i stylów; nie oczyszcza niezaufanego HTML w Markdownie.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| liczby w tabeli z PDF w złych kolumnach | `markitdown` na tabeli ze scalonymi komórkami | `docling`, kontrola sum |
| `NaN` w Markdownie z XLSX | brak zapisanych wyników formuł | przelicz plik lub czytaj w Pythonie |
| podpis INVALID po „drobnej” zmianie | plik przepisany (qpdf/gs/pdfcpu) lub treść dopisana po podpisie | zmiany przed podpisem; po podpisie tylko kolejne podpisy |
| `appears to be filled already` | ponownie użyta nazwa pola | nowa nazwa pola |
| ostrzeżenie o łączeniu z magazynem systemu | brak `--trust-replace` | dodaj, gdy chcesz ufać tylko podanemu certyfikatowi |
| `Failed to build path for … Timestamp Responder` | certyfikat TSA spoza podanych zaufanych | przy `--trust-replace` dodaj certyfikat TSA albo waliduj bez `--trust-replace` |
| podpis niewidoczny | brak współrzędnych pola | `--field STRONA/X1,Y1,X2,Y2/NAZWA` |

## 7. Łączenie z innymi programami

- `docxtpl` → `unoserver` (PDF/A) → `pyhanko` (podpis B-T) → `pyhanko sign validate`.
- Podpisany PDF klienta → `pyhanko sign validate` (techniczne) + `dss-webapp` (kwalifikowany, listy zaufania).
- `markitdown`/`docling` → model językowy → `pandoc` (dokument wynikowy).
- Podpis XML (XAdES) – skill `python-formaty`.
