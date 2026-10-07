# Pełna konfiguracja produkcyjna: cargo-packager i cargo-deb

## cargo-packager: pełna sekcja metadata dla realnej dystrybucji

```toml
[package.metadata.packager]
product-name = "Danaco Console"
identifier = "pl.danaco.console"
category = "Utility"
copyright = "© 2026 Danaco Sp. z o.o."
authors = ["Danaco <kontakt@danaco.pl>"]
description = "Narzędzie konsolowe Danaco"
long-description = "Pełny, wieloliniowy opis widoczny w menedżerach pakietów Linux."
homepage = "https://danaco-group.pl"
icons = ["assets/icon-32.png", "assets/icon-128.png", "assets/icon-256.png"]

[package.metadata.packager.deb]
depends = ["libc6"]
section = "utils"
priority = "optional"

[package.metadata.packager.nsis]
installer-icon = "assets/icon.ico"
```

Kilka rozdzielczości ikon naraz (`icons = [...]`) pozwala `cargo-packager` wybrać właściwy rozmiar
dla każdego formatu docelowego — AppImage/Linux zwykle chce kwadratowego PNG (patrz potwierdzona
pułapka w głównym pliku SKILL.md, przepis 9), Windows NSIS chce osobno pliku `.ico`.

## cargo-deb: pełna sekcja z niestandardowymi zależnościami i skryptami

```toml
[package.metadata.deb]
maintainer = "Danaco <kontakt@danaco.pl>"
copyright = "2026, Danaco Sp. z o.o. <kontakt@danaco.pl>"
license-file = ["LICENSE", "4"]
extended-description = """
Pełny, wieloakapitowy opis pakietu widoczny w `apt show nazwa-pakietu`.
Może zajmować kilka linii.
"""
depends = "$auto, libssl3"
section = "utils"
priority = "optional"
assets = [
    ["target/release/nazwa-programu", "usr/bin/", "755"],
    ["README.md", "usr/share/doc/nazwa-programu/README", "644"],
    ["config/domyslna.toml", "etc/nazwa-programu/config.toml", "644"],
]
maintainer-scripts = "debian/"
```

- `depends = "$auto, ..."` — `$auto` każe `cargo-deb` **automatycznie wykryć** zależności
  dynamiczne binarki (przez `ldd`) i dopisać je jako zależności pakietu Debiana, z możliwością
  dopisania dodatkowych ręcznie po przecinku.
- `assets` — jawna lista plików do spakowania **poza** samą binarką (pliki konfiguracyjne, README,
  dane domyślne) z docelową ścieżką i uprawnieniami Unix.
- `maintainer-scripts` — katalog ze skryptami `postinst`/`postrm`/`preinst`/`prerm` (klasyczne
  skrypty Debiana uruchamiane przy instalacji/usuwaniu pakietu — np. tworzenie użytkownika systemowego,
  rejestracja usługi systemd).

## Rejestracja usługi systemd w pakiecie .deb (wzorzec)

```
[package.metadata.deb]
maintainer-scripts = "debian/"
systemd-units = { unit-name = "danaco-console" }
```

Z plikiem `danaco-console.service` w katalogu projektu, `cargo-deb` automatycznie umieści go w
`/lib/systemd/system/` i doda odpowiednie wywołania `systemctl daemon-reload`/`enable` do
generowanych skryptów `postinst` — standardowy sposób dystrybucji usługi systemowej jako pakiet
Debiana bez ręcznego pisania tych skryptów od zera.

## Porównanie cargo-deb i cargo-packager dla samego formatu .deb

| Aspekt | cargo-deb | cargo-packager --formats deb |
|---|---|---|
| Dojrzałość dla .deb | Bardzo wysoka — dedykowany wyłącznie temu formatowi od lat | Dobra, ale to jeden z wielu obsługiwanych formatów |
| Integracja systemd | Wbudowana (`systemd-units`) | Brak wprost — wymaga własnych skryptów |
| Automatyczne zależności `ldd` | Tak (`$auto`) | Nie — zależności trzeba wypisać ręcznie |
| Wiele formatów jedną konfiguracją | Nie (tylko .deb) | Tak (deb + appimage + msi + nsis + ...) |
| Podpisywanie aktualizacji | Nie | Tak (`cargo packager signer`) |

**Zalecenie praktyczne:** jeśli docelowa dystrybucja to **wyłącznie** Debian/Ubuntu z integracją
systemd — `cargo-deb`. Jeśli projekt ma trafić na wiele platform (Linux + Windows, ewentualnie
macOS) z jednym mechanizmem automatycznych aktualizacji — `cargo-packager`, mimo nieco mniejszej
głębi funkcji specyficznych dla samego Debiana.
