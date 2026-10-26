#!/usr/bin/env bash
# skill: meshcentral
# danaco-id: danaco-id-0304
# program: meshcentral
# plik: scripts/meshctrl.sh
# Wywołuje meshctrl.js z pakietu MeshCentral serwera; dane logowania bierze z instancja.env i admin.haslo
# w bieżącym katalogu, chyba że podano je w argumentach. Certyfikat samopodpisany akceptuje tylko dla 127.0.0.1.
# Użycie: meshctrl.sh POLECENIE [OPCJE meshctrl]
set -euo pipefail
N=/danaco-nexus/danaco-programs/code/node/bin/node
M=/danaco-nexus/danaco-programs/servers/meshcentral/srodowisko/node_modules/meshcentral/meshctrl.js
polecenie="${1:?podaj polecenie meshctrl, np. serverinfo}"
shift
logowanie=()
if [ -f instancja.env ] && [ -f admin.haslo ]; then
    . ./instancja.env
    logowanie=(--url "$URL" --loginuser admin --loginpass "$(cat admin.haslo)")
    case "$URL" in wss://127.0.0.1:*) export NODE_TLS_REJECT_UNAUTHORIZED=0 ;; esac
fi
exec "$N" "$M" "$polecenie" "${logowanie[@]}" "$@" 2> >(grep -v 'NODE_TLS_REJECT_UNAUTHORIZED\|--trace-warnings' >&2)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `meshcentral` · danaco-id-0304 · plik `scripts/meshctrl.sh`
