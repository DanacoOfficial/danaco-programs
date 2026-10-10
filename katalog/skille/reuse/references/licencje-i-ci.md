---
skill: reuse
danaco-id: danaco-id-0848
program: reuse
plik: references/licencje-i-ci.md
temat: "Kategorie licencji i wyrażenia SPDX, reuse lint w haku i CI, migracja dep5 do REUSE.toml"
---

# reuse — licencje, wyrażenia SPDX, CI

Kiedy czytać ten plik: gdy trzeba wybrać licencję dla projektu albo zrozumieć obowiązki
wynikające z licencji (to wiedza ogólna, nie porada prawna — sporne przypadki do prawnika klienta),
gdy wpinasz `reuse lint` w hak lub CI, oraz gdy repozytorium ma jeszcze stary plik `.reuse/dep5`.

## Kategorie licencji

| Kategoria | Przykłady (SPDX) | Główny obowiązek przy dystrybucji |
|---|---|---|
| permisywne | `MIT`, `ISC`, `BSD-2-Clause`, `BSD-3-Clause`, `Apache-2.0` | zachować informację o prawach i tekst licencji; Apache-2.0 także `NOTICE` |
| słaby copyleft plikowy | `MPL-2.0`, `EPL-2.0` | zmienione pliki tej biblioteki na tej samej licencji |
| słaby copyleft biblioteczny | `LGPL-2.1-only`, `LGPL-3.0-or-later` | możliwość podmiany biblioteki, kod zmian biblioteki |
| silny copyleft | `GPL-2.0-only`, `GPL-3.0-or-later` | całe dzieło pochodne na GPL ze źródłami |
| sieciowy copyleft | `AGPL-3.0-only` | jak GPL, także przy udostępnianiu jako usługa sieciowa |
| własnościowa | `LicenseRef-Danaco-Wlasnosciowa` | warunki umowy; tekst w `LICENSES/` piszesz sam |

Wyrażenia SPDX:

- `MIT OR Apache-2.0` — wybór jednej z licencji.
- `MIT AND Zlib` — obie naraz (różne części pliku lub pakietu).
- `GPL-2.0-only` a `GPL-2.0-or-later` — ma znaczenie przy łączeniu z kodem `GPL-3.0` i `Apache-2.0`
  (Apache-2.0 jest zgodna z GPL-3.0, nie z GPL-2.0-only).

Kod pisany na zlecenie i pozostający własnością klienta zwykle nie dostaje licencji otwartej:
nagłówek `SPDX-License-Identifier: LicenseRef-<nazwa>` i plik `LICENSES/LicenseRef-<nazwa>.txt`
z zastrzeżeniem praw albo odwołaniem do umowy. `reuse download --all` pomija identyfikatory
`LicenseRef-`, a `reuse lint` zgłasza ich brak, dopóki pliku nie dołożysz.

## Bramka w haku i CI

lefthook:

```yaml
pre-commit:
  jobs:
    - name: reuse
      run: reuse lint --lines
```

pre-commit (binarium z PATH serwera):

```yaml
repos:
  - repo: local
    hooks:
      - id: reuse
        name: reuse lint
        entry: reuse lint --lines
        language: system
        pass_filenames: false
```

`reuse lint` sprawdza całe drzewo (nie pliki z commitu), dlatego `pass_filenames: false`.
Typowe repozytorium: poniżej sekundy. W CI `reuse lint --json` daje pola `summary.compliant`,
`summary.used_licenses`, `non_compliant` (szczegóły braków) do własnego raportu.

## Opcje globalne

- `--root KATALOG` — korzeń projektu inny niż katalog bieżący.
- `--include-submodules`, `--include-meson-subprojects` — domyślnie podmoduły git i podprojekty
  Meson są pomijane.
- `--no-multiprocessing` — przy ograniczonej liczbie procesów (piaskownice, kontenery).

## Migracja `.reuse/dep5`

Starszy format oznaczeń zbiorczych (`.reuse/dep5`, składnia Debian copyright) jest przestarzały.
`reuse convert-dep5` tworzy z niego `REUSE.toml` i usuwa stary plik — wynik przejrzyj (`git diff`)
i zatwierdź razem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `reuse` · danaco-id-0848 · plik `references/licencje-i-ci.md`
