#!/usr/bin/env bash
# skill: inkscape · danaco-id: danaco-id-0572 · program: inkscape · plik: scripts/druk-cmyk.sh
# SVG → PDF do druku: tekst w krzywych, opcjonalny spad, konwersja RGB → CMYK (Ghostscript)
# i kontrola: rozmiar strony, fonty, gradienty zamienione na obraz, średnie pokrycie farb, TAC.
# Użycie: druk-cmyk.sh WEJ.svg WYJ.pdf [SPAD_MM=0]
#   SPAD_MM – poszerza stronę (viewBox) o N mm z każdej strony. Tło/aplą „do krawędzi” musi
#             w źródle wychodzić za stronę – inaczej spad będzie biały (skrypt to sygnalizuje).
#   PROFIL=…icc – profil CMYK druku (zmienna środowiska), np. /usr/share/color/icc/ISOcoated_v2_bas.ICC
#             (offset powlekany, FOGRA39) albo PSO_Uncoated_ISO12647_bas.ICC (niepowlekany);
#             bez niego Ghostscript używa domyślnego, przybliżonego profilu CMYK.
# Uwaga: --export-margin w Inkscape 1.4.3 jest ignorowane (PDF i PNG) – dlatego spad przez viewBox.
set -uo pipefail
IN=${1:?svg}; OUT=${2:?pdf}; SPAD=${3:-0}
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/druk.XXXX")
SRC="$IN"
if [ "$SPAD" != "0" ]; then
  python3 - "$IN" "$T/spad.svg" "$SPAD" <<'PY'
import re, sys
src, dst, mm = sys.argv[1], sys.argv[2], float(sys.argv[3])
s = open(src, encoding="utf-8").read()
vb = re.search(r'viewBox="([^"]+)"', s)
x, y, w, h = map(float, vb.group(1).replace(",", " ").split())
wa = re.search(r'<svg[^>]*\swidth="([0-9.]+)(mm|px|pt)?"', s)
# jednostka użytkownika → mm: z width (mm/pt/px), domyślnie px (96 dpi)
jedn = {"mm": 1.0, "pt": 25.4 / 72, "px": 25.4 / 96, None: 25.4 / 96}
mm_na_u = float(wa.group(1)) * jedn[wa.group(2)] / w if wa else 25.4 / 96
d = mm / mm_na_u
s = s.replace(vb.group(0), f'viewBox="{x-d:g} {y-d:g} {w+2*d:g} {h+2*d:g}"', 1)
def pop(m):
    v = float(m.group(2)); u = m.group(3) or ""
    k = {"mm": 1, "pt": 72 / 25.4, "px": 96 / 25.4, "": 96 / 25.4}[u]
    return f'{m.group(1)}="{v + 2*mm*k:g}{u}"'
s = re.sub(r'(?<=<svg)([^>]*)', lambda m: re.sub(r'\b(width|height)="([0-9.]+)(mm|px|pt)?"', pop, m.group(1)), s, count=1)
open(dst, "w", encoding="utf-8").write(s)
PY
  SRC="$T/spad.svg"
fi
inkscape "$SRC" --export-text-to-path --export-area-page --export-type=pdf --export-filename="$T/rgb.pdf" 2>/dev/null
ICC=(); [ -n "${PROFIL:-}" ] && ICC=(--permit-file-read="$(dirname "$PROFIL")/" -sOutputICCProfile="$PROFIL")
# -dSAFER blokuje odczyt profilu spoza dozwolonych ścieżek („Permission denied”) – stąd --permit-file-read
gs -q -dBATCH -dNOPAUSE -dSAFER -sDEVICE=pdfwrite -dCompatibilityLevel=1.6 \
   -sColorConversionStrategy=CMYK -dProcessColorModel=/DeviceCMYK "${ICC[@]}" \
   -sOutputFile="$OUT" "$T/rgb.pdf"
echo "profil:   ${PROFIL:-domyślny Ghostscript (przybliżenie)}"
echo "strona:   $(pdfinfo "$OUT" | awk -F: '/Page size/{gsub(/^ +/,"",$2);print $2}') (1 mm = 2,835 pt)"
echo "fonty:    $(pdffonts "$OUT" | tail -n +3 | wc -l) (oczekiwane 0)"
echo "obrazy:   $(pdfimages -list "$OUT" | tail -n +3 | wc -l) (gradienty Ghostscript zamienia przy konwersji na obraz CMYK ~360 ppi)"
echo "pokrycie: $(gs -q -dBATCH -dNOPAUSE -sDEVICE=ink_cov -o - "$OUT" | head -1) [% średnio C M Y K]"
gs -q -dBATCH -dNOPAUSE -sDEVICE=tiff32nc -r72 -sOutputFile="$T/c.tif" "$OUT"
tac=$(magick "$T/c.tif" -separate -evaluate-sequence mean -format '%[fx:maxima*400]' info:)
echo "TAC max:  ${tac%.*}% (offset powlekany ≤ 300–320%, niepowlekany ≤ 260–280%, gazeta ≤ 240%)"
if [ "$SPAD" != "0" ]; then
  # pasek spadu (2 px przy 72 dpi) – czy jest zadrukowany?
  brzeg=$(magick "$T/c.tif" -crop "100%x2+0+0" -separate -evaluate-sequence max -format '%[fx:mean*100]' info:)
  awk -v b="$brzeg" 'BEGIN{exit !(b<1)}' && echo "spad:     BIAŁY (grafika nie wychodzi za stronę w źródle) – popraw tło, jeśli ma być do krawędzi" \
                                           || echo "spad:     zadrukowany (${brzeg%.*}% farby na górnej krawędzi)"
fi
rm -r "$T" >/dev/null 2>&1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
