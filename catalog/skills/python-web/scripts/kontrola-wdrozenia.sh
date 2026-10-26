#!/usr/bin/env bash
# skill: python-web
# danaco-id: danaco-id-1100
# program: python-web
# plik: scripts/kontrola-wdrozenia.sh
# Kontrola gotowości projektu Django przed oddaniem: check, migracje zgodne z modelem, testy, check --deploy.
# Użycie: kontrola-wdrozenia.sh [KATALOG_PROJEKTU]   (domyślnie bieżący; wymaga DJANGO_SECRET_KEY w środowisku)
set -uo pipefail
cd "${1:-.}"
[ -f manage.py ] || { echo "brak manage.py w $(pwd)" >&2; exit 2; }
: "${DJANGO_SECRET_KEY:?ustaw DJANGO_SECRET_KEY}"
kod=0
krok() { echo "== $1"; shift; "$@" || { echo "BŁĄD: $*"; kod=1; }; }
DJANGO_DEBUG=1 krok "check" python-web manage.py check
DJANGO_DEBUG=1 krok "migracje zgodne z modelem" python-web manage.py makemigrations --check --dry-run
DJANGO_DEBUG=1 krok "testy" python-web manage.py test
echo "== check --deploy (DEBUG wyłączony)"
wynik=$(env -u DJANGO_DEBUG DJANGO_HOSTS=${DJANGO_HOSTS:-example.pl,127.0.0.1} python-web manage.py check --deploy 2>&1)
echo "$wynik"
echo "ostrzeżenia deploy: $(grep -c -E '\((security|mail|staticfiles)\.[A-Z][0-9]+\)' <<<"$wynik")"
exit $kod

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-web` · danaco-id-1100 · plik `scripts/kontrola-wdrozenia.sh`
