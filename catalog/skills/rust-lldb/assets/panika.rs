// skill: rust-lldb · danaco-id: danaco-id-0859 · program: rust-lldb · plik: assets/panika.rs
// Program próbny: panika przy indeksie poza zakresem w funkcji pobierz.
fn pobierz(v: &[u8], i: usize) -> u8 {
    v[i]
}

fn main() {
    let dane: Vec<u8> = vec![1, 2];
    println!("{}", pobierz(&dane, 5));
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
