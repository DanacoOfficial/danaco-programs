#!/bin/bash
# skill: ocrmypdf
# danaco-id: danaco-id-0423
# program: ocrmypdf
# plik: scripts/potok-ocr.sh
#
# Potok dla setek stron słabych skanów: (1) szybki przebieg całości Tesseractem, (2) ocena stron bez wzorca (ocena-stron.py),
# (3) ponowny OCR tylko podejrzanych stron paddleocr jako wtyczką ocrmypdf, (4) wynik: PDF/A i jeden plik tekstu (strony rozdzielone znakiem \f).
# Użycie: potok-ocr.sh WE.pdf KATALOG_WYNIKU [--prog 30] [--najgorsze N]
# Wynik w katalogu: wynik.pdf, wynik.txt, ocena.tsv; w logu liczba stron poprawionych drugim silnikiem.
set -euo pipefail
we=$(readlink -f "$1"); wy=$2; shift 2
katalog=$(dirname "$(readlink -f "$0")")
mkdir -p "$wy"; wy=$(readlink -f "$wy")
watki=${OCR_WATKI:-8}

ocrmypdf -l pol --skip-text --jobs "$watki" --sidecar "$wy/przebieg1.txt" "$we" "$wy/przebieg1.pdf" > "$wy/przebieg1.log" 2>&1 || {
  echo "przebieg 1: kod $? — $wy/przebieg1.log"; exit 1; }
strony_pdf=$(pdfinfo "$we" | awk '/^Pages/ {print $2}')
python3 "$katalog/ocena-stron.py" "$wy/przebieg1.txt" --stron "$strony_pdf" "$@" > "$wy/ocena.tsv"
strony=$(sed -n 's/^DO_POWTORKI=//p' "$wy/ocena.tsv")
if [ -z "$strony" ]; then
  cp "$wy/przebieg1.pdf" "$wy/wynik.pdf"; cp "$wy/przebieg1.txt" "$wy/wynik.txt"
  echo "powtórka: brak podejrzanych stron"; exit 0
fi
mkdir -p "$wy/teksty-paddleocr"
PADDLE_TEKSTY="$wy/teksty-paddleocr" PADDLE_WATKI=${PADDLE_WATKI:-8} ocrmypdf --plugin "$katalog/silnik-paddleocr.py" \
  --pdf-renderer hocr -l pol --redo-ocr --jobs 1 --pages "$strony" "$wy/przebieg1.pdf" "$wy/wynik.pdf" > "$wy/przebieg2.log" 2>&1 || {
  echo "przebieg 2: kod $? — $wy/przebieg2.log"; exit 1; }
python3 - "$wy" "$strony_pdf" <<'PY'
import sys
from pathlib import Path
wy, liczba = Path(sys.argv[1]), int(sys.argv[2])
strony = (wy / "przebieg1.txt").read_text(encoding="utf-8").split("\f")
strony = (strony + [""] * liczba)[:liczba]
for plik in (wy / "teksty-paddleocr").glob("strona-*.txt"):
    strony[int(plik.stem.split("-")[1]) - 1] = plik.read_text(encoding="utf-8")
(wy / "wynik.txt").write_text("\f".join(strony), encoding="utf-8")
PY
echo "powtórka paddleocr: strony $strony"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocrmypdf` · danaco-id-0423 · plik `scripts/potok-ocr.sh`
