#!/bin/bash
set -e
cd ${TMPDIR:-/tmp}/proby-skilli/python-wiedza
rm -rf pgdata
initdb -D pgdata -U testowy --auth=trust >/dev/null 2>&1
pg_ctl -D pgdata -l pg.log -o "-p 15544 -k /tmp" start >/dev/null 2>&1
sleep 2
/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python - <<'PYEOF'
import psycopg
with psycopg.connect("host=/tmp port=15544 dbname=postgres user=testowy") as conn:
    with conn.cursor() as cur:
        cur.execute("CREATE TABLE dokumenty (id SERIAL PRIMARY KEY, tresc TEXT, wektor FLOAT8[])")
        cur.execute("INSERT INTO dokumenty (tresc, wektor) VALUES (%s, %s)", ("przykladowy tekst", [0.1, 0.2, 0.3]))
        conn.commit()
        cur.execute("SELECT id, tresc, wektor FROM dokumenty")
        for row in cur.fetchall():
            print("  wiersz z bazy:", row)
print("  psycopg polaczenie + zapis + odczyt: OK")
PYEOF
pg_ctl -D pgdata stop -m fast >/dev/null 2>&1
rm -rf pgdata pg.log
echo "  postgres ephemeralny zatrzymany i posprzatany"
