#!/bin/sh
# skill: kill
# danaco-id: danaco-id-0290
# program: kill
# plik: scripts/zatrzymaj-proces.sh
#
# Zatrzymuje własny proces: sygnał TERM, oczekiwanie do podanego limitu, a gdy proces nie reaguje, sygnał KILL.
# Wypisuje zatrzymany-TERM, zatrzymany-KILL albo proces-nie-istnieje. Kod wyjścia 1 tylko dla nieistniejącego procesu.
# Użycie: zatrzymaj-proces.sh PID [LIMIT_SEKUND]

if [ "$#" -lt 1 ]; then
  echo "Użycie: zatrzymaj-proces.sh PID [LIMIT_SEKUND]" >&2
  exit 64
fi

pid="$1"
limit="${2:-5}"

proces_dziala() {
  stan=$(ps -o stat= -p "$pid" 2>/dev/null)
  [ -n "$stan" ] && [ "${stan#Z}" = "$stan" ]
}

if ! kill -TERM "$pid" 2>/dev/null; then
  echo "proces-nie-istnieje"
  exit 1
fi

licznik=0
maksimum=$((limit * 10))
while proces_dziala && [ "$licznik" -lt "$maksimum" ]; do
  sleep 0.1
  licznik=$((licznik + 1))
done

if proces_dziala; then
  kill -KILL "$pid" 2>/dev/null
  echo "zatrzymany-KILL"
else
  echo "zatrzymany-TERM"
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kill` · danaco-id-0290 · plik `scripts/zatrzymaj-proces.sh`
