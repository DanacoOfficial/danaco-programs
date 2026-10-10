---
name: flatpak-builder
description: "Buduje aplikację Flatpak z manifestu YAML albo JSON w piaskownicy z runtime i SDK (org.freedesktop, GNOME, KDE), eksportuje ją do repozytorium OSTree i pakietu .flatpak, deklaruje uprawnienia piaskownicy (finish-args); bez sieci sprawdza manifest (--show-manifest, --show-deps) i pobiera źródła (--download-only). Używaj zawsze, gdy pada „zrób Flatpak”, „manifest Flatpak”, „opublikuj na Flathub”, „sprawdź manifest przed budową”, „SDK not installed”, „uprawnienia aplikacji Flatpak”. Na serwerze nie ma Flathub ani SDK, więc pełna budowa wymaga zgody właściciela na pobranie runtime. Przenośny plik bez piaskownicy daje AppImage (linuxdeploy, appimagetool), pakiety .deb i .rpm nfpm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/kod/flatpak-builder/program/usr/bin/flatpak-builder), Flatpak 1.16 bez zdalnych repozytoriów i bez runtime; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0705
  program: flatpak-builder
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.4.8"
---

# flatpak-builder

Czyta manifest (identyfikator aplikacji, runtime, SDK, moduły ze źródłami i poleceniami budowy,
`finish-args`), pobiera źródła, buduje moduły po kolei w piaskownicy SDK do katalogu budowy, a na
końcu eksportuje wynik do repozytorium OSTree (`--repo`), z którego powstaje pakiet `.flatpak` albo
publikacja na Flathub.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `flatpak-builder` → `/danaco-nexus/danaco-programs/kod/flatpak-builder/program/usr/bin/flatpak-builder` |
| wersja | `flatpak-builder-1.4.8`, silnik Flatpak 1.16 |
| zdalne repozytoria | brak (`flatpak remotes` — pusto), Flathub nie jest dodany |
| runtime i SDK | żadne nie są zainstalowane |
| stan budowy | domyślnie `.flatpak-builder/` obok manifestu; `--state-dir` przenosi go w inne miejsce |

Wniosek: bez zgody właściciela działają kontrola manifestu, lista źródeł i pobieranie źródeł.
Pełna budowa wymaga `flatpak remote-add --user flathub …` i pobrania `org.freedesktop.Sdk`
oraz `Platform` w wersji z manifestu (razem około 1 GB) do instalacji użytkownika — zapytaj
właściciela, zanim to zrobisz.

Kiedy co innego: jeden plik bez instalacji i piaskownicy — AppImage (`linuxdeploy`,
`appimagetool`); pakiet systemowy `.deb`, `.rpm` — `nfpm`; projekt Pythona — `briefcase` (sam
generuje manifest Flatpak); Tauri i Electron — ich własne pakowanie.

## Manifest

Wzór w `assets/manifest-wzor.yml`. Zasady:

- `id` w odwróconej domenie (`pl.danaco.Aplikacja`); plik nazwij `<id>.yml`.
- `runtime-version` zgodna z istniejącą gałęzią runtime (`'24.08'` w cudzysłowie — bez niego YAML
  zrobi z niej liczbę).
- `finish-args` to uprawnienia widoczne dla użytkownika przy instalacji: dawaj tylko potrzebne
  (`--share=network`, `--socket=wayland`, `--filesystem=xdg-documents`); `--filesystem=home` i
  `host` utrudniają przyjęcie na Flathub.
- Źródła `archive` i `git` muszą mieć `sha256` albo `commit` — budowa ma być powtarzalna.

## Przepisy

### Kontrola manifestu i lista źródeł bez sieci

```bash przepis
cp "$SKILL_DIR/assets/manifest-wzor.yml" pl.danaco.Demo.yml
flatpak-builder --show-manifest pl.danaco.Demo.yml > znormalizowany.json
grep -o '"runtime-version" : "[^"]*"' znormalizowany.json
flatpak-builder --show-deps pl.danaco.Demo.yml
# oczekiwane: "runtime-version" : "24.08"
# oczekiwane: demo.sh
```

