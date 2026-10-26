#!/bin/sh
# skill: nuclei
# danaco-id: danaco-id-0076
# program: nuclei
# plik: scripts/skan-na-celu-probnym.sh
#
# Uruchamia lokalny cel próbny (scripts/cel-probny.py), czeka na numer portu, wywołuje
# nuclei z opcją -duc na tym celu i zamyka serwer. Dalsze argumenty trafiają do nuclei.
# Kod wyjścia to kod nuclei (64 przy błędnym wywołaniu, 70 gdy serwer nie wystartował).
# Użycie: skan-na-celu-probnym.sh TRYB ARGUMENTY_NUCLEI...

if [ "$#" -lt 2 ]; then
  echo "Użycie: skan-na-celu-probnym.sh TRYB ARGUMENTY_NUCLEI..." >&2
  exit 64
fi

tryb="$1"
shift
katalog_skryptow=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
plik_portu="$PWD/port-celu-probnego.txt"
rm -f "$plik_portu"

python3 "$katalog_skryptow/cel-probny.py" "$tryb" "$plik_portu" >/dev/null 2>&1 &
serwer=$!

oczekiwanie=0
while [ ! -s "$plik_portu" ] && [ "$oczekiwanie" -lt 50 ]; do
  sleep 0.1
  oczekiwanie=$((oczekiwanie + 1))
done

if [ ! -s "$plik_portu" ]; then
  kill "$serwer" 2>/dev/null
  echo "Serwer próbny nie wystartował" >&2
  exit 70
fi

port=$(cat "$plik_portu")
nuclei -duc -u "http://127.0.0.1:$port" "$@" </dev/null
kod=$?

kill "$serwer" 2>/dev/null
wait "$serwer" 2>/dev/null
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `nuclei` · danaco-id-0076 · plik `scripts/skan-na-celu-probnym.sh`
