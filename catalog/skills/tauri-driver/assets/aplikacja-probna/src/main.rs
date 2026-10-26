// skill: tauri-driver
// danaco-id: danaco-id-1056
// program: tauri-driver
// plik: assets/aplikacja-probna/src/main.rs
#[tauri::command]
fn przywitaj(imie: &str) -> String {
    format!("Witaj, {imie}! Pozdrowienia z Rusta.")
}

fn main() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![przywitaj])
        .run(tauri::generate_context!())
        .expect("nie udało się uruchomić aplikacji");
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `tauri-driver` · danaco-id-1056 · plik `assets/aplikacja-probna/src/main.rs`
