#!/usr/bin/env bash
# skill: nfpm
# danaco-id: danaco-id-0794
# program: nfpm
# plik: scripts/projekt-probny.sh
#
# Przygotowuje w bieżącym katalogu komplet plików do assets/nfpm-wzor.yaml: program demo,
# konfigurację demo.conf, skrypty postinst.sh (tworzy /var/lib/demo) i postrm.sh (sprząta przy
# purge), kopię wzoru jako nfpm.yaml oraz pusty katalog dist/ na paczki.
# Użycie: projekt-probny.sh   (uruchamiaj w pustym katalogu projektu)
set -euo pipefail

katalog_skilla="$(cd "$(dirname "$0")/.." && pwd)"
printf '#!/bin/sh\necho "demo uruchomiony"\n' > demo
printf 'port=8080\n' > demo.conf
printf '#!/bin/sh\nset -e\nmkdir -p /var/lib/demo\n' > postinst.sh
printf '#!/bin/sh\nset -e\nif [ "$1" = "purge" ]; then rm -rf /var/lib/demo; fi\n' > postrm.sh
cp "$katalog_skilla/assets/nfpm-wzor.yaml" nfpm.yaml
mkdir -p dist
echo "projekt próbny gotowy: nfpm.yaml, demo, demo.conf, postinst.sh, postrm.sh, dist/"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `nfpm` · danaco-id-0794 · plik `scripts/projekt-probny.sh`
