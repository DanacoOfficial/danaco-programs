// skill: dx
// danaco-id: danaco-id-0697
// program: dx
// plik: assets/main.rs
use dioxus::prelude::*;

fn main() {
    dioxus::launch(app);
}

#[component]
fn app() -> Element {
    let mut n = use_signal(|| 0);
    rsx! {
        div {
            h1 { "Licznik" }
            button { onclick: move |_| n += 1, "Kliknięcia: {n}" }
        }
    }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `dx` · danaco-id-0697 · plik `assets/main.rs`
