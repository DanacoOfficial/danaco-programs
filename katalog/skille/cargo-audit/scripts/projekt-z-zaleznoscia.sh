#!/usr/bin/env bash
# skill: cargo-audit
# danaco-id: danaco-id-0055
# program: cargo-audit
# plik: scripts/projekt-z-zaleznoscia.sh
# Zakłada w bieżącym katalogu crate biblioteki z podanymi zależnościami i tworzy Cargo.lock,
# żeby sprawdzić cargo audit bez prawdziwego projektu.
# Użycie: projekt-z-zaleznoscia.sh KATALOG 'time = "=0.1.45"' ['inna = "1"' ...]
set -euo pipefail
katalog=${1:?Użycie: projekt-z-zaleznoscia.sh KATALOG ZALEZNOSC...}
shift
mkdir -p "$katalog/src"
{
  printf '[package]\nname = "%s"\nversion = "0.1.0"\nedition = "2021"\n\n[dependencies]\n' "$(basename "$katalog" | tr -c 'a-z0-9_\n' '_')"
  for zalezn in "$@"; do printf '%s\n' "$zalezn"; done
} > "$katalog/Cargo.toml"
printf 'pub fn f() {}\n' > "$katalog/src/lib.rs"
(cd "$katalog" && cargo generate-lockfile -q)
echo "$katalog/Cargo.lock"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cargo-audit` · danaco-id-0055 · plik `scripts/projekt-z-zaleznoscia.sh`
