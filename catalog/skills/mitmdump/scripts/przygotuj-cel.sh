#!/bin/sh
# skill: mitmdump
# danaco-id: danaco-id-0071
# program: mitmdump
# plik: scripts/przygotuj-cel.sh
set -e
port="$1"
skrypty="$(dirname "$0")"
openssl req -x509 -newkey rsa:2048 -nodes -keyout cel.key -out cel.crt -days 1 \
  -subj /CN=127.0.0.1 -addext subjectAltName=IP:127.0.0.1 2>/dev/null
echo '{"wiadomosc":"witaj z celu https","token_sesji":"abc"}' > dane.json
python3 "$skrypty/cel-https.py" "$port" cel.crt cel.key > cel.log 2>&1 &
echo $! > cel.pid
sh "$skrypty/czekaj-na-port.sh" "$port"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mitmdump` · danaco-id-0071 · plik `scripts/przygotuj-cel.sh`
