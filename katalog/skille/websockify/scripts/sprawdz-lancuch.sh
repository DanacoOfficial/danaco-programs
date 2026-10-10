#!/usr/bin/env bash
# skill: websockify
# danaco-id: danaco-id-0363
# program: websockify
# plik: scripts/sprawdz-lancuch.sh
# Sprawdza łańcuch podglądu ekranu warstwa po warstwie i wskazuje pierwszą uszkodzoną: serwer VNC (powitanie RFB),
# strona noVNC (kod 200) i most WebSocket (101 oraz powitanie RFB przez most).
# Użycie: sprawdz-lancuch.sh PORT_WS PORT_VNC   (porty z pliku porty sesji podglad.sh). Kod 0 = cały łańcuch działa.
set -u
[ $# -eq 2 ] || { echo "użycie: sprawdz-lancuch.sh PORT_WS PORT_VNC" >&2; exit 2; }
ws=$1; vnc=$2
tu="$(cd "$(dirname "$0")" && pwd)"
etap() { printf '%-28s %s\n' "$1" "$2"; }

powitanie=$(/usr/bin/python3 - "$vnc" <<'PY' 2>/dev/null
import socket, sys
try:
    s = socket.create_connection(("127.0.0.1", int(sys.argv[1])), timeout=5)
    print(s.recv(12).decode().strip())
except OSError:
    pass
PY
)
if [[ "$powitanie" == RFB* ]]; then etap "1 serwer VNC (x11vnc)" "dziala: $powitanie"; else
  etap "1 serwer VNC (x11vnc)" "BRAK powitania RFB na 127.0.0.1:$vnc: sprawdz x11vnc i ekran X"; exit 1; fi

kod=$(/usr/bin/python3 -c "import urllib.request as u; print(u.urlopen('http://127.0.0.1:$ws/vnc.html', timeout=5).status)" 2>/dev/null || true)
if [ "$kod" = "200" ]; then etap "2 strona noVNC (--web)" "dziala: 200"; else
  etap "2 strona noVNC (--web)" "BRAK 200 na 127.0.0.1:$ws/vnc.html: sprawdz websockify i opcje --web"; exit 1; fi

wynik=$(/usr/bin/python3 "$tu/klient-ws.py" "ws://127.0.0.1:$ws/websockify" --protokol binary 2>&1 || true)
if grep -q "101" <<< "$wynik" && grep -q "RFB 003" <<< "$wynik"; then etap "3 most WebSocket" "dziala: 101 i powitanie RFB"; else
  etap "3 most WebSocket" "BRAK 101 albo RFB przez most: websockify nie dochodzi do VNC; wynik: $(head -n 2 <<< "$wynik" | tr '\n' ' ')"; exit 1; fi
echo "lancuch: dziala"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `websockify` · danaco-id-0363 · plik `scripts/sprawdz-lancuch.sh`
