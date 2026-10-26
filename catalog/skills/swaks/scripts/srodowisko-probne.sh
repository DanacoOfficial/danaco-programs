#!/bin/sh
# skill: swaks
# danaco-id: danaco-id-1276
# program: swaks
# plik: scripts/srodowisko-probne.sh
# Stawia lokalne środowisko prób poczty w katalogu $2: certyfikat próbny (CN=localhost), serwer SMTP
# (STARTTLS na porcie $3, TLS od połączenia na $3+1000) i serwer IMAP Dovecot na porcie $4 nad tymi samymi skrzynkami.
# Użycie: srodowisko-probne.sh start KATALOG PORT_SMTP PORT_IMAP [opcje serwera SMTP]   |   srodowisko-probne.sh stop KATALOG
set -e
KATALOG_SKILLA=$(cd "$(dirname "$0")/.." && pwd)
POLECENIE="$1"
KATALOG=$(mkdir -p "$2" && cd "$2" && pwd)
case "$POLECENIE" in
start)
  PORT_SMTP="$3"
  PORT_IMAP="$4"
  shift 4
  openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj /CN=localhost \
    -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" \
    -keyout "$KATALOG/klucz.pem" -out "$KATALOG/certyfikat.pem" 2>/dev/null
  python3 "$KATALOG_SKILLA/scripts/serwer-smtp-probny.py" "$KATALOG" "$PORT_SMTP" \
    --port-tls $((PORT_SMTP + 1000)) --certyfikat "$KATALOG/certyfikat.pem" --klucz "$KATALOG/klucz.pem" "$@" \
    > "$KATALOG/smtp.out" 2>&1 &
  for _ in 1 2 3 4 5 6 7 8 9 10; do
    grep -q serwer-smtp-gotowy "$KATALOG/smtp.out" 2>/dev/null && break
    sleep 0.5
  done
  grep -q serwer-smtp-gotowy "$KATALOG/smtp.out" || { cat "$KATALOG/smtp.out" >&2; exit 1; }
  sh "$KATALOG_SKILLA/scripts/serwer-imap-probny.sh" "$KATALOG" "$PORT_IMAP"
  ;;
stop)
  kill "$(cat "$KATALOG/smtp.pid")" "$(cat "$KATALOG/master.pid")" 2>/dev/null || true
  ;;
*)
  echo "użycie: srodowisko-probne.sh start KATALOG PORT_SMTP PORT_IMAP | stop KATALOG" >&2
  exit 2
  ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `swaks` · danaco-id-1276 · plik `scripts/srodowisko-probne.sh`
