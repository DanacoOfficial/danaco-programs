#!/bin/bash
P=/danaco/nexus/skille-robocze/paddleocr/proby
cd "$P"; mkdir -p sb/tmp out
export HOME=$P/sb TMPDIR=$P/sb/tmp LC_NUMERIC=C
V6="--text_detection_model_name PP-OCRv6_medium_det --text_recognition_model_name PP-OCRv6_medium_rec"
t() { local n=$1; shift; local s=$(date +%s.%N); "$@" > out/$n.log 2>&1; local k=$?; printf '### %s kod=%s czas=%.1fs\n' "$n" "$k" "$(echo "$(date +%s.%N) - $s" | bc)"; }
t r01_orient_jawnie paddleocr ocr -i do-gory-nogami.png --lang pl --enable_mkldnn False --use_doc_orientation_classify True --use_doc_unwarping False --use_textline_orientation False --save_path out/r01
t r02_skan_bez_unwarp paddleocr ocr -i skan-krzywy.jpg --lang pl --enable_mkldnn False --use_doc_unwarping False --save_path out/r02
t r03_a4_struct paddleocr pp_structurev3 -i dok/a4-150dpi.png --enable_mkldnn False $V6 --use_doc_unwarping False --save_path out/r03
t r04_api python-paddleocr -c '
from paddleocr import PPStructureV3
p = PPStructureV3(text_detection_model_name="PP-OCRv6_medium_det", text_recognition_model_name="PP-OCRv6_medium_rec",
                  enable_mkldnn=False, use_doc_unwarping=False, use_formula_recognition=False, use_seal_recognition=False, use_chart_recognition=False)
for r in p.predict("dok/faktura-ramki.png"):
    r.save_to_markdown("out/r04")
    md = r.markdown
    print(md["markdown_texts"][:300])
'
t r05_api_ocr_domyslny python-paddleocr -c '
from paddleocr import PaddleOCR
ocr = PaddleOCR(lang="pl", enable_mkldnn=False)
for r in ocr.predict("obrocony90.png"):
    d = r.json["res"]; print(d["doc_preprocessor_res"]["angle"], d["rec_texts"])
'
