#!/usr/bin/env bash
# skill: ansible-playbook
# danaco-id: danaco-id-0245
# program: ansible-playbook
# plik: scripts/mierz-idempotencje.sh
# Mierzy idempotencję: dwa kolejne przebiegi playbooka, liczba changed na host w każdym, a gdy drugi przebieg
# coś zmienia - nazwy zadań, które zmieniły stan. Kod wyjścia 1, gdy drugi przebieg ma changed > 0.
# Użycie: mierz-idempotencje.sh PLAYBOOK [opcje ansible-playbook, np. -i hosty.ini --tags konfiguracja]
# Wykonuje playbook naprawdę (dwa razy) - uruchamiaj na celu próbnym albo hoście, na którym zmiana jest zamierzona.
set -euo pipefail
playbook=${1:?podaj playbook}
shift
export ANSIBLE_DEPRECATION_WARNINGS=False
dziennik=$(mktemp)
trap 'rm -f "$dziennik"' EXIT

przebieg() {
  ansible-playbook "$playbook" "$@" -v >"$dziennik" 2>&1 || { cat "$dziennik"; echo "przebieg zakończony błędem"; exit 2; }
  grep -E '^\S+ +: ok=' "$dziennik" | sed -E 's/ +: ok=([0-9]+) +changed=([0-9]+).*/ ok=\1 changed=\2/'
}

echo "== przebieg 1"; przebieg "$@" | sed 's/^/  /'
echo "== przebieg 2"; drugi=$(przebieg "$@"); echo "$drugi" | sed 's/^/  /'
razem=$(echo "$drugi" | sed -E 's/.*changed=([0-9]+)/\1/' | paste -sd+ | bc)
if [ "$razem" -gt 0 ]; then
  echo "zadania zmieniające stan w drugim przebiegu:"
  awk '/^TASK \[/{z=$0} /^changed: /{print "  " z}' "$dziennik" | sort -u
  echo "IDEMPOTENCJA: BŁĄD (changed=$razem)"; exit 1
fi
echo "IDEMPOTENCJA: OK (changed=0)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ansible-playbook` · danaco-id-0245 · plik `scripts/mierz-idempotencje.sh`
