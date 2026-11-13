---
skill: actionlint
danaco-id: danaco-id-0628
program: actionlint
plik: references/format-and-configuration.md
temat: "Format wyjścia (-format, JSON), plik actionlint.yaml, wpięcie w pre-commit i CI"
---

# actionlint — format wyjścia, konfiguracja, integracje

Kiedy czytać ten plik: gdy wynik actionlint ma trafić do skryptu, raportu albo kontrole w CI (pola
JSON, szablony Go), gdy trzeba zadeklarować etykiety self-hosted, zmienne konfiguracji `vars.*`
albo wyciszenia dla jednego pliku, i gdy wpinasz kontrolę w pre-commit lub GitHub Actions.

## Format wyjścia

`-format` przyjmuje szablon Go wykonywany na liście błędów. Pola błędu: `Message`, `Filepath`,
`Line`, `Column`, `EndColumn`, `Kind`, `Snippet`. Funkcja `json` daje gotowy JSON:

```
actionlint -format '{{json .}}' .github/workflows/*.yml > "$TMPDIR/actionlint.json"
```

Każdy element ma klucze `message`, `filepath`, `line`, `column`, `kind`, `snippet`, `end_column`.
Grupuj po `kind` (`runner-label`, `expression`, `shellcheck`, `syntax-check`, `action`, `job-needs`,
`credentials` i inne), nie po treści komunikatu — treść zmienia się między wersjami. Uwagi
o wstrzyknięciach mają `kind` = `expression` i treść zawierającą `potentially untrusted`.

`-oneline` daje jedną uwagę na wiersz (`plik:wiersz:kolumna: treść [kind]`) — wygodne do `grep`
i do adnotacji w CI. `-no-color` wyłącza kolory, gdy wyjście idzie do pliku.

`-stdin-filename nazwa.yml` z argumentem `-` sprawdza treść ze standardowego wejścia (np. workflow
wygenerowany przez skrypt) i podaje tę nazwę w uwagach.

## Plik `.github/actionlint.yaml`

Sprawdzony wzór (actionlint 1.7.12):

```yaml
self-hosted-runner:
  labels:
    - moj-serwer
    - gpu
config-variables:
  - SRODOWISKO
  - REGION
paths:
  .github/workflows/stary.yml:
    ignore:
      - "SC2086"
```

- `self-hosted-runner.labels` — własne etykiety runnerów.
- `config-variables` — lista dozwolonych `vars.*`; użycie spoza listy daje uwagę
  `undefined configuration variable`. Brak klucza wyłącza tę kontrolę.
- `paths.<glob>.ignore` — wyrażenia regularne wyciszające uwagi tylko w pasujących plikach; lepsze
  niż globalne `-ignore` w wywołaniu, bo wyciszenie jest jawne w repozytorium.

Plik jest wykrywany przy uruchomieniu bez argumentów w repozytorium git i przy plikach leżących
w tym repozytorium. Poza repozytorium zawsze dodawaj `-config-file`.

## pre-commit

```yaml
repos:
  - repo: local
    hooks:
      - id: actionlint
        name: actionlint
        entry: actionlint
        language: system
        files: ^\.github/workflows/.*\.ya?ml$
```

`language: system` używa binarium z PATH serwera zamiast pobierać je z sieci przy pierwszym
uruchomieniu.

## GitHub Actions (krok w samym workflow)

```yaml
- name: actionlint
  run: |
    bash <(curl -sSfL https://raw.githubusercontent.com/rhysd/actionlint/main/scripts/download-actionlint.bash) 1.7.12
    ./actionlint -color
```

Przypinaj wersję (tu 1.7.12, ta sama co na serwerze), żeby lokalny wynik i wynik w CI były
identyczne.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `actionlint` · danaco-id-0628 · plik `references/format-and-configuration.md`
