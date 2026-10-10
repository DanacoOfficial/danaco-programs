---
name: cargo-audyt-zaleznosci
description: "Polityka zależności projektu Rust: cargo-deny 0.20 (licencje z listą dozwolonych, podatności RustSec, zakazane i zdublowane wersje, dozwolone źródła) i cargo-machete 0.9 (nieużywane zależności, --fix). Uczy budowy deny.toml (jakie licencje dopuścić, co z copyleft, duplikaty), czytania zgłoszeń i decyzji wyjątków. Sięgaj przy „sprawdź licencje zależności Rust”, „czy możemy to wydać komercyjnie”, „usuń nieużywane crate'y”, „bramka zależności w CI dla Rusta”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# cargo-deny i cargo-machete — polityka zależności Rust

## 1. Co które narzędzie sprawdza

| Pytanie | Polecenie | Uwagi |
|---|---|---|
| Czy licencje wszystkich zależności są zgodne z polityką? | `cargo deny check licenses` | lista `allow` w `deny.toml` |
| Znane podatności, porzucone lub wycofane wersje | `cargo deny check advisories` | baza RustSec (jak `cargo audit`, skill `cargo-narzedzia-jakosci`) |
| Zakazane paczki, kilka wersji tej samej paczki | `cargo deny check bans` | `multiple-versions`, `deny`, `skip` |
| Skąd wolno pobierać (crates.io, git, rejestr firmowy) | `cargo deny check sources` | blokuje „git = …” z obcych hostów |
| Zależności zadeklarowane, ale nieużywane w kodzie | `cargo machete` | analiza tekstowa, bez kompilacji, 0,01 s |

Wersje (02.10.2026): `cargo-deny 0.20.2`, `cargo-machete 0.9.2`. `CARGO_HOME` jest od 02.10.2026 na koncie
(`/danaco-nexus/danaco-cache/konta/<konto>/cargo`; `/danaco-nexus/danaco-programs` tylko do odczytu) — ustawiają go środowisko kont
i nakładki `cargo-*`; baza RustSec (`advisory-db`) pobiera się tam przy pierwszym audycie. W sesji bez
zmiennych: `. /etc/profile.d/51-danaco-cache.sh`.

## 2. Przepis: pierwsza polityka dla projektu (sprawdzone 02.10.2026)

Projekt próbny: `serde`, `serde_json`, `regex`, `rand 0.8` (26 paczek po rozwiązaniu).

```bash
cargo generate-lockfile          # deny i machete pracują na Cargo.lock / Cargo.toml
cargo deny init                  # deny.toml z komentarzami
cargo deny check                 # 0,72 s; „advisories ok, bans ok, licenses FAILED, sources ok”
cargo deny list                  # licencje → paczki: MIT 25, Apache-2.0 21, Unlicense 2, Unicode-3.0 1, BSD-2-Clause 1…
```

25 × `error[rejected]: failed to satisfy license requirements` — **domyślna lista `allow` jest
pusta**: narzędzie zmusza do świadomej decyzji. Po ustawieniu:

```toml
[licenses]
allow = ["MIT", "Apache-2.0", "Apache-2.0 WITH LLVM-exception", "Unicode-3.0", "BSD-3-Clause", "Zlib"]

[bans]
multiple-versions = "deny"
```

wynik: `advisories ok, bans ok, licenses ok, sources ok`, kod 0, plus
`warning[license-not-encountered]` dla `BSD-3-Clause` i `Zlib` — lista `allow` zawiera licencje,
których żadna zależność nie używa. Utrzymuj listę minimalną (dodawaj licencję, gdy pojawi się
zależność), żeby każda nowa licencja była decyzją, a nie przypadkiem.

Paczki dwulicencyjne (`MIT OR Apache-2.0`, `Unlicense OR MIT`) przechodzą, gdy dozwolona jest
**którakolwiek** z alternatyw. Własny pakiet bez pola `license` w `Cargo.toml` jest zgłaszany jako
`unlicensed` — dodaj `license = "…"` albo `publish = false` i `[licenses.private] ignore = true`.

## 3. Jak budować politykę licencji

| Grupa | Przykłady | Typowa decyzja dla produktu zamkniętego |
|---|---|---|
| Permisywne | MIT, Apache-2.0, BSD-2/3-Clause, ISC, Zlib, Unicode-3.0, Unlicense, CC0-1.0 | dozwolone (obowiązek: dołączyć teksty licencji i noty) |
| Słaby copyleft | MPL-2.0, LGPL-2.1/3.0 | MPL — zwykle dozwolone (zmiany w plikach MPL udostępnia się); LGPL w statycznie linkowanym Rust — **do decyzji prawnej** |
| Silny copyleft | GPL-2.0/3.0, AGPL-3.0 | zablokowane, chyba że cały produkt jest GPL; AGPL dotyczy też usług sieciowych |
| Niestandardowe, brak licencji | `LicenseRef-…`, `unlicensed` | blokada do wyjaśnienia |

