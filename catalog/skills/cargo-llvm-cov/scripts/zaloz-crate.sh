#!/usr/bin/env bash
# skill: cargo-llvm-cov
# danaco-id: danaco-id-1007
# program: cargo-llvm-cov
# plik: scripts/zaloz-crate.sh
# Zakłada w KATALOG crate "klas" z funkcją klasyfikuj() i testem, który pomija gałąź "ujemna".
# Wszystkie gałęzie leżą w jednym wierszu, więc pokrycie linii wynosi 100%, a regionów nie.
# Użycie: zaloz-crate.sh KATALOG
set -euo pipefail
katalog=${1:?Użycie: zaloz-crate.sh KATALOG}
mkdir -p "$katalog/src"
printf '[package]\nname = "klas"\nversion = "0.1.0"\nedition = "2021"\n\n[dependencies]\n' > "$katalog/Cargo.toml"
cat > "$katalog/src/lib.rs" <<'RS'
pub fn klasyfikuj(x: i64) -> &'static str {
    if x < 0 { "ujemna" } else if x == 0 { "zero" } else { "dodatnia" }
}

#[cfg(test)]
mod testy {
    use super::*;

    #[test]
    fn zero_i_dodatnia() {
        assert_eq!(klasyfikuj(0), "zero");
        assert_eq!(klasyfikuj(5), "dodatnia");
    }
}
RS
echo "$katalog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cargo-llvm-cov` · danaco-id-1007 · plik `scripts/zaloz-crate.sh`
