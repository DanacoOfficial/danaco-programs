---
name: cargo-udeps
description: "Znajduje w projekcie Rust zależności zadeklarowane w Cargo.toml, których kod nie używa: normalne, dev i build, w całym workspace, po kompilacji projektu (cargo-udeps 0.1.61, polecenie cargo udeps). Dokładniejszy od cargo-machete, bo korzysta z informacji kompilatora; wymaga opcji nightly, którą nakładka włącza na stabilnym toolchainie przez RUSTC_BOOTSTRAP. Używaj zawsze przy porządkach zależności, przed publikacją crate'u i w CI Rust, przy „nieużywane zależności rust”. Szybki przegląd bez kompilacji robi cargo-machete."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1299
  program: cargo-udeps
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.1.61"
---

# cargo-udeps: nieużywane zależności Rust

`cargo udeps` kompiluje projekt (`cargo check`) z dodatkowym raportem zależności i porównuje go z `Cargo.toml`. Wynik wymienia nieużywane zależności w sekcjach `dependencies`, `dev-dependencies` i `build-dependencies`; kod wyjścia 1 oznacza ich obecność. Fałszywe trafienia (użycie tylko w doc-testach, makrach, cechach opcjonalnych) wyłącza `[package.metadata.cargo-udeps.ignore]`.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| nieużywane zależności z informacji kompilatora | **cargo-udeps** |
| szybki przegląd bez kompilacji (heurystyka) | `cargo-machete` |
| podatności zależności | `cargo-audit`, `cargo-deny` |
| lamiące zmiany API biblioteki | `cargo-semver-checks` |
| kompilacja i testy projektu | `cargo` |

## Przepisy

### Nieużywane zależności normalne i deweloperskie

Dwa crate'y ścieżkowe zadeklarowane, ale nieużyte w kodzie; wynik wymienia oba, a kod wyjścia to 1.

```bash przepis
cargo new --vcs none -q --lib pomocnicza
cargo new --vcs none -q --lib testowa
cargo new --vcs none -q app
printf '[package]\nname = "app"\nversion = "0.1.0"\nedition = "2024"\n\n[dependencies]\npomocnicza = { path = "../pomocnicza" }\n\n[dev-dependencies]\ntestowa = { path = "../testowa" }\n' > app/Cargo.toml
cd app
cargo-udeps udeps --all-targets > ../wynik.txt 2>&1 || echo "kod=$?"
grep -E '"pomocnicza"|"testowa"|dev-dependencies' ../wynik.txt
# limit: 300
# oczekiwane: kod=1
# oczekiwane: "pomocnicza"
# oczekiwane: "testowa"
```

### Wykluczenie fałszywego trafienia

Zależność używana tylko w sposób niewidoczny dla kompilatora trafia do listy ignorowanych.

```bash przepis
cargo new --vcs none -q --lib pomocnicza
cargo new --vcs none -q --lib testowa
cargo new --vcs none -q app
printf '[package]\nname = "app"\nversion = "0.1.0"\nedition = "2024"\n\n[dependencies]\npomocnicza = { path = "../pomocnicza" }\n\n[dev-dependencies]\ntestowa = { path = "../testowa" }\n' > app/Cargo.toml
cd app
printf '\n[package.metadata.cargo-udeps.ignore]\nnormal = ["pomocnicza"]\ndevelopment = ["testowa"]\n' >> Cargo.toml
cargo-udeps udeps --all-targets > ../wynik.txt 2>&1 && echo czysto
grep -E 'All deps seem to have been used' ../wynik.txt
# limit: 300
# oczekiwane: czysto
# oczekiwane: All deps seem to have been used
```

### Wynik w JSON dla skryptów

`--output json` wypisuje obiekt z polami `success` i `unused_deps`.

```bash przepis
cargo new --vcs none -q --lib pomocnicza
cargo new --vcs none -q --lib testowa
cargo new --vcs none -q app
printf '[package]\nname = "app"\nversion = "0.1.0"\nedition = "2024"\n\n[dependencies]\npomocnicza = { path = "../pomocnicza" }\n\n[dev-dependencies]\ntestowa = { path = "../testowa" }\n' > app/Cargo.toml
cd app
cargo-udeps udeps --all-targets --output json 2>/dev/null > ../wynik.json || true
grep -o '"success":false' ../wynik.json
grep -o '"normal":\["pomocnicza"\]' ../wynik.json
# limit: 300
# oczekiwane: "success":false
# oczekiwane: "normal":["pomocnicza"]
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `the option -Z ... is only accepted on the nightly compiler` | na stabilnym toolchainie opcje nightly są zablokowane | nakładka `cargo-udeps` ustawia `RUSTC_BOOTSTRAP=1`; przy bezpośrednim wywołaniu ustaw tę zmienną |
| fałszywe trafienia | użycie tylko w doc-testach, makrach proceduralnych, cechach opcjonalnych lub `build.rs` | `[package.metadata.cargo-udeps.ignore]` albo sprawdzenie `--all-targets --all-features` |
| brak trafień w dev-dependencies | domyślnie kompiluje tylko cele produkcyjne | `--all-targets` |
| pierwszy przebieg trwa długo | pełna kompilacja zależności | `CARGO_BUILD_JOBS=4`; kolejne przebiegi są szybkie (pamięć `target/`) |
| `cargo udeps` nie jest znane | polecenie nazywa się `cargo-udeps`, podpolecenie `udeps` | `cargo-udeps udeps` albo `cargo udeps`, gdy bin jest w PATH |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-udeps` · danaco-id-1299 · plik `SKILL.md`
