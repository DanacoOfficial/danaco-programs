// skill: kontrola
// danaco-id: danaco-id-0643
// program: kontrola
// plik: assets/wzorce-testow/tabela.rs
// Wzór testu tabelarycznego (Rust), do modułu testów w pliku z funkcją `odsetki`.
// Wartości oczekiwane pochodzą z wymagania: 8% rocznie do 30 dni zwłoki włącznie, 12% od 31 dnia, wynik do groszy.
#[test]
fn odsetki_tabela() {
    let przypadki = [
        (1000.0, 0, 0.0),
        (1000.0, -3, 0.0),
        (36500.0, 1, 8.0),
        (1000.0, 10, 2.19),
        (1000.0, 30, 6.58),
        (1000.0, 31, 10.19),
        (36500.0, 365, 4380.0),
    ];
    for (kwota, dni, oczekiwane) in przypadki {
        assert_eq!(odsetki(kwota, dni), oczekiwane, "kwota {kwota}, dni {dni}");
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `danaco-quality-check` · danaco-id-0643 · plik `assets/wzorce-testow/tabela.rs`