`--show-manifest` wypisuje manifest jako znormalizowany JSON — porównaj pola z zamierzonymi,
bo tak wychodzą na jaw literówki w kluczach i wartości źle zinterpretowane przez YAML.

### Błąd składni i nieznany klucz

```bash przepis
printf 'id: x\nmodules:\n  - name: a\n   buildsystem: simple\n' > zly.yml
flatpak-builder --show-manifest zly.yml 2>&1 || echo "zla skladnia kod=$?"
printf 'id: x\nmodulez: []\n' > literowka.yml
flatpak-builder --show-manifest literowka.yml 2>&1 | grep -o 'Unknown property modulez' || true
# oczekiwane: did not find expected '-' indicator
# oczekiwane: zla skladnia kod=1
# oczekiwane: Unknown property modulez
```

Nieznany klucz daje tylko ostrzeżenie i kod 0 — moduły zapisane jako `modulez` zostaną po
cichu pominięte. W skryptach kontroli szukaj `Unknown property` w wyjściu.

### Budowa bez SDK i pobranie samych źródeł

```bash przepis
cp "$SKILL_DIR/assets/manifest-wzor.yml" pl.danaco.Demo.yml
printf '#!/bin/sh\necho demo\n' > demo.sh
flatpak-builder --disable-download --state-dir=stan budowa pl.danaco.Demo.yml 2>&1 || echo "budowa kod=$?"
flatpak-builder --allow-missing-runtimes --download-only --state-dir=stan budowa pl.danaco.Demo.yml >/dev/null 2>&1
ls stan
# oczekiwane: Unable to find sdk org.freedesktop.Sdk version 24.08
# oczekiwane: budowa kod=1
# oczekiwane: checksums
```

`--disable-download` nie jest trybem próbnym: gwarantuje tylko, że nic nie zostanie pobrane.
`--download-only` z `--allow-missing-runtimes` sprawdza, czy wszystkie źródła są osiągalne i
sumy się zgadzają, bez SDK.

### Pełna budowa, eksport i pakiet

```bash przepis-bez-uruchomienia
# powód: wymaga Flathub i pobrania org.freedesktop.Sdk 24.08 (około 1 GB) — tylko za zgodą właściciela
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak-builder --user --install-deps-from=flathub --jobs=4 --force-clean --state-dir=stan --repo=repo budowa pl.danaco.Demo.yml
flatpak build-bundle repo pl.danaco.Demo.flatpak pl.danaco.Demo
```

`--jobs=4` ogranicza równoległość (domyślnie wszystkie 32 wątki). Stan `--user` trafia do
`~/.local/share/flatpak`, które na serwerze wskazuje pamięć podręczną konta. Gotowy `.flatpak`
instaluje się poleceniem `flatpak install --user pl.danaco.Demo.flatpak`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Unable to find sdk org.freedesktop.Sdk version …` | SDK nie jest zainstalowane | za zgodą właściciela `--install-deps-from=flathub --user` |
| moduł się nie buduje, choć manifest „przechodzi” | literówka w kluczu, tylko ostrzeżenie `Unknown property` | `--show-manifest` i porównanie pól |
| `runtime-version` 24.1 zamiast 24.10 | wartość bez cudzysłowu zamieniona na liczbę | zawsze `'24.10'` |
| katalog `.flatpak-builder` w repozytorium projektu | domyślny stan obok manifestu | `--state-dir` poza repozytorium, wpis w `.gitignore` |
| budowa zajmuje cały serwer | `--jobs` domyślnie NCPU | `--jobs=4` |
| odrzucenie na Flathub | szerokie `finish-args`, brak metadanych AppStream | węższe uprawnienia, plik `metainfo.xml` |

## Pliki paczki

- `assets/manifest-wzor.yml` — skopiuj jako punkt wyjścia nowego manifestu (runtime freedesktop
  24.08, moduł `simple`, minimalne uprawnienia).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flatpak-builder` · danaco-id-0705 · plik `SKILL.md`
