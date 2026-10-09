#!/bin/bash
P=/danaco/nexus/skille-robocze/easyocr/proby
cd "$P"; mkdir -p sb/tmp out
export HOME=$P/sb TMPDIR=$P/sb/tmp LC_NUMERIC=C PYTHONWARNINGS=ignore
M="--model_storage_directory /danaco-nexus/danaco-programs/modele/docling/EasyOcr --gpu False --download_enabled ''"
PY=/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python
t() { local n=$1; shift; local s=$(date +%s.%N); "$@" > out/$n.log 2>&1; local k=$?; printf '### %s kod=%s czas=%.1fs\n' "$n" "$k" "$(echo "$(date +%s.%N) - $s" | bc)"; }
t e27_drobny_progi $PY -c '
import easyocr
r = easyocr.Reader(["pl","en"], gpu=False, model_storage_directory="/danaco-nexus/danaco-programs/modele/docling/EasyOcr", download_enabled=False, user_network_directory=".easyocr-siec", verbose=False)
for f in ["drobny.png","drobny-x3.png"]:
    for kw in [dict(), dict(text_threshold=0.5, low_text=0.3), dict(canvas_size=3000, mag_ratio=1.5)]:
        try:
            w = r.readtext(f, detail=0, **kw)
        except Exception as e:
            w = ["BLAD: " + type(e).__name__]
        print(f, kw, w)
'
t e28_obrot_magick bash -c "magick obrocony.png -rotate -90 out/prosty.png && easyocr -l pl en -f out/prosty.png --model_storage_directory /danaco-nexus/danaco-programs/modele/docling/EasyOcr --gpu False --download_enabled '' --detail 0"
t e29_szary bash -c "magick drobny.png -resize 200% -threshold 60% out/drobny-bw.png && easyocr -l pl en -f out/drobny-bw.png --model_storage_directory /danaco-nexus/danaco-programs/modele/docling/EasyOcr --gpu False --download_enabled '' --detail 0"
