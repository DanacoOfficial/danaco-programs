#!/usr/bin/env bash
# skill: marksman
# danaco-id: danaco-id-0782
# program: marksman
# plik: scripts/dokumentacja-proba.sh
#
# Tworzy w bieżącym katalogu dwuplikową dokumentację Markdown z poprawnymi i zerwanymi odnośnikami
# (do pliku, do sekcji, wiki-link) oraz znacznik obszaru roboczego .marksman.toml.
# Użycie: dokumentacja-proba.sh [--bez-znacznika]
set -euo pipefail

printf '# Projekt\n\n## Instalacja\n\nZobacz [konfiguracja](konfiguracja.md#ustawienia) i [brak](nie-ma.md).\nPatrz [[konfiguracja]] oraz [[nieistniejacy]].\n' > README.md
printf '# Konfiguracja\n\n## Ustawienia\n\nTekst.\n' > konfiguracja.md
if [ "${1:-}" != "--bez-znacznika" ]; then
  : > .marksman.toml
fi
echo "dokumentacja próbna: README.md, konfiguracja.md"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `marksman` · danaco-id-0782 · plik `scripts/dokumentacja-proba.sh`
