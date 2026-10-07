#!/bin/bash
set -x
BASE=~/tmp/skille-proby/carbone-render
mkdir -p "$BASE"
cd "$BASE"

# --- dane JSON ---
cat > dane.json << 'EOF'
{
  "tytul": "Raport sprzedazy - wrzesien 2026",
  "data": "2026-09-28",
  "klient": {
    "nazwa": "Studio Przyklad Sp. z o.o.",
    "adres": { "miasto": "Gdansk", "ulica": "Dluga 12" }
  },
  "aktywny": true,
  "produkty": [
    { "nazwa": "Licencja Nexus - pakiet Start", "ilosc": 2, "cena": 1499.9 },
    { "nazwa": "Wdrozenie i konfiguracja", "ilosc": 1, "cena": 3200 },
    { "nazwa": "Wsparcie techniczne - miesiac", "ilosc": 3, "cena": 450.5 }
  ]
}
EOF

# --- szablon markdown z tagami Carbone ---
cat > szablon.md << 'EOF'
# {d.tytul}

Klient: {d.klient.nazwa}, miasto: {d.klient.adres.miasto}

Data raportu: {d.data:formatD(DD/MM/YYYY)} ({d.data:formatD(D MMMM YYYY)})

Status klienta: {d.aktywny:ifEQ(true):show(Aktywny):elseShow(Nieaktywny)}

Pole spoza danych (test brakujacej wartosci): [{d.brakujace_pole}]

| Produkt | Ilosc | Cena |
|---|---|---|
| {d.produkty[i].nazwa} | {d.produkty[i].ilosc} | {d.produkty[i].cena:formatC()} |

Koniec raportu.
EOF

echo "=== pandoc: markdown -> docx ==="
pandoc szablon.md -o szablon.docx
ls -la szablon.docx

echo "=== pandoc: markdown -> odt ==="
pandoc szablon.md -o szablon.odt
ls -la szablon.odt

echo "=== sprawdzenie ze tagi Carbone przetrwaly w document.xml (docx) ==="
mkdir -p _sprawdz_docx && cd _sprawdz_docx && unzip -o -q ../szablon.docx word/document.xml && grep -c "{d\." word/document.xml; cd ..

echo "=== CSV -> XLSX przez LibreOffice headless (dla szablonu arkusza) ==="
cat > szablon.csv << 'EOF'
Produkt,Ilosc,Cena
{d.produkty[i].nazwa},{d.produkty[i].ilosc},{d.produkty[i].cena:formatC()}
EOF
soffice --headless --convert-to xlsx szablon.csv 2>&1 | tail -5
ls -la szablon.xlsx
