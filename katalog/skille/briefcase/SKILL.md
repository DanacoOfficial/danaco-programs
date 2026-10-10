---
name: briefcase
description: "Pakuje aplikację Pythona do natywnego instalatora (BeeWare Briefcase 0.4.5): na tym serwerze realnie pakiet .deb (linux system) dla aplikacji konsolowej i aplikacji Toga z GTK, z binarką startową, stroną man i metadanymi z pyproject.toml; szkielet projektu briefcase new bez pytań (-Q). AppImage, Flatpak i rpm na serwerze nie działają, MSI i .app/.dmg buduje się na Windows i macOS. Używaj zawsze, gdy pada „zrób paczkę .deb z aplikacji Pythona”, „instalator aplikacji Python”, „BeeWare”, „Toga”, „briefcase new/build/package”, także gdy użytkownik nie wymienia Briefcase."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0644
  program: briefcase
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.4.5"
---

# briefcase

Bierze projekt Pythona opisany w `pyproject.toml` (sekcja `[tool.briefcase]`) i tworzy z niego pakiet
natywny dla platformy: na Linuksie `.deb` z binarką startową w C, kodem w `/usr/lib/<app>/`, stroną
man i metadanymi. Pakiet `linux system` korzysta z systemowego Pythona dystrybucji, na której powstał.

## 1. Kiedy briefcase, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| pakiet `.deb` aplikacji Pythona z metadanymi, instalowany przez `apt` | `briefcase package linux system` |
| jeden plik wykonywalny bez Pythona u odbiorcy | `pyinstaller`, `nuitka` |
| `.deb` albo `.rpm` z gotowych plików dowolnego języka | `nfpm` |
| Flatpak z ręcznego manifestu | `flatpak-builder` (wymaga runtime z Flathub) |
| AppImage | `linuxdeploy`, `appimagetool` (`briefcase … appimage` nie działa, sekcja 2) |
| aplikacja okienkowa Qt w Pythonie | `python-aplikacje` (PySide6), pakowanie `pyinstaller` |
| narzędzie CLI dla programistów | wheel, `uv tool install` |

## 2. Instalacja i stan na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/briefcase` → `kod/briefcase/srodowisko/bin/briefcase` |
| wersja | `0.4.5`, środowisko na Pythonie 3.14 |
| pamięć | `$XDG_CACHE_HOME/briefcase` (szablony `briefcase-template`, `linux-system`, `linux-appimage`; narzędzia `linuxdeploy`, `java17`, `android_sdk`) |
| pip | pobrane koła w `PIP_CACHE_DIR=/danaco-nexus/danaco-cache/pip` |

| Format | Wynik na serwerze |
|---|---|
| `new` (szablon z pamięci) | działa offline, ok. 3 s |
| `linux system` (.deb), aplikacja konsolowa | działa: build ok. 4 s, package ok. 2 s |
| `linux system` (.deb), aplikacja Toga | działa po usunięciu `libcanberra-gtk3-module` z `system_runtime_requires`; pobiera `toga-gtk` z PyInstallera sieci (ok. 50 s) |
| `linux system -p rpm` | błąd (`DEBIAN/control` not found, zła data w `%changelog`) — rpm tylko z `--target fedora:…` w Dockerze |
| `linux appimage --no-docker` | błąd szablonu: `'collections.OrderedDict object' has no attribute 'host_arch'` |
| `linux flatpak` | brak zdalnych repozytoriów i runtime (`flatpak remotes` puste); wymaga pobrania ok. 1 GB z Flathub |
| `android gradle` | wymaga ręcznej akceptacji warunków Android SDK — `--no-input` jej nie przechodzi |
| `windows`, `macOS`, `iOS` | tylko na tych systemach |

## 3. Zasady pracy

1. Zawsze `--no-input`: bez niego Briefcase pyta i czeka na klawiaturę.
2. W `new` podawaj wszystkie metadane przez `-Q`: `formal_name`, `app_name`, `bundle`, `description`,
   `author`, `author_email`, `url`, `license`. Bez nich paczka dostaje szablonowego opiekuna
   i opis „My first application”.
3. `license` przyjmuje wyłącznie klucz z listy szablonu: `BSD-3-Clause`, `MIT`, `Apache-2.0`,
   `GPL-2.0`, `GPL-2.0+`, `GPL-3.0`, `GPL-3.0+`, `LicenseRef-Proprietary`, `LicenseRef-Other`.
   Opis słowny kończy `new` kodem 99 (przepis 2).
