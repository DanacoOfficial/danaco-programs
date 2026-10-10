#!/usr/bin/env bash
# skill: kroj-zastepczy · danaco-id: danaco-id-1087 · program: kroj-zastepczy · plik: scripts/zrodla-local.sh
# Zamienia src: local("Arial") albo local("Times New Roman") w regule kroju zastępczego na listę krojów
# o tych samych metrykach, dostępnych także na Linuksie (Liberation, Arimo, Tinos).
# Użycie: kroj-zastepczy "Inter" | zrodla-local.sh   albo   zrodla-local.sh plik.css
set -euo pipefail
sed -e 's|src: local("Arial");|src: local("Arial"), local("ArialMT"), local("Liberation Sans"), local("Arimo");|' \
    -e 's|src: local("Times New Roman");|src: local("Times New Roman"), local("TimesNewRomanPSMT"), local("Liberation Serif"), local("Tinos");|' \
    "${1:--}"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kroj-zastepczy` · danaco-id-1087 · plik `scripts/zrodla-local.sh`
