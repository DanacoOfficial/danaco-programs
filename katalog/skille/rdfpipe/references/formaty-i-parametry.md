---
skill: rdfpipe
danaco-id: danaco-id-0207
program: rdfpipe
plik: references/formaty-i-parametry.md
temat: "Formaty RDF w rdfpipe: nazwy i rozszerzenia, parametry parsera i serializera, prefiksy, stdin, sprawdzanie poprawności"
---

# Formaty i parametry `rdfpipe`

## Kiedy czytać ten plik

Czytaj go, gdy dobierasz format wejścia lub wyjścia, gdy `rdfpipe` zgłasza `Could not guess RDF format` albo
`ParserError`, gdy dane przychodzą z potoku (stdin), gdy wynik ma mieć czytelne prefiksy albo gdy plik ma
być tylko sprawdzony pod kątem poprawności.

## Trójki i zapisy

RDF zapisuje wiedzę jako trójki podmiot, orzeczenie, obiekt (na przykład `ex:anna ex:pracujeW ex:danaco`).
Ten sam graf ma wiele zapisów (serializacji). `rdfpipe` wczytuje graf z jednego zapisu i wypisuje go w innym
na standardowe wyjście.

## Formaty

| Nazwa w `-i` i `-o` | Rozszerzenie | Uwagi |
|---|---|---|
| `turtle`, `ttl` | `.ttl` | czytelny, z prefiksami |
| `longturtle` | | jeden predykat w wierszu; dobry do przeglądu zmian w git |
| `nt`, `ntriples`, `nt11` | `.nt` | jedna trójka w wierszu; do `sort`, `diff`, `grep` i łączenia `cat` |
| `xml`, `pretty-xml` | `.rdf`, `.owl` | RDF/XML; `pretty-xml` zagnieżdża opisy |
| `json-ld` | `.jsonld` | dane strukturalne stron; kontekst przez `context=` w API |
| `n3` | `.n3` | nadzbiór Turtle |
| `trig`, `nquads`, `trix` | `.trig`, `.nq`, `.trix` | grafy nazwane (zbiory danych) |
| `hext` | `.hext` | JSON w wierszach (strumieniowy) |

## Wejście

- Bez `-i` `rdfpipe` zgaduje format po rozszerzeniu pliku.
- Dla standardowego wejścia (`-`) zakłada Turtle. JSON-LD lub RDF/XML z potoku wymaga jawnego `-i json-ld`
  albo `-i xml`, inaczej `ParserError`.
- Adres URL też jest dozwolony, ale w piaskownicy sieć idzie przez pośrednika; pobierz plik i pracuj lokalnie.
- Nietypowe rozszerzenie: podaj `-i FORMAT`, żeby uniknąć błędu `Could not guess RDF format`.

## Parametry parsera i serializera

Format można rozszerzyć parametrami: `FORMAT:(+)KW1,-KW2,KW3=WARTOŚĆ`. Szczegółowe nazwy zależą od formatu;
sprawdź je w pomocy `rdfpipe --help`.

## Prefiksy w wyniku

Opcja `--ns=ex=http://przyklad.pl/` ustawia prefiks `ex` w wyniku (Turtle, RDF/XML). Powtórz opcję dla kilku
prefiksów. Bez niej niezadeklarowane przestrzenie dostają nazwy `ns1`, `ns2`, co jest poprawne, ale
nieczytelne.

## Sprawdzanie poprawności

`rdfpipe --no-out plik.ttl` parsuje plik i nic nie wypisuje. Poprawny plik kończy się kodem 0, błąd składni
daje komunikat błędu i niezerowy kod. To najtańsza kontrola składni pliku RDF.

## Komunikaty

- Komunikaty „Loading ... as turtle” idą na stderr. W potoku używaj `2>/dev/null`; nie kieruj stderr do pliku
  wynikowego.
- Przy `-o nt` pojawia się ostrzeżenie `UserWarning` o kodowaniu UTF-8 na stderr; jest nieszkodliwe.
- Kolejność trójek na wyjściu nie jest stała. Do porównań użyj skryptu `scripts/ten-sam-graf.py` paczki albo posortowanego
  N-Triples (`LC_ALL=C sort`).

## Dobór formatu do zadania

| Zadanie | Format |
|---|---|
| przegląd przez człowieka | `turtle` lub `longturtle` |
| `grep`, `sort`, `diff`, `cat` | `nt` |
| dane strukturalne strony | `json-ld` |
| wymiana ze starszym systemem | `xml` |
| kilka grafów w jednym pliku | `trig` lub `nquads` |
| strumieniowanie wierszami | `hext` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfpipe` · danaco-id-0207 · plik `references/formaty-i-parametry.md`
