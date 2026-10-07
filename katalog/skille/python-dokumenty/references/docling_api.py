# Docling w Pythonie: PDF bez OCR, tabele jako DataFrame, nagłówki z poziomami.
import sys, time
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
opcje = PdfPipelineOptions(do_ocr=False, do_table_structure=True)
konw = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opcje)})
t = time.time(); wynik = konw.convert(sys.argv[1]); dok = wynik.document
print("status:", wynik.status.name, "stron:", len(dok.pages), "czas: %.1f s" % (time.time() - t))
for i, tab in enumerate(dok.tables, 1):
    df = tab.export_to_dataframe(doc=dok)
    print(f"tabela {i}: {df.shape[0]}x{df.shape[1]}", list(df.columns))
for elem, poziom in dok.iterate_items():
    if elem.label.value in ("title", "section_header"):
        print("nagłówek", getattr(elem, "level", None), elem.text)
