---
name: cargo-modules
description: "Pokazuje wewnętrzną strukturę crate'a Rust (cargo-modules 0.27.0): drzewo modułów, typów i funkcji z widocznością (structure), graf rzeczywistych zależności między modułami w formacie DOT (dependencies) i pliki .rs niepodpięte żadnym mod (orphans, kod 1). Używaj przed refaktoryzacją nieznanego crate'a, do przeglądu architektury i kontroli warstw (domena nie zależy od infrastruktury), przy „jak zbudowany jest ten projekt Rust”, „narysuj graf modułów”, „czy są osierocone pliki”, „cykl między modułami”. Zależności między crate'ami pokazuje cargo tree, graf importów JS/TS — depcruise."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie jako cargo-modules lub cargo modules (nakładka bin/cargo-modules); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0657
  program: cargo-modules
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.27.0"
---

# cargo-modules — struktura i graf modułów crate'a Rust

cargo-modules 0.27.0 analizuje crate silnikiem rust-analyzer (bez generowania kodu maszynowego). Uruchamiaj w katalogu z `Cargo.toml` albo z `--manifest-path`. Mały crate — ok. 1 s.

## Kiedy cargo-modules, a kiedy inny program

| Pytanie | Program |
|---|---|
| z czego składa się crate, co jest publiczne | **cargo-modules structure** |
| który moduł używa którego | **cargo-modules dependencies** |
| pliki `.rs` bez `mod` | **cargo-modules orphans** |
| zależności między crate'ami | `cargo tree` |
| graf importów JS/TS | `depcruise` |
| martwe funkcje wewnątrz modułów | ostrzeżenia `dead_code` z `cargo check` |

## Zasady

- W crate z biblioteką i binarką wskaż cel: `--lib` albo `--bin NAZWA`.
- Kolory ANSI pojawiają się także w potoku — do plików i skryptów ustaw `NO_COLOR=1`.
- `--focus-on` wymaga pełnej ścieżki z nazwą crate'a albo `crate::` (`mo::domena::*`); sama nazwa modułu daje `no items found matching use tree`.
- `dependencies` zawsze z `--no-sysroot` (bez tego graf zalewają węzły `std`/`core`); `--no-externs` usuwa zewnętrzne crate'y.
- Krawędź `uses` powstaje z typów w sygnaturach i ciałach funkcji; wywołanie funkcji powiązanej przez samą ścieżkę (`crate::infra::Baza::zapisz(…)`) bez użycia typu w sygnaturze w 0.27 nie tworzy krawędzi — sprawdzając warstwy, analizuj też `rg 'crate::infra'`.
- `orphans` kończy się kodem 1 przy znalezisku (z `--deny` i bez) — gotowa kontrola w CI.
- `--acyclic` ocenia graf przed filtrami i potrafi wskazać „cykl” typ ↔ własna metoda; do kontroli warstw używaj `scripts/warstwy.sh`.

## Przepisy

Skrypt `scripts/crate-warstwy.sh` tworzy w bieżącym katalogu crate `mo` z modułami `domena` i `infra` (z celowym naruszeniem warstw), modułem prywatnym `pomoce` i osieroconym plikiem `src/stary.rs`.

### 1. Drzewo struktury z widocznością

```bash przepis
bash "$SKILL_DIR/scripts/crate-warstwy.sh" && cd mo
NO_COLOR=1 cargo-modules structure --lib
# oczekiwane: mod pomoce: pub(crate)
# oczekiwane: struct Zamowienie: pub
```

### 2. Osierocony plik jako kontrola

```bash przepis
bash "$SKILL_DIR/scripts/crate-warstwy.sh" && cd mo
NO_COLOR=1 cargo-modules orphans --lib > sieroty.txt 2>&1 || echo "kod $?"
grep -o "orphaned module \`stary\`" sieroty.txt
# oczekiwane: kod 1
# oczekiwane: orphaned module `stary`
```

### 3. Krawędzie między warstwami

```bash przepis
bash "$SKILL_DIR/scripts/crate-warstwy.sh" && cd mo
NO_COLOR=1 cargo-modules dependencies --lib --no-externs --no-sysroot --no-owns 2>/dev/null > graf.dot
bash "$SKILL_DIR/scripts/warstwy.sh" graf.dot
# oczekiwane: domena -> infra
# oczekiwane: infra -> domena
```

Para `domena -> infra` i `infra -> domena` to cykl warstw. Naprawa: kontrakt (`trait Repozytorium`) w domenie, implementacja w infrastrukturze — potem zostaje tylko `infra -> domena`. W CI: `bash warstwy.sh graf.dot | grep -q 'domena -> infra' && exit 1`.

### 4. Obraz grafu

```bash
NO_COLOR=1 cargo-modules dependencies --lib --no-sysroot --no-externs --layout dot > graf.dot
dot -Tsvg graf.dot -o graf.svg
```

Graphviz może wypisać `Error: lost … edge` przy krawędziach między sąsiednimi węzłami — sprawdzaj istnienie i rozmiar pliku, nie samo słowo „Error”.

## Pliki paczki

- `scripts/crate-warstwy.sh` — tworzy przykładowy crate `mo` (domena, infrastruktura, osierocony plik); użyj do nauki i do sprawdzenia, czy cargo-modules działa.
- `scripts/warstwy.sh` — z pliku DOT wypisuje zliczone krawędzie między modułami najwyższego poziomu (`N a -> b`); kontrola architektury w CI.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd wyboru celu | crate ma lib i bin | `--lib` albo `--bin NAZWA` |
| `no items found matching use tree` | `--focus-on` bez nazwy crate'a | `--focus-on 'nazwa::modul::*'` |
| graf pełen `std::…` | brak `--no-sysroot` | dodaj `--no-sysroot` |
| znane wywołanie nie ma krawędzi | wywołanie przez ścieżkę bez użycia typu | uzupełnij kontrolę przez `rg` |
| kody `[38;5;…m` w pliku | kolory w potoku | `NO_COLOR=1` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-modules` · danaco-id-0657 · plik `SKILL.md`
