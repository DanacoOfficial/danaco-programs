#!/bin/bash
# skill: jdb
# danaco-id: danaco-id-0742
# program: jdb
# plik: scripts/sesja-jdb.sh
# Nieinteraktywna sesja jdb: polecenia z pliku trafiają do debugera dopiero wtedy, gdy jest na nie gotowy.
# Użycie: sesja-jdb.sh PLIK_POLECEN [-- ARGUMENTY_JDB...]
# Wiersz „czekaj: TEKST” wstrzymuje wysyłanie, aż TEKST pojawi się w wyjściu jdb (limit SESJA_JDB_LIMIT, domyślnie 60 s).
# Pozostałe wiersze to polecenia jdb (stop at, run, where, locals, print, cont...). Wyjście sesji idzie na stdout.
set -u
polecenia=${1:?podaj plik poleceń}
shift
[ "${1:-}" = "--" ] && shift
limit=${SESJA_JDB_LIMIT:-60}
robocze=$(mktemp -d "${TMPDIR:-/tmp}/sesja-jdb.XXXXXX")
trap '/usr/bin/rm -rf "$robocze"' EXIT
mkfifo "$robocze/we"
jdb "$@" < "$robocze/we" > "$robocze/wy" 2>&1 &
jdb_pid=$!
exec 3> "$robocze/we"
kod=0
while IFS= read -r wiersz || [ -n "$wiersz" ]; do
  case "$wiersz" in
    "czekaj: "*)
      tekst=${wiersz#czekaj: }
      koniec=$((SECONDS + limit))
      until grep -qF -- "$tekst" "$robocze/wy"; do
        if [ "$SECONDS" -ge "$koniec" ] || ! kill -0 "$jdb_pid" 2>/dev/null; then
          echo "sesja-jdb: nie doczekano się „$tekst”" >&2
          kod=1
          break 2
        fi
        sleep 0.2
      done ;;
    ""|"#"*) ;;
    *) printf '%s\n' "$wiersz" >&3; sleep 0.3 ;;
  esac
done < "$polecenia"
printf 'quit\n' >&3 2>/dev/null
exec 3>&-
for _ in $(seq 50); do kill -0 "$jdb_pid" 2>/dev/null || break; sleep 0.2; done
kill "$jdb_pid" 2>/dev/null
wait "$jdb_pid" 2>/dev/null
cat "$robocze/wy"
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jdb` · danaco-id-0742 · plik `scripts/sesja-jdb.sh`
