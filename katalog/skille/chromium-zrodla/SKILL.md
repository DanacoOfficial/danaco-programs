---
name: chromium-zrodla
description: "Wspólne źródła Chromium 154 i depot_tools serwera (/danaco-nexus/danaco-programs/kod/chromium) oraz polecenie chromium-drzewo, które zakłada projektowi drzewo budowy przeglądarki z twardych dowiązań. Użyj przy budowie przeglądarki opartej na Chromium (Nexus One), zakładaniu drzewa budowy dla nowego projektu albo przy nakładaniu poprawek projektu na Chromium. Nie dla uruchamiania stron (chrome, playwright)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# Źródła Chromium i drzewa budowy

## Model
- `/danaco-nexus/danaco-programs/kod/chromium/<wersja>/src` — czyste źródła (bez poprawek, bez `out/`), właściciel root.
- `/danaco-nexus/danaco-programs/kod/chromium/depot_tools` — gclient, gn, autoninja, siso.
- Projekt ma tylko swoje poprawki (np. `nexus-one/kod/przegladarka`: `patches/`, `overrides/`, skrypty) i drzewo
  budowy w `<katalog projektu>/budowa/chromium` z własnymi wynikami `out/`.

## Przepisy
1. Nowe drzewo: `chromium-drzewo <katalog projektu>/budowa/chromium` (domyślnie najnowsza wersja;
   `--wersja W`, `--lista`). Zajmuje kilka MB: pliki są twardymi dowiązaniami do źródeł.
2. Środowisko: `PATH=/danaco-nexus/danaco-programs/kod/chromium/depot_tools:$PATH`, `DEPOT_TOOLS_UPDATE=0`, pamięci
   (vpython, cipd, siso) w pamięci konta lub projektu — wzór: `nexus-one/kod/przegladarka/scripts/env.sh`.
3. Poprawki projektu: `git apply`, `install`, `git checkout` podmieniają pliki (usuń i utwórz) — działa.
   Własne skrypty piszące pliki muszą zapisywać do pliku tymczasowego i robić podmianę
   (`Path.replace`); zapis w miejscu dostaje „Permission denied”, bo plik należy do roota — to zabezpiecza
   wspólne źródła.
4. Budowa: `gn gen out/<profil>` i `autoninja -C out/<profil> chrome`. Pełna budowa oficjalna wymaga zgody
   właściciela (`/wydanie <wersja>`); na co dzień profil testing.

## Nowa wersja Chromium
Pobiera admin do `/danaco-nexus/danaco-programs/kod/chromium/<nowa>` (`gclient sync --no-history` jak w `sync.sh`
przeglądarki), potem `git config core.trustctime false` i `git update-index --refresh`, `chown -R root:root`.
Starą wersję usuwa się, gdy żaden projekt z niej nie buduje.

## Pułapki
- Po `chown` źródeł git widzi zmienione ctime: `core.trustctime=false` i `git update-index --refresh`
  (w źródłach i w drzewie), inaczej `git apply --3way` zgłasza „nie pasuje do indeksu”.
- Twarde dowiązania do plików roota tworzy tylko root (`fs.protected_hardlinks=1`) — dlatego
  `chromium-drzewo` używa sudo i oddaje katalogi kontu.
- Drzewo musi leżeć na tym samym systemie plików co `/danaco-nexus/danaco-programs` (ścieżki przez `/danaco/...`).
