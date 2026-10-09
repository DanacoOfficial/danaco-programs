---
name: cargo-narzedzia-jakosci
description: "Bramki jakości projektu Rust: cargo-audit (podatności i nieutrzymywane paczki z bazy RustSec w Cargo.lock), cargo-llvm-cov (pokrycie regionów i progi --fail-under-*), cargo-fuzz (libFuzzer na stabilnym rustc, minimalizacja crasha, test regresyjny) i cargo-binstall (gotowe binarki narzędzi zamiast kompilacji). Sięgaj przy „sprawdź zależności Rust pod kątem podatności”, „ile kodu pokrywają testy”, „sfuzzuj parser”, „zainstaluj narzędzie cargo bez kompilowania”, „przygotuj CI dla projektu Rust”."
---

# cargo-narzedzia-jakosci — audit, llvm-cov, fuzz, binstall

## 1. Kiedy które narzędzie

| Pytanie | Narzędzie | Co daje | Czego nie daje |
|---|---|---|---|
| Czy zależności mają znane luki albo są porzucone? | `cargo audit` | RUSTSEC z wersją naprawczą | nie wie, czy podatny kod jest wywoływany |
| Których gałęzi testy nie dotykają? | `cargo llvm-cov` | regiony, linie, funkcje; progi | nie mówi, czy asercje są dobre (to: `cargo mutants`, skill `testy-mutacyjne-i-pokrycie`) |
| Czy parser/dekoder wytrzyma dowolne dane? | `cargo fuzz` | crash z plikiem reprodukującym | nie sprawdza poprawności wyniku, tylko awarie i asercje |
| Narzędzie CLI z crates.io bez kompilacji | `cargo binstall` | binarka w sekundy | — |

Polityka licencji, duplikaty wersji, dozwolone źródła i nieużywane zależności: skill
`cargo-audyt-zaleznosci` (cargo-deny, cargo-machete). Projekt wielojęzyczny: `osv-scanner`,
`trivy`.

## 2. Środowisko na danaco-nexus (sprawdzone 01.10.2026)

```bash
. /etc/profile.d/51-danaco-cache.sh      # CARGO_HOME, RUSTUP_HOME, gdy sesja ich nie ma
cargo --version                          # cargo 1.98.1; rustc 1.98.1; tylko toolchain stable
cargo audit --version; cargo llvm-cov --version; cargo fuzz --version; cargo binstall -V
# cargo-audit-audit 0.22.2 · cargo-llvm-cov 0.9.1 · cargo-fuzz 0.13.2 · 1.24.0
```

- `CARGO_HOME` jest od 02.10.2026 na koncie: `/danaco-nexus/danaco-cache/konta/<konto>/cargo` (programy tylko do odczytu;
  ustawia środowisko kont i pomocnik nakładek `bin/.zapis-konta.sh`). Baza RustSec trafia do
  `$CARGO_HOME/advisory-db` konta — pierwsze `cargo audit`/`cargo deny` ją pobiera; `--db` nie jest potrzebne.
- Wywołanie zawsze `cargo <nazwa>` (spacja); `cargo-binstall` podaje wersję przez `-V`
  (`--version` oczekuje wersji pakietu do instalacji).
- Wyniki budowy (`target/`) w katalogu projektu albo `CARGO_TARGET_DIR=$TMPDIR/…` — fuzzing
  dokłada 133 MB `fuzz/target` na mały projekt; sprzątaj.
- Fuzzing to ciężki proces: `nice -n 19 ionice -c3 timeout …`, jeden naraz.
- cargo-fuzz potrzebuje funkcji nightly; nakładka `/danaco-nexus/danaco-programs/bin/cargo-fuzz` sama ustawia
  `RUSTC_BOOTSTRAP=1`, więc działa na stable bez przełączania toolchainu (sprawdzone 01.10.2026).

## 3. cargo audit — podatności w Cargo.lock

### Przepis i interpretacja

