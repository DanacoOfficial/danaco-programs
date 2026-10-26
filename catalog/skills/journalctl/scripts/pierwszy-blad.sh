#!/usr/bin/env bash
# skill: journalctl
# danaco-id: danaco-id-1201
# program: journalctl
# plik: scripts/pierwszy-blad.sh
# Pokazuje, kto zawiódł pierwszy: najwcześniejszy wpis o priorytecie do podanego (domyślnie err) z każdego źródła,
# w kolejności czasu. Pierwszy wiersz to kandydat na przyczynę, kolejne to zwykle skutki łańcucha.
# Użycie: journalctl --since ... -o json | pierwszy-blad.sh [PRIORYTET_MAX 0-7] [ILE_WIERSZY]
# Treść przechodzi przez maskuj-sekrety.sh i jest obcięta do 110 znaków.
set -euo pipefail
prio="${1:-3}"
ile="${2:-12}"
katalog=$(dirname "$(readlink -f "$0")")
praca=$(mktemp -d "${TMPDIR:-/tmp}/pierwszy-blad.XXXXXX")
trap 'rm -rf "$praca"' EXIT
cat > "$praca/wejscie.ndjson"
if [ ! -s "$praca/wejscie.ndjson" ]; then
  echo "brak wpisów na wejściu"
  exit 0
fi
duckdb -csv -noheader -c "
SET TimeZone='UTC';
SELECT strftime(to_timestamp(__REALTIME_TIMESTAMP::BIGINT / 1e6), '%H:%M:%S') AS godzina,
       PRIORITY AS p,
       COALESCE(UNIT, CASE WHEN _SYSTEMD_UNIT LIKE '%.service' THEN _SYSTEMD_UNIT END, SYSLOG_IDENTIFIER, _COMM, _SYSTEMD_UNIT, 'nieznane') AS zrodlo,
       replace(left(MESSAGE, 110), chr(10), ' ') AS tresc
FROM read_json('$praca/wejscie.ndjson', format='newline_delimited', ignore_errors=true,
  columns={__REALTIME_TIMESTAMP:'VARCHAR', PRIORITY:'VARCHAR', MESSAGE:'VARCHAR', UNIT:'VARCHAR', _SYSTEMD_UNIT:'VARCHAR', SYSLOG_IDENTIFIER:'VARCHAR', _COMM:'VARCHAR'})
WHERE PRIORITY::INT <= $prio
QUALIFY row_number() OVER (PARTITION BY zrodlo ORDER BY __REALTIME_TIMESTAMP::BIGINT) = 1
ORDER BY __REALTIME_TIMESTAMP::BIGINT LIMIT $ile;" | bash "$katalog/maskuj-sekrety.sh"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `journalctl` · danaco-id-1201 · plik `scripts/pierwszy-blad.sh`
