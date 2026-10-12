---
skill: rdf2dot
danaco-id: danaco-id-0205
program: rdf2dot
plik: references/czytelnosc-i-fragmenty.md
temat: "Budowa pliku DOT z rdf2dot, pomiary czasu i rozmiaru obrazu dla większych grafów, wycinanie fragmentu wokół zasobu, skrypt do obrazu"
---

# Czytelność diagramów rdf2dot i wycinanie fragmentów

## Kiedy czytać ten plik

Czytaj go, gdy graf RDF ma więcej niż kilkadziesiąt zasobów, gdy obraz wychodzi nieczytelny, gdy trzeba
pokazać otoczenie jednego zasobu albo gdy powstaje powtarzalny potok od pliku RDF do SVG lub PNG.
Pomiary wykonano na serwerze (rdflib 7.6.0, Graphviz 14.1.2).

## Co zawiera plik DOT

Plik zaczyna się od `digraph {` i ustawia `node [ fontname="DejaVu Sans" ]`. Krawędź ma postać
`node0 -> node1 [ color=BLACK, label=< <font point-size='10' color='#336633'>rdf:type</font> > ]`, a węzły
są tabelami HTML (tytuł z `rdfs:label`, IRI, wiersze literałów). Nazwy `nodeN` są numerowane w kolejności
przetwarzania i nie są stałe między uruchomieniami na innych danych, więc nie opieraj na nich kodu.
Komunikaty o wczytaniu (`Loading … done. (22 triples …)`) trafiają na stderr; plik DOT zapisuj opcją `-o`.

## Pomiary

| Graf | Krawędzie | `rdf2dot` | `dot -Tsvg` | Obraz |
|---|---|---|---|---|
| mały graf z `assets/g.ttl` (22 trójki), układ w pionie (domyślny) | 13 | 0,01 s | 0,03 s | 1404 × 487 pt |
| ten sam graf, układ w poziomie (`-Grankdir=LR`) | 13 | 0,01 s | 0,03 s | 1357 × 464 pt |
| 300 zasobów w trzech relacjach, układ w pionie | 600 | 0,11 s | 1,1 s | 1741 × 25030 pt |
| ten sam graf, układ w poziomie | 600 | 0,11 s | 1,3 s | 55507 × 1212 pt |

Obrazy dużego grafu są technicznie poprawne, ale rozmiar rzędu 25 tys. punktów w jednej osi czyni je nieczytelnymi. Przy
kilkudziesięciu węzłach i większej liczbie krawędzi wycinaj fragment zamiast zmniejszać obraz.

## Fragment wokół zasobu

`scripts/fragment-grafu.py` zapisuje na stdout Turtle z otoczeniem zasobu do podanej głębokości
(domyślnie 2): trójki, w których zasób jest podmiotem lub obiektem, i kolejne trójki zasobów sąsiednich;
węzły puste są przechodzone razem z zasobem, który je wskazuje. Zasób spoza grafu kończy skrypt kodem 1.

```bash
PY=/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
$PY -I "$SKILL_DIR/scripts/fragment-grafu.py" "$SKILL_DIR/assets/g.ttl" http://przyklad.pl/anna 1 > f1.ttl
```

Dla zasobu `ex:anna` z `assets/g.ttl`: głębokość 1 daje 4 trójki (2 krawędzie na diagramie), głębokość 2
daje 13 trójek (7 krawędzi), głębokość 3 daje 19 z 22 trójek (12 krawędzi). Liczbę trójek skrypt wypisuje
na stderr w wierszu `# trójek: …`.

## Obraz jednym poleceniem

`bash "$SKILL_DIR/scripts/rdf-do-obrazu.sh" PLIK_RDF WYNIK.svg|WYNIK.png [FORMAT_RDF] [TB|LR]` zapisuje DOT
do pliku tymczasowego, renderuje `dot` z krojem `Noto Sans` dla węzłów i krawędzi, usuwa plik tymczasowy
i wypisuje liczbę krawędzi. Błąd wczytania (brak pliku, zły format) kończy skrypt kodem 1 z ostatnimi
wierszami komunikatu; inne rozszerzenie wyniku niż `.svg` i `.png` kończy go kodem 64.

## Wskazówki doboru

- Układ `LR` poszerza obraz, `TB` (domyślny) wydłuża go (graf 300 zasobów: 55507 × 1212 pt kontra
  1741 × 25030 pt); żaden z nich nie ratuje dużego grafu, więc dziel go na fragmenty.
- Do publikacji graf z setek zasobów zastąp diagramem pisanym ręcznie (`d2`) albo kilkoma fragmentami.
- Obraz zapisuj razem z poleceniem, które go wytworzyło (plik RDF, zasób, głębokość), aby dało się go odtworzyć.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdf2dot` · danaco-id-0205 · plik `references/czytelnosc-i-fragmenty.md`
