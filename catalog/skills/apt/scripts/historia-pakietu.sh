#!/usr/bin/env bash
# skill: apt
# danaco-id: danaco-id-1215
# program: apt
# plik: scripts/historia-pakietu.sh
# Pokazuje, kiedy pakiet był instalowany, aktualizowany albo usuwany, z historii apt (także plików .gz po rotacji).
# Użycie: historia-pakietu.sh PAKIET [KATALOG_LOGÓW]   (domyślnie /var/log/apt; plik czytelny bez roota)
set -euo pipefail
pakiet="${1:?podaj nazwę pakietu, np. openssh-server}"
katalog="${2:-/var/log/apt}"
shopt -s nullglob
pliki=("$katalog"/history.log.*.gz "$katalog"/history.log)
if [ "${#pliki[@]}" -eq 0 ]; then
  echo "BŁĄD: brak plików history.log w $katalog" >&2
  exit 2
fi
for plik in "${pliki[@]}"; do
  zcat -f -- "$plik"
done | awk -v p="$pakiet" '
  /^Start-Date:/ { data = $2 " " $3; kto = ""; next }
  /^(Commandline|Requested-By):/ { if (kto == "") { kto = $0; sub(/^[^:]*: /, "", kto) } ; next }
  /^(Install|Upgrade|Downgrade|Remove|Purge|Reinstall):/ {
    akcja = $1; sub(/:$/, "", akcja)
    tresc = $0; sub(/^[^:]*: /, "", tresc)
    n = split(tresc, wpisy, /\), /)
    for (i = 1; i <= n; i++) {
      split(wpisy[i], czesci, " ")
      nazwa = czesci[1]; sub(/:.*/, "", nazwa)
      if (nazwa == p) { w = wpisy[i]; sub(/^[^ ]* \(/, "", w); sub(/\)$/, "", w); print data "  " akcja "  " w "  [" kto "]"; ile++ }
    }
  }
  END { if (!ile) { print "brak wpisów dla pakietu " p; exit 1 } }' | sort

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `apt` · danaco-id-1215 · plik `scripts/historia-pakietu.sh`
