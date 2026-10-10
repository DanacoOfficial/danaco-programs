---
name: cargo-deny
description: "Egzekwuje politykę zależności projektu Rust z pliku deny.toml (cargo-deny 0.20.2): licencje z listą dozwolonych, porady RustSec (podatności, porzucone i wycofane paczki), zakazane crate'y i zdublowane wersje, dozwolone źródła (rejestry, repozytoria git); kod wyjścia to suma bitów nieudanych kontroli, raport tekstowy albo JSON, cargo deny list pokazuje licencje wszystkich paczek. Używaj zawsze, gdy trzeba sprawdzić licencje zależności Rust przed wydaniem komercyjnym, ustawić bramkę zależności w CI, zakazać paczki albo źródła git, wyjaśnić błąd rejected, banned, duplicate lub source-not-allowed, także gdy użytkownik pyta tylko „czy możemy to wydać”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (cargo deny albo cargo-deny); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0056
  program: cargo-deny
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.20.2"
---

# cargo-deny

`cargo deny check` czyta `Cargo.lock` i metadane paczek, a potem przykłada do nich politykę z
`deny.toml`. Cztery kontrole: `advisories`, `bans`, `licenses`, `sources`. Każda nieudana dokłada
swój bit do kodu wyjścia, więc skrypt CI wie, która zawiodła.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cargo deny …` albo `cargo-deny …` (nakładka `/danaco-nexus/danaco-programs/bin/cargo-deny`) |
| wersja | 0.20.2 |
| baza porad | `$CARGO_HOME/advisory-db` konta — ta sama co dla `cargo audit`; pierwsze sprawdzenie porad pobiera ją z sieci |
| kod wyjścia | 0 wszystko ok; bity: 1 `advisories`, 2 `bans`, 4 `licenses`, 8 `sources` (np. 3 = porady i zakazy) |

## Kiedy cargo-deny, a kiedy inny program

| Pytanie | Program |
|---|---|
| licencje, zakazy, duplikaty, źródła i porady w jednej bramce | `cargo-deny` |
| tylko podatności, szybki raport JSON/SARIF | `cargo-audit` |
| nieużywane zależności | `cargo-machete` |
| zgodność licencji plików repozytorium (nagłówki SPDX) | `reuse` |
| podatności wielu ekosystemów naraz | `osv-scanner` |

## Polecenia

| Polecenie | Znaczenie |
|---|---|
| `cargo deny init` | `deny.toml` z komentarzami; **lista `allow` licencji jest pusta** |
| `cargo deny check [advisories bans licenses sources]` | wszystkie albo wybrane kontrole |
| `cargo deny list` | licencja → paczki (do raportu dla klienta); `-l crate` odwrotnie |
| `cargo deny --format json check` | wiersze JSON (diagnostyka i podsumowanie) |
| `cargo deny fetch` | pobranie bazy porad i indeksu przed pracą offline |
| `--exclude-dev`, `--workspace`, `--exclude CRATE`, `-t TRÓJKA` | zawężenie grafu |
| `-D`/`-W`/`-A KOD` przy `check` | podniesienie lub obniżenie wagi diagnostyki (np. `-D warnings`) |

`assets/deny.toml` to sprawdzona polityka startowa dla produktu zamkniętego: licencje
permisywne, prywatne paczki bez licencji, zakaz `openssl`, ostrzeżenie o duplikatach, tylko
crates.io.

## Przepisy

`scripts/projekt-z-zaleznoscia.sh` zakłada crate z podanymi zależnościami i tworzy `Cargo.lock`.
Przepisy działają pod `set -e`, dlatego kod wyjścia czytają przez `|| kod=$?`.

### Pierwsze sprawdzenie po init: pusta lista licencji

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'oorandom = "11"' > /dev/null
cd proj && cargo deny init 2> /dev/null
kod=0; cargo deny check licenses > raport.txt 2>&1 || kod=$?
grep -c 'error\[rejected\]' raport.txt; echo "kod=$kod"
# oczekiwane: kod=4
# limit: 300
```

Narzędzie zmusza do świadomej decyzji: bez listy `allow` odrzuca każdą licencję.

