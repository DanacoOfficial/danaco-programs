#!/usr/bin/env bash
# skill: perf
# danaco-id: danaco-id-0812
# program: perf
# plik: scripts/profil.sh
# Profil programu jednym poleceniem: sudo perf record -g, oddanie pliku kontowi, raport własny i łączny, zwinięte stosy i opcjonalnie wykres SVG.
# Raporty czyta sudo perf report, dopóki plik należy do roota (perf odmawia czytania cudzego pliku nawet rootowi), potem plik przechodzi na konto.
# Mapa symboli Pythona /tmp/perf-PID.map ma prawa 0600 roota. Czas łączny pochodzi z perf report, bo wykres z flamegraph gubi nazwy ramek Pythona i Node (py::funkcja:plik).
# Użycie: profil.sh [-d] [-F HZ] [-n ILE] [-g REGEX] [-w WYKRES.svg] KATALOG_WYNIKOW -- polecenie [argumenty]
# -g: w widoku łącznym zostaw tylko ramki pasujące do REGEX (np. 'py::' dla Pythona, 'JS:' dla Node).
# -d: stosy przez DWARF (kod bez wskaźnika ramki; pliki dziesiątki razy większe). Wyniki w KATALOG_WYNIKOW: perf.data, stosy.folded.
set -euo pipefail
tryb="-g"
czestotliwosc=999
ile=10
wykres=""
wzorzec=""
while getopts "dF:n:g:w:" opcja; do
  case "$opcja" in
    d) tryb="--call-graph dwarf,16384" ;;
    F) czestotliwosc="$OPTARG" ;;
    n) ile="$OPTARG" ;;
    g) wzorzec="$OPTARG" ;;
    w) wykres="$OPTARG" ;;
    *) exit 2 ;;
  esac
done
shift $((OPTIND - 1))
katalog="${1:?podaj katalog wyników}"
shift
[ "${1:-}" = "--" ] && shift
[ "$#" -gt 0 ] || { echo "brak polecenia po --" >&2; exit 2; }
mkdir -p "$katalog"
dane="$katalog/perf.data"
export LC_ALL=C
# shellcheck disable=SC2086
sudo -n perf record -F "$czestotliwosc" $tryb -o "$dane" -- "$@" > "$katalog/wyjscie-programu.txt" 2> "$katalog/perf-record.txt"
echo "próbek: $(grep -o '([0-9]* samples)' "$katalog/perf-record.txt" | tr -dc '0-9'), plik $(du -h "$dane" | cut -f1)"
przefiltruj() {
  if [ -n "$wzorzec" ]; then grep -E "$wzorzec"; else grep -vE '\] (_start|__libc_start|0x0|Py_BytesMain|PyEval|_PyEval|PyObject|_PyObject)'; fi
}
echo "== czas własny (gdzie CPU faktycznie pracuje)"
sudo -n perf report -i "$dane" --stdio --no-children --percent-limit 1 -g none --sort dso,sym 2>/dev/null | grep -v '^#' | grep -v '^$' | head -"$ile"
echo "== czas łączny (funkcja razem z tym, co wywołuje; od najgorętszej ścieżki z góry)"
sudo -n perf report -i "$dane" --stdio --children --percent-limit 3 -g none --sort sym 2>/dev/null | grep -v '^#' | grep -v '^$' | przefiltruj | head -"$ile"
sudo -n chown "$(id -un):" "$dane"
flamegraph --perfdata "$dane" --post-process "tee $katalog/stosy.folded" -o "${wykres:-$katalog/wykres.svg}" > /dev/null 2>&1 || echo "uwaga: wykres nie powstał (flamegraph)" >&2
[ -n "$wykres" ] || rm -f "$katalog/wykres.svg"
echo "stosy zwinięte: $katalog/stosy.folded"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `perf` · danaco-id-0812 · plik `scripts/profil.sh`
