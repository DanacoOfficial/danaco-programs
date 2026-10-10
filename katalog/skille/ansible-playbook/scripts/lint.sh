#!/usr/bin/env bash
# skill: ansible-playbook
# danaco-id: danaco-id-0245
# program: ansible-playbook
# plik: scripts/lint.sh
# ansible-lint w profilu production dla playbooka albo katalogu projektu. Narzędzia nie ma w katalogu programów,
# więc skrypt zakłada jednorazowe środowisko w $TMPDIR/ansible-lint-srodowisko (uv, pierwsze użycie ok. 30 s).
# Użycie: lint.sh [ścieżka ...]   (domyślnie bieżący katalog; PROFIL=min|basic|moderate|safety|shared|production)
set -euo pipefail
srodowisko=${TMPDIR:?brak TMPDIR}/ansible-lint-srodowisko
if [ ! -x "$srodowisko/bin/ansible-lint" ]; then
  uv venv --quiet "$srodowisko" >/dev/null
  uv pip install --quiet --python "$srodowisko/bin/python" ansible-lint >/dev/null
fi
export ANSIBLE_DEPRECATION_WARNINGS=False
PATH="$srodowisko/bin:$PATH" "$srodowisko/bin/ansible-lint" --offline --profile "${PROFIL:-production}" "${@:-.}" 2>&1 \
  | grep -v '^WARNING: PATH altered'
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ansible-playbook` · danaco-id-0245 · plik `scripts/lint.sh`
