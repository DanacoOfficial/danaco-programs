#!/bin/sh
# skill: potrace
# danaco-id: danaco-id-0593
# program: potrace
# plik: scripts/warstwy-kolorow.sh
# Wektoryzuje logo o płaskich kolorach warstwami: dla każdego koloru maska -> potrace -C kolor,
# potem jeden plik SVG. Kolory są dokładnie te podane (z księgi znaku), a tło nie staje się ścieżką.
# Użycie: warstwy-kolorow.sh wejscie.png wynik.svg '#1d4ed8' '#f59e0b' [...]
# Zmienne: FUZZ (domyślnie 12%) - tolerancja koloru przy wycinaniu maski; TURD (domyślnie 8) - plamki.
set -eu
[ $# -ge 3 ] || { echo "użycie: $0 wejscie.png wynik.svg '#kolor1' ['#kolor2' ...]" >&2; exit 2; }
wejscie=$1; wynik=$2; shift 2
robocze=$(mktemp -d "${TMPDIR:-/tmp}/warstwy.XXXXXX")
trap 'rm -r "$robocze"' EXIT
n=0
for kolor in "$@"; do
  n=$((n + 1))
  magick "$wejscie" -alpha remove -fuzz "${FUZZ:-12%}" -fill black -opaque "$kolor" \
    -fill white +opaque black "$robocze/maska-$n.pbm"
  potrace "$robocze/maska-$n.pbm" -s -t "${TURD:-8}" -C "$kolor" -o "$robocze/warstwa-$n.svg"
done
python3 - "$wynik" "$robocze" "$n" <<'PY'
import re, sys
wynik, katalog, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
naglowek, grupy = None, []
for i in range(1, n + 1):
    tekst = open(f"{katalog}/warstwa-{i}.svg", encoding="utf-8").read()
    naglowek = naglowek or re.search(r"<svg[^>]*>", tekst, re.S).group(0)
    grupy += re.findall(r"<g transform.*?</g>", tekst, re.S)
with open(wynik, "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" standalone="no"?>\n' + naglowek + "\n" + "\n".join(grupy) + "\n</svg>\n")
print(f"{wynik}: {n} warstw kolorów")
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `potrace` · danaco-id-0593 · plik `scripts/warstwy-kolorow.sh`
