---
name: ociocheck
description: "Sprawdza konfigurację OpenColorIO (ociocheck z OCIO 2.5.1): wczytuje plik config.ocio albo konfigurację wbudowaną (ocio://default, ocio://studio-config-latest), sprawdza role, przestrzenie barw, pary wyświetlacz i widok, przekształcenia nazwane i wszystkie pliki LUT (.cube, .spi3d) z search_path, wypisuje domyślny wyświetlacz i widok, a z --oconfig zapisuje plik w uporządkowanej postaci. Używaj zawsze, gdy trzeba sprawdzić config.ocio przed użyciem w oiiotool, Blenderze lub Kricie, znaleźć brakujący LUT albo błędną rolę, ustalić domyślny widok ACES konfiguracji albo uporządkować ręcznie edytowany plik OCIO, także gdy użytkownik nie wymienia programu. Konwersje obrazów według konfiguracji robi oiiotool, profile ICC do druku transicc i tificc, LUT z palety lutgen."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0585
  program: ociocheck
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "OpenColorIO 2.5.1"
---

# ociocheck — kontrola konfiguracji OpenColorIO

`ociocheck --iconfig plik.ocio` przechodzi przez wszystkie przestrzenie barw, pary wyświetlacz–widok
i przekształcenia, także nieaktywne, i wczytuje każdy LUT. W przeciwieństwie do samego parsowania
konfiguracji znajduje brakujące pliki LUT, zanim oiiotool, Blender albo Krita zaczną liczyć
z błędnym kolorem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ociocheck` → `/danaco-nexus/danaco-programs/bin/ociocheck` → `/usr/bin/ociocheck` (pakiet systemowy) |
| wersja | OpenColorIO 2.5.1 |
| konfiguracja studyjna | `/danaco-nexus/danaco-programs/zasoby/grafika/ocio/studio-config-all-views-v4.0.0_aces-v2.0_ocio-v2.5.ocio` (sprawdzenie około 0,5 s) |
| wbudowane | `ocio://default` (ACES 2.0), `ocio://studio-config-latest` |
| `$OCIO` | pusta — bez `--iconfig` program sprawdza „wyłączone zarządzanie kolorem” i kończy się kodem 0 |

Kiedy co innego: konwersja obrazu przez konfigurację i widok wyświetlania — `oiiotool`
(`--colorconfig`, `--ociodisplay`); profile ICC i CMYK — `transicc`, `tificc`, `collink`; LUT gradacji
z palety marki — `lutgen`.

## Opcje i wynik

| Opcja | Działanie |
|---|---|
| `--iconfig plik\|ocio://nazwa` | konfiguracja do sprawdzenia (domyślnie `$OCIO`) |
| `--oconfig plik` | zapis konfiguracji w postaci uporządkowanej (wszystkie pola jawnie) |

Raport ma sekcje `General`, `(Display, View) pairs`, `Roles`, `ColorSpaces`, `Named Transforms`,
`Looks`, `Validation`. Ostatni wiersz: `Tests complete.` (kod 0) albo `N tests failed.` (kod 1).
`WARNING: NOT DEFINED (color_timing)` dla ról opcjonalnych nie jest błędem.

## Przepisy

### 1. Konfiguracja studyjna ACES i domyślny widok

```bash przepis
S=/danaco-nexus/danaco-programs/zasoby/grafika/ocio/studio-config-all-views-v4.0.0_aces-v2.0_ocio-v2.5.ocio
ociocheck --iconfig "$S" > studio.txt 2>&1
grep -o 'Tests complete.' studio.txt
ociocheck --iconfig ocio://default > domyslna.txt 2>&1
grep -E 'Default (Display|View)' domyslna.txt
# oczekiwane: Tests complete.
# oczekiwane: Default Display: sRGB - Display
# oczekiwane: Default View: ACES 2.0 - SDR 100 nits (Rec.709)
```

### 2. Brakujący LUT: błąd, kod 1, poprawka

Sekcja `Validation` mówi „passed”, bo parsowanie się udało — błąd brakującego pliku widać dopiero
w liście przestrzeni barw i w kodzie wyjścia.

