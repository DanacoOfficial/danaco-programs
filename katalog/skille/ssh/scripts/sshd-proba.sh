#!/bin/bash
# skill: ssh
# danaco-id: danaco-id-0341
# program: ssh
# plik: scripts/sshd-proba.sh
# Jednorazowy serwer sshd bez uprawnień roota, tylko na 127.0.0.1, do prób klienta ssh, scp i sftp.
# Użycie: sshd-proba.sh start [KATALOG]  -> KATALOG/config z aliasem "proba" (domyślnie ./sshd-proba)
#         sshd-proba.sh stop  [KATALOG]
set -euo pipefail
akcja="${1:-start}"
K="$(realpath -m "${2:-sshd-proba}")"
case "$akcja" in
  start)
    mkdir -p "$K"; chmod 700 "$K"
    ssh-keygen -q -t ed25519 -N '' -C sshd-proba-host -f "$K/host_ed25519" <<<y >/dev/null
    ssh-keygen -q -t ed25519 -N '' -C sshd-proba-klient -f "$K/klient_ed25519" <<<y >/dev/null
    cp "$K/klient_ed25519.pub" "$K/authorized_keys"
    chmod 600 "$K/authorized_keys"
    port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
    cat > "$K/sshd_config" <<KONF
Port $port
ListenAddress 127.0.0.1
HostKey $K/host_ed25519
PidFile $K/sshd.pid
AuthorizedKeysFile $K/authorized_keys
PasswordAuthentication no
KbdInteractiveAuthentication no
UsePAM no
StrictModes no
Subsystem sftp internal-sftp
KONF
    cat > "$K/config" <<KONF
Host proba
    HostName 127.0.0.1
    Port $port
    User $(id -un)
    IdentityFile $K/klient_ed25519
    IdentitiesOnly yes
    BatchMode yes
    StrictHostKeyChecking accept-new
    UserKnownHostsFile $K/known_hosts
    LogLevel ERROR
KONF
    /usr/sbin/sshd -f "$K/sshd_config" -E "$K/sshd.log"
    for _ in $(seq 50); do [ -s "$K/sshd.pid" ] && break; sleep 0.1; done
    echo "sshd-proba: port $port, konfiguracja $K/config"
    ;;
  stop)
    [ -s "$K/sshd.pid" ] && kill "$(cat "$K/sshd.pid")" && echo "sshd-proba: zatrzymany"
    ;;
  *)
    echo "użycie: $0 start|stop [KATALOG]" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ssh` · danaco-id-0341 · plik `scripts/sshd-proba.sh`