```bash
cargo audit                     # 3,5 s z pobraniem bazy (1279 wpisów)
cargo audit --json > audit.json # do raportu i skryptów
cargo tree -i time              # skąd przychodzi podatna paczka (bezpośrednio czy przechodnio)
```

Wynik na projekcie z `time = "=0.1.45"`:

```
Crate:     time
Version:   0.1.45
Title:     Potential segfault in the time crate
ID:        RUSTSEC-2020-0071
Severity:  6.2 (medium)
Solution:  Upgrade to >=0.2.23
error: 1 vulnerability found!            (kod 1)
```

Z paczką nieutrzymywaną (`ansi_term 0.12`): `Warning: unmaintained … RUSTSEC-2021-0139`,
„1 allowed warning found”, **kod 0**. Dopiero `cargo audit -D warnings` daje kod 1.

Decyzje przy każdym zgłoszeniu:

1. **Czy jest wersja naprawcza zgodna z semver?** → `cargo update -p paczka` i ponowny audyt.
2. **Paczka przychodzi przechodnio** (`cargo tree -i`) → aktualizacja paczki nadrzędnej; gdy
   niemożliwa — `[patch.crates-io]` albo zgłoszenie u autora.
3. **Brak poprawki, a podatna funkcja nie jest używana** → wyjątek z uzasadnieniem w
   `.cargo/audit.toml` (`[advisories] ignore = ["RUSTSEC-…"]`) albo `--ignore RUSTSEC-…`;
   każdy wyjątek z datą przeglądu. Nigdy wyjątku „hurtem”.
4. **`unmaintained`/`yanked`** → nie blokuje wydania, ale wpisz do planu wymiany; w CI dla
   nowych projektów `-D warnings`, dla starych — bez, żeby nie paraliżować pracy.

Pułapka: `cargo audit` czyta **`Cargo.lock`**, nie `Cargo.toml`. Po zmianie zależności bez
budowania audyt pokazuje stary stan — najpierw `cargo generate-lockfile` (sprawdzone: po zamianie
zależności w `Cargo.toml` audyt nadal zgłaszał `time`, dopóki lockfile nie został odświeżony).
Biblioteki też powinny mieć `Cargo.lock` w CI, choćby wygenerowany na potrzeby audytu.

JSON do raportu: `vulnerabilities.found`, `vulnerabilities.list[].advisory.id`, `warnings`.

## 4. cargo llvm-cov — pokrycie, które coś znaczy

### Linie kłamią, regiony nie

Funkcja z próby:

```rust
pub fn klasyfikuj(x: i64) -> &'static str {
    if x < 0 { "ujemna" } else if x == 0 { "zero" } else { "dodatnia" }
}
```

Testy sprawdzają tylko `0` i `5`. Wynik (sprawdzone 01.10.2026, 0,3 s po kompilacji):
**linie 100 %, regiony 93,33 % (2 z 30 niepokryte)**. Gałąź `"ujemna"` leży w tej samej linii co
pokryte warunki, więc pokrycie linii jej nie widzi. Dlatego progiem jakości są **regiony**:

```bash
cargo llvm-cov --summary-only                        # tabela: regiony, funkcje, linie
cargo llvm-cov --summary-only --fail-under-lines 95  # kod 0 — przepuszcza lukę
cargo llvm-cov --summary-only --fail-under-regions 95 # kod 1 — łapie ją
cargo llvm-cov --text | grep -B1 '\^0'               # gdzie dokładnie: znacznik ^0 pod regionem
cargo llvm-cov --lcov --output-path lcov.info        # dla CI, Codecov, diff-cover
cargo llvm-cov --html                                # raport w target/llvm-cov/html
```

Jak ustalać próg:

