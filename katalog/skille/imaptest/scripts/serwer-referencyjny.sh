#!/bin/sh
# skill: imaptest
# danaco-id: danaco-id-1266
# program: imaptest
# plik: scripts/serwer-referencyjny.sh
# Uruchamia serwer IMAP Dovecot w katalogu roboczym ($1), na 127.0.0.1:$2, z użytkownikami u1..uN i hasłem "tajne".
# Serwer działa w tle; zatrzymanie: kill $(cat "$1/master.pid").
# Gniazda Dovecota leżą w krótkim katalogu $TMPDIR/dv.*, bo ścieżka gniazda unixowego ma limit 107 znaków.
set -e
KATALOG="$1"
PORT="${2:-19143}"
DOVECOT=/danaco-nexus/danaco-programs/testy/dovecot
mkdir -p "$KATALOG/poczta"
RUN=$(mktemp -d "${TMPDIR:-/tmp}/dv.XXXXXX")
cat > "$KATALOG/dovecot.conf" <<KONF
dovecot_config_version = 2.4.4
dovecot_storage_version = 2.4.4
base_dir = $RUN
state_dir = $RUN
log_path = $KATALOG/dovecot.log
protocols = imap
listen = 127.0.0.1
ssl = no
mail_driver = maildir
mail_path = $KATALOG/poczta/%{user}/Maildir
auth_allow_cleartext = yes
default_internal_user = $(id -un)
default_internal_group = $(id -gn)
default_login_user = $(id -un)
first_valid_uid = $(id -u)
service imap-login {
  chroot =
  inet_listener imap {
    port = $PORT
  }
  inet_listener imaps {
    port = 0
  }
}
passdb static {
  password = tajne
}
userdb static {
  fields {
    uid = $(id -u)
    gid = $(id -g)
    home = $KATALOG/poczta/%{user}
  }
}
KONF
"$DOVECOT/sbin/dovecot" -c "$KATALOG/dovecot.conf"
for _ in 1 2 3 4 5 6 7 8 9 10; do
  [ -f "$RUN/master.pid" ] && break
  sleep 1
done
cp "$RUN/master.pid" "$KATALOG/master.pid"
echo "serwer-gotowy 127.0.0.1:$PORT"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `imaptest` · danaco-id-1266 · plik `scripts/serwer-referencyjny.sh`
