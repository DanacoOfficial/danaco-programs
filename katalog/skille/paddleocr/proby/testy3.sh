#!/bin/bash
P=/danaco/nexus/skille-robocze/paddleocr/proby
cd "$P"; mkdir -p sb/tmp out
export HOME=$P/sb TMPDIR=$P/sb/tmp LC_NUMERIC=C
t() { local n=$1; shift; local s=$(date +%s.%N); "$@" > out/$n.log 2>&1; local k=$?; printf '### %s kod=%s czas=%.1fs\n' "$n" "$k" "$(echo "$(date +%s.%N) - $s" | bc)"; }
t p21_doc2md paddleocr doc2md -i oferta.docx -q
t p22_rec paddleocr text_recognition -i wiersz.png --model_name PP-OCRv6_medium_rec --enable_mkldnn False
t p23_det paddleocr text_detection -i faktura-test.png --model_name PP-OCRv6_medium_det --enable_mkldnn False
t p24_structure paddleocr pp_structurev3 -i faktura-test.png --enable_mkldnn False
