// skill: rust-lldb · danaco-id: danaco-id-0859 · program: rust-lldb · plik: assets/stan.rs
// Program próbny: typowe typy std do podglądu w debugerze.
use std::collections::HashMap;

fn main() {
    let v = vec![1, 2, 3];
    let imie = String::from("Ala");
    let opcja: Option<u32> = Some(7);
    let mut m = HashMap::new();
    m.insert("klucz", 42);
    // Pułapka w przepisach stoi w wierszu 12 (println).
    println!("{} {} {:?} {:?}", v.len(), imie, opcja, m);
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
