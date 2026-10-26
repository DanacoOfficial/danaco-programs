#!/bin/bash
# skill: radicale-haslo
# danaco-id: danaco-id-0331
# program: radicale-haslo
# plik: scripts/usun-konto.sh
# Użycie: bash usun-konto.sh PLIK_KONT LOGIN
# Usuwa wiersz konta z pliku kont Radicale, bo radicale-haslo nie usuwa kont. Nowa treść powstaje w pliku tymczasowym w tym
# samym katalogu z prawami 600 i zastępuje oryginał jednym przeniesieniem, więc plik nigdy nie jest niekompletny. Kody
# wyjścia: 0 usunięto, 2 błąd użycia, 3 konto nie istnieje.
set -eu

plik="${1:?podaj plik kont}"
login="${2:?podaj login do usuniecia}"
[ -f "$plik" ] || { echo "brak pliku: $plik" >&2; exit 2; }
case "$login" in
    *[!a-zA-Z0-9._-]*|'')
        echo "niedozwolony login: $login" >&2
        exit 2
        ;;
esac

if ! cut -d: -f1 "$plik" | grep -qxF -- "$login"; then
    echo "konto nie istnieje: $login" >&2
    exit 3
fi

katalog="$(dirname "$plik")"
tymczasowy="$(umask 077; mktemp "$katalog/.users.XXXXXX")"
grep -v -E "^${login//./\\.}:" "$plik" > "$tymczasowy" || true
chmod 600 "$tymczasowy"
mv "$tymczasowy" "$plik"
echo "usunieto $login"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `radicale-haslo` · danaco-id-0331 · plik `scripts/usun-konto.sh`
