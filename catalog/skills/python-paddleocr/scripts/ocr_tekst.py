#!/usr/bin/env python3
# skill: python-paddleocr
# danaco-id: danaco-id-0441
# program: python-paddleocr
# plik: scripts/ocr_tekst.py
"""OCR wielu plikow jednym zaladowaniem modeli PaddleOCR (PP-OCRv6, CPU).

Uruchamiaj przez nakladke serwera:
  python-paddleocr ocr_tekst.py PLIK_LUB_KATALOG [...] [--wyjscie KATALOG] [--prog 0.5] [--jsonl] [--watki 4]

Dla kazdego obrazu (PNG, JPG, BMP, TIFF, WebP) i kazdej strony PDF wypisuje tekst
w kolejnosci czytania (z gory na dol, w wierszu od lewej). --wyjscie zapisuje obok
plik .txt z tekstem i .json z pelnym wynikiem PaddleOCR. --jsonl wypisuje jeden
rekord JSON na linie tekstu (tekst, pewnosc, ramka x1,y1,x2,y2) zamiast czystego tekstu.
Domyslnie: orientacja strony (0/90/180/270) i wierszy wlaczona, prostowanie UVDoc wylaczone.
"""
import argparse, json, os, sys, time
from pathlib import Path

ROZSZ = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp", ".pdf"}


def pliki(wejscia):
    for w in wejscia:
        p = Path(w)
        if p.is_dir():
            yield from sorted(x for x in p.iterdir() if x.suffix.lower() in ROZSZ)
        else:
            yield p


def kolejnosc(teksty, wyniki, ramki):
    """Sortuje linie w kolejnosc czytania: wiersze (tolerancja pol wysokosci), potem x."""
    linie = sorted(zip(teksty, wyniki, ramki), key=lambda t: (t[2][1], t[2][0]))
    wiersze, biezacy = [], []
    for l in linie:
        if biezacy:
            y0, y1 = biezacy[0][2][1], biezacy[0][2][3]
            if abs(l[2][1] - y0) > (y1 - y0) / 2:
                wiersze.append(biezacy); biezacy = []
        biezacy.append(l)
    if biezacy:
        wiersze.append(biezacy)
    return [sorted(w, key=lambda t: t[2][0]) for w in wiersze]


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("wejscie", nargs="+")
    a.add_argument("--wyjscie", help="katalog na .txt i .json")
    a.add_argument("--prog", type=float, default=0.5, help="minimalna pewnosc linii (0-1)")
    a.add_argument("--lang", default="pl")
    a.add_argument("--watki", type=int, default=4, help="watki CPU (cpu_threads), domyslnie 4")
    a.add_argument("--jsonl", action="store_true")
    a.add_argument("--szybko", action="store_true",
                   help="bez orientacji strony i wierszy (ok. 15%% szybciej, tylko proste skany)")
    a.add_argument("--prostuj", action="store_true",
                   help="prostowanie UVDoc (tylko zdjecia wygietych kartek; na plaskich skanach potrafi uciac linie)")
    o = a.parse_args()

    from paddleocr import PaddleOCR
    t0 = time.time()
    ocr = PaddleOCR(lang=o.lang, enable_mkldnn=False, use_doc_orientation_classify=not o.szybko,
                    use_doc_unwarping=o.prostuj, use_textline_orientation=not o.szybko,
                    cpu_threads=o.watki)
    print(f"[modele: {time.time() - t0:.1f} s]", file=sys.stderr)
    if o.wyjscie:
        os.makedirs(o.wyjscie, exist_ok=True)

    for plik in pliki(o.wejscie):
        t = time.time()
        for nr, wynik in enumerate(ocr.predict(str(plik))):
            r = wynik.json["res"]
            ramki = [list(map(int, b)) for b in r["rec_boxes"]]
            wiersze = kolejnosc(r["rec_texts"], r["rec_scores"], ramki)
            wiersze = [[l for l in w if l[1] >= o.prog] for w in wiersze]
            wiersze = [w for w in wiersze if w]
            nazwa = plik.stem + (f"_s{nr + 1}" if plik.suffix.lower() == ".pdf" else "")
            if o.jsonl:
                for w in wiersze:
                    for tx, sc, bx in w:
                        print(json.dumps({"plik": nazwa, "tekst": tx, "pewnosc": round(float(sc), 3),
                                          "ramka": bx}, ensure_ascii=False))
            else:
                tekst = "\n".join(" ".join(l[0] for l in w) for w in wiersze)
                print(f"== {nazwa} ==\n{tekst}")
            if o.wyjscie:
                Path(o.wyjscie, nazwa + ".txt").write_text(
                    "\n".join(" ".join(l[0] for l in w) for w in wiersze) + "\n", encoding="utf-8")
                wynik.save_to_json(os.path.join(o.wyjscie, nazwa + ".json"))
        print(f"[{plik.name}: {time.time() - t:.2f} s]", file=sys.stderr)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-paddleocr` · danaco-id-0441 · plik `scripts/ocr_tekst.py`
