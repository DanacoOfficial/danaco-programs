#!/bin/bash
BASE=~/tmp/skille-proby/carbone-render
cd "$BASE"

echo "=== A) brak pliku szablonu ==="
carbone-render nieistnieje.docx dane.json wynik-a.pdf
echo "kod wyjscia: $?"

echo "=== B) niepoprawny JSON (blad skladni) ==="
echo '{ "tytul": "test", }' > zle.json
carbone-render szablon.docx zle.json wynik-b.pdf
echo "kod wyjscia: $?"

echo "=== C) zagniezdzony obiekt calkowicie nieobecny w danych ==="
cat > dane-niepelne.json << 'EOF'
{ "tytul": "Test niepelnych danych" }
EOF
carbone-render szablon.docx dane-niepelne.json wynik-c.pdf
echo "kod wyjscia: $?"
pdftotext -layout wynik-c.pdf - 2>/dev/null | head -10

echo "=== D) nieobslugiwany/zly format wyjsciowy (rozszerzenie) ==="
carbone-render szablon.docx dane.json wynik-d.dziwny
echo "kod wyjscia: $?"
ls -la wynik-d.dziwny 2>&1

echo "=== E) niepoprawna nazwa formattera w tagu ==="
mkdir -p _zly_formatter
python3 << 'PYEOF'
import zipfile
content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>'''
rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''
document = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:body><w:p><w:r><w:t>{d.tytul:formatterKtoryNieIstnieje()}</w:t></w:r></w:p></w:body>
</w:document>'''
with zipfile.ZipFile('_zly_formatter/zly.docx', 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', content_types)
    z.writestr('_rels/.rels', rels)
    z.writestr('word/document.xml', document)
PYEOF
carbone-render _zly_formatter/zly.docx dane.json wynik-e.pdf
echo "kod wyjscia: $?"

echo "=== F) konwersja walutowa bez zdefiniowanych kursow (convCurr do EUR) ==="
mkdir -p _walutowy
python3 << 'PYEOF'
import zipfile
content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>'''
rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''
document = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:body><w:p><w:r><w:t>Cena PLN: {d.cena:formatC()} / probna konwersja EUR: {d.cena:convCurr(EUR):formatC()}</w:t></w:r></w:p></w:body>
</w:document>'''
with zipfile.ZipFile('_walutowy/waluta.docx', 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', content_types)
    z.writestr('_rels/.rels', rels)
    z.writestr('word/document.xml', document)
PYEOF
echo '{"cena": 1000}' > dane-cena.json
carbone-render _walutowy/waluta.docx dane-cena.json wynik-f.pdf
echo "kod wyjscia: $?"
pdftotext -layout wynik-f.pdf - 2>/dev/null
