#!/usr/bin/env bash
# skill: lottie-convert
# danaco-id: danaco-id-1141
# program: lottie-convert
# plik: scripts/podglad-lottie.sh
# Podgląd i pomiar animacji Lottie bez przeglądarki: pasek klatek (PNG), GIF, rozmiary plików,
# zgodność pętli (pierwsza vs ostatnia klatka) i – opcjonalnie – porównanie z prawdziwym
# odtwarzaczem webowym (anim-klatki, dotLottie w przeglądarce).
# Użycie: podglad-lottie.sh ANIM.json KATALOG [N_KLATEK_PASKA=6] [--web]
set -uo pipefail
A=${1:?json}; K=${2:?katalog}; N=${3:-6}; WEB=${4:-}
mkdir -p "$K"; b=$(basename "${A%.*}")
read -r IP OP FR W H < <(python3 -c "import json,sys;d=json.load(open('$A'));print(d['ip'],d['op'],d['fr'],d['w'],d['h'])")
echo "klatki $IP–$OP @ $FR fps = $(awk -v a="$IP" -v b="$OP" -v f="$FR" 'BEGIN{printf "%.2f", (b-a)/f}') s, $W×$H, JSON $(stat -c %s "$A") B"
kl=()
for i in $(seq 0 $((N-1))); do
  f=$(awk -v a="$IP" -v b="$OP" -v i="$i" -v n="$N" 'BEGIN{printf "%d", a + (b-1-a)*i/(n-1)}')
  lottie-convert "$A" "$K/$b-k$f.png" --frame "$f" >/dev/null 2>&1; kl+=("$K/$b-k$f.png")
done
magick "${kl[@]}" -background white -alpha remove -bordercolor '#DDDDDD' -border 2 +append "$K/$b-pasek.png"
echo "pasek: $K/$b-pasek.png (klatki: $(printf '%s ' "${kl[@]##*-k}" | sed 's/.png//g'))"
# pętla: pierwsza i ostatnia klatka powinny być (prawie) identyczne
lottie-convert "$A" "$K/p.png" --frame "$IP" >/dev/null 2>&1; lottie-convert "$A" "$K/o.png" --frame "$((OP-1))" >/dev/null 2>&1
r=$(magick compare -metric RMSE "$K/p.png" "$K/o.png" null: 2>&1 | sed -E 's/.*\(([0-9.e-]+)\).*/\1/')
echo "pierwsza vs ostatnia klatka: RMSE $(awk -v r="$r" 'BEGIN{printf "%.2f", r*100}')% (pętla bez szwu: < 1%; intro: duże – to normalne)"
s=$(date +%s.%N); lottie-convert "$A" "$K/$b.gif" >/dev/null 2>&1
echo "GIF: $(stat -c %s "$K/$b.gif") B ($(LC_ALL=C printf '%.1f' "$(echo "$(date +%s.%N)-$s" | bc)") s)"
lottie-convert "$A" "$K/$b.lottie" >/dev/null 2>&1; echo "dotLottie: $(stat -c %s "$K/$b.lottie") B"
gzip -9 -c "$A" > "$K/$b.json.gz"; echo "JSON gzip (tak serwuje serwer WWW): $(stat -c %s "$K/$b.json.gz") B"
rm -f "$K/p.png" "$K/o.png" "${kl[@]}" "$K/$b.json.gz"
if [ "$WEB" = "--web" ]; then
  # ta sama klatka z odtwarzacza webowego; różnice > 3% = funkcja nieobsługiwana przez jeden z silników
  t=$(awk -v a="$IP" -v b="$OP" -v f="$FR" 'BEGIN{printf "%.3f", (a+(b-a)*0.5)/f}')
  fm=$(awk -v a="$IP" -v b="$OP" 'BEGIN{printf "%d", a+(b-a)*0.5}')
  anim-klatki "$A" -o "$K/web" -r "${W}x${H}" -t "$t" --tlo '#FFFFFF' >/dev/null 2>&1
  w=$(ls "$K/web"/*.png 2>/dev/null | head -1)
  lottie-convert "$A" "$K/py.png" --frame "$fm" >/dev/null 2>&1
  if [ -n "$w" ]; then
    magick "$K/py.png" -background white -alpha remove "$K/py2.png"
    magick "$w" -resize "${W}x${H}!" -background white -alpha remove "$K/web2.png"
    r=$(magick compare -metric RMSE "$K/py2.png" "$K/web2.png" null: 2>&1 | sed -E 's/.*\(([0-9.e-]+)\).*/\1/')
    echo "python-lottie vs odtwarzacz webowy (klatka $fm): RMSE $(awk -v r="$r" 'BEGIN{printf "%.2f", r*100}')%"
    magick "$K/py2.png" "$K/web2.png" +append "$K/$b-py-vs-web.png"; echo "porównanie: $K/$b-py-vs-web.png"
  else echo "anim-klatki nie wyrenderował klatki"; fi
  rm -rf "$K/py.png" "$K/py2.png" "$K/web2.png"
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lottie-convert` · danaco-id-1141 · plik `scripts/podglad-lottie.sh`
