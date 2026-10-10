#!/usr/bin/env bash
# skill: pwmigrate
# danaco-id: danaco-id-0196
# program: pwmigrate
# plik: scripts/proba-migracji.sh
# Przepuszcza oczekujące migracje przez up, down i ponownie up na tymczasowej kopii bazy SQLite i porównuje liczby wierszy.
# Użycie: proba-migracji.sh BAZA.db [MODUL_MODELI]  (uruchamiaj w katalogu projektu z ./migrations)
set -euo pipefail

if [ "$#" -lt 1 ]; then
    echo "użycie: proba-migracji.sh BAZA.db [MODUL_MODELI]" >&2
    exit 2
fi
baza=$(realpath "$1")
modul=${2:-}
[ -f "$baza" ] || { echo "brak pliku bazy: $baza" >&2; exit 1; }

katalog=$(mktemp -d)
trap 'rm -rf -- "$katalog"' EXIT
proba="$katalog/proba.db"
cp -- "$baza" "$proba"

liczby() {
    python3 - "$proba" <<'PY'
import sqlite3, sys
c = sqlite3.connect(sys.argv[1])
tabele = [r[0] for r in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%' and name != 'schema_migration' order by 1")]
print(" ".join(f"{t}={c.execute(f'select count(*) from \"{t}\"').fetchone()[0]}" for t in tabele))
PY
}

przed=$(liczby)
pwmigrate "$proba" up
po_up=$(liczby)
if [ -n "$modul" ]; then
    PYTHONPATH=. pwmigrate "$proba" diff "$modul"
fi
pwmigrate "$proba" down
pwmigrate "$proba" up
po_ponownym=$(liczby)

echo "przed:       $przed"
echo "po up:       $po_up"
echo "po up-down-up: $po_ponownym"
[ "$po_up" = "$po_ponownym" ] || { echo "RÓŻNICA po cyklu up-down-up" >&2; exit 1; }
echo "cykl up-down-up zgodny"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pwmigrate` · danaco-id-0196 · plik `scripts/proba-migracji.sh`
