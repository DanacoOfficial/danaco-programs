#!/bin/sh
# skill: swaks
# danaco-id: danaco-id-1276
# program: swaks
# plik: scripts/serwer-imap-probny.sh
# Uruchamia serwer IMAP Dovecot na 127.0.0.1:$2 nad skrzynkami Maildir w $1/poczta/<użytkownik>/Maildir,
# czyli tymi samymi, do których dostarcza serwer-smtp-probny.py. Każdy użytkownik loguje się hasłem "tajne".
# Zatrzymanie: kill $(cat "$1/master.pid"). Gniazda leżą w krótkim katalogu $TMPDIR/dv.*, bo ścieżka gniazda ma limit 107 znaków.
set -e
KATALOG=$(mkdir -p "$1" && cd "$1" && pwd)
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
"$DOVECOT/sbin/dovecot" -c "$KATALOG/dovecot.conf" > "$KATALOG/dovecot.out" 2>&1
for _ in 1 2 3 4 5 6 7 8 9 10; do
  [ -f "$RUN/master.pid" ] && break
  sleep 1
done
cp "$RUN/master.pid" "$KATALOG/master.pid"
echo "serwer-imap-gotowy 127.0.0.1:$PORT"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `swaks` · danaco-id-1276 · plik `scripts/serwer-imap-probny.sh`
