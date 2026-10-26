#!/bin/sh
# skill: mariadb
# danaco-id: danaco-id-0148
# program: mariadb
# plik: scripts/instancja-proba.sh
# Użycie: instancja-proba.sh start | stop
# Instancja próbna MariaDB bez sieci (tylko gniazdo), root bez hasła (--skip-grant-tables).
# Profil AppArmor mariadbd pozwala zapisywać tylko w /var/lib/mysql, /tmp, /var/tmp i /dev/shm,
# dlatego dane leżą w /tmp/mariadb-proba.* (tmpfs, ok. 140 MB w pamięci). Ścieżkę instancji
# zapisuje w ./mariadb-instancja; gniazdo: $(cat mariadb-instancja)/s.sock. stop usuwa katalog.
set -e
plik="$PWD/mariadb-instancja"
case "$1" in
  start)
    k=$(mktemp -d /tmp/mariadb-proba.XXXXXX)
    echo "$k" > "$plik"
    TMPDIR="$k" mariadb-install-db --no-defaults --datadir="$k/dane" --auth-root-authentication-method=normal \
      --skip-test-db > "$k/install.log" 2>&1
    TMPDIR="$k" mariadbd --no-defaults --datadir="$k/dane" --tmpdir="$k" --socket="$k/s.sock" --pid-file="$k/m.pid" \
      --skip-networking --skip-grant-tables --innodb-buffer-pool-size=32M --log-error="$k/err.log" &
    for _ in $(seq 1 100); do
      mariadb --no-defaults -S "$k/s.sock" -u root -e 'select 1' > /dev/null 2>&1 && exit 0
      sleep 0.1
    done
    echo "instancja-proba.sh: serwer nie wystartował, dziennik: $k/err.log" >&2
    exit 1
    ;;
  stop)
    [ -r "$plik" ] || exit 0
    k=$(cat "$plik")
    case "$k" in /tmp/mariadb-proba.*) ;; *) echo "instancja-proba.sh: nieoczekiwana ścieżka $k" >&2; exit 2 ;; esac
    mariadb-admin --no-defaults -S "$k/s.sock" -u root shutdown > /dev/null 2>&1 || true
    for _ in $(seq 1 50); do [ -e "$k/m.pid" ] || break; sleep 0.1; done
    rm -r "$k" "$plik"
    ;;
  *)
    echo "użycie: instancja-proba.sh start | stop" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mariadb` · danaco-id-0148 · plik `scripts/instancja-proba.sh`
