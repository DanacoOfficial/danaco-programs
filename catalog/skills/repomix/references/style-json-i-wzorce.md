---
skill: repomix
danaco-id: danaco-id-0847
program: repomix
plik: references/style-json-i-wzorce.md
temat: "Styl json do skryptów, kontrola --token-budget, podział dużego repozytorium, redukcja treści, tryb MCP"
---

# repomix — styl JSON, budżet tokenów, duże repozytoria

Kiedy czytać ten plik: gdy wynik pakowania ma być dalej przetwarzany programowo (wyciąganie
pojedynczych plików), gdy trzeba twardo pilnować okna kontekstu modelu, gdy repozytorium jest za
duże na jeden plik wynikowy albo gdy rozważasz usuwanie komentarzy i pustych wierszy.

## Styl `json` — jedyny format do parsowania

Styl `xml` nie jest poprawnym XML (zdanie wprowadzające przed pierwszym znacznikiem, treść plików
bez ucieczek), a `markdown` i `plain` służą do czytania. `--style json` daje poprawny JSON
z trzema kluczami (repomix 1.18.1):

- `fileSummary` — obiekt z polami `generationHeader`, `purpose`, `fileFormat`, `usageGuidelines`,
  `notes` (ten sam tekst instrukcji dla modelu co w nagłówku innych stylów);
- `directoryStructure` — drzewo katalogów jako jeden napis;
- `files` — **słownik** `{"ścieżka": "treść"}`, nie tablica obiektów `{path, content}`.

```bash
repomix --quiet --style json -o "$TMPDIR/wynik.json" projekt
python3 -c 'import json,sys; print("\n".join(json.load(open(sys.argv[1]))["files"]))' "$TMPDIR/wynik.json"
jq -r '.files["src/main.py"]' "$TMPDIR/wynik.json"
```

Zapytanie `jq '.files[].path'` zwraca błąd — `.files` jest kluczowany ścieżką.

Jeśli potrzebny jest XML przechodzący przez parser, `--parsable-style` dodaje ucieczki znaków
specjalnych w treści.

## `--token-budget` — twarda kontrola

```bash
repomix --quiet --token-budget 50000 -o "$TMPDIR/wynik.xml" projekt || echo "za duże: kod $?"
```

Po przekroczeniu limitu repomix kończy się kodem 1, ale **plik wynikowy i tak powstaje** (sprawdzone
na 1.18.1) — w skrypcie nie traktuj obecności pliku jako sukcesu, sprawdzaj kod wyjścia. Liczba
tokenów zależy od tokenizera: `--token-count-encoding o200k_base` (domyślny) albo `cl100k_base`;
dla modeli Claude oba są tylko przybliżeniem. Diagnoza, co zajmuje miejsce: `--top-files-len 20`
i `--token-count-tree 1000` (drzewo z liczbą tokenów, próg pokazywania).

## Duże repozytorium

Szybka orientacja bez treści: `repomix --no-files --stdout projekt` — nagłówek i struktura katalogów,
bez żadnego `<file>`. Rozmiar i języki szybciej poda `scc`.

Podział logiczny po modułach:

```bash
for modul in backend frontend wspolne; do
  repomix --quiet --include "${modul}/**" -o "$TMPDIR/wynik-${modul}.xml" .
  echo "${modul}: $(wc -c < "$TMPDIR/wynik-${modul}.xml") znaków"
done
```

Podział mechaniczny jednego przebiegu: `--split-output 150kb -o "$TMPDIR/w.xml"` tworzy `w.1.xml`,
`w.2.xml`… (sprawdzone: 6 plików po 4 KB przy progu 10 kb dało 3 części).

## Redukcja treści

- `--compress` — Tree-sitter wyciąga strukturę (klasy, sygnatury); na małych projektach wynik bywa
  większy niż bez kompresji, mierz na prawdziwym repozytorium.
- `--remove-empty-lines` — bezpieczne, puste wiersze nie niosą treści.
- `--remove-comments` — ryzykowne w zadaniach „zrozum i wyjaśnij”: komentarze niosą kontekst
  biznesowy i ostrzeżenia; dla zadań mechanicznych strata nieistotna.
- `--no-file-summary`, `--no-directory-structure` — usuwają stały nagłówek i drzewo.

## Kontekst z historii git

`--include-diffs` dodaje sekcję z bieżącymi zmianami (drzewo robocze i indeks), `--include-logs`
z `--include-logs-count N` — ostatnie commity. Przydatne, gdy model ma ocenić zmianę w kontekście
całego projektu.

## Tryb `--mcp`

`repomix --mcp` uruchamia długo działający serwer Model Context Protocol (z `--sandbox KATALOG`
ograniczającym dostęp do plików). Na tym serwerze katalog programów ma własny serwer MCP
`danaco-programy`, a jednorazowe pakowanie z wiersza poleceń wystarcza — trybu serwera nie
uruchamiaj na stałe.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `repomix` · danaco-id-0847 · plik `references/style-json-i-wzorce.md`
