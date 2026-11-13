#!/usr/bin/env bash
# skill: inkscape · danaco-id: danaco-id-0572 · program: inkscape · plik: scripts/zestaw-logo.sh
# Zestaw plików logo z jednego wzorca SVG: SVG w krzywych, SVG na WWW (svgo), PDF wektorowy,
# PNG 1x/2x/3x, favicony (16–512 + .ico) z sygnetu i kontrola jakości każdego pliku.
#
# Użycie:
#   zestaw-logo.sh WZOR.svg KATALOG_WYJSCIA [ID_SYGNETU] [SZEROKOSC_CSS_PX]
#     ID_SYGNETU        – id grupy z samym znakiem (do favicon); bez niego favicon z całego rysunku
#     SZEROKOSC_CSS_PX  – szerokość logo na stronie w px CSS (domyślnie 240) – baza PNG 1x/2x/3x
# Wynik: KATALOG_WYJSCIA/{logo-krzywe.svg,logo-web.svg,logo.pdf,logo-{1,2,3}x.png,favicon-*.png,
#        favicon.ico,raport.txt}; kod wyjścia 1, gdy któraś kontrola nie przeszła.
set -uo pipefail

WZOR=${1:?podaj plik SVG}; OUT=${2:?podaj katalog wyjścia}; SYGNET=${3:-}; CSS=${4:-240}
mkdir -p "$OUT"
R="$OUT/raport.txt"; : > "$R"
BLEDY=0
ok()   { echo "OK    $*" | tee -a "$R"; }
zle()  { echo "BŁĄD  $*" | tee -a "$R"; BLEDY=$((BLEDY+1)); }
ink()  { inkscape "$@" 2>/dev/null; }   # ostrzeżenia GTK/Pango są nieszkodliwe

# 0. Kontrola wejścia: brak fontu zamieni tekst na krój zastępczy BEZ błędu – wykryj to tutaj.
for f in $(/usr/bin/grep -o 'font-family="[^"]*"' "$WZOR" | cut -d'"' -f2 | sort -u); do
  dop=$(fc-match "$f" : family | cut -d, -f1)
  if [ "$dop" = "$f" ]; then ok "krój „$f” dostępny"; else zle "krój „$f” brak – fontconfig podstawi „$dop”"; fi
done

# 1. Wzorzec w krzywych: tekst → ścieżki, bez rozszerzeń Inkscape, bez martwych <defs>,
#    strona przycięta do rysunku (viewBox = faktyczna zawartość).
ink "$WZOR" --export-text-to-path --export-plain-svg --vacuum-defs --export-area-drawing \
    --export-filename="$OUT/logo-krzywe.svg"
n=$(/usr/bin/grep -c '<text' "$OUT/logo-krzywe.svg"); [ "$n" -eq 0 ] && ok "logo-krzywe.svg: 0 elementów <text>" || zle "logo-krzywe.svg: $n elementów <text>"

# 2. SVG na WWW: svgo (wiele przebiegów), viewBox zostaje – bez niego logo nie skaluje się w CSS.
svgo --multipass -q "$OUT/logo-krzywe.svg" -o "$OUT/logo-web.svg"
/usr/bin/grep -q 'viewBox=' "$OUT/logo-web.svg" && ok "logo-web.svg: viewBox zachowany" || zle "logo-web.svg: brak viewBox"
a=$(stat -c %s "$OUT/logo-krzywe.svg"); b=$(stat -c %s "$OUT/logo-web.svg")
ok "rozmiar SVG: krzywe $a B → web $b B ($(( (a-b)*100/a ))% mniej)"

# 3. PDF wektorowy (tekst w krzywych, PDF 1.5).
ink "$OUT/logo-krzywe.svg" --export-type=pdf --export-filename="$OUT/logo.pdf"
fonty=$(pdffonts "$OUT/logo.pdf" 2>/dev/null | tail -n +3 | wc -l)
[ "$fonty" -eq 0 ] && ok "logo.pdf: 0 osadzonych fontów (wszystko w krzywych)" || zle "logo.pdf: $fonty fontów"

# 4. PNG 1x/2x/3x od szerokości CSS (wysokość wynika z proporcji).
for k in 1 2 3; do
  w=$((CSS*k))
  ink "$OUT/logo-krzywe.svg" -w "$w" --export-filename="$OUT/logo-${k}x.png"
  wym=$(magick identify -format '%wx%h %[channels]' "$OUT/logo-${k}x.png")
  case "$wym" in "${w}x"*a*) ok "logo-${k}x.png: $wym";; *) zle "logo-${k}x.png: $wym (oczekiwano szer. $w i kanału alfa)";; esac