- Nowy projekt: regiony ≥ 90 % i `--fail-uncovered-regions` dla nowych plików.
- Istniejący projekt: zmierz stan, ustaw próg równy obecnemu (zaokrąglony w dół) i podnoś;
  ważniejsze od liczby globalnej jest pokrycie **zmienionych** linii (lcov + `diff-cover`, skill
  `testy-mutacyjne-i-pokrycie`).
- 100 % regionów nie znaczy „dobrze przetestowane” — test bez asercji też pokrywa kod. Po pokryciu
  uruchom `cargo mutants` na krytycznym module.
- `--branch` (pokrycie gałęzi) jest niestabilne — wymaga nightly; na serwerze tylko stable.

## 5. cargo fuzz — awarie na dowolnych danych

### Kiedy fuzzować

Każda funkcja przyjmująca bajty lub tekst z zewnątrz: parsery formatów, dekodery protokołów,
deserializacja, kompresja, wyrażenia. Nie fuzzuj logiki biznesowej bez wejścia binarnego — tu
lepsze są testy własności (`proptest`, skill `testy-mutacyjne-i-wlasciwosciowe`).

### Przepis: od celu do testu regresyjnego (sprawdzone 01.10.2026)

Funkcja z błędem — brak kontroli długości ramki:

```rust
pub fn parsuj(b: &[u8]) -> Option<&[u8]> {
    if b.len() < 5 || &b[0..4] != b"DNC1" { return None; }
    let n = b[4] as usize;
    Some(&b[5..5 + n])          // błąd
}
```

```bash
cargo fuzz init                                # fuzz/Cargo.toml, fuzz/fuzz_targets/fuzz_target_1.rs
cat > fuzz/fuzz_targets/fuzz_target_1.rs <<'EOF'
#![no_main]
use libfuzzer_sys::fuzz_target;
fuzz_target!(|data: &[u8]| { let _ = lib1::parsuj(data); });
EOF
nice -n 19 ionice -c3 timeout 600 cargo fuzz run fuzz_target_1 -- -max_total_time=60
```

Wynik: budowa 8,3 s, awaria po ok. 500 wykonaniach (ułamek sekundy):

```
panicked at src/lib.rs:10:12: range end index 260 out of range for slice of length 8
Test unit written to fuzz/artifacts/fuzz_target_1/crash-1aa22c…
Error: Fuzz target exited with exit status: 77        (cargo fuzz kończy się kodem 1)
```

Plik crasha: `44 4e 43 31 ff ff ff ff` = `DNC1` + długość 255. Czterobajtowa „magia” nie jest
przeszkodą — libFuzzer śledzi porównania ze stałymi (w logu `CMP … DE: "\377\377\377\377"`) i
podstawia je. Trudne dla fuzzera są dopiero sumy kontrolne, skróty i kompresja — wtedy w celu
fuzzingu licz sumę samodzielnie albo wyłącz jej sprawdzanie flagą `cfg(fuzzing)`.

Dalej:

```bash
cargo fuzz tmin fuzz_target_1 fuzz/artifacts/fuzz_target_1/crash-…   # minimalizacja (tu: 5 bajtów)
# poprawka: b.get(5..5 + n)
# test regresyjny z bajtami crasha, NA STAŁE w testach jednostkowych:
#   #[test] fn za_krotka() { assert_eq!(parsuj(b"DNC1\xff"), None); }
cargo test
cargo fuzz run fuzz_target_1 -- -max_total_time=30    # Done 48 218 555 runs in 31 second(s), kod 0
```

Zasady dobrego celu fuzzingu:

- Cel nie może sam panikować na poprawnie odrzuconym wejściu (`let _ =`, nie `.unwrap()`).
- Dodaj **asercje własności** w celu, np. „parsowanie → serializacja → parsowanie daje to samo”;
  fuzzer wtedy szuka też błędów logicznych, nie tylko paniki.
- Korpus startowy (`fuzz/corpus/<cel>/`) z kilku poprawnych plików przyspiesza dotarcie w głąb.
- Długość wejścia ogranicz `-max_len=` do realnych rozmiarów formatu.
- Budżet: na przegląd 60–300 s na cel; nocne CI dłużej. Brak crasha po krótkim czasie to nie
  dowód poprawności — podaj w raporcie liczbę wykonań i czas.

