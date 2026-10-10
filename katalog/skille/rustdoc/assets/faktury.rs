// skill: rustdoc · danaco-id: danaco-id-0861 · program: rustdoc · plik: assets/faktury.rs
//! Obliczenia na fakturach (biblioteka próbna do przepisów rustdoc).

/// Kwota brutto z kwoty netto i stawki VAT w procentach.
///
/// ```
/// assert_eq!(faktury::brutto(100, 23), 123);
/// ```
pub fn brutto(netto: u64, vat: u64) -> u64 {
    netto + netto * vat / 100
}

/// Pomocnicza funkcja widoczna tylko z --document-private-items.
fn prywatna() {}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