Wyjątek dla jednej paczki zamiast poluzowania całej listy:

```toml
[[licenses.exceptions]]
crate = "nazwa"
allow = ["MPL-2.0"]
```

Raport dla klienta: `cargo deny list` (licencja → paczki) + teksty licencji
(`cargo about` nie jest w katalogu; minimum — lista z `cargo deny list -l crate`).

## 4. Podatności, duplikaty, źródła

Dodanie `time = "=0.1.45"` (sprawdzone):

```
error[vulnerability]: Potential segfault in the time crate
   ├ ID: RUSTSEC-2020-0071
advisories FAILED
error[duplicate]: found 2 duplicate entries for crate 'wasi'
bans FAILED
```

Jedna stara zależność łamie dwie kontrole naraz: podatność i druga wersja `wasi`. Decyzje:

- **Podatność:** aktualizacja (`cargo update -p`), zamiana paczki albo wyjątek
  `[advisories] ignore = [{ id = "RUSTSEC-…", reason = "…" }]` z uzasadnieniem i datą przeglądu.
- **Duplikaty:** `multiple-versions = "deny"` w nowych projektach; w starych `"warn"` i stopniowe
  porządki. Gdy duplikat wynika z ekosystemu (dwie wersje `windows-sys`), `skip = [{ crate = "x@0.48", reason = "…" }]`
  albo `skip-tree` — nie wyłączaj całej kontroli. `cargo tree -d` pokazuje, kto ciągnie którą wersję.
- **Źródła:** `[sources] unknown-git = "deny"`, `allow-git = ["https://github.com/firma/…"]`;
  zależności z gałęzi git bez `rev` to brak powtarzalności budowy.

## 5. cargo-machete — nieużywane zależności

```bash
cargo machete                 # „app -- ./Cargo.toml: rand, regex”, kod 1
cargo machete --fix           # usuwa wpisy z Cargo.toml
cargo build && cargo test     # obowiązkowo po --fix (sprawdzone: kompilacja przechodzi)
```

machete szuka nazw paczek w kodzie tekstowo, więc myli się, gdy:

- paczka jest używana tylko przez makro innej paczki albo w `build.rs` — fałszywy alarm;
- nazwa w kodzie różni się od nazwy paczki (`package = "…"` w `Cargo.toml`, myślnik vs podkreślenie);
- paczka jest potrzebna tylko jako funkcja (`features`) dla innej zależności.

Fałszywy alarm wyciszaj jawnie:

```toml
[package.metadata.cargo-machete]
ignored = ["nazwa-paczki"]
```

Dokładniejsze (z kompilacją) jest `cargo-udeps`, ale wymaga nightly — na serwerze go nie ma.

## 6. Bramka CI

```bash
set -e
cargo machete
cargo deny check            # wszystkie cztery kontrole; kod ≠ 0 przy błędzie
```

`deny.toml` i `Cargo.lock` w repozytorium; zmiany w `deny.toml` przechodzą przegląd jak kod.
Gotowe wzorce `deny.toml` (firmowy rejestr, wyjątki, `skip-tree`):
`references/wzorce-deny-toml.md`.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dziesiątki `error[rejected]` przy pierwszym `check` | pusta lista `allow` | polityka z sekcji 2–3 |
| `… is unlicensed` dla własnej paczki | brak `license` w `Cargo.toml` | pole `license` lub `[licenses.private]` |
| `warning[license-not-encountered]` | zbyt szeroka lista `allow` | usuń nieużywane licencje |
| `error[duplicate]` po dodaniu jednej zależności | stara paczka ciągnie starsze wersje | `cargo tree -d`, aktualizacja albo `skip` z uzasadnieniem |
| deny nie widzi nowej zależności | nieodświeżony `Cargo.lock` | `cargo generate-lockfile` |
| machete zgłasza używaną paczkę | makro, `build.rs`, zmieniona nazwa | `[package.metadata.cargo-machete] ignored` |
| po `machete --fix` błąd kompilacji | fałszywy alarm | przywróć wpis, dodaj do `ignored` |

## 8. Łączenie z innymi programami

- `cargo-narzedzia-jakosci` — `cargo audit`, pokrycie, fuzzing.
- `cargo-pakowanie` — przed wydaniem `.deb` licencje zależności do pliku `copyright`.
- `osv-scanner`, `trivy` — podatności w repozytorium wielojęzycznym i obrazach.
- `knip` (JS), `deadcode` (Go) — odpowiedniki „nieużywanych zależności/kodu” w innych językach.