4. Klucz `-Q`, którego szablon nie zna, jest pomijany tylko z ostrzeżeniem
   `These project configuration overrides were not used` — czytaj ostrzeżenia, nie sam kod wyjścia.
5. Aplikacja bez okna: `-Q bootstrap=Console` (w `pyproject.toml` pojawia się `console_app = true`
   i znika Toga). `-Q gui_framework=None` nie działa.
6. `long_description` w `pyproject.toml` ma szablonowy tekst — uzupełnij go przed `package`.
7. Pakiet `linux system` zależy od `libpython3.14` i `libc6 (>= 2.43)` tej dystrybucji (Ubuntu
   „resolute”). Pod inną dystrybucję: `briefcase package linux system --target debian:bookworm`
   (budowa w Dockerze, pobiera obraz).
8. Nie instaluj paczki na serwerze (`apt install` zmienia system, pilnuje tego straż pakietów);
   sprawdzaj ją `dpkg-deb -x` albo w kontenerze.
9. Przy błędzie Briefcase zapisuje dziennik w `logs/` katalogu bieżącego — to tam jest pełny ślad.

## 4. Przepisy

### Przepis 1: szkielet aplikacji konsolowej bez pytań

```bash przepis
briefcase new --no-input -Q formal_name="Licznik" -Q app_name=licznik -Q bundle=pl.danaco \
  -Q license=MIT -Q bootstrap=Console -Q author="Zespół Danaco" -Q author_email="biuro@example.com" \
  -Q description="Liczy słowa" -Q url="https://example.com/licznik" 2>&1 | grep -E 'existing template|Generated'
grep -E '^(console_app|license|author) ' licznik/pyproject.toml
ls licznik/src/licznik
# oczekiwane: Using existing template
# oczekiwane: console_app = true
# oczekiwane: license = "MIT"
# oczekiwane: app.py
```

Szablon pochodzi z pamięci `$XDG_CACHE_HOME/briefcase/templates`, więc `new` działa bez sieci.
Kod aplikacji jest w `src/<app_name>/app.py`, funkcja `main()`.

### Przepis 2: wartość spoza listy szablonu i nieznany klucz `-Q`

```bash przepis
briefcase new --no-input -Q app_name=zla -Q license="BSD license" >wynik.txt 2>&1 || echo "kod=$?"
ls logs | grep -c new.log
briefcase new --no-input -Q app_name=dobra -Q gui_framework=None 2>&1 | grep -A2 'not used'
grep -c toga dobra/pyproject.toml
# oczekiwane: kod=99
# oczekiwane: These project configuration overrides were not used:
# oczekiwane: gui_framework = None
```

Pierwsze wywołanie kończy się kodem 99 bez czytelnego komunikatu (na wyjściu tylko `'BSD license'`);
przyczyna jest w dzienniku `logs/briefcase.*.new.log`. Drugie tworzy aplikację Toga mimo
`gui_framework=None`.

### Przepis 3: aplikacja konsolowa → pakiet .deb i próba działania

```bash przepis
briefcase new --no-input -Q formal_name="Licznik" -Q app_name=licznik -Q bundle=pl.danaco -Q license=MIT \
  -Q bootstrap=Console -Q author="Zespół Danaco" -Q author_email="biuro@example.com" -Q description="Liczy słowa" >/dev/null 2>&1
cd licznik
printf 'import sys\n\n\ndef main():\n    print("słów:", len(sys.stdin.read().split()))\n' > src/licznik/app.py
briefcase build linux system --no-input >/dev/null 2>&1
briefcase package linux system --no-input 2>&1 | grep Packaged
mkdir rozp && dpkg-deb -x dist/*.deb rozp && echo "ala ma kota i psa" | rozp/usr/bin/licznik
# oczekiwane: Packaged dist/licznik_0.0.1-1~ubuntu-resolute_amd64.deb
# oczekiwane: słów: 5
```

`build` przy pierwszym wywołaniu wykonuje też `create` (szablon, środowisko aplikacji, binarka startowa
kompilowana `make`). Po zmianie kodu wystarczy `build -u`; po zmianie zależności `build -r`.

### Przepis 4: kontrola metadanych i zawartości paczki

