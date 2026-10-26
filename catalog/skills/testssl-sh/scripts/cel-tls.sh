#!/usr/bin/env bash
# skill: testssl-sh
# danaco-id: danaco-id-0088
# program: testssl.sh
# plik: scripts/cel-tls.sh
# Lokalny cel testowy TLS (openssl s_server na 127.0.0.1, losowy wolny port, certyfikat samopodpisany).
# Użycie: cel-tls.sh start KATALOG [DNI_WAZNOSCI]  -> wypisuje port; cel-tls.sh stop KATALOG
set -euo pipefail
tryb="${1:?start albo stop}"
kat="${2:?katalog roboczy}"
case "$tryb" in
  start)
    dni="${3:-90}"
    mkdir -p "$kat"
    openssl req -x509 -newkey rsa:2048 -keyout "$kat/klucz.pem" -out "$kat/cert.pem" \
      -days "$dni" -nodes -subj "/CN=localhost" 2>/dev/null
    port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
    openssl s_server -accept "127.0.0.1:$port" -cert "$kat/cert.pem" -key "$kat/klucz.pem" \
      -www -quiet >/dev/null 2>&1 &
    echo $! > "$kat/serwer.pid"
    for _ in $(seq 1 50); do
      if (exec 3<>"/dev/tcp/127.0.0.1/$port") 2>/dev/null; then echo "$port"; exit 0; fi
      sleep 0.1
    done
    echo "serwer TLS nie wystartował" >&2
    exit 1
    ;;
  stop)
    [ -f "$kat/serwer.pid" ] && kill "$(cat "$kat/serwer.pid")" 2>/dev/null || true
    ;;
  *)
    echo "nieznany tryb: $tryb" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `testssl-sh` · danaco-id-0088 · plik `scripts/cel-tls.sh`