```bash przepis
mkdir -p luts
cp "$SKILL_DIR/assets/config-z-lut.ocio" config.ocio
kod=0; ociocheck --iconfig config.ocio > przed.txt 2>&1 || kod=$?
grep -o "file reference 'marka.cube' could not be located" przed.txt | sed -n 1p
grep -o '[0-9]* tests failed.' przed.txt; echo "kod: $kod"
printf 'LUT_3D_SIZE 2\n0 0 0\n1 0 0\n0 1 0\n1 1 0\n0 0 1\n1 0 1\n0 1 1\n1 1 1\n' > luts/marka.cube
ociocheck --iconfig config.ocio > po.txt 2>&1 && grep -o 'Tests complete.' po.txt
# oczekiwane: file reference 'marka.cube' could not be located
# oczekiwane: 2 tests failed.
# oczekiwane: kod: 1
# oczekiwane: Tests complete.
```

`search_path` jest liczona względem katalogu pliku `.ocio`; ścieżki z wieloma katalogami rozdzielaj `:`.

### 3. Brak pliku, pusta zmienna OCIO i zły zapis konfiguracji wbudowanej

```bash przepis
kod=0; ociocheck --iconfig brak.ocio > brak.txt 2>&1 || kod=$?
grep -o "could not read 'brak.ocio'" brak.txt; echo "kod: $kod"
env -u OCIO ociocheck > pusta.txt 2>&1
grep -o 'Color management disabled' pusta.txt
ociocheck --iconfig 'ocio:://studio-config-latest' > zly.txt 2>&1 || true
grep -o 'could not read' zly.txt
# oczekiwane: could not read 'brak.ocio'
# oczekiwane: kod: 1
# oczekiwane: Color management disabled
# oczekiwane: could not read
```

Bez `--iconfig` i bez `$OCIO` kontrola „przechodzi”, choć nic nie sprawdziła — zawsze podawaj plik.

### 4. Uporządkowanie ręcznie edytowanego pliku

`--oconfig` zapisuje konfigurację ze wszystkimi polami jawnie (`strictparsing`, `file_rules`, `luma`,
pełne opisy przestrzeni) — dobra postać do przeglądu zmian w repozytorium.

```bash przepis
mkdir -p luts
printf 'LUT_3D_SIZE 2\n0 0 0\n1 0 0\n0 1 0\n1 1 0\n0 0 1\n1 0 1\n0 1 1\n1 1 1\n' > luts/marka.cube
printf 'ocio_profile_version: 2\nsearch_path: luts\nroles:\n  default: liniowa\n  scene_linear: liniowa\ndisplays:\n  sRGB:\n    - !<View> {name: Standard, colorspace: liniowa}\ncolorspaces:\n  - !<ColorSpace>\n    name: liniowa\n' > reczny.ocio
ociocheck --iconfig reczny.ocio --oconfig uporzadkowany.ocio > log.txt 2>&1
grep -c -E '^strictparsing: true|^file_rules:' uporzadkowany.ocio
# oczekiwane: 2
```

## Pliki paczki

- `assets/config-z-lut.ocio` — minimalna konfiguracja z jednym LUT w widoku wyświetlania; użyj jako
  wzoru konfiguracji marki z własnym LUT albo do sprawdzenia, jak ociocheck zgłasza brak pliku.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „passed” mimo błędu LUT | `Validation` to tylko parsowanie | czytaj ostatni wiersz i kod wyjścia |
| „Color management disabled”, kod 0 | brak `--iconfig`, pusta `$OCIO` | zawsze `--iconfig` |
| `could not read 'ocio:://…'` | dwa dwukropki | `ocio://studio-config-latest` |
| LUT nie znaleziony mimo istnienia | `search_path` względem katalogu `.ocio` | popraw ścieżkę albo przenieś LUT |
| ostrzeżenia `NOT DEFINED (aces_interchange)` | brak ról opcjonalnych | dopisz role, gdy konfiguracja ma współpracować z ACES |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ociocheck` · danaco-id-0585 · plik `SKILL.md`
