#!/bin/bash
# Seria prob easyocr w symulowanej piaskownicy (HOME i TMPDIR w proby/).
P=/danaco/nexus/skille-robocze/easyocr/proby
cd "$P"
rm -rf sb out; mkdir -p sb/tmp out
export HOME=$P/sb TMPDIR=$P/sb/tmp
M="--model_storage_directory /danaco-nexus/danaco-programs/modele/docling/EasyOcr --download_enabled False --gpu False"
PY=/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python
t() { local n=$1; shift; local s=$(date +%s.%N); "$@" > out/$n.log 2>&1; local k=$?; printf '### %s kod=%s czas=%.1fs\n' "$n" "$k" "$(echo "$(date +%s.%N) - $s" | bc)"; }

t e01_prosty easyocr -l pl en -f tekst-pl.png $M
t e02_detail0 easyocr -l pl en -f faktura-test.png $M --detail 0
t e03_akapit easyocr -l pl en -f faktura-test.png $M --detail 0 --paragraph True
t e04_json easyocr -l pl en -f faktura-test.png $M --output_format json
t e05_skan easyocr -l pl en -f skan-krzywy.jpg $M --detail 1
t e06_drobny easyocr -l pl en -f drobny.png $M --detail 0
t e07_drobny_mag easyocr -l pl en -f drobny.png $M --detail 0 --mag_ratio 2
t e08_baner easyocr -l pl en -f baner.png $M --detail 1
t e09_obrot_bez easyocr -l pl en -f obrocony.png $M --detail 0
t e10_obrot_info easyocr -l pl en -f obrocony.png $M --detail 0 --rotation_info 90 270
t e11_allowlist easyocr -l en -f cyfry.png $M --detail 0 --allowlist "0123456789-"
t e12_cyfry_zwykle easyocr -l pl en -f cyfry.png $M --detail 0
t e13_tylko_en easyocr -l en -f tekst-pl.png $M --detail 0
t e14_cyrylica easyocr -l ru en -f tekst-pl.png $M --detail 0
t e15_beam easyocr -l pl en -f skan-krzywy.jpg $M --detail 0 --decoder beamsearch --beamWidth 5
t e16_bez_modeli easyocr -l pl en -f tekst-pl.png --gpu False --download_enabled False
t e17_skrypt env EASYOCR_WATKI=8 $PY ../scripts/easyocr_tekst.py tekst-pl.png faktura-test.png skan-krzywy.jpg baner.png --wyjscie out/e17
t e18_skrypt_jsonl $PY ../scripts/easyocr_tekst.py faktura-test.png --jsonl
t e19_workers easyocr -l pl en -f faktura-test.png $M --detail 0 --quantize False
echo "### HOME po probach:"; find "$HOME" -maxdepth 3 -not -path "*/tmp*" | head
echo "### .easyocr-siec:"; ls -la .easyocr-siec 2>&1
echo "### TMPDIR:"; du -sh "$TMPDIR"/* 2>/dev/null