## 6. cargo binstall — narzędzia bez kompilacji

```bash
cargo binstall --no-confirm --disable-telemetry --install-path "$TMPDIR/narzedzia" --root "$TMPDIR/narzedzia-root" cargo-nextest
# Done in 2,87 s; cargo-nextest 0.9.146 (36 MB)
```

Najpierw sprawdź katalog serwera — `cargo-nextest`, `cargo-mutants`, `cargo-deny`,
`cargo-machete`, `cargo-flamegraph`, `cargo-zigbuild` i inne już są w `/danaco-nexus/danaco-programs/bin`.
binstall służy do odtworzenia narzędzi w CI klienta albo do jednorazowej próby w `$TMPDIR`;
trwała instalacja na serwerze to wpis do katalogu programów przez właściciela, nie `~/.cargo/bin`.
W CI przypinaj wersję (`cargo binstall cargo-nextest@0.9.146`).

## 7. Bramka jakości projektu Rust (CI lub przed oddaniem)

```bash
set -e
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo generate-lockfile                         # tylko gdy brak Cargo.lock
cargo audit -D warnings                         # w starym projekcie bez -D warnings
cargo llvm-cov --summary-only --fail-under-regions 90
timeout 400 cargo fuzz run cel -- -max_total_time=300   # gdy są parsery
```

Raport dla klienta: lista RUSTSEC z decyzją (aktualizacja/wyjątek/wymiana), pokrycie regionów
z listą niepokrytych miejsc, wynik fuzzingu (czas, liczba wykonań, crashe z plikami i testami
regresyjnymi).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| audyt pokazuje paczkę, której już nie ma w `Cargo.toml` | nieodświeżony `Cargo.lock` | `cargo generate-lockfile` / `cargo update` |
| audyt kod 0 mimo ostrzeżeń `unmaintained` | ostrzeżenia nie blokują | `-D warnings` |
| `the option Z is only accepted on the nightly compiler` | `cargo-fuzz` spoza nakładki serwera | `RUSTC_BOOTSTRAP=1` albo nakładka z `/danaco-nexus/danaco-programs/bin` |
| pokrycie linii 100 %, a gałąź nieprzetestowana | kilka gałęzi w jednej linii | progi na regionach |
| cel fuzzingu „znajduje” własny `unwrap` | cel panikuje na odrzuceniu | `let _ =`, obsługa `Err` w celu |
| `cargo binstall --version` → błąd | flaga oznacza wersję pakietu | `cargo binstall -V` |
| `CARGO_HOME` nieustawione w sesji | sesja aplikacji bez profile.d | `. /etc/profile.d/51-danaco-cache.sh` |
| dysk pełen `target/` | fuzz i llvm-cov budują osobne profile | `CARGO_TARGET_DIR=$TMPDIR/…`, sprzątanie `rm -r` |

## 9. Łączenie z innymi programami

- `cargo-audyt-zaleznosci` — cargo-deny (licencje, bany, źródła), cargo-machete.
- `testy-mutacyjne-i-pokrycie` — `cargo mutants`, diff-cover na lcov z sekcji 4.
- `testy-mutacyjne-i-wlasciwosciowe` — proptest zamiast fuzzingu dla logiki.
- `clang` — te same mechanizmy LLVM (libFuzzer, llvm-cov) dla C/C++.
- `osv-scanner`, `trivy` — audyt repozytorium wielojęzycznego, obrazy kontenerów.
- `bramka` — szybkie testy i pokrycie zmian w pętli pracy agenta.

Licencje: cargo-audit, cargo-llvm-cov, cargo-fuzz — MIT/Apache-2.0; cargo-binstall — GPL-3.0
(samo narzędzie); baza RustSec — CC0.
