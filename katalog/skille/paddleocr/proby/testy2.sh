#!/bin/bash
P=/danaco/nexus/skille-robocze/paddleocr/proby
cd "$P"; mkdir -p sb/tmp out
export HOME=$P/sb TMPDIR=$P/sb/tmp LC_NUMERIC=C
F="--lang pl --enable_mkldnn False --use_doc_orientation_classify False --use_doc_unwarping False --use_textline_orientation False"
t() { local n=$1; shift; local s=$(date +%s.%N); "$@" > out/$n.log 2>&1; local k=$?; printf '### %s kod=%s czas=%.1fs\n' "$n" "$k" "$(echo "$(date +%s.%N) - $s" | bc)"; }
t p15_obrot90 paddleocr ocr -i obrocony.png $F
t p16_obrot180 paddleocr ocr -i do-gory-nogami.png $F
t p17_textline_orient paddleocr ocr -i do-gory-nogami.png --lang pl --enable_mkldnn False --use_doc_orientation_classify False --use_doc_unwarping False --use_textline_orientation True
t p18_api python-paddleocr -c '
from paddleocr import PaddleOCR
ocr = PaddleOCR(lang="pl", enable_mkldnn=False, use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
for r in ocr.predict("faktura-test.png"):
    d = r.json["res"]
    for t, s in zip(d["rec_texts"], d["rec_scores"]):
        print(f"{s:.3f}\t{t}")
'
t p19_obrot_magick bash -c "magick obrocony.png -rotate -90 out/wyprostowany.png && paddleocr ocr -i out/wyprostowany.png $F"
t p20_tesseract tesseract faktura-test.png stdout -l pol
