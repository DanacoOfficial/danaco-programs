#!/usr/bin/env bash
# skill: qdrant
# danaco-id: danaco-id-0202
# program: qdrant
# plik: scripts/zatrzymaj-qdrant.sh
# Zatrzymuje instancję uruchomioną przez uruchom-qdrant.sh po PID z pliku qdrant.pid i czeka na koniec procesu.
# Użycie: zatrzymaj-qdrant.sh KATALOG_INSTANCJI
katalog="${1:?podaj katalog instancji}"
plik_pid="$katalog/qdrant.pid"
[ -r "$plik_pid" ] || { echo "BŁĄD: brak pliku $plik_pid" >&2; exit 1; }
pid="$(cat "$plik_pid")"
if kill -0 "$pid" 2> /dev/null; then
  kill "$pid"
  for _ in $(seq 1 100); do
    kill -0 "$pid" 2> /dev/null || break
    sleep 0.1
  done
fi
if kill -0 "$pid" 2> /dev/null; then
  echo "BŁĄD: proces $pid nadal działa" >&2
  exit 1
fi
echo "qdrant zatrzymany (PID ${pid})"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qdrant` · danaco-id-0202 · plik `scripts/zatrzymaj-qdrant.sh`
