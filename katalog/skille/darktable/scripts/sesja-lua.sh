#!/bin/bash
# skill: darktable
# danaco-id: danaco-id-0956
# program: darktable
# plik: scripts/sesja-lua.sh
# Sesja darktable z oknem na wirtualnym ekranie, sterowana skryptem Lua (luarc), zakończona po zapisaniu
# pliku wyniku. dt.control.quit() w luarc nie zamyka programu na starcie, dlatego sesję kończy ten skrypt.
#   sesja-lua.sh KATALOG_KONFIGURACJI SKRYPT.lua PLIK_WYNIKU CZAS_S [ZDJECIA_LUB_KATALOG...]
set -euo pipefail
konf=$(realpath -m "${1:?katalog konfiguracji}"); lua=${2:?skrypt Lua}; wynik=$(realpath -m "${3:?plik wyniku}")
czas=${4:?limit czasu w sekundach}; shift 4
mkdir -p "$konf" "$konf/cache"
cp "$lua" "$konf/luarc"
# Mostek dostępności GTK (AT-SPI przez D-Bus) przy kilku sesjach naraz kończył darktable błędem ochrony pamięci.
export NO_AT_BRIDGE=1
rm -f "$wynik"
uruchom() {
  setsid timeout "$czas" xvfb-run -a darktable --configdir "$konf" --cachedir "$konf/cache" "$@" \
    > "$konf/sesja.log" 2>&1 &
  grupa=$!
  for _ in $(seq "$((czas * 2))"); do
    [ -s "$wynik" ] && break
    kill -0 "$grupa" 2>/dev/null || break
    sleep 0.5
  done
  kill -TERM -- "-$grupa" 2>/dev/null || true
  wait "$grupa" 2>/dev/null || true
}
xmp_spis() {
  local a
  for a in "$@"; do if [ -d "$a" ]; then printf '%s\n' "$a"; else dirname -- "$a"; fi; done | sort -u \
    | while IFS= read -r k; do find "$k" -maxdepth 1 -name '*.xmp' 2>/dev/null; done | sort
}
xmp_przed=$(xmp_spis "$@")
# darktable 5.x sporadycznie pada przy starcie (Segmentation fault po imporcie XMP). Przerwana sesja zostawia
# bazę i świeże pliki XMP, które przy ponownym imporcie potrafią wywołać tę samą awarię, dlatego jedna ponowna
# próba startuje z czystą bazą i bez XMP utworzonych przez przerwaną sesję (wcześniejsze XMP zostają).
for proba in 1 2; do
  uruchom "$@"
  [ -s "$wynik" ] && break
  grep -q 'Segmentation fault' "$konf/sesja.log" || break
  [ "$proba" = 2 ] && break
  echo "darktable padł przy starcie (Segmentation fault), ponowna próba" >&2
  rm -f "$konf"/library.db* "$konf"/data.db* "$konf"/darktablerc
  comm -13 <(printf '%s\n' "$xmp_przed") <(xmp_spis "$@") \
    | while IFS= read -r x; do [ -n "$x" ] && rm -f "$x"; done
done
if [ -s "$wynik" ]; then
  echo "sesja zakonczona, wynik: $wynik"
else
  echo "brak wyniku po ${czas} s, log: $konf/sesja.log" >&2
  exit 1
fi
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `darktable` · danaco-id-0956 · plik `scripts/sesja-lua.sh`
