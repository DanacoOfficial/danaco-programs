#!/bin/bash
# skill: tailscaled
# danaco-id: danaco-id-0348
# program: tailscaled
# plik: scripts/siec-proba.sh
# Sieć próbna na pętli zwrotnej: serwer headscale i węzły tailscaled w trybie userspace (bez roota).
# Ścieżki gniazd są względne (limit 107 bajtów), więc uruchamiaj zawsze z tego samego katalogu.
# Użycie: siec-proba.sh start PORT_BAZOWY [nazwa[:uzytkownik][:tag]...]
#         siec-proba.sh stop
# Porty: PORT_BAZOWY..+3 serwer, od +10 po dwa na węzeł (WireGuard, SOCKS5).
# Plik polityka.hujson w bieżącym katalogu zostaje włączony jako polityka ACL.
set -euo pipefail
akcja="${1:?start albo stop}"
mkdir -p siec
H="headscale --config hs.yaml"

id_uzytkownika() {
  $H users list -o json | python3 -c "import json, sys; print(next((u['id'] for u in (json.load(sys.stdin) or []) if u['name'] == sys.argv[1]), ''))" "$1"
}

case "$akcja" in
  start)
    P="${2:?port bazowy}"
    shift 2
    cat > hs.yaml <<KONF
server_url: http://127.0.0.1:$P
listen_addr: 127.0.0.1:$P
metrics_listen_addr: 127.0.0.1:$((P + 1))
grpc_listen_addr: 127.0.0.1:$((P + 2))
grpc_allow_insecure: true
unix_socket: siec/hs.sock
private_key_path: siec/private.key
noise:
  private_key_path: siec/noise_private.key
database:
  type: sqlite
  sqlite:
    path: siec/db.sqlite
prefixes:
  v4: 100.64.0.0/10
  v6: fd7a:115c:a1e0::/48
derp:
  server:
    enabled: true
    region_id: 999
    region_code: "proba"
    region_name: "Proba"
    stun_listen_addr: "127.0.0.1:$((P + 3))"
    private_key_path: siec/derp.key
    automatically_add_embedded_derp_region: true
  urls: []
  paths: []
  auto_update_enabled: false
dns:
  magic_dns: false
  override_local_dns: false
  base_domain: siec-proba.internal
  nameservers:
    global: [127.0.0.1]
KONF
    if [ -f polityka.hujson ]; then
      printf 'policy:\n  mode: file\n  path: polityka.hujson\n' >> hs.yaml
    fi
    $H serve > siec/hs.log 2>&1 &
    echo $! > siec/hs.pid
    for _ in $(seq 100); do
      [ "$(grep -c 'listening and serving' siec/hs.log)" -ge 3 ] && break
      sleep 0.1
    done
    n=0
    for w in "$@"; do
      IFS=: read -r nazwa uz tag <<< "$w"
      uz="${uz:-admin}"
      [ -n "$(id_uzytkownika "$uz")" ] || $H users create "$uz" > /dev/null
      opcje=(--user "$(id_uzytkownika "$uz")" --expiration 1h -o json)
      [ -n "${tag:-}" ] && opcje+=(--tags "$tag")
      klucz=$($H preauthkeys create "${opcje[@]}" | python3 -c "import json, sys; print(json.load(sys.stdin)['key'])")
      d="siec/$nazwa"
      mkdir -p "$d"
      pw=$((P + 10 + 2 * n))
      ps=$((P + 11 + 2 * n))
      n=$((n + 1))
      echo "127.0.0.1:$ps" > "$d/socks"
      tailscaled --tun=userspace-networking --socket="$d/s.sock" --state="$d/stan" --statedir="$d" \
        --port="$pw" --socks5-server="127.0.0.1:$ps" > "$d/demon.log" 2>&1 &
      echo $! > "$d/demon.pid"
      for _ in $(seq 50); do
        [ -S "$d/s.sock" ] && break
        sleep 0.1
      done
      tailscale --socket="$d/s.sock" up --login-server="http://127.0.0.1:$P" --authkey="$klucz" \
        --hostname="$nazwa" --timeout=30s
    done
    echo "siec-proba: headscale 127.0.0.1:$P, węzły: $n"
    ;;
  stop)
    for d in siec/*/; do
      [ -S "$d/s.sock" ] && { tailscale --socket="$d/s.sock" down 2>/dev/null || true; }
      [ -s "$d/demon.pid" ] && { kill "$(cat "$d/demon.pid")" 2>/dev/null || true; }
    done
    [ -s siec/hs.pid ] && { kill "$(cat siec/hs.pid)" 2>/dev/null || true; }
    sleep 0.5
    echo "siec-proba: zatrzymana"
    ;;
  *)
    echo "użycie: $0 start PORT_BAZOWY [nazwa[:uzytkownik][:tag]...] | stop" >&2
    exit 2
    ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tailscaled` · danaco-id-0348 · plik `scripts/siec-proba.sh`
