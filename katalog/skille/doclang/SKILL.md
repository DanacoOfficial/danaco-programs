---
name: doclang
description: "doclang 0.7.3 to narzędzie formatu DocLang (XML ze znacznikami struktury dokumentu z ekosystemu Docling): validate sprawdza plik wobec dołączonego schematu XSD i reguł Schematron (współrzędne location, nagłówki list, wątki, pola formularzy), raport tekstowy albo JSON, kod 1 przy błędach; pack pakuje znaczniki ze stronami PNG i zasobami do archiwum .dclx (OPC). Używaj, gdy pada: sprawdź plik DocLang, walidacja wyniku docling --to doclang, spakuj DocLang do .dclx, czy archiwum .dclx jest poprawne. Samą konwersję dokumentu do DocLang robi docling albo docling-serialize, walidację zwykłego XML wobec XSD xmllint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0391
  program: doclang
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.7.3"
---

# doclang

DocLang zapisuje strukturę dokumentu (nagłówki z poziomem, akapity, listy, tabele, pola formularzy)
razem z położeniem każdego elementu na stronie (`<location value="…"/>`, siatka 0–511). Walidacja ma
dwa etapy: XSD sprawdza budowę elementów i typy atrybutów, Schematron — reguły, których XSD nie
wyrazi (zakres i kolejność współrzędnych, układ list, odwołania wątków).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `doclang` w środowisku `dokumenty/python-dokumenty/srodowisko` |
| wersja | 0.7.3 (`doclang --version`) |
| Schematron | backend `saxonche` 13.0.0 doinstalowany 10.10.2026 — pełna walidacja działa |
| przestrzeń nazw | `https://www.doclang.ai/ns/v0`; wynik `docling-serialize` jej nie ma — wtedy `-n` |

Kiedy co innego: konwersja dokumentu do DocLang — `docling convert --to doclang` albo
`docling-serialize plik.json --to dclx`; walidacja zwykłego XML wobec XSD — `xmllint --schema`;
przekształcenia XML — `saxon`, `xmlstarlet`.

## Polecenia i opcje

| Polecenie | Opcje |
|---|---|
| `doclang validate PLIK` | `--xsd-only`, `--schematron-only`, `-n` (dopisuje brakującą przestrzeń nazw), `-q` (tylko kod), `-v`, `-f text\|json` |
| `doclang pack ZNACZNIKI` | `-o plik.dclx`, `--pages KATALOG` (1.png, 2.png…), `--page PLIK` (powtarzalne), `--asset ŚCIEŻKA=PLIK`, `--assets KATALOG`, `--validate`, `-q` |

Archiwum `.dclx` zawiera `document.xml`, `pages/N.png`, `assets/…`, `[Content_Types].xml` i `_rels/.rels`.

## Przepisy

### Pełna walidacja poprawnego dokumentu

```bash przepis
doclang validate "$SKILL_DIR/assets/oferta.xml"
doclang validate "$SKILL_DIR/assets/oferta.xml" -q && echo "kod=0"
# oczekiwane: XSD validation passed
# oczekiwane: Schematron validation passed
# oczekiwane: VALIDATION SUCCESSFUL
# oczekiwane: kod=0
```

### Błędy XSD w raporcie JSON

```bash przepis
printf '<doclang xmlns="https://www.doclang.ai/ns/v0" version="0.7"><heading level="x">A</heading><nieznany/></doclang>\n' > zly.xml
doclang validate zly.xml -f json > raport.json || echo "kod=$?"
python3 -c "import json; r=json.load(open('raport.json')); print('xsd', r['xsd']['valid'], len(r['xsd']['errors']))"
grep -o "not a valid value of the atomic type 'xs:positiveInteger'" raport.json
# oczekiwane: kod=1
# oczekiwane: xsd False 2
# oczekiwane: not a valid value of the atomic type 'xs:positiveInteger'
```

### Reguły Schematron: współrzędne poza siatką

```bash przepis
printf '<doclang xmlns="https://www.doclang.ai/ns/v0" version="0.7">\n<text><location value="300"/><location value="10"/><location value="100"/><location value="900"/>Akapit</text>\n</doclang>\n' > loc.xml
doclang validate loc.xml --xsd-only -q && echo "samo XSD: kod=0"
doclang validate loc.xml 2>&1 | grep -E 'Found value=900|VALIDATION' || true
# oczekiwane: samo XSD: kod=0
# oczekiwane: Found value=900, axis_limit=512
# oczekiwane: VALIDATION FAILED
```

XSD przepuszcza współrzędną 900 i odwróconą ramkę (x0 > x1); dopiero Schematron je odrzuca.
Dlatego `--xsd-only` używaj tylko świadomie.

### Wynik docling bez przestrzeni nazw i pakowanie

```bash przepis
sed 's# xmlns="https://www.doclang.ai/ns/v0"##' "$SKILL_DIR/assets/oferta.xml" > bez-ns.xml
doclang validate bez-ns.xml -q || echo "bez -n kod=$?"
doclang validate bez-ns.xml -n -q && echo "z -n kod=0"
printf 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==' | base64 -d > strona.png
doclang pack "$SKILL_DIR/assets/oferta.xml" -o oferta.dclx --page strona.png --validate -q
python3 -c "import zipfile; print(sorted(zipfile.ZipFile('oferta.dclx').namelist()))"
# oczekiwane: bez -n kod=1
# oczekiwane: z -n kod=0
# oczekiwane: ['[Content_Types].xml', '_rels/.rels', 'document.xml', 'pages/1.png']
```

`pack --validate` nie ma opcji `-n`: znaczniki z `docling-serialize` przed pakowaniem uzupełnij o
`xmlns="https://www.doclang.ai/ns/v0"` w elemencie `<doclang>` albo pakuj bez `--validate`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No matching global declaration available for the validation root` | brak przestrzeni nazw | `-n` albo `xmlns` w `<doclang>` |
| `Schematron validation requires a backend` | środowisko bez `saxonche` (stan sprzed 10.10.2026, inny serwer) | `--xsd-only` jako obejście; właściwie doinstalować `saxonche` |
| w JSON z `--xsd-only` widać `"schematron": {"valid": true}` | etap pominięty, a pole ma wartość domyślną | ufaj tylko części `xsd` |
| `pack --validate` odrzuca poprawny wynik docling | brak przestrzeni nazw | `xmlns` przed pakowaniem |
| błędy z numerem wiersza 0 | walidator w trybie z dopisaną przestrzenią nazw nie podaje wierszy | szukaj po ścieżce XPath w komunikacie Schematron albo po nazwie elementu |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/oferta.xml` | do prób walidacji i pakowania oraz jako wzór poprawnych znaczników DocLang z przestrzenią nazw |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `doclang` · danaco-id-0391 · plik `SKILL.md`
