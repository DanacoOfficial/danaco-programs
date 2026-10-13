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
# darktable 5.x sporadycznie pada przy starcie (Segmentation fault po imporcie XMP); wtedy jedna ponowna próba.
for proba in 1 2; do
  uruchom "$@"
  [ -s "$wynik" ] && break
  grep -q 'Segmentation fault' "$konf/sesja.log" || break
  [ "$proba" = 1 ] && echo "darktable padł przy starcie (Segmentation fault), ponowna próba" >&2
done
if [ -s "$wynik" ]; then
  echo "sesja zakonczona, wynik: $wynik"
else
  echo "brak wyniku po ${czas} s, log: $konf/sesja.log" >&2
  exit 1
fi
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `darktable` · danaco-id-0956 · plik `scripts/sesja-lua.sh`
