#!/usr/bin/env python3
# skill: python-formaty
# danaco-id: danaco-id-0439
# program: python-formaty
# plik: scripts/docx_proba.py
"""Minimalny poprawny DOCX z podanych akapitów (do prób porównania wersji bez Worda i pandoc).

Użycie: docx_proba.py WYNIK.docx "akapit pierwszy" ["akapit drugi" …]
"""
import sys
import zipfile
from xml.sax.saxutils import escape

TYPY = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '</Types>')
RELACJE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
           '<Relationship Id="rId1" Target="word/document.xml" '
           'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"/>'
           '</Relationships>')


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    akapity = "".join(f'<w:p><w:r><w:t xml:space="preserve">{escape(a)}</w:t></w:r></w:p>' for a in sys.argv[2:])
    dokument = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                f'<w:body>{akapity}</w:body></w:document>')
    with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED) as archiwum:
        archiwum.writestr("[Content_Types].xml", TYPY)
        archiwum.writestr("_rels/.rels", RELACJE)
        archiwum.writestr("word/document.xml", dokument)
    print(f"zapisano {sys.argv[1]}: {len(sys.argv) - 2} akapity")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-formaty` · danaco-id-0439 · plik `scripts/docx_proba.py`
