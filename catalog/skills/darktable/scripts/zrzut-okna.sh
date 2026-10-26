#!/bin/bash
# skill: darktable
# danaco-id: danaco-id-0956
# program: darktable
# plik: scripts/zrzut-okna.sh
# Zrzut ekranu okna darktable z wirtualnego ekranu: start, czekanie, zrzut całego ekranu, zamknięcie.
# Przy pierwszym starcie z nowym katalogiem konfiguracji okno zasłania kreator „Witaj w darktable”.
#   zrzut-okna.sh KATALOG_KONFIGURACJI ZRZUT.png CZEKANIE_S [ZDJECIA_LUB_KATALOG...]
set -euo pipefail
konf=$(realpath -m "${1:?katalog konfiguracji}"); zrzut=$(realpath -m "${2:?plik PNG}"); czekanie=${3:?sekundy}
shift 3
mkdir -p "$konf/cache"
export DT_KONF="$konf" DT_ZRZUT="$zrzut" DT_CZEKANIE="$czekanie"
timeout "$((czekanie + 60))" xvfb-run -a -s "-screen 0 1280x800x24" bash -c '
  darktable --configdir "$DT_KONF" --cachedir "$DT_KONF/cache" "$@" > "$DT_KONF/zrzut.log" 2>&1 &
  pid=$!
  sleep "$DT_CZEKANIE"
  magick import -window root "$DT_ZRZUT"
  kill "$pid"; wait "$pid" 2>/dev/null || true
' zrzut "$@" || true
[ -s "$zrzut" ] || { echo "brak zrzutu, log: $konf/zrzut.log" >&2; exit 1; }
magick identify -format 'zrzut %wx%h\n' "$zrzut"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `darktable` · danaco-id-0956 · plik `scripts/zrzut-okna.sh`
