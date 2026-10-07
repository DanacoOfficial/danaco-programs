#!/bin/bash
# Seria prob paddleocr / python-paddleocr w symulowanej piaskownicy (HOME i TMPDIR w proby/).
P=/danaco/nexus/skille-robocze/paddleocr/proby
cd "$P"
rm -rf sb out; mkdir -p sb/tmp out
export HOME=$P/sb TMPDIR=$P/sb/tmp
F="--lang pl --enable_mkldnn False --use_doc_orientation_classify False --use_doc_unwarping False --use_textline_orientation False"
t() { local n=$1; shift; local s=$(date +%s.%N); "$@" > out/$n.log 2>&1; local k=$?; printf '### %s kod=%s czas=%.1fs\n' "$n" "$k" "$(echo "$(date +%s.%N) - $s" | bc)"; }

# 1. bez --save_path: czy pobiera czcionke? (tylko wypis na ekran)
t p01_bez_zapisu paddleocr ocr -i tekst-pl.png $F
# 2. zapis wynikow z lokalna czcionka (bez pobierania simfang.ttf)
t p02_lokalna_czcionka env PADDLE_PDX_LOCAL_FONT_FILE_PATH=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf paddleocr ocr -i faktura-test.png $F --save_path out/p02
# 3. krzywy, zaszumiony skan JPG
t p03_skan env PADDLE_PDX_LOCAL_FONT_FILE_PATH=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf paddleocr ocr -i skan-krzywy.jpg $F --save_path out/p03
# 4. drobny tekst: domyslnie i z wiekszym limit_side_len
t p04a_drobny paddleocr ocr -i drobny.png $F
t p04b_drobny paddleocr ocr -i drobny.png $F --text_det_limit_side_len 960 --text_det_limit_type min
# 5. baner jasny na ciemnym
t p05_baner paddleocr ocr -i baner.png $F
# 6. PDF dwustronicowy
t p06_pdf env PADDLE_PDX_LOCAL_FONT_FILE_PATH=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf paddleocr ocr -i dwie-strony.pdf $F --save_path out/p06
# 7. katalog wsadowy
t p07_katalog env PADDLE_PDX_LOCAL_FONT_FILE_PATH=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf paddleocr ocr -i wsad $F --save_path out/p07
# 8. lang en na polskim tekscie
t p08_lang_en paddleocr ocr -i tekst-pl.png --lang en --enable_mkldnn False --use_doc_orientation_classify False --use_doc_unwarping False --use_textline_orientation False
# 9. prog pewnosci
t p09_prog paddleocr ocr -i skan-krzywy.jpg $F --text_rec_score_thresh 0.9
# 10. enable_mkldnn True (domyslne) - czy dziala
t p10_mkldnn paddleocr ocr -i tekst-pl.png --lang pl --use_doc_orientation_classify False --use_doc_unwarping False --use_textline_orientation False
# 11. skrypt python-paddleocr, wiele plikow, jedno ladowanie modeli
t p11_skrypt python-paddleocr ../scripts/ocr_tekst.py wsad skan-krzywy.jpg dwie-strony.pdf --wyjscie out/p11
# 12. skrypt, tryb jsonl
t p12_jsonl python-paddleocr ../scripts/ocr_tekst.py faktura-test.png --jsonl
# 13. slowa z ramkami (return_word_box)
t p13_slowa paddleocr ocr -i faktura-test.png $F --return_word_box True
# 14. device cpu jawnie + watki
t p14_watki paddleocr ocr -i faktura-test.png $F --device cpu --cpu_threads 4
echo "### HOME po probach:"; find "$HOME" -maxdepth 3 -not -path "*/tmp/*" | head -30
echo "### TMPDIR:"; du -sh "$TMPDIR"/* 2>/dev/null; ls "$TMPDIR/paddlex-cache" 2>/dev/null
