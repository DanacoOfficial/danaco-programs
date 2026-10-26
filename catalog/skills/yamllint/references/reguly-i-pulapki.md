---
skill: yamllint
danaco-id: danaco-id-0920
program: yamllint
plik: references/reguly-i-pulapki.md
temat: "Reguły domyślne i opcjonalne, pułapki YAML 1.1 i 1.2, kotwice, cudzysłowy, puste wartości, hak i CI"
---

# yamllint — reguły, pułapki YAML, integracje

Kiedy czytać ten plik: gdy ustalasz zestaw reguł projektu (zwłaszcza opcjonalnych), gdy wartość
wczytana przez aplikację różni się od tej w pliku, gdy compose albo CI używa kotwic i aliasów,
oraz gdy wpinasz yamllint w hak przed commitem i krok CI.

## Reguły w konfiguracji `default`

- Błędy: `anchors`, `braces`, `brackets`, `colons`, `commas`, `empty-lines`, `hyphens`, `indentation`,
  `key-duplicates`, `line-length` (80), `new-line-at-end-of-file`, `new-lines`, `trailing-spaces`.
- Ostrzeżenia: `comments`, `comments-indentation`, `document-start`, `truthy`.
- Wyłączone (włącz w projekcie, gdy potrzebne): `document-end`, `empty-values`, `float-values`,
  `key-ordering`, `octal-values`, `quoted-strings`.

## Te same wartości w różnych parserach

| Zapis | PyYAML (YAML 1.1) | yq (YAML 1.2) | Reguła yamllint |
|---|---|---|---|
| `kraj: NO` | `false` | `"NO"` | `truthy` |
| `godzina: 12:30` | 750 (sześćdziesiątkowo) | `"12:30"` | brak — tylko cudzysłów |
| `wersja: 1.10` | 1.1 | 1.10 | brak — tylko cudzysłów |
| `kod: 0755` | 493 (ósemkowo) | 755 | `octal-values` (`forbid-implicit-octal`) |
| `kod: 0o755` | napis `"0o755"` | 493 | `octal-values` (`forbid-explicit-octal`) |
| `liczba: 1e3` | napis `"1e3"` | 1000 | `float-values` (`forbid-scientific-notation`) |
| powtórzony klucz | ostatnia wartość | oba klucze w wyniku | `key-duplicates` |

Wniosek: wartości, które mają być napisami, zawsze w cudzysłowie; w kontroli włącz `octal-values`.

## Reguły opcjonalne w praktyce

Kotwice i aliasy (compose, CI):

```
yamllint -d '{extends: default, rules: {anchors: {forbid-undeclared-aliases: true, forbid-duplicated-anchors: true, forbid-unused-anchors: true}}}' plik.yaml
```

Zgłasza `found undeclared alias "brak"`, `found duplicated anchor`, `found unused anchor "sierota"`.
Parser zatrzyma się tylko na aliasie bez kotwicy; powtórzona kotwica cicho podmienia wartości
w kolejnych aliasach.

Cudzysłowy według zasad zespołu: `quoted-strings: {quote-type: double, required: only-when-needed}`
zgłasza zbędny cudzysłów (`nazwa: "Sklep"`), ale nie w `kod: "01234"` — yamllint rozumie, że tam
cudzysłów zmienia typ. `required: true` wymaga cudzysłowu przy każdym napisie.

Puste wartości: `empty-values: enable` zgłasza `KLUCZ:` bez wartości (`null`) — w compose oznacza
to przekazanie zmiennej z powłoki albo pustej, co bywa niezamierzone.

Kolejność kluczy: `key-ordering: enable` wymaga alfabetycznej kolejności (pliki tłumaczeń, listy
ustawień); kolejność zależy od ustawienia `locale` w konfiguracji.

## Hak i CI

lefthook:

```yaml
pre-commit:
  jobs:
    - name: yamllint
      glob: "*.{yml,yaml}"
      run: yamllint -s {staged_files}
```

pre-commit (binarium z PATH serwera):

```yaml
repos:
  - repo: local
    hooks:
      - id: yamllint
        name: yamllint
        entry: yamllint -s
        language: system
        types: [yaml]
```

CI: `yamllint -s -f github .` (adnotacje w PR) albo `-f parsable > "$TMPDIR/yamllint.txt"`.

Wdrożenie w istniejącym repozytorium: `yamllint --list-files .` (czy właściwe pliki),
`yamllint -d relaxed .` (błędy merytoryczne), `prettier --write` na plikach YAML, potem docelowa
konfiguracja `.yamllint` i hak z `-s`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `yamllint` · danaco-id-0920 · plik `references/reguly-i-pulapki.md`
