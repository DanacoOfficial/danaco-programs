---
name: cargo-packager
description: "Tworzy instalatory i pakiety aplikacji Rust w wielu formatach z jednej konfiguracji w Cargo.toml (cargo-packager 0.11.8): deb, AppImage i pacman na tym serwerze, a NSIS, WiX i dmg w konfiguracji dla systemów docelowych; podpis aktualizacji (signer). Używaj, gdy trzeba zrobić AppImage albo kilka formatów naraz z projektu Rust, przy „instalator dla klienta”, „AppImage z programu Rust”, „pakiety dla różnych systemów”, „Could not find a square icon”. Rozbudowany .deb dla apt (Depends, conffiles, lintian) lepiej robi cargo-deb, aplikację Tauri — tauri build."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie jako cargo packager (nakładka bin/cargo-packager); AppImage wymaga APPIMAGE_EXTRACT_AND_RUN=1; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0658
  program: cargo-packager
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.11.8"
---

# cargo-packager — wiele formatów instalatorów z jednej konfiguracji

cargo-packager 0.11.8 czyta `[package.metadata.packager]`, uruchamia `before-packaging-command` i pakuje binarki do formatów z `--formats`. Narzędzia pomocnicze AppImage (linuxdeploy, AppRun) pobiera z sieci przy pierwszym użyciu do `$XDG_CACHE_HOME/.cargo-packager`.

## Kiedy cargo-packager, a kiedy inny program

| Potrzeba | Program |
|---|---|
| AppImage albo kilka formatów naraz | **cargo packager** |
| `.deb` dla apt z `Depends`, conffiles, kontrolą lintian | `cargo deb` — pakiet z cargo-packager ma puste `Maintainer` i brak `Depends` |
| aplikacja Tauri | `tauri build` |
| `.exe`/`.msi` dla Windows | najpierw `cargo xwin`; NSIS i WiX wymagają narzędzi Windows |

## Konfiguracja

```toml
[package.metadata.packager]
product-name = "Licz"
identifier = "pl.danaco.licz"
before-packaging-command = "cargo build --release"
out-dir = "dist"
icons = ["ikony/32x32.png", "ikony/128x128.png"]
```

- `product-name` i `identifier` są obowiązkowe. Bez `before-packaging-command` pakowane są stare binarki z `target/release`.
- `icons` — kwadratowe PNG; bez nich AppImage kończy się `ERROR Could not find a square icon to use as AppImage icon`. Ikony zastępcze tworzy `scripts/ikona-png.py`.
- Formaty: `deb`, `appimage`, `pacman` działają na Linuksie; `nsis`, `wix` wymagają narzędzi Windows, `app`, `dmg` — macOS.

## AppImage na tym serwerze: APPIMAGE_EXTRACT_AND_RUN=1

Bez tej zmiennej AppImage kończy się `terminate called after throwing an instance of 'std::logic_error' … subprocess failed (exit code 127)`: linuxdeploy uruchamia wtyczkę `linuxdeploy-plugin-appimage.AppImage`, która próbuje zamontować się przez FUSE, a montowanie FUSE z kont nie działa. Zmienna każe wszystkim AppImage rozpakować się do katalogu tymczasowego zamiast montowania. Tej samej zmiennej użyj przy uruchamianiu gotowego AppImage na serwerze.

## Przepisy

### 1. Pakiet deb jednym poleceniem

```bash przepis
cargo new --vcs none -q licz && cd licz
cp "$SKILL_DIR/assets/Cargo-packager.toml" Cargo.toml
python3 "$SKILL_DIR/scripts/ikona-png.py" ikony >/dev/null
cargo packager --release --formats deb > log.txt 2>&1
ls dist/
dpkg-deb -I dist/licz_0.1.0_amd64.deb | grep -c Depends || true
# oczekiwane: licz_0.1.0_amd64.deb
# oczekiwane: 0
```

Wynik `0` to brak pola `Depends` — dlatego pakiety dla apt rób cargo-deb.

### 2. AppImage i jego uruchomienie

```bash przepis
# limit: 300
cargo new --vcs none -q licz && cd licz
cp "$SKILL_DIR/assets/Cargo-packager.toml" Cargo.toml
python3 "$SKILL_DIR/scripts/ikona-png.py" ikony >/dev/null
APPIMAGE_EXTRACT_AND_RUN=1 cargo packager --release --formats appimage > log.txt 2>&1
APPIMAGE_EXTRACT_AND_RUN=1 ./dist/licz_0.1.0_x86_64.AppImage
# oczekiwane: Hello, world!
```

### 3. Brak ikon — rozpoznanie błędu

```bash przepis
cargo new --vcs none -q licz && cd licz
cp "$SKILL_DIR/assets/Cargo-packager.toml" Cargo.toml
sed -i '/^icons/d' Cargo.toml
cargo packager --release --formats appimage > log.txt 2>&1 || echo "kod $?"
grep -o 'Could not find a square icon' log.txt
# oczekiwane: kod 1
# oczekiwane: Could not find a square icon
```

## Podpis aktualizacji

`cargo packager signer generate --ci --path klucz` tworzy parę kluczy; bez `--ci` polecenie pyta o hasło i bez terminala kończy się `No such device or address`. Klucz prywatny to sekret: poza repozytorium, z prawami 0600, nigdy nie wyświetlaj go na ekranie; hasło podawaj z menedżera sekretów (`--password`).

## Pliki paczki

- `assets/Cargo-packager.toml` — `Cargo.toml` z kompletną sekcją `[package.metadata.packager]`; skopiuj jako punkt wyjścia.
- `scripts/ikona-png.py` — tworzy kwadratowe ikony PNG (`KATALOG [ROZMIAR …]`); użyj, gdy projekt nie ma jeszcze ikon, a trzeba sprawdzić AppImage.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `subprocess failed (exit code 127)` przy AppImage | wtyczka linuxdeploy montuje się przez FUSE | `APPIMAGE_EXTRACT_AND_RUN=1` |
| `Could not find a square icon` | brak `icons` | kwadratowe PNG w `icons` |
| deb bez `Depends` i z pustym `Maintainer` | tak działa cargo-packager | `cargo deb` dla apt |
| w pakiecie stara wersja programu | brak `before-packaging-command` | `before-packaging-command = "cargo build --release"` |
| `signer generate` → `No such device or address` | pytanie o hasło bez terminala | `--ci` albo `--password` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-packager` · danaco-id-0658 · plik `SKILL.md`
