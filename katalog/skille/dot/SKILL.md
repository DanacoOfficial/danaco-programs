---
name: dot
description: "Układa grafy opisane w języku DOT warstwowo (Graphviz 14.1.2, silnik dot) i zapisuje SVG, PNG, PDF albo JSON ze współrzędnymi: graf zależności modułów i pakietów, drzewo, hierarchia, przepływ, diagram ER z rekordów, klastry jako granice modułów; renderuje też wynik madge i depcruise. Używaj zawsze, gdy trzeba zamienić plik .dot na obraz, narysować graf zależności albo hierarchię generowaną skryptem, ustalić pozycje węzłów po automatycznym układzie, także gdy użytkownik nie wymienia Graphviz. Na tym serwerze działa wyłącznie silnik dot — neato, fdp, sfdp, circo i twopi zgłaszają brak silnika; układ siłowy lub promienisty da drawio (--layout organic, radialTree). Ładny diagram architektury: d2; Mermaid: mmdc; UML: plantuml."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/usr/bin/dot, w PATH także przez /danaco-nexus/danaco-programs/bin/dot), bez okna i sieci, tylko silnik układu dot; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0546
  program: dot
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "14.1.2"
---

# dot — układ warstwowy grafów z opisu DOT

`dot` z pakietu Graphviz czyta opis grafu (węzły, krawędzie, atrybuty), przydziela węzły do warstw tak,
by krawędzie szły w jednym kierunku, minimalizuje skrzyżowania i renderuje wynik. To najszybsze
narzędzie na serwerze dla dużych grafów hierarchicznych i naturalny odbiorca formatu DOT, który
eksportują `madge`, `depcruise`, kompilatory i własne skrypty.

## Kiedy dot, a kiedy sąsiad

| Zadanie | Narzędzie | Dlaczego |
|---|---|---|
| graf zależności modułów i pakietów, drzewo, hierarchia, setki węzłów | **dot** | szybki układ warstwowy, 1000 węzłów w 0,3 s |
| plik `.dot` z innego narzędzia do obrazu | **dot** | natywny format |
| pozycje węzłów po układzie dla własnego renderera | **dot** (`-Tjson`) | współrzędne w JSON |
| diagram architektury z kontenerami i ładnym wyglądem domyślnym | `d2` | lepsza typografia, motywy |
| sieć bez hierarchii (układ siłowy), mapa promienista | `drawio` (`--layout organic`, `radialTree`) | silniki neato i twopi nie działają na tym serwerze |
| sekwencja, Gantt, C4, UML | `plantuml`, `mmdc` | dedykowana składnia |
| pikselowe, ręczne rozmieszczenie | `drawio`, `inkscape` | `dot` zawsze liczy układ sam |

## Ograniczenie tego serwera: tylko silnik dot

Zainstalowane są wtyczki `core`, `dot_layout`, `gd` i `pango`; brakuje pakietu
`libgvplugin-neato-layout8`. Polecenia `neato`, `fdp`, `sfdp`, `circo`, `twopi`, `osage`, `patchwork`
istnieją, ale kończą się kodem 1 i komunikatem `There is no layout engine support for "neato". Use one
of: dot`; tak samo `dot -Kneato`. Pakiet systemowy może zatwierdzić wyłącznie właściciel serwera
(`danaco-zatwierdz-pakiet`), po instalacji trzeba odświeżyć konfigurację wtyczek (`dot -c`). Do tego
czasu projektuj graf pod hierarchię albo wybierz inne narzędzie od razu.

## Wywołanie i opcje

`dot -T<format> [-G|-N|-E atrybut=wartość] plik.dot -o wynik` — pomoc: `dot -?`.

| Opcja | Działanie |
|---|---|
| `-Tsvg`, `-Tpng`, `-Tpdf`, `-Tjson` | format; `-Tsvg:cairo` rysuje tekst krzywymi |
| `-o plik`, `-O` | plik wyjściowy; `-O` nazywa wynik od wejścia (`g.dot.svg`) |
| `-Gatrybut=w`, `-Natrybut=w`, `-Eatrybut=w` | atrybut grafu, wszystkich węzłów, wszystkich krawędzi bez edycji pliku |
| `-Grankdir=LR`, `-Gdpi=150`, `-Gsize="8,11!"` | kierunek, rozdzielczość rastra, wymuszony rozmiar w calach |
| `-v`, `-V` | tryb szczegółowy (lista wtyczek), wersja |
| `-q` | wycisza ostrzeżenia |

Bez `-o` wynik idzie na stdout — przy PNG i PDF zawsze podawaj plik.

## Przepisy

### 1. Graf do SVG i PNG z jawnym krojem

Bez `fontname` SVG dostaje `Times,serif` — także etykiety krawędzi, więc krój ustaw i dla `node`,
i dla `edge`. `Noto Sans` to krój, który na serwerze zwraca `fc-match sans`.

```bash przepis
cat > g.dot <<'KONIEC'
digraph G { rankdir=LR; node [shape=box, fontname="Noto Sans"]; edge [fontname="Noto Sans"];
  A -> B -> C; A -> C [label="skrót"]; }
KONIEC
dot -Tsvg g.dot -o g.svg
dot -Tpng -Gdpi=150 g.dot -o g.png
echo "Times w SVG: $(grep -c 'Times' g.svg || true)"
file g.png
# oczekiwane: Times w SVG: 0
# oczekiwane: PNG image data
```

### 2. Klastry i wymuszona warstwa, sprawdzone współrzędnymi

