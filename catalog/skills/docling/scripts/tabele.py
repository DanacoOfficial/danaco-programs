#!/danaco-nexus/danaco-programs/documents/python-dokumenty/srodowisko/bin/python
# skill: docling
# danaco-id: danaco-id-0392
# program: docling
# plik: scripts/tabele.py
"""Wyciąga tabele z PDF przez API Docling (bez OCR) i wypisuje nagłówki z poziomami.

Użycie: tabele.py PLIK.pdf [KATALOG_CSV]
Z KATALOG_CSV zapisuje każdą tabelę jako tabela-N.csv (UTF-8, separator ;).
Liczby w tabelach zostają tekstem (np. „1 200,00 zł”) — konwersję robi się świadomie po odczycie.
"""
import os
import sys

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("użycie: tabele.py PLIK.pdf [KATALOG_CSV]")
    opcje = PdfPipelineOptions(do_ocr=False, do_table_structure=True)
    konwerter = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opcje)})
    wynik = konwerter.convert(sys.argv[1])
    dok = wynik.document
    print(f"status: {wynik.status.name}, stron: {len(dok.pages)}")
    katalog = sys.argv[2] if len(sys.argv) == 3 else None
    if katalog:
        os.makedirs(katalog, exist_ok=True)
    for nr, tabela in enumerate(dok.tables, 1):
        df = tabela.export_to_dataframe(doc=dok)
        print(f"tabela {nr}: {df.shape[0]}x{df.shape[1]} kolumny={list(df.columns)}")
        if katalog:
            df.to_csv(os.path.join(katalog, f"tabela-{nr}.csv"), sep=";", index=False)
    for element, _ in dok.iterate_items():
        if element.label.value in ("title", "section_header"):
            print(f"nagłówek poziom={getattr(element, 'level', None)}: {element.text}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `docling` · danaco-id-0392 · plik `scripts/tabele.py`
