#!/usr/bin/env bash
# skill: journalctl
# danaco-id: danaco-id-1201
# program: journalctl
# plik: scripts/statystyka-bledow.sh
# Liczy wpisy z wyjścia journalctl -o json: ranking źródeł i rozkład na godziny (UTC) w jednym przebiegu duckdb.
# Użycie: journalctl -p err -b -o json | statystyka-bledow.sh [PLIK_NDJSON] [ILE_WIERSZY]
# Bez pliku czyta standardowe wejście. Źródło to UNIT, potem usługa (_SYSTEMD_UNIT z końcówką .service), SYSLOG_IDENTIFIER, _COMM, _SYSTEMD_UNIT.
set -euo pipefail
plik="${1:-}"
ile="${2:-10}"
praca=$(mktemp -d "${TMPDIR:-/tmp}/statystyka-bledow.XXXXXX")
trap 'rm -rf "$praca"' EXIT
if [ -z "$plik" ] || [ "$plik" = "-" ]; then
  plik="$praca/wejscie.ndjson"
  cat > "$plik"
fi
if [ ! -s "$plik" ]; then
  echo "brak wpisów na wejściu"
  exit 0
fi
duckdb -markdown -c "
SET TimeZone='UTC'; SET threads=4;
CREATE TEMP TABLE w AS
SELECT to_timestamp(__REALTIME_TIMESTAMP::BIGINT / 1e6) AS t,
       COALESCE(UNIT, CASE WHEN _SYSTEMD_UNIT LIKE '%.service' THEN _SYSTEMD_UNIT END, SYSLOG_IDENTIFIER, _COMM, _SYSTEMD_UNIT, 'nieznane') AS zrodlo
FROM read_json('$plik', format='newline_delimited', ignore_errors=true,
  columns={__REALTIME_TIMESTAMP:'VARCHAR', UNIT:'VARCHAR', _SYSTEMD_UNIT:'VARCHAR', SYSLOG_IDENTIFIER:'VARCHAR', _COMM:'VARCHAR'});
SELECT zrodlo, count(*) AS wpisy, min(t)::TIMESTAMP(0) AS pierwszy, max(t)::TIMESTAMP(0) AS ostatni
FROM w GROUP BY zrodlo ORDER BY wpisy DESC LIMIT $ile;
SELECT date_trunc('hour', t)::TIMESTAMP(0) AS godzina, zrodlo, count(*) AS wpisy
FROM w GROUP BY ALL ORDER BY wpisy DESC LIMIT $ile;
SELECT count(*) AS razem, count(DISTINCT zrodlo) AS zrodla FROM w;"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `journalctl` · danaco-id-1201 · plik `scripts/statystyka-bledow.sh`
