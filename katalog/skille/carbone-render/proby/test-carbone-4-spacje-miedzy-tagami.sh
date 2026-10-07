#!/bin/bash
set -x
BASE=~/tmp/skille-proby/carbone-render
cd "$BASE"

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
<w:body>
<w:p><w:r><w:t xml:space="preserve">Trzy osobne tagi: {d.data:formatD(D)} {d.data:formatD(MMMM)} {d.data:formatD(YYYY)}</w:t></w:r></w:p>
</w:body>
</w:document>'''

with zipfile.ZipFile('recznie2.docx', 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', content_types)
    z.writestr('_rels/.rels', rels)
    z.writestr('word/document.xml', document)
print("zapisano recznie2.docx")
PYEOF

carbone-render recznie2.docx dane.json recznie2-wynik.pdf
pdftotext -layout recznie2-wynik.pdf -
