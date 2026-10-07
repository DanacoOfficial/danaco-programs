---
name: cargo-pakowanie
description: "Pakowanie aplikacji Rust do dystrybucji: cargo-deb 3.8 (.deb z automatycznymi zależnościami, metadane, changelog, kontrola lintian, test instalacji w kontenerze) i cargo-packager 0.11 (wiele formatów naraz: deb, AppImage, NSIS/MSI, dmg; podpis aktualizacji). Uczy, jak wygląda porządny pakiet, czym różnią się wyniki obu narzędzi i jak je sprawdzić. Sięgaj przy „zrób pakiet .deb z programu Rust”, „instalator dla klienta”, „lintian zgłasza błędy”, „cargo-deb czy cargo-packager”."
---

# Pakowanie Rust: cargo-deb i cargo-packager

## 1. Które narzędzie

| Potrzeba | Wybór | Dlaczego |
|---|---|---|
| Pakiet Debian/Ubuntu dla serwera lub stacji klienta | **cargo-deb** | zależności `Depends` wyliczane z binarki, pełna kontrola nad plikami, zgodny z lintian |
| Aplikacja desktop na kilka systemów (deb, AppImage, Windows, macOS) z jednej konfiguracji | **cargo-packager** | jedna sekcja konfiguracji, wiele formatów, mechanizm aktualizacji |
| Aplikacja Tauri | `tauri build` (skill `tauri`) | ma własne pakowanie |
| Jeden plik dla dowolnej dystrybucji | AppImage (skill `appimage-budowanie`) | |
| Binarka dla starszych systemów / Windows | najpierw skill `cargo-kompilacja-krzyzowa` | pakiet nie naprawi zbyt nowego glibc |

Wersje (02.10.2026): `cargo-deb 3.8.0`, `cargo-packager 0.11.8`; `lintian` i `dpkg-deb` w systemie.
W sesji bez zmiennych Rust: `. /etc/profile.d/51-danaco-cache.sh`.

## 2. Przepis: porządny .deb (sprawdzone 02.10.2026)

### 2.1 Metadane w Cargo.toml

```toml
[package]
name = "licz"
version = "0.1.0"
edition = "2024"
license = "MIT"
description = "Licznik przykładowy"
repository = "https://example.com/licz"

[package.metadata.deb]
maintainer = "Danaco <biuro@example.com>"
copyright = "2026, Danaco"
extended-description = "Narzędzie przykładowe."
section = "utils"
changelog = "debian/changelog"
assets = [
  ["target/release/licz", "usr/bin/", "755"],
  ["README.md", "usr/share/doc/licz/README", "644"],
]
```

`debian/changelog` w formacie Debiana (dzień tygodnia musi zgadzać się z datą — lintian sprawdza):

```
licz (0.1.0-1) stable; urgency=medium

  * Pierwsze wydanie.

 -- Danaco <biuro@example.com>  Fri, 02 Oct 2026 10:00:00 +0000
```

### 2.2 Budowa i kontrola

```bash
cargo deb                                   # 0,63 s (po kompilacji); target/debian/licz_0.1.0-1_amd64.deb
dpkg-deb -I target/debian/licz_*.deb        # Package, Version 0.1.0-1, Depends: libc6 (>= 2.34)
dpkg-deb -c target/debian/licz_*.deb        # /usr/bin/licz, /usr/share/doc/licz/{README,copyright}
lintian target/debian/licz_*.deb
```

Lintian na pierwszej wersji (bez `changelog` i `copyright`):

```
E: licz: no-changelog usr/share/doc/licz/changelog.Debian.gz (non-native package)
W: licz: copyright-without-copyright-notice
W: licz: no-manual-page [usr/bin/licz]
```

Po dodaniu `changelog` i `copyright`: zostają tylko ostrzeżenia (strona man; „initial-upload-closes-no-bugs”
— nieistotne poza archiwum Debiana). Kryterium oddania: **brak `E:`**, każde `W:` świadomie
zaakceptowane albo naprawione.

### 2.3 Test instalacji na systemie docelowym

```bash
podman run --rm -v "$PWD/target/debian:/d:Z" docker.io/library/debian:12 \
  bash -c 'dpkg -i /d/licz_0.1.0-1_amd64.deb && licz && dpkg -L licz | head'
# Hello, world!  → instalacja i uruchomienie w czystym Debianie 12
```

`Depends: libc6 (>= 2.34)` wynika z glibc hosta budującego. Debian 11 (2.31) pakietu nie
zainstaluje — dla starszych systemów zbuduj binarkę `cargo zigbuild --target x86_64-unknown-linux-gnu.2.17`
i wskaż ją w `assets` (skill `cargo-kompilacja-krzyzowa`).

