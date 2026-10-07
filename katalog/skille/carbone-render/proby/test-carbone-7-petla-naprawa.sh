#!/bin/bash
set -x
BASE=~/tmp/skille-proby/carbone-render
mkdir -p "$BASE"
cd "$BASE"

cat > dane.json << 'EOF'
{
  "produkty": [
    { "nazwa": "Licencja Nexus - pakiet Start", "ilosc": 2, "cena": 1499.9 },
    { "nazwa": "Wdrozenie i konfiguracja", "ilosc": 1, "cena": 3200 },
    { "nazwa": "Wsparcie techniczne - miesiac", "ilosc": 3, "cena": 450.5 }
  ]
}
EOF

echo "=== WERSJA A: jeden wiersz z [i] (to co bylo w oryginalnym tescie) ==="
cat > szablon_a.md << 'EOF'
| Produkt | Ilosc | Cena |
|---|---|---|
| {d.produkty[i].nazwa} | {d.produkty[i].ilosc} | {d.produkty[i].cena} |
EOF
pandoc szablon_a.md -o szablon_a.docx
carbone-render szablon_a.docx dane.json wynik_a.pdf
echo "--- tresc PDF (wersja A) ---"
pdftotext -layout wynik_a.pdf -

echo "=== WERSJA B: dwa wiersze, [i] i [i+1] (hipoteza: potrzebna para do wykrycia granicy) ==="
cat > szablon_b.md << 'EOF'
| Produkt | Ilosc | Cena |
|---|---|---|
| {d.produkty[i].nazwa} | {d.produkty[i].ilosc} | {d.produkty[i].cena} |
| {d.produkty[i+1].nazwa} | {d.produkty[i+1].ilosc} | {d.produkty[i+1].cena} |
EOF
pandoc szablon_b.md -o szablon_b.docx
carbone-render szablon_b.docx dane.json wynik_b.pdf
echo "--- tresc PDF (wersja B) ---"
pdftotext -layout wynik_b.pdf -

echo "=== WERSJA C: dwa wiersze, oba z [i] (identyczny znacznik, bez +1) ==="
cat > szablon_c.md << 'EOF'
| Produkt | Ilosc | Cena |
|---|---|---|
| {d.produkty[i].nazwa} | {d.produkty[i].ilosc} | {d.produkty[i].cena} |
| {d.produkty[i].nazwa} | {d.produkty[i].ilosc} | {d.produkty[i].cena} |
EOF
pandoc szablon_c.md -o szablon_c.docx
carbone-render szablon_c.docx dane.json wynik_c.pdf
echo "--- tresc PDF (wersja C) ---"
pdftotext -layout wynik_c.pdf -

echo "=== sprawdzenie xlsx z ta sama logika (wersja B w arkuszu, xlsx->xlsx) ==="
cat > szablon_b.csv << 'EOF'
Produkt,Ilosc,Cena
{d.produkty[i].nazwa},{d.produkty[i].ilosc},{d.produkty[i].cena}
{d.produkty[i+1].nazwa},{d.produkty[i+1].ilosc},{d.produkty[i+1].cena}
EOF
soffice --headless --convert-to xlsx szablon_b.csv
carbone-render szablon_b.xlsx dane.json wynik_b_xlsx.xlsx
mkdir -p _sprawdz_b_xlsx && cd _sprawdz_b_xlsx
unzip -o -q ../wynik_b_xlsx.xlsx
ls xl/worksheets/
grep -o "Licencja Nexus[^<]*\|Wdrozenie[^<]*\|Wsparcie[^<]*" xl/worksheets/sheet1.xml xl/sharedStrings.xml 2>/dev/null
cd ..
