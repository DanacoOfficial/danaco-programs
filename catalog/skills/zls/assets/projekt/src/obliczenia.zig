// skill: zls · danaco-id: danaco-id-0923 · program: zls · plik: assets/projekt/src/obliczenia.zig
/// Liczy kwotę netto z kwoty brutto i stawki VAT (0.23 dla 23%).
pub fn netto(brutto: f64, stawka: f64) f64 {
    return brutto / (1.0 + stawka);
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `zls` · danaco-id-0923 · plik `assets/projekt/src/obliczenia.zig`
