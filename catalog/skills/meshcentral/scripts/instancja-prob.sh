#!/usr/bin/env bash
# skill: meshcentral
# danaco-id: danaco-id-0304
# program: meshcentral
# plik: scripts/instancja-prob.sh
# Instancja próbna MeshCentral w bieżącym katalogu z bezpieczną konfiguracją (assets/config-bezpieczny.json):
# nasłuch tylko 127.0.0.1:PORT, bez portu 80 i serwera AMT 4433, bez samodzielnych kont, kopie w ./kopie.
# Zakłada administratora (hasło losowe w pliku admin.haslo, prawa 600) przy zatrzymanym serwerze.
# Użycie: instancja-prob.sh start PORT | stop
set -euo pipefail
akcja="${1:?podaj start albo stop}"
W="$PWD"
SKRYPTY="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

case "$akcja" in
  start)
    port="${2:?podaj port powyżej 20000}"
    mkdir -p dane kopie pliki
    sed -e "s#\"port\": 28180#\"port\": $port#" -e "s#\"KOPIE\"#\"$W/kopie\"#" \
        "$SKRYPTY/../assets/config-bezpieczny.json" > dane/config.json
    (umask 077; printf 'Proba-%s-Aa1\n' "$(head -c 12 /dev/urandom | base64 | tr -d '/+=')" > admin.haslo)
    meshcentral --datapath "$W/dane" --filespath "$W/pliki" --createaccount admin \
        --pass "$(cat admin.haslo)" --email admin@przyklad.test > konto.log 2>&1
    meshcentral --datapath "$W/dane" --filespath "$W/pliki" --adminaccount admin >> konto.log 2>&1
    nohup meshcentral --datapath "$W/dane" --filespath "$W/pliki" > mesh.log 2>&1 &
    echo $! > mesh.pid
    for _ in $(seq 1 180); do
        grep -q 'HTTPS server running' mesh.log && break
        sleep 1
    done
    port_rzecz="$(grep -o 'HTTPS server running on [0-9.]*:[0-9]*' mesh.log | grep -o '[0-9]*$' || true)"
    [ -n "$port_rzecz" ] || { tail -5 mesh.log >&2; exit 1; }
    echo "URL=wss://127.0.0.1:$port_rzecz" > instancja.env
    echo "meshcentral gotowy na 127.0.0.1:$port_rzecz"
    ;;
  stop)
    # Zatrzymanie nadzorcy kończy też proces serwera; zabicie samego serwera nadzorca by wznowił.
    [ -f mesh.pid ] && kill "$(cat mesh.pid)" 2>/dev/null || true
    sleep 1
    echo "instancja zatrzymana"
    ;;
  *) echo "nieznana akcja: $akcja (start albo stop)" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `meshcentral` · danaco-id-0304 · plik `scripts/instancja-prob.sh`
