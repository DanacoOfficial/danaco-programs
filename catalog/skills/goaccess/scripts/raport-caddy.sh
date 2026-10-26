#!/usr/bin/env bash
# skill: goaccess
# danaco-id: danaco-id-1218
# program: goaccess
# plik: scripts/raport-caddy.sh
# Raport goaccess z dziennika dostępu Caddy (JSON) z poprawnym czasem obsługi żądań i opcjonalnym oknem dat.
# Użycie: raport-caddy.sh WEJŚCIE WYNIK [--od D] [--do D] [--host H] [-- opcje goaccess]
# WEJŚCIE: plik dziennika, plik .gz albo - ; WYNIK: raport.html, raport.json, raport.csv albo json/csv (wyjście)
set -euo pipefail

katalog_skryptow="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
wejscie="${1:?podaj plik dziennika Caddy albo -}"
wynik="${2:?podaj wynik: raport.html, raport.json, raport.csv, json albo csv}"
shift 2

opcje_filtra=()
while [ $# -gt 0 ] && [ "$1" != "--" ]; do
  case "$1" in
    --od|--do|--host) opcje_filtra+=("$1" "${2:?brak wartości dla $1}"); shift 2 ;;
    *) echo "BŁĄD: nieznana opcja $1 (opcje goaccess podaj po --)" >&2; exit 2 ;;
  esac
done
[ "${1:-}" = "--" ] && shift

# Format CADDY wbudowany w goaccess 1.12 obcina ułamki sekund pola duration; %D czyta mikrosekundy.
format='{ "ts": "%x.%^", "request": { "client_ip": "%h", "proto":"%H", "method": "%m", "host": "%v", "uri": "%U", "headers": {"User-Agent": ["%u"], "Referer": ["%R"] }, "tls": { "cipher_suite":"%k", "version": "%K" } }, "duration": "%D", "size": "%b","status": "%s", "resp_headers": { "Content-Type": ["%M"] } }'

czytaj() {
  case "$wejscie" in
    -) cat ;;
    *.gz) gzip -dc -- "$wejscie" ;;
    *) cat -- "$wejscie" ;;
  esac
}

czytaj | python3 -I "$katalog_skryptow/filtr-dziennika.py" caddy - --czas-us "${opcje_filtra[@]}" \
  | goaccess - --log-format="$format" --date-format=%s --time-format=%s --no-progress -o "$wynik" "$@"

case "$wynik" in
  json|csv) ;;
  *) echo "raport zapisany: $wynik" >&2 ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `goaccess` · danaco-id-1218 · plik `scripts/raport-caddy.sh`
