#!/bin/bash
set -x
BASE=~/tmp/skille-proby/carbone-render
cd "$BASE"

echo "=== 1) docx -> pdf ==="
time carbone-render szablon.docx dane.json wynik-docx.pdf
echo "kod: $?"
ls -la wynik-docx.pdf

echo "=== tekst z PDF (pdftotext) - weryfikacja danych ==="
pdftotext -layout wynik-docx.pdf - | sed -n '1,25p'

echo "=== 2) docx -> docx (wypelniony szablon, nadal edytowalny) ==="
time carbone-render szablon.docx dane.json wynik-wypelniony.docx
ls -la wynik-wypelniony.docx
mkdir -p _sprawdz_wynik && cd _sprawdz_wynik && unzip -o -q ../wynik-wypelniony.docx word/document.xml && grep -o "Studio Przyklad[^<]*" word/document.xml; cd ..

echo "=== 3) odt -> pdf ==="
time carbone-render szablon.odt dane.json wynik-odt.pdf
ls -la wynik-odt.pdf
pdftotext -layout wynik-odt.pdf - | sed -n '1,20p'

echo "=== 4) odt -> odt ==="
time carbone-render szablon.odt dane.json wynik-odt.odt
ls -la wynik-odt.odt

echo "=== 5) xlsx -> pdf ==="
time carbone-render szablon.xlsx dane.json wynik-xlsx.pdf
ls -la wynik-xlsx.pdf
pdftotext -layout wynik-xlsx.pdf - | sed -n '1,20p'

echo "=== 6) xlsx -> xlsx (wypelniony arkusz) ==="
time carbone-render szablon.xlsx dane.json wynik-xlsx-wypelniony.xlsx
ls -la wynik-xlsx-wypelniony.xlsx
mkdir -p _sprawdz_xlsx && cd _sprawdz_xlsx && unzip -o -q ../wynik-xlsx-wypelniony.xlsx xl/worksheets/sheet1.xml xl/sharedStrings.xml 2>&1 && grep -o "Licencja Nexus[^<]*\|Wdrozenie[^<]*\|Wsparcie[^<]*" xl/sharedStrings.xml; cd ..
