#!/bin/bash
# skill: rr
# danaco-id: danaco-id-0852
# program: rr
# plik: scripts/nagraj-i-cofnij.sh
# Nagrywa program przez sudo, pakuje nagranie i odtwarza je w gdb wsadowo z poleceniami z pliku.
# Użycie: nagraj-i-cofnij.sh KATALOG_NAGRANIA PLIK_POLECEN_GDB -- program [argumenty…]
#         nagraj-i-cofnij.sh KATALOG_NAGRANIA PLIK_POLECEN_GDB          (tylko odtworzenie)
set -euo pipefail
RR_BIN=/danaco-nexus/danaco-programs/bin/rr
GDB_BIN=/danaco-nexus/danaco-programs/bin/gdb
if [ $# -lt 2 ]; then
  echo "użycie: $0 KATALOG_NAGRANIA PLIK_POLECEN_GDB [-- program argumenty…]" >&2
  exit 2
fi
nagranie=$(realpath -m "$1")
polecenia=$(realpath "$2")
shift 2
if [ "${1:-}" = "--" ]; then
  shift
  if [ -e "$nagranie" ]; then
    echo "katalog nagrania już istnieje: $nagranie" >&2
    exit 2
  fi
  program=$(realpath "$1")
  shift
  # Kod wyjścia nagrywanego programu nie jest błędem nagrania; rr ps pokaże go niżej.
  sudo -n "$RR_BIN" record -o "$nagranie" "$program" "$@" || true
  # Pakowanie zamienia twarde dowiązania do plików systemu na kopie; bez niego nagranie
  # dzieli i-węzły z bibliotekami programu.
  sudo -n "$RR_BIN" pack "$nagranie"
fi
sudo -n "$RR_BIN" ps "$nagranie"
# Polecenia idą jako -ex: plik przez -x gdb wykonuje, zanim rr podłączy proces.
argumenty=()
while IFS= read -r wiersz || [ -n "$wiersz" ]; do
  case "$wiersz" in ''|'#'*) continue ;; esac
  argumenty+=(-ex "$wiersz")
done < "$polecenia"
timeout "${RR_LIMIT:-300}" sudo -n "$RR_BIN" replay -d "$GDB_BIN" "$nagranie" -- -q -batch "${argumenty[@]}" 2>&1 \
  | grep -v -E '^\[ERROR .*Metadata of|BFD: warning: system-supplied DSO|Discarding section \.replay\.text'
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rr` · danaco-id-0852 · plik `scripts/nagraj-i-cofnij.sh`