```bash przepis
briefcase new --no-input -Q formal_name="Licznik" -Q app_name=licznik -Q bundle=pl.danaco -Q license=MIT \
  -Q bootstrap=Console -Q author="Zespół Danaco" -Q author_email="biuro@example.com" -Q description="Liczy słowa" >/dev/null 2>&1
cd licznik && briefcase package linux system --no-input >/dev/null 2>&1
dpkg-deb -f dist/*.deb Package Maintainer Depends
dpkg-deb -c dist/*.deb | grep -oE '\./usr/(bin/licznik|share/man/man1/licznik.1.gz|share/doc/licznik/copyright)'
# oczekiwane: Maintainer: Zespół Danaco <biuro@example.com>
# oczekiwane: Depends: libc6 (>= 2.43), libpython3.14
# oczekiwane: ./usr/bin/licznik
# oczekiwane: ./usr/share/man/man1/licznik.1.gz
```

`package` sam wykonuje brakujące `create` i `build`. Dalsza kontrola: `lintian --tag-display-limit 0
dist/*.deb` zgłasza dla szablonu `syntax-error-in-debian-changelog` (plik `CHANGELOG` nie jest w
formacie Debiana) i ostrzeżenie groff o kroju `C` na stronie man — przed publikacją w repozytorium
apt uzupełnij changelog.

### Przepis 5: aplikacja okienkowa Toga → .deb

```bash przepis
# limit: 400
briefcase new --no-input -Q formal_name=Okienko -Q app_name=okienko -Q bundle=pl.danaco -Q license=MIT >/dev/null 2>&1
cd okienko
briefcase build linux system --no-input 2>&1 | grep -o 'apt install libcanberra-gtk3-module' || true
sed -i '/"libcanberra-gtk3-module",/d' pyproject.toml
briefcase build linux system -r --no-input 2>&1 | grep -E 'Successfully installed' || true
briefcase package linux system --no-input 2>&1 | grep Packaged
dpkg-deb -f dist/*.deb Depends
# oczekiwane: apt install libcanberra-gtk3-module
# oczekiwane: toga-gtk
# oczekiwane: gir1.2-gtk-3.0
```

Szablon Toga wymaga na maszynie budującej pakietu `libcanberra-gtk3-module`, którego serwer nie ma
(i nie instalujemy). Moduł potrzebny jest tylko w czasie działania, więc usuń go z
`system_runtime_requires` sekcji `linux.system.debian` (odbiorca dostanie go jako zalecany pakiet
GTK) i buduj z `-r` — inaczej po przerwanej pierwszej budowie `app_packages` zostaje puste.
Zależności Toga (`toga-gtk`, `pycairo`, `pygobject`) pobierane są z PyPI i kompilowane.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie czeka bez końca | brak `--no-input` | `--no-input` zawsze |
| `new` kończy się kodem 99, na wyjściu sama wartość | `license` spoza listy SPDX szablonu | klucz z zasady 3, dziennik w `logs/` |
| `-Q` bez efektu | klucz nieznany szablonowi | ostrzeżenie `overrides were not used`, popraw nazwę |
| `Unable to build … missing system dependencies` | `libcanberra-gtk3-module` w szablonie Toga | usuń z `system_runtime_requires` (przepis 5) |
| zbudowana aplikacja Toga bez `toga` w `app_packages` | przerwana pierwsza budowa | `build -r` |
| `Maintainer: Jane Developer` | brak `-Q author`, `-Q author_email` | metadane w `new` albo w `pyproject.toml` |
| paczka nie instaluje się na Debianie 12 | zależność od `libpython3.14`, `libc6 (>= 2.43)` | `--target debian:bookworm` (Docker) |
| `-p rpm`: `File not found: …/DEBIAN/control` | rpm budowany na Ubuntu | `--target fedora:<wersja>` w Dockerze albo `nfpm` |
| AppImage: `has no attribute 'host_arch'` | szablon appimage niezgodny z 0.4.5 | `linuxdeploy`/`appimagetool` albo `pyinstaller` |
| Flatpak nie startuje budowy | brak Flathub i runtime | `flatpak-builder` po zgodzie na pobranie ok. 1 GB |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/platformy-i-konfiguracja.md` | pełny układ `pyproject.toml` (`[tool.briefcase.app.*.linux.system.debian]`), polecenia `dev`, `run`, `update`, budowa pod inną dystrybucję, Android i formaty dla Windows i macOS |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `briefcase` · danaco-id-0644 · plik `SKILL.md`