### Polityka startowa z paczki: wszystko zielone

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'oorandom = "11"' > /dev/null
cd proj && cp "$SKILL_DIR/assets/deny.toml" .
sed -i 's/^\[package\]/[package]\npublish = false/' Cargo.toml
cargo deny check 2>&1 | tail -1
# oczekiwane: advisories ok, bans ok, licenses ok, sources ok
# limit: 300
```

`publish = false` z `private = { ignore = true }` zwalnia własną paczkę z wymogu licencji.

### Podatność i zakazana paczka naraz

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'time = "=0.1.45"' > /dev/null
cd proj && cp "$SKILL_DIR/assets/deny.toml" . && sed -i 's/^\[package\]/[package]\npublish = false/' Cargo.toml
sed -i 's/{ crate = "openssl"/{ crate = "time", reason = "time 0.1 porzucone" },\n    { crate = "openssl"/' deny.toml
kod=0; cargo deny check > raport.txt 2>&1 || kod=$?
grep -oE "error\[(vulnerability|banned)\]" raport.txt | sort -u; echo "kod=$kod"
# oczekiwane: error[banned]
# oczekiwane: error[vulnerability]
# oczekiwane: kod=3
# limit: 300
```

### Licencja copyleft we własnej paczce

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'oorandom = "11"' > /dev/null
cd proj && cp "$SKILL_DIR/assets/deny.toml" .
sed -i 's/^\[package\]/[package]\nlicense = "GPL-3.0-only"/' Cargo.toml
kod=0; cargo deny check licenses > raport.txt 2>&1 || kod=$?
grep -o 'GPL-3.0-only' raport.txt | head -1; echo "kod=$kod"
# oczekiwane: GPL-3.0-only
# oczekiwane: kod=4
# limit: 300
```

### Licencje wszystkich paczek do raportu

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'oorandom = "11"' 'time = "=0.1.45"' > /dev/null
cd proj && cp "$SKILL_DIR/assets/deny.toml" .
cargo deny list 2>/dev/null | cut -c1-60
# oczekiwane: MIT (
# oczekiwane: oorandom@11
# limit: 300
```

### Zależność z repozytorium git spoza listy

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'cfg-if = { git = "https://github.com/rust-lang/cfg-if" }' > /dev/null
cd proj && cp "$SKILL_DIR/assets/deny.toml" . && sed -i 's/^\[package\]/[package]\npublish = false/' Cargo.toml
kod=0; cargo deny check sources > raport.txt 2>&1 || kod=$?
grep -o "error\[source-not-allowed\]" raport.txt; echo "kod=$kod"
# oczekiwane: error[source-not-allowed]
# oczekiwane: kod=8
# limit: 300
```

Dozwolone repozytoria wpisz do `allow-git` (albo całą organizację do `[sources.allow-org]`); zależność
z gałęzi bez `rev` to brak powtarzalności budowy.

## Polityka licencji — jak decydować

| Grupa | Przykłady | Produkt zamknięty |
|---|---|---|
| permisywne | MIT, Apache-2.0, BSD-2/3-Clause, ISC, Zlib, Unicode-3.0, Unlicense, CC0-1.0 | dozwolone (dołącz teksty licencji) |
| słaby copyleft | MPL-2.0, LGPL-2.1/3.0 | MPL zwykle tak; LGPL przy statycznym linkowaniu Rust — decyzja prawna |
| silny copyleft | GPL-2.0/3.0, AGPL-3.0 | nie, chyba że cały produkt jest na tej licencji |
| brak, niestandardowe | `unlicensed`, `LicenseRef-…` | blokada do wyjaśnienia |

Paczka dwulicencyjna (`MIT OR Apache-2.0`) przechodzi, gdy dozwolona jest którakolwiek
alternatywa. Wyjątek dla jednej paczki zamiast poszerzania listy:
`[[licenses.exceptions]] crate = "nazwa"`, `allow = ["MPL-2.0"]`. Listę `allow` trzymaj minimalną.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| dziesiątki `error[rejected]` po `init` | pusta lista `allow` | polityka jak w `assets/deny.toml` |
| `d1 = 0.1.0 is unlicensed` | własna paczka bez pola `license` | `license = "…"` albo `publish = false` i `private.ignore` |
| `error[duplicate]` po dodaniu jednej paczki | stara paczka ciągnie starsze wersje | `cargo tree -d`; aktualizacja albo `skip` z uzasadnieniem |
| nowa zależność niewidoczna | nieodświeżony `Cargo.lock` | `cargo generate-lockfile` |
| porady paczek tylko dla Windows na Linuksie | pełny graf platform | `[graph] targets = [...]` |
| kod 3 zamiast 1 | kod to suma bitów kontroli | dekoduj: 1 porady, 2 zakazy, 4 licencje, 8 źródła |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [assets/deny.toml](assets/deny.toml) | gdy zakładasz politykę zależności w nowym projekcie albo porządkujesz istniejącą |
| [scripts/projekt-z-zaleznoscia.sh](scripts/projekt-z-zaleznoscia.sh) | gdy potrzebujesz próbnego crate z wybranymi zależnościami do sprawdzenia polityki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-deny` · danaco-id-0056 · plik `SKILL.md`
