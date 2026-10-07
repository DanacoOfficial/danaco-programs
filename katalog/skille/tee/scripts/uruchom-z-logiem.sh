#!/usr/bin/env bash
# skill: tee
# danaco-id: danaco-id-0224
# program: tee
# plik: scripts/uruchom-z-logiem.sh
# Uruchamia polecenie, pokazuje jego wyjście (stdout i stderr) i dopisuje je do pliku logu przez tee -a.
# Kod wyjścia skryptu to kod polecenia, nie tee. Użycie: uruchom-z-logiem.sh PLIK_LOGU POLECENIE [ARGUMENTY ...]
log="${1:?podaj plik logu}"
shift
if [ "$#" -eq 0 ]; then
  echo "BŁĄD: podaj polecenie do uruchomienia" >&2
  exit 2
fi
mkdir -p "$(dirname "$log")"
"$@" 2>&1 | tee -a "$log"
kod="${PIPESTATUS[0]}"
echo "kod polecenia: ${kod}" | tee -a "$log"
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tee` · danaco-id-0224 · plik `scripts/uruchom-z-logiem.sh`
