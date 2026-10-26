#!/usr/bin/env bash
# skill: open-screenshot-generator · danaco-id: danaco-id-0943 · program: open-screenshot-generator · plik: scripts/zrzut-sklepowy.sh
# Zrzut sklepowy bez człowieka: zrzut aplikacji w ramce telefonu z napisem nad nim, z szablonu HTML
# renderowanego w Chrome bez okna, dokładnie w wymaganym rozmiarze sklepu (np. 1080x1920, 1290x2796).
set -euo pipefail
zrzut="$(realpath "${1:?użycie: zrzut-sklepowy.sh <zrzut.png> <napis> <wynik.png> [SZERxWYS] [tło] [kolor napisu]}")"
napis="${2:?brak napisu}"
wynik="$(realpath -m "${3:?brak pliku wynikowego}")"
rozmiar="${4:-1080x1920}"
tlo="${5:-#12112a}"
kolor="${6:-#ffffff}"
szer="${rozmiar%x*}"; wys="${rozmiar#*x}"
robocze="$(mktemp -d "${TMPDIR:-/tmp}/zrzut-sklepowy.XXXXXX")"
trap 'rm -r "$robocze"' EXIT
napis_html="$(printf '%s' "$napis" | sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g')"
cat > "$robocze/kadr.html" <<HTML
<!doctype html><html lang="pl"><head><meta charset="utf-8"><style>
html,body{margin:0;width:${szer}px;height:${wys}px;overflow:hidden;background:${tlo}}
body{display:flex;flex-direction:column;align-items:center;font-family:"Inter","Noto Sans","DejaVu Sans",sans-serif}
h1{color:${kolor};font-size:calc(${szer}px*0.065);line-height:1.15;text-align:center;margin:calc(${wys}px*0.06) 8% calc(${wys}px*0.04)}
.telefon{flex:1;aspect-ratio:9/19.5;max-width:76%;border:calc(${szer}px*0.018) solid #0b0b0f;border-radius:calc(${szer}px*0.07);overflow:hidden;background:#000;margin-bottom:-6%}
.telefon img{width:100%;height:100%;object-fit:cover;display:block}
</style></head><body><h1>${napis_html}</h1><div class="telefon"><img src="file://${zrzut}" alt=""></div></body></html>
HTML
env -u DISPLAY chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
  --allow-file-access-from-files --window-size="${szer},${wys}" --screenshot="$wynik" "file://$robocze/kadr.html" >/dev/null 2>&1
[ -s "$wynik" ] || { echo "Chrome nie zapisał $wynik" >&2; exit 1; }
echo "$wynik"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
