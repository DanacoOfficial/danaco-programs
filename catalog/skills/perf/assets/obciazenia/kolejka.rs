// skill: perf
// danaco-id: danaco-id-0812
// program: perf
// plik: assets/obciazenia/kolejka.rs
use std::collections::VecDeque;
use std::env;

#[inline(never)]
fn przetworz_wolno(mut zadania: Vec<u64>) -> u64 {
    let mut suma = 0;
    while !zadania.is_empty() {
        suma += zadania.remove(0);
    }
    suma
}

#[inline(never)]
fn przetworz_szybko(zadania: Vec<u64>) -> u64 {
    let mut kolejka: VecDeque<u64> = zadania.into();
    let mut suma = 0;
    while let Some(zadanie) = kolejka.pop_front() {
        suma += zadanie;
    }
    suma
}

fn main() {
    let wolny = env::args().nth(1).as_deref() == Some("wolny");
    let zadania: Vec<u64> = (0..100_000).collect();
    let wynik = if wolny { przetworz_wolno(zadania) } else { przetworz_szybko(zadania) };
    println!("{} {}", if wolny { "wolny" } else { "szybki" }, wynik);
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `perf` · danaco-id-0812 · plik `assets/obciazenia/kolejka.rs`
