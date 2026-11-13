#!/usr/bin/env bash
# skill: danaco-trash-list
# danaco-id: danaco-id-1224
# program: danaco-trash-list
# plik: scripts/sprawdz-kosz.sh
# Sprawdza bez roota stan kosza /danaco-nexus/danaco-trash: właściciel, tryb, ACL usługi panelu diagnostyki, timer naprawy.
# Kod wyjścia: 0 kosz poprawny, 1 wymaga naprawy (sudo danaco-trash-list albo decyzja właściciela).
set -uo pipefail
kosz="${1:-/danaco-nexus/danaco-trash}"
bledy=0
sprawdz() {
  if [ "$2" = "$3" ]; then echo "$1: tak"; else echo "$1: NIE (jest $2)"; bledy=$((bledy + 1)); fi
}
[ -d "$kosz" ] || { echo "brak katalogu $kosz"; exit 1; }
sprawdz "właściciel root:danaco-official" "$(stat -c '%U:%G' "$kosz")" "root:danaco-official"
sprawdz "tryb 3770" "$(stat -c '%a' "$kosz")" "3770"
if command -v getfacl >/dev/null 2>&1; then
  acl=$(getfacl -p "$kosz" 2>/dev/null | grep -c '^user:danaco-diagnostic-service:rwx' || true)
  sprawdz "ACL user:danaco-diagnostic-service:rwx" "$acl" "1"
fi
stan_timera=$(systemctl is-active danaco-trash-permissions.timer 2>/dev/null || true)
sprawdz "timer danaco-trash-permissions.timer aktywny" "$stan_timera" "active"
if [ "$bledy" -eq 0 ]; then echo "kosz poprawny"; else echo "kosz wymaga naprawy: sudo danaco-trash-list"; exit 1; fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-trash-list` · danaco-id-1224 · plik `scripts/sprawdz-kosz.sh`
