#!/bin/sh
# skill: hurl
# danaco-id: danaco-id-1023
# program: hurl
# plik: scripts/przygotuj-przyklad.sh
# Przygotowuje w KATALOG dane do uruchomienia testów z assets/testy przeciw scripts/serwer-api.py:
# wybiera wolny port 127.0.0.1, zapisuje lokalne.env (baza, login, sha_faktury), sekrety.env (hasło,
# prawa 0600) i faktura.txt (35 B, przesyłana w teście załącznika). Wypisuje port.
# Użycie: przygotuj-przyklad.sh KATALOG
set -eu
K="${1:?podaj katalog}"
mkdir -p "$K"
PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')
printf 'Faktura FV/1/2026 – kwota 123,00\n' > "$K/faktura.txt"
SHA=$(sha256sum "$K/faktura.txt" | cut -d' ' -f1)
printf 'baza=http://127.0.0.1:%s\nlogin=jan@example.pl\nsha_faktury=%s\n' "$PORT" "$SHA" > "$K/lokalne.env"
umask 077
printf 'haslo=Tajne-Haslo-1\n' > "$K/sekrety.env"
echo "$PORT"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hurl` · danaco-id-1023 · plik `scripts/przygotuj-przyklad.sh`
