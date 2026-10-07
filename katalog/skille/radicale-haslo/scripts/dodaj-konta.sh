#!/bin/bash
# skill: radicale-haslo
# danaco-id: danaco-id-0331
# program: radicale-haslo
# plik: scripts/dodaj-konta.sh
# Użycie: bash dodaj-konta.sh LISTA_LOGINOW KATALOG
# Dla każdego loginu z listy (jeden w wierszu) generuje losowe hasło, zapisuje je w KATALOG/hasla/LOGIN (prawa 0600) i
# zakłada lub zmienia konto w KATALOG/users poleceniem radicale-haslo (hasło ze standardowego wejścia). Dozwolone znaki
# loginu: litery, cyfry, kropka, podkreślenie i myślnik. Wypisuje liczbę kont; kod wyjścia 2 oznacza zły login.
set -eu

lista="${1:?podaj plik z loginami, jeden w wierszu}"
katalog="${2:?podaj katalog projektu}"
[ -f "$lista" ] || { echo "brak pliku z loginami: $lista" >&2; exit 2; }

umask 077
mkdir -p "$katalog/hasla"
dodane=0
while IFS= read -r login || [ -n "$login" ]; do
    [ -n "$login" ] || continue
    case "$login" in
        *[!a-zA-Z0-9._-]*)
            echo "niedozwolony login: $login" >&2
            exit 2
            ;;
    esac
    haslo="$(head -c 18 /dev/urandom | base64)"
    printf '%s\n' "$haslo" > "$katalog/hasla/$login"
    printf '%s\n' "$haslo" | radicale-haslo "$login" "$katalog/users" > /dev/null
    dodane=$((dodane + 1))
done < "$lista"
echo "dodano $dodane kont"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `radicale-haslo` · danaco-id-0331 · plik `scripts/dodaj-konta.sh`