`subgraph cluster_*` rysuje ramkę modułu. `{ rank=same; ... }` wymusza wspólną warstwę — ale nie
łącz go z węzłami z różnych klastrów: `dot` usuwa wtedy węzły z klastra (`already in a rankset,
deleted from cluster`). `-Tjson` pokazuje pozycje po układzie, więc układ sprawdzisz automatycznie.

```bash przepis
printf 'digraph { subgraph cluster_a { label="Moduł A"; a1 -> a2; }\n subgraph cluster_b { label="Moduł B"; b1 -> b2; }\n a2 -> b1; }\n' > c.dot
dot -Tsvg c.dot -o c.svg && grep -c 'class="cluster"' c.svg
printf 'digraph { A -> B -> C; { rank=same; B; C; } }\n' > r.dot
dot -Tjson r.dot | python3 -c "import json,sys; y={o['name']:o['pos'].split(',')[1] for o in json.load(sys.stdin)['objects'] if 'pos' in o}; print('B i C w jednej warstwie' if y['B']==y['C'] else 'różne warstwy')"
# oczekiwane: 2
# oczekiwane: B i C w jednej warstwie
```

### 3. Kontrola składni w skrypcie generującym DOT

Błędny DOT daje kod 1 i numer wiersza; `-o /dev/null` sprawdza bez zapisu.

```bash przepis
if echo 'digraph { A -> }' | dot -Tsvg -o /dev/null 2> blad.txt; then echo "nieoczekiwany sukces"; exit 1; fi
cat blad.txt
# oczekiwane: syntax error in line 1
```

### 4. Silniki inne niż dot nie działają

Przepis potwierdza stan serwera; gdy kiedyś przestanie przechodzić, silniki zostały doinstalowane
i trzeba zaktualizować ten skill.

```bash przepis
printf 'graph { a -- b -- c -- a }\n' > siec.dot
if neato -Tsvg siec.dot -o siec.svg 2> blad.txt; then echo "neato działa"; else cat blad.txt; fi
# oczekiwane: Use one of: dot
```

### 5. Diagram ER z rekordów do PDF

`|` dzieli pola rekordu, `{}` układa je pionowo. Strona PDF ma rozmiar grafu, nie A4.

```bash przepis
cat > er.dot <<'KONIEC'
digraph { node [shape=record, fontname="Noto Sans"];
  klient [label="{Klient|id: int|nazwa: text}"];
  zamowienie [label="{Zamówienie|id: int|klient_id: int}"];
  zamowienie -> klient [label="należy do"]; }
KONIEC
dot -Tpdf er.dot -o er.pdf
pdfinfo er.pdf | grep -E 'Pages|Page size'
# oczekiwane: Pages:           1
```

### 6. Etykiety przy krawędziach prostokątnych

`splines=ortho` nie obsługuje `label` (ostrzeżenie, etykieta w przypadkowym miejscu, kod 0);
`xlabel` działa poprawnie.

```bash przepis
printf 'digraph { splines=ortho; a -> b [label="tak"]; }\n' | dot -Tsvg -o /dev/null 2> ostrzezenie.txt
printf 'digraph { splines=ortho; a -> b [xlabel="tak"]; }\n' | dot -Tsvg -o /dev/null 2> czysto.txt
echo "label: $(grep -c Orthogonal ostrzezenie.txt), xlabel: $(grep -c Orthogonal czysto.txt || true)"
# oczekiwane: label: 1, xlabel: 0
```

### 7. Czytelność dużego grafu: sprawdź, zanim skalujesz

Drzewo 200 węzłów ma naturalną szerokość ponad 8000 pt; wciśnięte w A4 daje pismo poniżej 2 pt.
Licz skalę z nagłówka SVG i dziel graf, zamiast go zmniejszać.

```bash przepis
python3 -c "print('digraph { node [fontname=\"Noto Sans\"];'); [print(f'n{i} -> n{2*i+1}; n{i} -> n{2*i+2};') for i in range(100)]; print('}')" > duzy.dot
szer=$(dot -Tsvg duzy.dot | grep -o '<svg width="[0-9]*pt"' | grep -o '[0-9]*')
awk -v s="$szer" 'BEGIN { k = 576 / s; printf "skala na A4: %.3f, pismo 14 pt -> %.1f pt\n", k, 14 * k }'
# oczekiwane: skala na A4:
```

## Pułapki

- Nazwa podgrafu bez przedrostka `cluster` nie rysuje ramki; `rank=same` na węzłach z różnych klastrów
  wyrzuca je z klastrów (ostrzeżenie, kod 0).
- Etykiety rekordów: `|`, `{`, `}`, `<`, `>` w treści poprzedź `\`.
- `-Gsize` bez `!` jest tylko górnym limitem; z `!` wymusza skalowanie — sprawdź czytelność
  (przepis 7, `references/atrybuty-i-czytelnosc.md`).
- SVG z Graphviz bywa rozgadany — przed publikacją przepuść przez `svgo`.
- Graf sieciowy wciśnięty w hierarchię wygląda jak drzewo z odsyłaczami; to sygnał, że potrzebny jest
  układ siłowy (`drawio --layout organic`), którego `dot` nie da.

## Pliki paczki

- `references/atrybuty-i-czytelnosc.md` — język DOT, słownik atrybutów węzłów, krawędzi i grafu,
  wzorzec diagramu architektury, kryteria czytelności z pomiarami, formaty wyjścia; czytaj przy pisaniu
  źródła od zera, przy dużych grafach i przy wyborze formatu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dot` · danaco-id-0546 · plik `SKILL.md`
