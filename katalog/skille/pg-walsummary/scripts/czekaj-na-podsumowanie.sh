#!/bin/sh
# skill: pg-walsummary
# danaco-id: danaco-id-0184
# program: pg_walsummary
# plik: scripts/czekaj-na-podsumowanie.sh
# Czeka, aż proces sumowania WAL obejmie podaną pozycję LSN (połączenie z PGHOST, PGPORT, PGUSER).
# Punkt kontrolny dopisuje rekord za przełączonym segmentem, bez którego sumowanie stoi na jego końcu.
# Użycie: czekaj-na-podsumowanie.sh LSN [BAZA]
set -e
lsn="$1"
baza="${2:-postgres}"
if [ -z "$lsn" ]; then
  echo "użycie: czekaj-na-podsumowanie.sh LSN [BAZA]" >&2
  exit 64
fi
psql -X -q -d "$baza" -c "CHECKPOINT"
proba=0
while [ "$proba" -lt 60 ]; do
  ile=$(psql -X -d "$baza" -Atc "SELECT count(*) FROM pg_available_wal_summaries() WHERE end_lsn >= '$lsn'")
  if [ "$ile" -gt 0 ]; then
    exit 0
  fi
  proba=$((proba + 1))
  sleep 0.5
done
echo "czekaj-na-podsumowanie.sh: brak podsumowania do $lsn po 30 s (czy summarize_wal = on?)" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pg-walsummary` · danaco-id-0184 · plik `scripts/czekaj-na-podsumowanie.sh`
