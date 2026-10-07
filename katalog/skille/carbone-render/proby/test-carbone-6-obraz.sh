#!/bin/bash
set -x
BASE=~/tmp/skille-proby/carbone-render
cd "$BASE"

# male realne zdjecie testowe + jego wersja base64 do wstrzykniecia jako dana
magick -size 60x40 xc:"#1a2b6d" oryginal.png
python3 << 'PYEOF'
import base64
with open('oryginal.png', 'rb') as f:
    b64 = base64.b64encode(f.read()).decode('ascii')
with open('oryginal_b64.txt', 'w') as f:
    f.write('data:image/png;base64,' + b64)
print("dlugosc base64:", len(b64))
PYEOF

python3 << 'PYEOF'
import zipfile

content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="png" ContentType="image/png"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>'''

rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

doc_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId100" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image1.png"/>
</Relationships>'''

document = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
 xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
 xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<w:body>
<w:p><w:r><w:t>Logo firmy ponizej:</w:t></w:r></w:p>
<w:p><w:r><w:drawing>
<wp:inline distT="0" distB="0" distL="0" distR="0">
<wp:extent cx="571500" cy="381000"/>
<wp:docPr id="1" name="Obraz1" descr="{d.zdjecie}"/>
<wp:cNvGraphicFramePr/>
<a:graphic>
<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
<pic:pic>
<pic:nvPicPr>
<pic:cNvPr id="0" name="Obraz1" descr="{d.zdjecie}"/>
<pic:cNvPicPr/>
</pic:nvPicPr>
<pic:blipFill>
<a:blip r:embed="rId100"/>
<a:stretch><a:fillRect/></a:stretch>
</pic:blipFill>
<pic:spPr>
<a:xfrm><a:off x="0" y="0"/><a:ext cx="571500" cy="381000"/></a:xfrm>
<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
</pic:spPr>
</pic:pic>
</a:graphicData>
</a:graphic>
</wp:inline>
</w:drawing></w:r></w:p>
<w:p><w:r><w:t>Koniec.</w:t></w:r></w:p>
</w:body>
</w:document>'''

with zipfile.ZipFile('obrazek-szablon.docx', 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', content_types)
    z.writestr('_rels/.rels', rels)
    z.writestr('word/document.xml', document)
    z.writestr('word/_rels/document.xml.rels', doc_rels)
    z.write('oryginal.png', 'word/media/image1.png')
print("zapisano obrazek-szablon.docx")
PYEOF

python3 -c "
import json
b64 = open('oryginal_b64.txt').read()
json.dump({'zdjecie': b64}, open('dane-obraz.json','w'))
print('dane-obraz.json zapisany, dlugosc pola:', len(b64))
"

echo "=== render szablonu z obrazkiem ==="
carbone-render obrazek-szablon.docx dane-obraz.json obrazek-wynik.docx
echo "kod: $?"
ls -la obrazek-wynik.docx

echo "=== czy obraz w wyniku rozni sie od oryginalu wstawionego jako placeholder (podmiana zaszla) ==="
mkdir -p _sprawdz_obraz && cd _sprawdz_obraz
unzip -o -q ../obrazek-wynik.docx
ls -la word/media/ 2>&1
for f in word/media/*; do echo "$f:"; file "$f"; done
cd ..

echo "=== rowniez probka pdf ==="
carbone-render obrazek-szablon.docx dane-obraz.json obrazek-wynik.pdf
ls -la obrazek-wynik.pdf
