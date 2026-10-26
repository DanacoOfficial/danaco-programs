#!/bin/sh
# skill: streamlit
# danaco-id: danaco-id-0220
# program: streamlit
# plik: scripts/uruchom-w-tle.sh
# Użycie: uruchom-w-tle.sh APLIKACJA.py [DZIENNIK] — streamlit run na wolnym porcie 127.0.0.1 w tle;
# czeka do 30 s na /_stcore/health i wypisuje "PORT PID". Zatrzymanie: kill PID.
set -e
APLIKACJA="$1"
DZIENNIK="${2:-streamlit.log}"
[ -f "$APLIKACJA" ] || { echo "brak pliku aplikacji: $APLIKACJA" >&2; exit 2; }
PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
streamlit run "$APLIKACJA" --server.address 127.0.0.1 --server.port "$PORT" > "$DZIENNIK" 2>&1 &
PID=$!
for _ in $(seq 1 60); do
  if curl -s "http://127.0.0.1:$PORT/_stcore/health" 2>/dev/null | grep -q ok; then
    echo "$PORT $PID"
    exit 0
  fi
  kill -0 "$PID" 2>/dev/null || break
  sleep 0.5
done
kill "$PID" 2>/dev/null || true
echo "aplikacja nie wystartowała, dziennik: $DZIENNIK" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `streamlit` · danaco-id-0220 · plik `scripts/uruchom-w-tle.sh`
