#!/usr/bin/env bash
# skill: jstatd
# danaco-id: danaco-id-0761
# program: jstatd
# plik: scripts/probka-rmi.sh
# Uruchamia jstatd na wolnym porcie, listuje JVM przez RMI, pobiera próbki jstat -gcutil dla wskazanego
# PID i zawsze zatrzymuje demona. Demon nasłuchuje na wszystkich interfejsach tylko przez czas próby.
# Użycie: probka-rmi.sh PID [LICZBA_PROBEK]
# Kody wyjścia: 0 próbki pobrane, 1 demon nie wystartował albo brak odpowiedzi, 2 błąd użycia.
set -euo pipefail

pid=${1:-}
probki=${2:-3}
if ! [[ "$pid" =~ ^[0-9]+$ ]]; then
  echo "BŁĄD: podaj PID procesu Java: probka-rmi.sh PID [LICZBA_PROBEK]" >&2
  exit 2
fi

wolny_port() {
  python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'
}
port=$(wolny_port)
dziennik=$(mktemp)
trap 'kill "${demon:-0}" 2>/dev/null || true; rm -f "$dziennik"' EXIT

jstatd -J-Xmx64m -J-Djava.rmi.server.hostname=127.0.0.1 -p "$port" > "$dziennik" 2>&1 &
demon=$!
for _ in $(seq 1 20); do
  grep -q 'jstatd started' "$dziennik" && break
  sleep 0.5
done
grep -q 'jstatd started' "$dziennik" || { echo "BŁĄD: jstatd nie wystartował" >&2; cat "$dziennik" >&2; exit 1; }
echo "demon: $(grep -o 'bound to .*' "$dziennik")"

echo "JVM widoczne przez RMI:"
jps -l "rmi://127.0.0.1:$port" | sed 's/^/  /'
LC_ALL=C jstat -gcutil "$pid@127.0.0.1:$port" 300 "$probki"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jstatd` · danaco-id-0761 · plik `scripts/probka-rmi.sh`
