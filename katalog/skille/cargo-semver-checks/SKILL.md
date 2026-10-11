---
name: cargo-semver-checks
description: "Porównuje publiczne API biblioteki Rust z poprzednią wersją i wykrywa zmiany łamiące zgodność semantyczną: usunięte lub zmienione funkcje, pola, typy, cechy, zmiana liczby parametrów, utracone implementacje (cargo-semver-checks 0.51, ponad 200 kontroli). Baza porównania: wydanie z crates.io, rewizja git albo katalog. Używaj zawsze przed publikacją crate'u i w CI biblioteki, gdy trzeba rozstrzygnąć, czy zmiana wymaga wersji głównej, przy „semver”, „breaking change w rust”. Podatności i zakazane zależności sprawdza cargo-deny."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1300
  program: cargo-semver-checks
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.51.0"
---

# cargo-semver-checks: lamiące zmiany API biblioteki Rust

cargo-semver-checks buduje dokumentację rustdoc w JSON dla wersji bazowej i bieżącej, po czym uruchamia zapytania (lints), każde z typem `major` albo `minor`. Wynik kończy podsumowanie, jaka zmiana numeru wersji jest wymagana. Kod wyjścia 0 oznacza brak łamiących zmian, 100 ich obecność. Działa na stabilnym kompilatorze.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| czy zmiana API łamie zgodność semantyczną | **cargo-semver-checks** |
| nieużywane zależności | `cargo-udeps`, `cargo-machete` |
| podatności i zakazane zależności | `cargo-audit`, `cargo-deny` |
| budowa i testy | `cargo` |
| publikacja i wersjonowanie wydań | `cargo publish`, `release-plz` |

## Przepisy

### Zmiana łamiąca: nowy parametr i usunięte pole

Katalog `nowa` ma zmienione API względem `stara`; kod 100 i dwie kontrole major.

```bash przepis
cargo new --vcs none -q --lib stara
printf 'pub fn dodaj(a: i32, b: i32) -> i32 { a + b }\npub struct Punkt { pub x: i32, pub y: i32 }\n' > stara/src/lib.rs
cp -r stara nowa
printf 'pub fn dodaj(a: i32, b: i32, c: i32) -> i32 { a + b + c }\npub struct Punkt { pub x: i32 }\n' > nowa/src/lib.rs
cd nowa
cargo-semver-checks semver-checks --baseline-root ../stara > ../wynik.txt 2>&1 || echo "kod=$?"
grep -E 'function_parameter_count_changed|struct_pub_field_missing' ../wynik.txt | head -n 2
grep -E 'Summary' ../wynik.txt
# limit: 300
# oczekiwane: kod=100
# oczekiwane: function_parameter_count_changed
# oczekiwane: 2 major and 0 minor checks failed
```

### Zmiana zgodna: dodana funkcja

Dodanie elementu to zmiana `minor` — wynik bez błędów.

```bash przepis
cargo new --vcs none -q --lib stara
printf 'pub fn dodaj(a: i32, b: i32) -> i32 { a + b }\npub struct Punkt { pub x: i32, pub y: i32 }\n' > stara/src/lib.rs
cp -r stara nowa
printf 'pub fn dodaj(a: i32, b: i32) -> i32 { a + b }\npub fn odejmij(a: i32, b: i32) -> i32 { a - b }\npub struct Punkt { pub x: i32, pub y: i32 }\n' > nowa/src/lib.rs
cd nowa
cargo-semver-checks semver-checks --baseline-root ../stara > ../wynik.txt 2>&1 && echo zgodne
grep -E 'Summary' ../wynik.txt
# limit: 300
# oczekiwane: zgodne
# oczekiwane: no semver update required
```

### Wykaz kontroli

`--list` wypisuje identyfikatory kontroli z typem major lub minor — przydatne, by zrozumieć raport.

```bash przepis
cargo-semver-checks semver-checks --list > lista.txt
awk 'NR == 3 {print $1, $2}' lista.txt
grep -c ' major ' lista.txt
# oczekiwane: attribute_proc_macro_missing major
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `baseline-root` z inną nazwą crate'u | porównywane crate'y muszą mieć tę samą nazwę w Cargo.toml | `--baseline-rev` (git) albo skopiuj katalog z tą samą nazwą |
| brak wersji bazowej | crate nieopublikowany w crates.io | `--baseline-rev origin/main` albo `--baseline-root` |
| raport o kontroli major przy pre-1.0 | w 0.x zmiana `minor` numeru też jest łamiąca | `--release-type minor` zgodnie z planowanym numerem |
| pierwszy przebieg trwa dłużej | kompilacja rustdoc JSON obu wersji | kolejne przebiegi korzystają z pamięci `target` |
| zmiana cech (features) niewidoczna | domyślnie sprawdza cechy domyślne | `--all-features` albo `--features` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-semver-checks` · danaco-id-1300 · plik `SKILL.md`
