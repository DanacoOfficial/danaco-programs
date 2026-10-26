---
skill: vnu
danaco-id: danaco-id-1115
program: vnu
plik: references/integracja-i-wydajnosc.md
temat: "Kontrola wdrożenia strony, hak pre-commit z renderem szablonów, raport JSON wielu stron, porównanie z achecker i html-validate, wydajność JVM"
---

# vnu w potoku: kontrola, hak, raporty i wydajność

Kiedy czytać ten plik: gdy wpinasz `vnu` w pre-commit albo CI, budujesz kontrolę wdrożenia strony,
zestawiasz raport walidacji wielu stron dla klienta, porównujesz wynik z `achecker` lub
`html-validate` albo walidacja trwa dłużej niż kilka sekund.

## Kontrola wdrożenia strony

Kolejność: poprawność, dostępność, odnośniki, wydajność. Każdy krok kończy się kodem 1 przy
problemach, więc pierwszy błąd zatrzymuje wdrożenie:

```bash
npm run build                                   # albo hugo, zola, astro build → dist/
vnu --Werror --skip-non-html --also-check-css dist/ || { echo "HTML lub CSS niepoprawny" >&2; exit 1; }
achecker --policies WCAG_2_2 --outputFormat json --outputFolder "$TMPDIR/achecker" dist/index.html
lychee --offline --no-progress dist/
```

## Hak pre-commit z renderem szablonów

Walidacja musi działać na świeżo wyrenderowanych plikach, dlatego render i `vnu` idą po kolei
(`piped: true` w `lefthook`):

```yaml
pre-commit:
  piped: true
  jobs:
    - name: render-szablonow
      glob: "szablony/*.j2"
      run: python3 render.py zbudowane/katalog.html
    - name: vnu
      glob: "{szablony/*.j2,*.html}"
      run: vnu --errors-only --skip-non-html zbudowane/
```

W próbie z 29.09.2026 hak zatrzymał commit błędem `Duplicate ID “p-A1”` — dwa produkty z tym samym
SKU w danych, niewidoczne w samym szablonie.

## Raport JSON dla wielu stron

Liczba błędów na stronę, malejąco:

```bash
vnu --errors-only --skip-non-html --format json --stdout dist/ \
  | jq -r '.messages | group_by(.url) | map("\(length)\t\(.[0].url | sub(".*/";""))") | .[]' | sort -rn
```

Podział na typy: `jq -c '[.messages[] | .type + (if .subType then "/" + .subType else "" end)]
| group_by(.) | map({(.[0]): length}) | add'` (dla `assets/bledna.html`: 9 `error`, 2 `info/warning`).
Format `text` (`Error: … From line 6, column 14; to line 6, column 16 in resource …`) nadaje się do
wklejenia w raport dla klienta, `xml` do narzędzi czytających `http://n.validator.nu/messages/`.

## vnu, html-validate i achecker na tej samej stronie

Wynik prób z 29.09.2026 na stronie z kaskadą `h1`, brakiem `alt` i `lang`, duplikatem `id` i złą rolą:

| Program | Wynik | Czego nie zgłosił |
|---|---|---|
| `vnu` | 9 błędów, 2 ostrzeżenia | `div` w `ul` (ukryty w kaskadzie `h1`) |
| `html-validate` | 12 błędów z nazwami reguł (`no-dup-id`, `element-permitted-content`, `wcag/h37`) | — |
| `achecker` (WCAG 2.2) | 4 naruszenia: `aria_role_allowed`, `html_lang_exists`, `img_alt_valid`, `skip_main_exists` | duplikat `id`, złe zagnieżdżenia |

Wniosek: poprawny HTML nie jest automatycznie dostępny, a narzędzie dostępności nie zgłosi
duplikatu `id` ani złego zagnieżdżenia — w kontroli potrzebne są oba rodzaje kontroli.

## Wydajność

| Pomiar (29.09.2026) | Wynik |
|---|---|
| jeden mały plik | ok. 0,55 s, prawie w całości start JVM, ok. 270 MB RAM |
| katalog 201 stron jednym wywołaniem | 0,62 s, 286 MB RAM |
| pętla po 20 plikach | 11,3 s |

- Listę plików z wyszukiwarki podawaj jednym wywołaniem: `fd -e html -X vnu --errors-only`.
- `JAVA_TOOL_OPTIONS` z `-XX:TieredStopAtLevel=1` (nawet z `-Xss4m`) kończy się
  `StackOverflowError while evaluating HTML schema … at least 512k`, a komunikat
  `Picked up JAVA_TOOL_OPTIONS` zanieczyszcza raport.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vnu` · danaco-id-1115 · plik `references/integracja-i-wydajnosc.md`
