#!/bin/bash
# Aktualizacja: pelny zestaw modeli, pp_structurev3, doc2md. HOME i TMPDIR w proby/.
P=/danaco/nexus/skille-robocze/paddleocr/proby
cd "$P"; rm -rf out; mkdir -p sb/tmp out
export HOME=$P/sb TMPDIR=$P/sb/tmp LC_NUMERIC=C
F3="--use_doc_orientation_classify False --use_doc_unwarping False --use_textline_orientation False"
V6="--text_detection_model_name PP-OCRv6_medium_det --text_recognition_model_name PP-OCRv6_medium_rec"
t() { local n=$1; shift; local s=$(date +%s.%N); "$@" > out/$n.log 2>&1; local k=$?; printf '### %s kod=%s czas=%.1fs\n' "$n" "$k" "$(echo "$(date +%s.%N) - $s" | bc)"; }

# OCR domyslny (z orientacja i prostowaniem) vs z trzema flagami - czas i wynik
t q01_domyslny paddleocr ocr -i tekst-pl.png --lang pl --enable_mkldnn False
t q02_flagi paddleocr ocr -i tekst-pl.png --lang pl --enable_mkldnn False $F3
t q03_skan_domyslny paddleocr ocr -i skan-krzywy.jpg --lang pl --enable_mkldnn False --save_path out/q03
t q04_skan_flagi paddleocr ocr -i skan-krzywy.jpg --lang pl --enable_mkldnn False $F3 --save_path out/q04
t q05_strona_domyslny paddleocr ocr -i dok/faktura-ramki.png --lang pl --enable_mkldnn False --save_path out/q05
t q06_strona_flagi paddleocr ocr -i dok/faktura-ramki.png --lang pl --enable_mkldnn False $F3 --save_path out/q06
# obroty: orientacja strony powinna naprawic 180
t q07_obrot180_domyslny paddleocr ocr -i do-gory-nogami.png --lang pl --enable_mkldnn False --save_path out/q07
t q08_obrot90_domyslny paddleocr ocr -i obrocony90.png --lang pl --enable_mkldnn False --save_path out/q08
t q09_tylko_orientacja paddleocr ocr -i do-gory-nogami.png --lang pl --enable_mkldnn False --use_doc_unwarping False --use_textline_orientation False --save_path out/q09
# bez sieci
t q10_offline unshare -rn paddleocr ocr -i tekst-pl.png --lang pl --enable_mkldnn False
# czcionka z nakladki: --save_path bez pobierania
t q11_czcionka paddleocr ocr -i tekst-pl.png --lang pl --enable_mkldnn False $F3 --save_path out/q11
# PP-StructureV3: domyslne modele OCR vs PP-OCRv6
t q12_struct_domyslny paddleocr pp_structurev3 -i dok/faktura-ramki.png --enable_mkldnn False --save_path out/q12
t q13_struct_v6 paddleocr pp_structurev3 -i dok/faktura-ramki.png --enable_mkldnn False $V6 --save_path out/q13
t q14_struct_bez_ramek paddleocr pp_structurev3 -i dok/faktura-bez-ramek.png --enable_mkldnn False $V6 --save_path out/q14
t q15_struct_szybko paddleocr pp_structurev3 -i dok/faktura-ramki.png --enable_mkldnn False $V6 $F3 --use_formula_recognition False --use_seal_recognition False --use_chart_recognition False --save_path out/q15
t q16_struct_pdf paddleocr pp_structurev3 -i dok/faktura-ramki.pdf --enable_mkldnn False $V6 $F3 --save_path out/q16
# doc2md
t q17_doc2md_lo paddleocr doc2md -i dok/faktura.docx -o out/faktura-docx.md
t q18_doc2md_pandoc paddleocr doc2md -i dok/oferta-pandoc.docx -o out/oferta.md
t q19_doc2md_xlsx paddleocr doc2md -i dok/cennik.xlsx
t q20_doc2md_formaty paddleocr doc2md --formats
echo "### HOME:"; find "$HOME" -maxdepth 3 -not -path "*/tmp*" | head
echo "### fonts:"; ls "$TMPDIR/paddlex-cache/fonts" 2>&1
