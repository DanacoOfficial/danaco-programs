#!/bin/sh
# skill: zint
# danaco-id: danaco-id-0626
# program: zint
# plik: scripts/odczytaj-kody.sh
# Odczytuje kody z plików PNG biblioteką zxing-cpp (python-formaty): także DataMatrix, GS1, Aztec
# i PDF417, których zbarimg nie zna. Wypisuje „plik<TAB>rodzaj<TAB>treść”; kod 4, gdy w którymś
# pliku nie znaleziono żadnego kodu.
# Użycie: odczytaj-kody.sh kod1.png [kod2.png ...]
set -eu
[ $# -ge 1 ] || { echo "użycie: $0 kod.png [kod2.png ...]" >&2; exit 2; }
exec python-formaty -c '
import sys
import zxingcpp
from PIL import Image
brak = 0
for plik in sys.argv[1:]:
    kody = zxingcpp.read_barcodes(Image.open(plik).convert("RGB"))
    if not kody:
        print(f"{plik}\tbrak-odczytu\t", flush=True)
        brak = 1
    for k in kody:
        print(f"{plik}\t{k.format}\t{k.text}")
sys.exit(4 if brak else 0)
' "$@"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zint` · danaco-id-0626 · plik `scripts/odczytaj-kody.sh`
