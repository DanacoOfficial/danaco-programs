#!/usr/bin/env bash
# skill: ansible-playbook
# danaco-id: danaco-id-0245
# program: ansible-playbook
# plik: scripts/kontrole-przed-wdrozeniem.sh
# Kontrole jakości playbooka przed uruchomieniem na produkcji:
# składnia, lista zadań, sucha próba z różnicami i (opcjonalnie) idempotencja na inwentarzu próbnym.
# Użycie: kontrole-przed-wdrozeniem.sh INWENTARZ PLAYBOOK [--idempotencja] [dodatkowe opcje ansible-playbook]
set -euo pipefail
inwentarz=${1:?podaj inwentarz}
playbook=${2:?podaj playbook}
shift 2
idempotencja=0
if [ "${1:-}" = "--idempotencja" ]; then idempotencja=1; shift; fi
export ANSIBLE_DEPRECATION_WARNINGS=False
log=$(mktemp)
trap 'rm -f "$log"' EXIT

uruchom() { ansible-playbook -i "$inwentarz" "$playbook" "$@" >"$log" 2>&1; }

uruchom --syntax-check "$@" || { cat "$log"; echo "KONTROLA składnia: BŁĄD"; exit 1; }
echo "KONTROLA składnia: OK"
uruchom --list-tasks "$@" && grep -E '^\s{6}\S' "$log" | sed 's/^ */  zadanie: /'
uruchom --check --diff "$@" || { cat "$log"; echo "KONTROLA sucha próba: BŁĄD"; exit 1; }
grep -E '^\S+ +: ok=' "$log" | sed 's/^/  check: /'
echo "KONTROLA sucha próba: OK"
if [ "$idempotencja" = 1 ]; then
  uruchom "$@" || { cat "$log"; echo "KONTROLA pierwszy przebieg: BŁĄD"; exit 1; }
  uruchom "$@" || { cat "$log"; echo "KONTROLA drugi przebieg: BŁĄD"; exit 1; }
  if grep -E '^\S+ +: ok=' "$log" | grep -vq 'changed=0'; then
    grep -E '^\S+ +: ok=' "$log"; echo "KONTROLA idempotencja: BŁĄD (drugi przebieg coś zmienił)"; exit 1
  fi
  echo "KONTROLA idempotencja: OK"
fi
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ansible-playbook` · danaco-id-0245 · plik `scripts/kontrole-przed-wdrozeniem.sh`
