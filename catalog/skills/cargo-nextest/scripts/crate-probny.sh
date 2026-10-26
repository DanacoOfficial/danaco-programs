#!/bin/sh
# skill: cargo-nextest
# danaco-id: danaco-id-1009
# program: cargo-nextest
# plik: scripts/crate-probny.sh
# Zakłada w KATALOG crate biblioteki Rust „lib1” bez zależności zewnętrznych: funkcje dodaj()
# (z przykładem w dokumentacji) i brutto(), testy dodaje, brutto_23, celowo_zly (celowo nieudany)
# i wolny (#[ignore]). Służy do prób cargo nextest i cargo test --doc.
# Użycie: crate-probny.sh KATALOG
set -eu
K="${1:?podaj katalog}"
mkdir -p "$K/src"
cat > "$K/Cargo.toml" <<'TOML'
[package]
name = "lib1"
version = "0.1.0"
edition = "2024"

[dependencies]
TOML
cat > "$K/src/lib.rs" <<'RS'
/// Dodaje dwie liczby.
///
/// ```
/// assert_eq!(lib1::dodaj(2, 2), 4);
/// ```
pub fn dodaj(a: i32, b: i32) -> i32 {
    a + b
}

pub fn brutto(netto: u64, stawka: u64) -> u64 {
    netto + netto * stawka / 100
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn dodaje() {
        assert_eq!(dodaj(2, 3), 5);
    }

    #[test]
    fn brutto_23() {
        assert_eq!(brutto(10000, 23), 12300);
    }

    #[test]
    fn celowo_zly() {
        assert_eq!(dodaj(2, 2), 5, "suma nie zgadza się");
    }

    #[test]
    #[ignore]
    fn wolny() {
        assert!(dodaj(0, 0) == 0);
    }
}
RS
echo "$K"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cargo-nextest` · danaco-id-1009 · plik `scripts/crate-probny.sh`
