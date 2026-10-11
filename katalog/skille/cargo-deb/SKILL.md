---
name: cargo-deb
description: "Buduje pakiet Debian/Ubuntu (.deb) z projektu Rust na podstawie Cargo.toml (cargo-deb 3.8.0): zależności Depends wyliczane z binarki, metadane opiekuna i pakietu, pliki konfiguracji jako conffiles, changelog, usługi systemd w assets, przepakowanie gotowej binarki (--no-build). Używaj, gdy trzeba zrobić .deb z programu Rust dla serwera lub stacji klienta, poprawić błędy lintian, przygotować pakiet dla starszego systemu, przy „zrób paczkę deb”, „instalacja przez apt/dpkg”. Wiele formatów desktopowych naraz (AppImage, NSIS, dmg) robi cargo-packager."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie jako cargo deb (nakładka bin/cargo-deb); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0652
  program: cargo-deb
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.8.0"
---

# cargo-deb — pakiety .deb z projektów Rust

cargo-deb 3.8.0 buduje projekt w profilu release i składa pakiet w `target/debian/<nazwa>_<wersja>-1_amd64.deb`. Metadane bierze z `[package]` i `[package.metadata.deb]`. Pakietu nie instaluj na serwerze (straż pakietów blokuje nowe pakiety) — sprawdzaj go `dpkg-deb`, `lintian` i w kontenerze.

## Kiedy cargo-deb, a kiedy inny program

| Potrzeba | Program |
|---|---|
| `.deb` dla serwera lub stacji, dystrybucja przez apt | **cargo deb** |
| kilka formatów desktopowych z jednej konfiguracji | `cargo packager` |
| aplikacja Tauri | `tauri build` |
| binarka dla starszego glibc przed pakowaniem | `cargo zigbuild` + `cargo deb --no-build` |

## Metadane, które robią porządny pakiet

```toml
[package]
description = "Licznik przykładowy"

[package.metadata.deb]
maintainer = "Danaco <biuro@example.com>"
copyright = "2026, Danaco"
extended-description = "Narzędzie przykładowe."
section = "utils"
changelog = "debian/changelog"
assets = [
  ["target/release/licz", "usr/bin/", "755"],
  ["licz.conf", "etc/licz/licz.conf", "644"],
]
conf-files = ["/etc/licz/licz.conf"]
```

- `Depends` cargo-deb wylicza sam z bibliotek binarki (`libc6 (>= 2.34)` dla budowy na tym serwerze) — odbiorca ze starszym glibc pakietu nie zainstaluje; wtedy binarkę buduj `cargo zigbuild --target x86_64-unknown-linux-gnu.2.17` i pakuj z `--no-build`.
- `conf-files` sprawia, że aktualizacja nie nadpisze zmian administratora w `/etc`.
- Bez `changelog` lintian zgłasza błąd `E: no-changelog`; dzień tygodnia w dacie wpisu musi się zgadzać (`date -R`).
- Usługa systemd: plik `.service` w `assets` do `lib/systemd/system/` albo klucz `systemd-units`; sprawdzaj instalację w kontenerze z systemd.

## Przepisy

Plik `assets/Cargo-deb.toml` zawiera sekcje metadanych z przykładu powyżej oraz pole `license` w `[package]`, którego cargo-deb wymaga do uzupełnienia metadanych pakietu.

### 1. Pakiet z metadanymi i plikiem konfiguracji

```bash przepis
cargo new --vcs none -q licz && cd licz
cp "$SKILL_DIR/assets/Cargo-deb.toml" Cargo.toml
echo 'poziom=1' > licz.conf
cargo deb -q >/dev/null 2>&1
dpkg-deb -I target/debian/licz_0.1.0-1_amd64.deb | grep -E 'Maintainer|Depends'
dpkg-deb -c target/debian/licz_0.1.0-1_amd64.deb | grep -o './usr/bin/licz'
# oczekiwane: Maintainer: Danaco <biuro@example.com>
# oczekiwane: Depends: libc6
# oczekiwane: ./usr/bin/licz
```

### 2. conffiles i kontrola lintian

```bash przepis
cargo new --vcs none -q licz && cd licz
cp "$SKILL_DIR/assets/Cargo-deb.toml" Cargo.toml
echo 'poziom=1' > licz.conf
cargo deb -q >/dev/null 2>&1
dpkg-deb -e target/debian/licz_0.1.0-1_amd64.deb ctl && cat ctl/conffiles
lintian target/debian/licz_0.1.0-1_amd64.deb > lintian.txt 2>&1 || true
grep -o 'E: licz: no-changelog' lintian.txt
# oczekiwane: /etc/licz/licz.conf
# oczekiwane: E: licz: no-changelog
```

Usuń błąd, dodając `debian/changelog` i `changelog = "debian/changelog"`; kryterium oddania pakietu: brak wierszy `E:`, każde `W:` przejrzane.

### 3. Przepakowanie gotowej binarki z własną wersją

```bash przepis
cargo new --vcs none -q licz && cd licz
cp "$SKILL_DIR/assets/Cargo-deb.toml" Cargo.toml
echo 'poziom=1' > licz.conf
cargo build -q --release
cargo deb --no-build --deb-version 0.1.0-7 -o dist/ >/dev/null 2>&1
ls dist/
# oczekiwane: licz_0.1.0-7_amd64.deb
```

## Test instalacji

Na serwerze nie instaluj pakietu. Sprawdzaj w czystym kontenerze systemu docelowego (`podman run --rm -v "$PWD/target/debian:/d:Z" docker.io/library/debian:12 bash -c 'dpkg -i /d/*.deb && licz'`) albo na maszynie klienta.

## Pliki paczki

- `assets/Cargo-deb.toml` — kompletny `Cargo.toml` z sekcją `[package.metadata.deb]` (opiekun, assets, conf-files); wzór do skopiowania w nowym projekcie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `E: no-changelog` | brak `changelog` | `debian/changelog` + klucz `changelog` |
| `W: copyright-without-copyright-notice` | brak `copyright` | `copyright = "rok, właściciel"` |
| pakiet nie instaluje się na starszym systemie | `Depends: libc6 (>= 2.34)` | zigbuild + `--no-build` |
| `dpkg -i` na serwerze odrzucone | straż pakietów | test w kontenerze |
| brak pliku w pakiecie | nie ma go w `assets` | dopisz wpis `[źródło, cel, prawa]` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-deb` · danaco-id-0652 · plik `SKILL.md`
