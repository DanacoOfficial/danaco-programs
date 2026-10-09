#!/bin/bash
P=/danaco/nexus/skille-robocze/easyocr/proby
cd "$P"; mkdir -p sb/tmp out
export HOME=$P/sb TMPDIR=$P/sb/tmp LC_NUMERIC=C PYTHONWARNINGS=ignore
M="--model_storage_directory /danaco-nexus/danaco-programs/modele/docling/EasyOcr --gpu False"
PY=/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python
t() { local n=$1; shift; local s=$(date +%s.%N); "$@" > out/$n.log 2>&1; local k=$?; printf '### %s kod=%s czas=%.1fs\n' "$n" "$k" "$(echo "$(date +%s.%N) - $s" | bc)"; }
t e20_pobieranie_wylaczone easyocr -l ru en -f tekst-pl.png $M --download_enabled "" --detail 0
t e21_drobny_x3 easyocr -l pl en -f drobny-x3.png $M --download_enabled "" --detail 0
t e22_rotacja_api $PY ../scripts/easyocr_tekst.py obrocony.png --rotacja 90 270
t e23_akapit_api $PY ../scripts/easyocr_tekst.py faktura-test.png --akapity
t e24_drobny_api $PY ../scripts/easyocr_tekst.py drobny-x3.png
t e25_czas_real bash -c "time easyocr -l pl en -f faktura-test.png $M --download_enabled '' --detail 0"
t e26_pl_only easyocr -l pl -f tekst-pl.png $M --download_enabled "" --detail 0
