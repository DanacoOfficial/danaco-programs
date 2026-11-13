---
skill: ace
danaco-id: danaco-id-0372
program: ace
plik: references/metadata-and-report-format.md
temat: "Metadane dostępności EPUB (schema:access*), budowa report.json w formacie EARL i wagi naruszeń"
---

# Metadane dostępności i format raportu Ace

## Kiedy czytać ten plik

Gdy trzeba ręcznie uzupełnić metadane w `content.opf`, zrozumieć pole raportu, którego nie wypisuje
`scripts/bledy-raportu.py`, albo zbudować zestawienie wielu tytułów z plików `report.json`.

## Metadane w `content.opf`

| Pole | Przykładowa wartość | Znaczenie | Kto wpisuje |
|---|---|---|---|
| `schema:accessMode` | `textual`, `visual` | jakim zmysłem odbierana jest treść | pandoc automatycznie |
| `schema:accessModeSufficient` | `textual` | tryb, który sam wystarcza do pełnego odbioru | pandoc automatycznie |
| `schema:accessibilityFeature` | `alternativeText`, `readingOrder`, `structuralNavigation`, `tableOfContents` | funkcje obecne w publikacji | pandoc automatycznie |
| `schema:accessibilityHazard` | `none` (albo `flashing`, `motionSimulation`, `sound`) | zagrożenia dla osób wrażliwych | pandoc automatycznie |
| `schema:accessibilitySummary` | zdanie po polsku | opis dostępności dla czytelnika | zawsze redaktor — brak = naruszenie `moderate` |
| `dcterms:conformsTo` | `EPUB Accessibility 1.1 - WCAG 2.1 Level AA` | deklaracja zgodności | ręcznie; brak nie jest naruszeniem |
| `a11y:certifiedBy`, `a11y:certifierCredential`, `a11y:certifierReport` | nazwa instytucji | formalna certyfikacja | ręcznie, tylko przy certyfikacji |

Zapis w EPUB 3 (przed `</metadata>`):

```xml
<meta property="schema:accessibilitySummary">Publikacja ma spis treści, nagłówki i opisy obrazów.</meta>
<meta property="dcterms:conformsTo">EPUB Accessibility 1.1 - WCAG 2.1 Level AA</meta>
```

Pandoc przyjmuje te wartości wyłącznie jako klucze YAML (`accessModes`, `accessModeSufficient`,
`accessibilityFeatures`, `accessibilityHazards`, `accessibilitySummary`); `--epub-metadata` z
elementami `<meta property="schema:…">` jest pomijane.

## Budowa `report.json`

| Klucz | Zawartość |
|---|---|
| `earl:result.earl:outcome` | `pass` albo `fail` — jedyny wiarygodny werdykt całej publikacji |
| `assertions[]` | jeden wpis na dokument (`earl:testSubject.url`, np. `EPUB/text/ch001.xhtml`) |
| `assertions[].assertions[]` | reguły: `earl:test.dct:title` (stały identyfikator reguły), `earl:test.earl:impact`, `earl:result.earl:outcome` |
| `a11y-metadata` | `missing`, `empty`, `present` — listy pól metadanych |
| `data.images[]` | `src`, `alt`, `describedby`, `figcaption` każdego obrazu |
| `outlines` | `toc`, `headings`, `html` — spis treści i konspekt nagłówków jako HTML |
| `earl:assertedBy.doap:release.doap:revision` | wersja Ace (1.4.6) |

Grupuj i filtruj po `dct:title`, nie po `dct:description` — opis bywa zmieniany między wersjami.

## Wagi naruszeń (`earl:impact`, skala axe-core)

| Waga | Przykład z prób | Decyzja |
|---|---|---|
| `critical` | `image-alt` — obraz bez atrybutu `alt` | naprawa przed publikacją |
| `serious` | `color-contrast` — tekst #bbbbbb na białym tle | naprawa przed publikacją |
| `moderate` | `metadata-accessibilitysummary`, `heading-order` (przeskok `#` → `####`) | naprawa przed wydaniem |
| `minor` | drobne uwagi ARIA | przy okazji albo świadoma decyzja opisana w `accessibilitySummary` |

## Czego Ace nie wykrywa

Pusty `alt=""` (traktowany jak obraz dekoracyjny), tabela danych bez `<th>`, fragment obcojęzyczny
bez `lang`, sens tekstu alternatywnego, kolejność czytania i jakość streszczenia dostępności.
Te punkty sprawdza człowiek albo agent na podstawie `data.images` i `outlines`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ace` · danaco-id-0372 · plik `references/metadata-and-report-format.md`
