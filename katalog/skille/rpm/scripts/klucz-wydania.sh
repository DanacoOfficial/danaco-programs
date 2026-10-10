#!/usr/bin/env bash
# skill: rpm
# danaco-id: danaco-id-0851
# program: rpm
# plik: scripts/klucz-wydania.sh
#
# Tworzy próbny klucz GPG wydania (RSA 2048, bez hasła, ważny rok) w osobnym pęku kluczy
# <katalog-gnupg> i eksportuje klucz publiczny do <plik.asc>. Klucz produkcyjny wydania nie
# powstaje tym skryptem: ma hasło i jest przechowywany poza serwerem.
# Użycie: klucz-wydania.sh <katalog-gnupg> <plik.asc> ["Imię Nazwisko"]
set -euo pipefail

export GNUPGHOME="${1:?podaj katalog pęku kluczy}"
wyjscie="${2:?podaj plik klucza publicznego}"
nazwa="${3:-Danaco Wydania}"
mkdir -p -m 700 "$GNUPGHOME"
printf '%%no-protection\nKey-Type: RSA\nKey-Length: 2048\nName-Real: %s\nName-Email: wydania@example.com\nExpire-Date: 1y\n%%commit\n' \
  "$nazwa" | gpg --batch --gen-key 2>/dev/null
gpg --export -a "$nazwa" > "$wyjscie"
echo "klucz: $nazwa, publiczny w $wyjscie"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rpm` · danaco-id-0851 · plik `scripts/klucz-wydania.sh`
