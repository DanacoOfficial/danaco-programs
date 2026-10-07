#!/bin/sh
# skill: dropuser
# danaco-id: danaco-id-0129
# program: dropuser
# plik: scripts/klaster-probny.sh
#
# Zakłada i uruchamia klaster próbny PostgreSQL w podanym katalogu albo go zatrzymuje.
# start: initdb (superużytkownik test, uwierzytelnianie trust), uruchomienie na gnieździe w KATALOG/sock
#        bez TCP, port losowy z zakresu 55100-55499 zapisany w KATALOG/port. Dodatkowe argumenty
#        po KATALOG trafiają do initdb.
# stop:  zatrzymanie klastra w trybie fast.
# Użycie: klaster-probny.sh start KATALOG_ABSOLUTNY [ARGUMENTY_INITDB...]
#         klaster-probny.sh stop KATALOG_ABSOLUTNY

akcja="$1"
katalog="$2"

if [ "$#" -lt 2 ]; then
  echo "Użycie: klaster-probny.sh {start|stop} KATALOG_ABSOLUTNY [ARGUMENTY_INITDB...]" >&2
  exit 64
fi
shift 2

case "$akcja" in
  start)
    mkdir -p "$katalog/sock"
    initdb -D "$katalog/dane" -U test --auth=trust "$@" > "$katalog/initdb.log" 2>&1 || exit 1
    losowa=$(od -An -N2 -tu2 /dev/urandom | tr -d ' ')
    port=$((55100 + losowa % 400))
    echo "$port" > "$katalog/port"
    pg_ctl -D "$katalog/dane" -o "-k $katalog/sock -p $port -h ''" -l "$katalog/pg.log" -w start > /dev/null || exit 1
    ;;
  stop)
    pg_ctl -D "$katalog/dane" -m fast -w stop > /dev/null
    ;;
  *)
    echo "Nieznana akcja: $akcja" >&2
    exit 64
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dropuser` · danaco-id-0129 · plik `scripts/klaster-probny.sh`
