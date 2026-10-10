#!/usr/bin/env bash
# skill: cargo-mutants
# danaco-id: danaco-id-1008
# program: cargo-mutants
# plik: scripts/zaloz-crate.sh
# Zakłada w KATALOG crate "rabaty" z funkcją rabat(kwota_gr, staly) i testami.
# Domyślnie testy są słabe (asercja "> 0", brak przypadku stałego klienta), więc mutanty przeżywają;
# --mocne-testy dodaje dokładne wartości i granicę progu, które zabijają wszystkie mutanty.
# Użycie: zaloz-crate.sh KATALOG [--mocne-testy]
set -euo pipefail
katalog=${1:?Użycie: zaloz-crate.sh KATALOG [--mocne-testy]}
mkdir -p "$katalog/src"
printf '[package]\nname = "rabaty"\nversion = "0.1.0"\nedition = "2021"\n\n[dependencies]\n' > "$katalog/Cargo.toml"
cat > "$katalog/src/lib.rs" <<'RS'
/// Rabat w groszach: 5% od 100 000 gr, stały klient +2 pp.
pub fn rabat(kwota_gr: u64, staly: bool) -> u64 {
    let mut proc = if kwota_gr >= 100_000 { 5 } else { 0 };
    if staly { proc += 2; }
    kwota_gr * proc / 100
}

#[cfg(test)]
mod testy {
    use super::*;

    #[test]
    fn duza_kwota_ma_rabat() { assert!(rabat(200_000, false) > 0); }

    #[test]
    fn mala_kwota_bez_rabatu() { assert_eq!(rabat(1_000, false), 0); }
RS
if [ "${2:-}" = "--mocne-testy" ]; then
  cat >> "$katalog/src/lib.rs" <<'RS'

    #[test]
    fn dokladna_wartosc() { assert_eq!(rabat(200_000, false), 10_000); }

    #[test]
    fn granica_progu() {
        assert_eq!(rabat(100_000, false), 5_000);
        assert_eq!(rabat(99_999, false), 0);
    }

    #[test]
    fn staly_klient() { assert_eq!(rabat(1_000, true), 20); }
RS
fi
echo "}" >> "$katalog/src/lib.rs"
echo "$katalog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cargo-mutants` · danaco-id-1008 · plik `scripts/zaloz-crate.sh`
