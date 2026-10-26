#!/usr/bin/env python3
# skill: rapidocr
# danaco-id: danaco-id-0446
# program: rapidocr
# plik: scripts/ocr_jsonl.py
"""OCR wielu obrazów RapidOCR jednym ładowaniem modeli: jeden rekord JSON na linię tekstu.

Użycie (interpreter środowiska dokumentów, w którym jest rapidocr):
  /danaco-nexus/danaco-programs/documents/python-dokumenty/srodowisko/bin/python ocr_jsonl.py OBRAZ… [--watki 4] [--prog 0.5]
Rekord: {"plik", "tekst", "pewnosc", "ramka": [x1, y1, x2, y2]}. Wynik CLI rapidocr to zrzut obiektu
Pythona, dlatego do skryptów służy ten plik. Liczba wątków ONNX Runtime domyślnie 4.
"""
import argparse
import json
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("obrazy", nargs="+")
    parser.add_argument("--watki", type=int, default=4)
    parser.add_argument("--prog", type=float, default=0.0)
    opcje = parser.parse_args()
    from rapidocr import RapidOCR
    silnik = RapidOCR(params={"EngineConfig.onnxruntime.intra_op_num_threads": opcje.watki})
    for obraz in opcje.obrazy:
        wynik = silnik(obraz)
        if wynik.txts is None:
            print(f"{obraz}: brak tekstu", file=sys.stderr)
            continue
        for tekst, pewnosc, ramka in zip(wynik.txts, wynik.scores, wynik.boxes):
            if pewnosc < opcje.prog:
                continue
            xs, ys = [p[0] for p in ramka], [p[1] for p in ramka]
            print(json.dumps({"plik": Path(obraz).name, "tekst": tekst, "pewnosc": round(float(pewnosc), 3),
                              "ramka": [int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))]},
                             ensure_ascii=False))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rapidocr` · danaco-id-0446 · plik `scripts/ocr_jsonl.py`
