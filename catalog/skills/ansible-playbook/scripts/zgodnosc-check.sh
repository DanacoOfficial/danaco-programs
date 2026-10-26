#!/usr/bin/env bash
# skill: ansible-playbook
# danaco-id: danaco-id-0245
# program: ansible-playbook
# plik: scripts/zgodnosc-check.sh
# Porównuje zapowiedź --check z rzeczywistością: changed na host z suchej próby i z przebiegu właściwego.
# Rozbieżność znaczy, że --check kłamie (zadania command/shell pomijane, zależności między zadaniami) i na tym
# playbooku nie wolno mu ufać bez poprawek. Wykonuje playbook naprawdę - tylko cel próbny lub zamierzona zmiana.
# Użycie: zgodnosc-check.sh PLAYBOOK [opcje ansible-playbook]
set -euo pipefail
playbook=${1:?podaj playbook}
shift
export ANSIBLE_DEPRECATION_WARNINGS=False
dziennik=$(mktemp)
trap 'rm -f "$dziennik"' EXIT
zmiany() { grep -E '^\S+ +: ok=' "$dziennik" | sed -E 's/^(\S+) +: ok=[0-9]+ +changed=([0-9]+).*/\1=\2/' | paste -sd' '; }
ansible-playbook "$playbook" "$@" --check >"$dziennik" 2>&1 || { cat "$dziennik"; exit 2; }
zapowiedz=$(zmiany)
ansible-playbook "$playbook" "$@" >"$dziennik" 2>&1 || { cat "$dziennik"; exit 2; }
rzeczywiste=$(zmiany)
echo "check:     $zapowiedz"
echo "rzeczywiste: $rzeczywiste"
if [ "$zapowiedz" = "$rzeczywiste" ]; then echo "ZGODNOŚĆ CHECK: OK"; else echo "ZGODNOŚĆ CHECK: ROZBIEŻNOŚĆ"; exit 1; fi
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ansible-playbook` · danaco-id-0245 · plik `scripts/zgodnosc-check.sh`
