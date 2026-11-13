---
name: cargo-binstall
description: "Instaluje gotowe binarki narzędzi Rust z wydań GitHub i QuickInstall zamiast kompilować je jak cargo install (cargo-binstall 1.24.0, wołany jako cargo binstall). Używaj, gdy trzeba szybko dostać narzędzie CLI z crates.io do katalogu projektu, do CI klienta albo do jednorazowej próby w $TMPDIR, przy „zainstaluj narzędzie cargo bez kompilacji”, „cargo install trwa za długo”, „przypnij wersję narzędzia w CI”. Najpierw sprawdź katalog programów serwera — wiele narzędzi (cargo-nextest, cargo-deny, cargo-machete) już tam jest."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie jako cargo binstall (nakładka bin/cargo-binstall, wymaga sieci); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0650
  program: cargo-binstall
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.24.0"
---

# cargo-binstall — gotowe binarki narzędzi Rust

cargo-binstall 1.24.0 szuka binarki narzędzia w kolejności strategii: metadane crate'a (`crate-meta-data`, wydania GitHub), serwis QuickInstall (`quick-install`), a na końcu kompilacja (`compile`, czyli `cargo install`). Wymaga sieci (crates.io, GitHub).

## Kiedy binstall, a kiedy inny sposób

| Zadanie | Sposób |
|---|---|
| narzędzie już jest w `/danaco-nexus/danaco-programs/bin` | użyj go — nie instaluj drugi raz |
| narzędzie do projektu, CI klienta, jednorazowa próba | **cargo binstall** do `--install-path` w projekcie lub `$TMPDIR` |
| narzędzie bez gotowych binarek dla Linuksa | `cargo install --root KATALOG` (minuty kompilacji) |
| trwałe narzędzie dla wszystkich kont serwera | wpis do katalogu programów przez właściciela, nie `$CARGO_HOME/bin` |

## Zasady

- Wersję podaje `cargo binstall -V`; `--version` oznacza wersję **pakietu do instalacji**.
- Agent zawsze dodaje `--no-confirm` (inaczej czeka na klawiaturę) i `--disable-telemetry`.
- `--disable-strategies compile` — bez tego brak gotowej binarki kończy się cichą kompilacją trwającą minuty.
- Domyślny cel to `$CARGO_HOME/bin` konta (`/danaco-nexus/danaco-cache/accounts/<konto>/cargo/bin`); podawaj `--install-path KATALOG` i `--no-track`, żeby nie zapisywać metadanych instalacji w `CARGO_HOME`.
- Wersję przypinaj: `nazwa@1.2.3` — powtarzalność w CI.
- `--dry-run` pokazuje, co i skąd zostałoby zainstalowane, bez zapisu.
- Binarki z sieci to cudzy kod: sprawdź źródło crate'a; `--only-signed` wymaga podpisu wydania (nie każde narzędzie go ma).

## Przepisy

### 1. Plan instalacji bez zapisu

```bash przepis
# limit: 120
cargo binstall --no-confirm --disable-telemetry --dry-run --install-path ./narz hexyl@0.16.0 2>&1 | grep -E 'hexyl =>|Dry-run'
test ! -e narz/hexyl && echo "nic nie zapisano"
# oczekiwane: Dry-run: Not proceeding to install fetched binaries
# oczekiwane: nic nie zapisano
```

### 2. Instalacja do katalogu projektu, bez kompilacji i bez śladu w CARGO_HOME

```bash przepis
# limit: 120
cargo binstall --no-confirm --disable-telemetry --no-track --disable-strategies compile --install-path ./narz hexyl@0.16.0 >/dev/null 2>&1
./narz/hexyl --version
printf 'Ala' | ./narz/hexyl --plain
# oczekiwane: hexyl 0.16.0
# oczekiwane: 41 6c 61
```

### 3. Wersja programu i brak crate'a

```bash przepis
# limit: 120
cargo binstall -V
cargo binstall --no-confirm --disable-telemetry --disable-strategies compile --install-path ./n nie-ma-takiego-crate-xyz-123 2>&1 | grep 'is not found' || true
# oczekiwane: 1.24.0
# oczekiwane: nie-ma-takiego-crate-xyz-123 is not found
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `cargo binstall --version` kończy się błędem | flaga oznacza wersję pakietu | `cargo binstall -V` |
| instalacja trwa minuty | spadek do strategii `compile` | `--disable-strategies compile` |
| polecenie czeka | brak `--no-confirm` | dodaj `--no-confirm` |
| narzędzie „zainstalowane”, ale nie ma go w PATH | `$CARGO_HOME/bin` konta jest na końcu PATH albo cel inny | `--install-path` i wywołanie pełną ścieżką |
| `Permission denied` w `…/kod/rust/cargo` | wywołanie z pominięciem nakładki | `CARGO_HOME=/danaco-nexus/danaco-cache/accounts/$USER/cargo` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-binstall` · danaco-id-0650 · plik `SKILL.md`
