#!/bin/bash
# skill: autossh
# danaco-id: danaco-id-0248
# program: autossh
# plik: scripts/proba-tunelu.sh
# Próba autossh bez dotykania ~/.ssh: prywatny sshd na 127.0.0.1, usługa HTTP, tunel -L przez
# autossh, zerwanie (kill -9 procesu ssh), sprawdzenie odnowienia, zatrzymanie i sprzątanie.
# Wszystko w bieżącym katalogu; wypisuje przebieg i dziennik autossh.
set -uo pipefail
wolny_port() { python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'; }
czekaj_na() { for _ in $(seq 1 50); do curl -s -m 1 "$1" > /dev/null && return 0; sleep 0.2; done; return 1; }
PORT_SSH=$(wolny_port); PORT_USLUGI=$(wolny_port); PORT_LOK=$(wolny_port)
ssh-keygen -q -t ed25519 -N '' -f hostkey && ssh-keygen -q -t ed25519 -N '' -f klient
cp klient.pub authorized_keys
cat > sshd_config <<KONF
Port $PORT_SSH
ListenAddress 127.0.0.1
HostKey $PWD/hostkey
AuthorizedKeysFile $PWD/authorized_keys
PasswordAuthentication no
KbdInteractiveAuthentication no
UsePAM no
StrictModes no
PidFile $PWD/sshd.pid
KONF
/usr/sbin/sshd -f "$PWD/sshd_config" -E "$PWD/sshd.log"
mkdir -p www && echo "usługa za tunelem" > www/index.html
python3 -m http.server "$PORT_USLUGI" --bind 127.0.0.1 --directory www > /dev/null 2>&1 &
echo $! > http.pid
AUTOSSH_GATETIME=0 AUTOSSH_LOGFILE="$PWD/autossh.log" autossh -M 0 -N -p "$PORT_SSH" \
  -o ExitOnForwardFailure=yes -o ServerAliveInterval=5 -o ServerAliveCountMax=2 -o BatchMode=yes \
  -o StrictHostKeyChecking=no -o UserKnownHostsFile="$PWD/known" -i "$PWD/klient" \
  -L "$PORT_LOK:127.0.0.1:$PORT_USLUGI" "$(id -un)@127.0.0.1" &
echo $! > autossh.pid
czekaj_na "http://127.0.0.1:$PORT_LOK/" && echo "tunel: $(curl -s "http://127.0.0.1:$PORT_LOK/")"
kill -9 "$(pgrep -P "$(cat autossh.pid)" ssh)"
sleep 1
czekaj_na "http://127.0.0.1:$PORT_LOK/" && echo "po zerwaniu: $(curl -s "http://127.0.0.1:$PORT_LOK/")"
kill "$(cat autossh.pid)"
sleep 1
pgrep -P "$(cat autossh.pid)" > /dev/null 2>&1 || echo "autossh zatrzymany"
kill "$(cat http.pid)" "$(cat sshd.pid)"
grep -o 'ssh exited on signal 9, restarting ssh' autossh.log | head -1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `autossh` · danaco-id-0248 · plik `scripts/proba-tunelu.sh`