### 2.4 Co jeszcze zwykle trzeba

- usługa systemd: plik `.service` w `assets` do `lib/systemd/system/` + `maintainer-scripts`
  (`postinst`: `systemctl daemon-reload`) albo klucz `systemd-units` cargo-deb (w tej próbie
  niesprawdzany — przetestuj instalację w kontenerze z systemd);
- pliki konfiguracji w `/etc` — `["licz.conf", "etc/licz/licz.conf", "644"]` w `assets` i
  `conf-files = ["/etc/licz/licz.conf"]` (sprawdzone: plik trafia do `conffiles` pakietu), żeby
  aktualizacja nie nadpisała zmian administratora;
- strona man (`help2man` albo ręczna) — usuwa ostrzeżenie lintian i pomaga użytkownikowi;
- `--no-build` — przepakowanie bez kompilacji (gdy binarkę zbudowano wcześniej, np. zigbuildem),
  `--output` — katalog wyniku.

## 3. cargo-packager — wiele formatów

```toml
[package.metadata.packager]
product-name = "Licz"
identifier = "pl.danaco.licz"
before-packaging-command = "cargo build --release"
out-dir = "dist"
icons = ["ikony/32x32.png", "ikony/128x128.png", "ikony/icon.png"]
```

```bash
cargo packager --release --formats deb,appimage
```

Sprawdzone: bez `icons` deb powstaje (`dist/licz_0.1.0_amd64.deb`, 195 KB), a AppImage kończy się
„ERROR Could not find a square icon to use as AppImage icon” (kod 1). Ikony kwadratowe PNG są
obowiązkowe dla AppImage i formatów desktopowych.

**Porównanie .deb:** pakiet z cargo-packager miał puste pole `Maintainer` i **brak `Depends`**;
cargo-deb wpisał `Depends: libc6 (>= 2.34)`. Dla pakietów serwerowych i dystrybucji przez apt —
cargo-deb; cargo-packager, gdy priorytetem jest wiele formatów desktopowych z jednego miejsca.

Podpis aktualizacji: `cargo packager signer generate --ci --path klucz` (bez `--ci` polecenie
pyta o hasło i bez terminala kończy się „No such device or address”). Klucz prywatny to sekret —
poza repozytorium, nie wyświetlaj go; do produkcji hasło z menedżera sekretów (`--password`).

Pełna konfiguracja (NSIS, WiX, dmg, pliki zasobów): `references/konfiguracja-pelna.md`.

## 4. Lista kontrolna pakietu

1. Nazwa, wersja (semver z `Cargo.toml`), architektura, opis krótki i długi.
2. `Maintainer` z adresem, `copyright`, licencja zgodna z `license` w `Cargo.toml`.
3. `Depends` zgodne z najstarszym wspieranym systemem (glibc!).
4. Pliki w standardowych miejscach (`/usr/bin`, `/usr/share/doc/<nazwa>`, `/etc/<nazwa>` jako conffiles).
5. `lintian` bez `E:`.
6. Instalacja, uruchomienie i odinstalowanie (`dpkg -r`) w czystym kontenerze systemu docelowego.
7. Suma `sha256sum` i changelog wydania.
8. Licencje zależności — `cargo deny list` (skill `cargo-audyt-zaleznosci`) do dokumentacji pakietu.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `E: no-changelog` | brak `changelog` w metadanych | `debian/changelog` + `changelog = …` |
| `W: copyright-without-copyright-notice` | brak `copyright` | `copyright = "rok, właściciel"` |
| `W: debian-changelog-has-wrong-day-of-week` | zły dzień tygodnia w dacie | `date -R` przy tworzeniu wpisu |
| pakiet nie instaluje się na starszym systemie | `Depends: libc6 (>= 2.34)` z hosta | binarka z zigbuild, `--no-build` |
| AppImage: „Could not find a square icon” | brak `icons` | kwadratowe PNG w `icons` |
| `signer generate` → „No such device or address” | pytanie o hasło bez terminala | `--ci` albo `--password` |
| deb z cargo-packager bez zależności | tak działa to narzędzie | cargo-deb dla dystrybucji przez apt |

## 6. Łączenie z innymi programami

- `cargo-kompilacja-krzyzowa` — binarki dla starszych glibc i Windows przed pakowaniem.
- `appimage-budowanie` — AppImage ręcznie, kontrola glibc.
- `cargo-audyt-zaleznosci` — licencje zależności do pliku `copyright`.
- `podman` / kontenery — test instalacji w czystym systemie.

Licencje: cargo-deb — MIT; cargo-packager — MIT/Apache-2.0.
