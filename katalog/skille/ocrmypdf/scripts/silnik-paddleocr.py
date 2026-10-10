# skill: ocrmypdf
# danaco-id: danaco-id-0423
# program: ocrmypdf
# plik: scripts/silnik-paddleocr.py
#
# Wtyczka ocrmypdf: zamiast Tesseract warstwę tekstu rozpoznaje paddleocr (PP-OCRv6, CPU). Wynik wraca do ocrmypdf jako hOCR,
# więc zostają PDF/A, --sidecar, --pages i reszta opcji. Linie z paddleocr dostają ramki słów proporcjonalnie do liczby znaków.
# Użycie: ocrmypdf --plugin $SKILL_DIR/scripts/silnik-paddleocr.py --pdf-renderer hocr -l pol --jobs 1 we.pdf wy.pdf
# PADDLE_TEKSTY=KATALOG zapisuje tekst każdej strony jako strona-N.txt (sidecar ocrmypdf przy --pages skleja pominięte strony w jeden wpis).
# --jobs 1: modele paddleocr ładują się przy każdej stronie; strony równolegle tylko przy wolnych rdzeniach (PADDLE_WATKI wątków na stronę).
import html
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from ocrmypdf import hookimpl
from ocrmypdf.pluginspec import OcrEngine, OrientationConfidence
from PIL import Image

PARAMETRY = [
    "--lang", "pl", "--enable_mkldnn", "False",
    "--use_doc_orientation_classify", "False", "--use_doc_unwarping", "False",
]


def hocr_z_linii(teksty, ramki, pewnosci, szerokosc, wysokosc, nazwa):
    wiersze = []
    for tekst, (x0, y0, x1, y1), pewnosc in zip(teksty, ramki, pewnosci):
        slowa = tekst.split()
        if not slowa:
            continue
        znaki = sum(len(s) for s in slowa) + len(slowa) - 1
        szerokosc_znaku = (x1 - x0) / max(znaki, 1)
        kursor, hocr_slowa = x0, []
        for slowo in slowa:
            koniec = kursor + len(slowo) * szerokosc_znaku
            hocr_slowa.append(
                f"<span class='ocrx_word' title='bbox {int(kursor)} {int(y0)} {int(koniec)} {int(y1)}; "
                f"x_wconf {int(pewnosc * 100)}'>{html.escape(slowo)}</span>"
            )
            kursor = koniec + szerokosc_znaku
        wiersze.append(
            f"<span class='ocr_line' title='bbox {int(x0)} {int(y0)} {int(x1)} {int(y1)}; baseline 0 0'>"
            + " ".join(hocr_slowa) + "</span>"
        )
    return (
        "<?xml version='1.0' encoding='UTF-8'?><html xmlns='http://www.w3.org/1999/xhtml'><body>"
        f"<div class='ocr_page' title='image \"{nazwa}\"; bbox 0 0 {szerokosc} {wysokosc}; ppageno 0'>"
        "<div class='ocr_carea'><p class='ocr_par'>" + "".join(wiersze) + "</p></div></div></body></html>"
    )


class SilnikPaddleocr(OcrEngine):
    @staticmethod
    def version():
        return subprocess.run(["paddleocr", "--version"], capture_output=True, text=True).stdout.strip()

    @staticmethod
    def creator_tag(options):
        return f"paddleocr {SilnikPaddleocr.version()}"

    def __str__(self):
        return f"paddleocr {self.version()}"

    @staticmethod
    def languages(options):
        return {"pol", "eng"}

    @staticmethod
    def get_orientation(input_file, options):
        return OrientationConfidence(angle=0, confidence=0.0)

    @staticmethod
    def generate_hocr(input_file, output_hocr, output_text, options):
        watki = os.environ.get("PADDLE_WATKI", "4")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as roboczy:
            polecenie = ["paddleocr", "ocr", "-i", str(input_file), *PARAMETRY, "--cpu_threads", watki, "--save_path", roboczy]
            wynik = subprocess.run(polecenie, capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": watki})
            plik = Path(roboczy) / f"{Path(input_file).stem}_res.json"
            if wynik.returncode != 0 or not plik.exists():
                raise RuntimeError(f"paddleocr zakończył się kodem {wynik.returncode}: {wynik.stderr[-400:]}")
            dane = json.loads(plik.read_text(encoding="utf-8"))
        with Image.open(input_file) as obraz:
            szerokosc, wysokosc = obraz.size
        teksty = dane["rec_texts"]
        Path(output_hocr).write_text(
            hocr_z_linii(teksty, dane["rec_boxes"], dane["rec_scores"], szerokosc, wysokosc, Path(input_file).name),
            encoding="utf-8",
        )
        tekst = "\n".join(teksty) + "\n"
        Path(output_text).write_text(tekst, encoding="utf-8")
        katalog_tekstow = os.environ.get("PADDLE_TEKSTY")
        numer = re.match(r"\d+", Path(input_file).stem)
        if katalog_tekstow and numer:
            (Path(katalog_tekstow) / f"strona-{int(numer.group())}.txt").write_text(tekst, encoding="utf-8")

    @staticmethod
    def generate_pdf(input_file, output_pdf, output_text, options):
        raise NotImplementedError("silnik paddleocr działa z --pdf-renderer hocr")


@hookimpl
def get_ocr_engine():
    return SilnikPaddleocr()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocrmypdf` · danaco-id-0423 · plik `scripts/silnik-paddleocr.py`
