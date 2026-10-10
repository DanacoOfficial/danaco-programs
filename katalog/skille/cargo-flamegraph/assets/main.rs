// skill: cargo-flamegraph · danaco-id-0654 · program: cargo-flamegraph · plik: assets/main.rs
// Program próbny: dwie gorące funkcje; black_box nie pozwala optymalizatorowi usunąć pętli.
fn suma_polowek(n: u64) -> f64 {
    let mut s = 0.0;
    for i in 0..n {
        s += std::hint::black_box(i as f64 * 0.5);
    }
    s
}

fn szereg_harmoniczny(n: u64) -> f64 {
    let mut s = 1.0;
    for i in 1..n {
        s += std::hint::black_box(1.0 / i as f64);
    }
    s
}

fn main() {
    let mut s = 0.0;
    for _ in 0..10 {
        s += suma_polowek(20_000_000);
        s += szereg_harmoniczny(20_000_000);
    }
    println!("{s:.0}");
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
