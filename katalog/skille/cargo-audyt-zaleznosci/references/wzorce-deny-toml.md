# Wzorce konfiguracji deny.toml dla typowych sytuacji Danaco

## Zezwolenie na szeroką, praktyczną listę licencji open source (start dla nowego projektu)

```toml
[licenses]
allow = [
    "MIT",
    "Apache-2.0",
    "Apache-2.0 WITH LLVM-exception",
    "BSD-2-Clause",
    "BSD-3-Clause",
    "ISC",
    "Unicode-3.0",
    "Zlib",
]
confidence-threshold = 0.8
```

Ta lista pokrywa zdecydowaną większość popularnych crate'ów z ekosystemu Rust bez wpuszczania
licencji typu copyleft (GPL/AGPL), które w projekcie komercyjnym Danaco mogłyby wymagać ujawnienia
kodu źródłowego całej aplikacji — świadoma decyzja projektowa, nie domyślne ustawienie narzędzia.

## Wyjątek dla konkretnego crate'a o innej licencji niż reszta

```toml
[[licenses.exceptions]]
allow = ["OpenSSL"]
crate = "ring"
```

Gdy jeden, konkretny, zaufany crate ma niestandardową licencję (np. z wyjątkiem OpenSSL), a reszta
projektu trzyma się ogólnej listy `allow` — wyjątek per-crate jest precyzyjniejszy niż dodawanie tej
licencji do globalnej listy `allow` (co objęłoby też inne, niesprawdzone crate'y z tą samą licencją).

## Zakaz konkretnego crate'a w całym drzewie (np. znany problem bezpieczeństwa/jakości)

```toml
[bans]
multiple-versions = "warn"
deny = [
    { crate = "openssl", reason = "Danaco wymaga rustls zamiast openssl — patrz decyzja architektoniczna ADR-012" },
]
```

`deny` w sekcji `[bans]` blokuje **każde** wystąpienie wskazanego crate'a w grafie zależności,
nawet tranzytywne — przydatne do wymuszenia decyzji architektonicznej (np. „w tym projekcie zawsze
`rustls`, nigdy `openssl`”) na poziomie całego drzewa, nie tylko zależności bezpośrednich.

## Ograniczenie źródeł tylko do oficjalnego crates.io

```toml
[sources]
unknown-registry = "deny"
unknown-git = "deny"
allow-registry = ["https://github.com/rust-lang/crates.io-index"]
```

Blokuje przypadkowe (albo złośliwe, przy przejętym `Cargo.toml`) dodanie zależności z nieznanego
rejestru albo bezpośrednio z repozytorium git spoza zaufanej listy — istotne zabezpieczenie w
łańcuchu dostaw (supply chain security), zwłaszcza dla projektów z wieloma współpracującymi
deweloperami/agentami mającymi prawo edycji `Cargo.toml`.

## Ignorowanie konkretnej, świadomie zaakceptowanej podatności RustSec

```toml
[advisories]
ignore = [
    "RUSTSEC-2023-0001",  # świadomie zaakceptowane: podatność nie dotyczy sposobu użycia w tym projekcie
]
```

Analogicznie do `# nosec`/`.gitleaksignore` w innych narzędziach bezpieczeństwa Danaco — pozwala
wyciszyć **konkretną, przeanalizowaną** podatność bez wyłączania całej kontroli `advisories`, z
komentarzem uzasadniającym decyzję wprost w pliku konfiguracyjnym (widoczne przy code review).

## CI: bramka blokująca merge przy jakimkolwiek niepowodzeniu

```bash
#!/bin/sh
set -e
cd "$(dirname "$0")/.."
. /etc/profile.d/51-danaco-cache.sh   # na danaco-nexus: wspólny CARGO_HOME (grupa programy-zapis); w CI klienta — jego CARGO_HOME
cargo machete --skip-target-dir
cargo deny check
echo "Audyt zależności: OK"
```

Prosty skrypt łączący oba narzędzia w jedną bramkę — `set -e` zatrzymuje na pierwszym niepowodzeniu
(nieużywana zależność albo dowolna kontrola `cargo deny`), zgodnie z zasadą „jeden czerwony wynik
wystarczy, żeby zablokować scalenie zmiany”.
