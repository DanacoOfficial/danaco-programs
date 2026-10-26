#!/usr/bin/env bash
# skill: rmiregistry
# danaco-id: danaco-id-0850
# program: rmiregistry
# plik: scripts/demo-rmi.sh
# Kompiluje przykład z assets/, uruchamia rejestr RMI na wolnym porcie, rejestruje usługę, wywołuje ją
# klientem i zatrzymuje oba procesy. Pokazuje, że rejestr musi mieć klasy interfejsu na classpath.
# Użycie: demo-rmi.sh KATALOG_ASSETS [IMIĘ]
# Kody wyjścia: 0 klient dostał odpowiedź, 1 brak odpowiedzi, 2 błąd użycia.
set -euo pipefail

zrodla=${1:-}
kto=${2:-świecie}
if [ ! -f "$zrodla/Usluga.java" ]; then
  echo "BŁĄD: podaj katalog z Usluga.java, Serwer.java i Klient.java" >&2
  exit 2
fi

robocze=$(mktemp -d)
trap 'kill "${rejestr:-0}" "${serwer:-0}" 2>/dev/null || true; rm -r "$robocze"' EXIT
javac -d "$robocze/klasy" "$zrodla/Usluga.java" "$zrodla/Serwer.java" "$zrodla/Klient.java"

port=$(python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
rmiregistry -J-Xmx64m -J-cp -J"$robocze/klasy" "$port" > "$robocze/rejestr.log" 2>&1 &
rejestr=$!
sleep 2
java -Xmx64m -Djava.rmi.server.hostname=127.0.0.1 -cp "$robocze/klasy" Serwer "$port" 20 > "$robocze/serwer.log" 2>&1 &
serwer=$!
for _ in $(seq 1 20); do
  grep -q 'zarejestrowano' "$robocze/serwer.log" && break
  sleep 0.5
done
echo "rejestr: port $port, $(head -n 1 "$robocze/serwer.log")"
timeout 30 java -Xmx64m -cp "$robocze/klasy" Klient "$port" "$kto"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rmiregistry` · danaco-id-0850 · plik `scripts/demo-rmi.sh`
