#!/usr/bin/env bash
# skill: ansible-playbook
# danaco-id: danaco-id-0245
# program: ansible-playbook
# plik: scripts/lint.sh
# ansible-lint w profilu production dla playbooka albo katalogu projektu. Od 12.10.2026 ansible-lint jest programem katalogu
# (nakładka bin/ansible-lint, środowisko devops/ansible-lint/srodowisko), więc skrypt tylko go woła.
# Użycie: lint.sh [ścieżka ...]   (domyślnie bieżący katalog; PROFIL=min|basic|moderate|safety|shared|production)
set -euo pipefail
ansible-lint --offline --profile "${PROFIL:-production}" "${@:-.}" 2>&1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ansible-playbook` · danaco-id-0245 · plik `scripts/lint.sh`
