---
name: cargo-deny
description: "Egzekwuje politykę zależności projektu Rust z pliku deny.toml (cargo-deny 0.20.2): porady RustSec (podatności, porzucone i wycofane paczki), zakazane crate'y, zdublowane wersje i wieloznaczne wersje zależności, dozwolone źródła (rejestry, repozytoria git); kod wyjścia to suma bitów nieudanych kontroli, raport tekstowy albo JSON. Używaj zawsze, gdy trzeba ustawić kontrolę zależności Rust w CI, zakazać paczki albo źródła git, ograniczyć duplikaty w grafie, wyjaśnić błąd banned, duplicate, wildcard lub source-not-allowed, także gdy użytkownik pyta tylko „czy te zależności są w porządku”."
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
`deny.toml`. Na tym serwerze używasz trzech kontroli: `advisories` (porady RustSec), `bans` (zakazy,
duplikaty, wersje wieloznaczne) i `sources` (skąd wolno pobierać paczki). Zawsze wymieniaj je jawnie:
`cargo deny check advisories bans sources`. Każda nieudana dokłada swój bit do kodu wyjścia, więc skrypt
CI wie, która zawiodła.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cargo deny …` albo `cargo-deny …` (nakładka `/danaco-nexus/danaco-programs/bin/cargo-deny`) |
| wersja | 0.20.2 |
| baza porad | `$CARGO_HOME/advisory-db` konta — ta sama co dla `cargo audit`; pierwsze sprawdzenie porad pobiera ją z sieci |
| kod wyjścia | 0 wszystko ok; bity: 1 `advisories`, 2 `bans`, 8 `sources` (np. 3 = porady i zakazy) |

## Kiedy cargo-deny, a kiedy inny program

| Pytanie | Program |
|---|---|
| zakazy, duplikaty, źródła i porady w jednej kontroli w CI | `cargo-deny` |
| tylko podatności, szybki raport JSON/SARIF | `cargo-audit` |
| nieużywane zależności | `cargo-machete` |
| podatności wielu ekosystemów naraz | `osv-scanner` |

## Polecenia

| Polecenie | Znaczenie |
|---|---|
| `cargo deny check advisories bans sources` | trzy kontrole tej paczki |
| `cargo deny --format json check advisories bans sources` | wiersze JSON (diagnostyka i podsumowanie) |
| `cargo deny fetch` | pobranie bazy porad i indeksu przed pracą offline |
| `--exclude-dev`, `--workspace`, `--exclude CRATE`, `-t TRÓJKA` | zawężenie grafu |
| `-D`/`-W`/`-A KOD` przy `check` | podniesienie lub obniżenie wagi diagnostyki (np. `-D warnings`) |

`assets/deny.toml` to sprawdzona polityka startowa: zakaz `openssl`, zakaz wersji wieloznacznych,
ostrzeżenie o duplikatach, tylko crates.io, porady z wyjątkami tylko z uzasadnieniem.

## Przepisy

`scripts/projekt-z-zaleznoscia.sh` zakłada crate z podanymi zależnościami i tworzy `Cargo.lock`.
Przepisy działają pod `set -e`, dlatego kod wyjścia czytają przez `|| kod=$?`.

### Polityka startowa z paczki: wszystko zielone

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'oorandom = "11"' > /dev/null
cd proj && cp "$SKILL_DIR/assets/deny.toml" .
cargo deny check advisories bans sources 2>&1 | tail -1
# oczekiwane: advisories ok, bans ok, sources ok
# limit: 300
```

### Podatność i zakazana paczka naraz

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'time = "=0.1.45"' > /dev/null
cd proj && cp "$SKILL_DIR/assets/deny.toml" .
sed -i 's/{ crate = "openssl"/{ crate = "time", reason = "time 0.1 porzucone" },\n    { crate = "openssl"/' deny.toml
kod=0; cargo deny check advisories bans sources > raport.txt 2>&1 || kod=$?
grep -oE "error\[(vulnerability|banned)\]" raport.txt | sort -u; echo "kod=$kod"
# oczekiwane: error[banned]
# oczekiwane: error[vulnerability]
# oczekiwane: kod=3
# limit: 300
```

### Zależność z repozytorium git spoza listy

```bash przepis
bash "$SKILL_DIR/scripts/projekt-z-zaleznoscia.sh" proj 'cfg-if = { git = "https://github.com/rust-lang/cfg-if" }' > /dev/null
cd proj && cp "$SKILL_DIR/assets/deny.toml" .
kod=0; cargo deny check sources > raport.txt 2>&1 || kod=$?
grep -o "error\[source-not-allowed\]" raport.txt; echo "kod=$kod"
# oczekiwane: error[source-not-allowed]
# oczekiwane: kod=8
# limit: 300
```

Dozwolone repozytoria wpisz do `allow-git` (albo całą organizację do `[sources.allow-org]`); zależność
z gałęzi bez `rev` to brak powtarzalności budowy.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| błędy kontroli, której nie zamawiałeś | `cargo deny check` bez listy uruchamia wszystkie kontrole | zawsze `check advisories bans sources` |
| `error[duplicate]` po dodaniu jednej paczki | stara paczka ciągnie starsze wersje | `cargo tree -d`; aktualizacja albo `skip` z uzasadnieniem |
| `error[wildcard]` | zależność `"*"` w `Cargo.toml` | konkretny zakres wersji |
| nowa zależność niewidoczna | nieodświeżony `Cargo.lock` | `cargo generate-lockfile` |
| porady paczek tylko dla Windows na Linuksie | pełny graf platform | `[graph] targets = [...]` |
| kod 3 zamiast 1 | kod to suma bitów kontroli | dekoduj: 1 porady, 2 zakazy, 8 źródła |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [assets/deny.toml](assets/deny.toml) | gdy zakładasz politykę zależności w nowym projekcie albo porządkujesz istniejącą |
| [scripts/projekt-z-zaleznoscia.sh](scripts/projekt-z-zaleznoscia.sh) | gdy potrzebujesz próbnego crate z wybranymi zależnościami do sprawdzenia polityki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-deny` · danaco-id-0056 · plik `SKILL.md`
