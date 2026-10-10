#!/bin/sh
# skill: ipptool
# danaco-id: danaco-id-0406
# program: ipptool
# plik: scripts/drukarka-wirtualna.sh
# Uruchamia i zatrzymuje wirtualną drukarkę IPP Everywhere (ippeveprinter) do prób ipptool.
# Użycie: drukarka-wirtualna.sh start KATALOG   -> wypisuje adres ipp://localhost:PORT/ipp/print
#         drukarka-wirtualna.sh stop KATALOG
# KATALOG przechowuje kolejkę (spool), dziennik i numer procesu; przyjęte pliki zostają w KATALOG/spool.
set -eu
akcja="${1:?podaj start albo stop}"
kat="${2:?podaj katalog roboczy}"
case "$akcja" in
start)
    mkdir -p "$kat/spool"
    port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()')
    # -r off: bez rejestracji w Avahi (inaczej asercja avahi_entry_group); -n localhost: nasłuch IPv4 i IPv6
    ippeveprinter -p "$port" -n localhost -r off -k -2 -d "$kat/spool" \
        -f application/pdf,image/jpeg,image/pwg-raster Wirtualna > "$kat/ippeveprinter.log" 2>&1 &
    echo $! > "$kat/ippeveprinter.pid"
    proby=0
    until ipptool -q "ipp://localhost:$port/ipp/print" get-printer-attributes.test 2>/dev/null; do
        proby=$((proby + 1))
        if [ "$proby" -ge 50 ]; then
            echo "drukarka nie wstała, dziennik: $kat/ippeveprinter.log" >&2
            exit 1
        fi
        sleep 0.1
    done
    echo "ipp://localhost:$port/ipp/print"
    ;;
stop)
    if [ -f "$kat/ippeveprinter.pid" ]; then
        kill "$(cat "$kat/ippeveprinter.pid")" 2>/dev/null || true
        rm -f "$kat/ippeveprinter.pid"
    fi
    ;;
*)
    echo "nieznana akcja: $akcja" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ipptool` · danaco-id-0406 · plik `scripts/drukarka-wirtualna.sh`