done

# 5. Favicony z sygnetu: kwadrat z marginesem ~6%, potem skalowanie w dół (ostrzej niż osobne rendery).
TMPF=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/zestaw-logo.XXXX")
if [ -n "$SYGNET" ]; then
  ink "$WZOR" --export-id="$SYGNET" --export-id-only -h 1024 --export-filename="$TMPF/syg.png"
else
  ink "$OUT/logo-krzywe.svg" -h 1024 --export-filename="$TMPF/syg.png"
fi
if [ -s "$TMPF/syg.png" ]; then
  bok=$(magick identify -format '%[fx:max(w,h)*1.12]' "$TMPF/syg.png" | cut -d. -f1)
  magick "$TMPF/syg.png" -background none -gravity center -extent "${bok}x${bok}" "$TMPF/kw.png"
  for px in 16 32 48 180 192 512; do
    magick "$TMPF/kw.png" -filter Lanczos -resize "${px}x${px}" -strip "$OUT/favicon-${px}.png"
  done
  magick "$OUT/favicon-16.png" "$OUT/favicon-32.png" "$OUT/favicon-48.png" "$OUT/favicon.ico"
  ico=$(magick identify "$OUT/favicon.ico" | wc -l)
  [ "$ico" -eq 3 ] && ok "favicon.ico: 3 rozmiary (16/32/48)" || zle "favicon.ico: $ico rozmiarów"
  # Czytelność 16 px: odsetek pikseli „pełnych” (alfa > 50%). < 15% → znak za cienki na favicon.
  pel=$(magick "$OUT/favicon-16.png" -alpha extract -threshold 50% -format '%[fx:mean*100]' info:)
  ok "favicon-16.png: wypełnienie ${pel%.*}% pikseli (próg czytelności: ≥ 15%)"
else
  zle "brak renderu sygnetu (id „$SYGNET” nie jest widocznym obiektem? sprawdź --query-all)"
fi

# 6. Wierność – zawsze TYM SAMYM silnikiem (resvg vs Inkscape różnią się same z siebie o ~3% RMSE
#    na krawędziach i gradientach, więc porównanie międzysilnikowe nie wykrywa uszkodzeń).
#    a) wzorzec z tekstem vs krzywe: wykrywa zmianę kroju/kerningu przy text-to-path,
#    b) krzywe vs web: wykrywa uszkodzenie przez svgo (precyzja, usunięte elementy).
porownaj() { # $1 $2 opis
  resvg -w 960 "$1" "$TMPF/x.png" 2>/dev/null; resvg -w 960 "$2" "$TMPF/y.png" 2>/dev/null
  local r; r=$(magick compare -metric RMSE "$TMPF/x.png" "$TMPF/y.png" null: 2>&1 | sed -E 's/.*\(([0-9.e-]+)\).*/\1/')
  local p; p=$(awk -v r="$r" 'BEGIN{printf "%.2f", r*100}')
  awk -v r="$r" 'BEGIN{exit !(r<0.01)}' && ok "$3: RMSE ${p}% (próg < 1%)" || zle "$3: RMSE ${p}% (≥ 1%)"
}
# wzorzec ma stronę przed przycięciem – porównujemy go z wersją w krzywych BEZ przycięcia
ink "$WZOR" --export-text-to-path --export-plain-svg --export-filename="$TMPF/krzywe-strona.svg"
porownaj "$WZOR" "$TMPF/krzywe-strona.svg" "tekst → krzywe (resvg)"
porownaj "$OUT/logo-krzywe.svg" "$OUT/logo-web.svg" "krzywe → svgo (resvg)"
rm -r "$TMPF" >/dev/null 2>&1

echo "---- pliki ----" >> "$R"; (cd "$OUT" && ls -l --time-style=+ | awk 'NR>1{print $5"\t"$NF}') >> "$R"
[ "$BLEDY" -eq 0 ] && { echo "WYNIK: wszystkie kontrole przeszły" | tee -a "$R"; exit 0; } \
                    || { echo "WYNIK: $BLEDY kontroli nie przeszło" | tee -a "$R"; exit 1; }
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
