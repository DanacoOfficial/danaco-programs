---
name: dot
description: "Renderuje diagramy Graphviz (grafy skierowane/hierarchiczne) z opisu tekstowego DOT do SVG, PNG, PDF, JSON i innych — schematy architektury, drzewa zależności, przepływy procesów, diagramy ER. Sięgaj po ten skill przy „narysuj diagram architektury\", „graf zależności modułów\", „schemat przepływu jako obraz\", „diagram z tekstu\", „wygeneruj graf z pliku .dot\", a także gdy inne narzędzia (madge, depcruise) eksportują wynik w DOT i trzeba go zamienić na obraz. WAŻNE ograniczenie tego serwera: działa WYŁĄCZNIE silnik układu `dot` (hierarchiczny); `neato`/`fdp`/`sfdp`/`circo`/`twopi`/`osage`/`patchwork` NIE działają (brak wtyczki układu w tej instalacji). Do układów sił/kołowych użyj `d2`/`mmdc`/`plantuml`."
license: Graphviz — Common Public License / EPL, zgodna z użyciem komercyjnym.
---

# dot (Graphviz) — diagramy z opisu tekstowego

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

`dot` (Graphviz 14.1.2) czyta opis grafu w języku DOT (węzły, krawędzie, atrybuty stylu) i układa go
hierarchicznie (algorytm warstwowy Sugiyamy: warstwy rang, minimalizacja skrzyżowań), renderując do
SVG/PNG/PDF/JSON i kilkunastu innych formatów. To narzędzie „kodu jako diagramu": opis żyje w
repozytorium jako tekst, diff jest czytelny, obraz generuje się na żądanie zamiast być ręcznie rysowany.

**Mocne strony:**
- Diagramy hierarchiczne (drzewa, przepływy, architektury warstwowe) — to, w czym `dot` jest najlepszy
  ze wszystkich narzędzi na serwerze.
- Źródło to zwykły tekst — łatwe do wygenerowania programistycznie (struktura danych → `.dot` → render),
  do wersjonowania w git, do przeglądu (code review diagramu jako tekstu).
- Formaty: SVG (skalowalny, web), PNG (dokumenty), PDF (druk), JSON (współrzędne węzłów po layoutcie
  do dalszego przetwarzania).
- Naturalny odbiorca wyjścia `madge`/`dependency-cruiser` (`depcruise`), które eksportują graf
  zależności w DOT — `dot` zamienia ich tekst w obraz.
- Klastry/podgrafy (`subgraph cluster_X`) i kształty rekordowe (`shape=record`) do diagramów ER
  i struktur danych — oba zweryfikowane działające.

**Kiedy NIE używać i czym zastąpić na tym serwerze:**
- **Układ sił fizycznych (sieci bez hierarchii), układ kołowy/promienisty** — na tym serwerze silniki
  `neato`/`fdp`/`sfdp`/`circo`/`twopi`/`osage`/`patchwork` NIE DZIAŁAJĄ (sekcja 5b). Użyj `d2` (własny
  automatyczny layout, także sieciowy), `mmdc` (Mermaid) albo zaprojektuj graf pod hierarchię `dot`
  (`rank=same`/`rankdir`).
- **Diagramy sekwencji, Gantta, mapy myśli** — `plantuml`/`d2`/`mmdc` mają dedykowaną składnię; DOT
  da się wygiąć, ale bezcelowo.
- **Bardzo duże grafy (tysiące węzłów)** — czytelność hierarchicznego layoutu spada, czas rośnie;
  agreguj (klastry, podsumowanie gałęzi) przed renderowaniem.
- **Ręczne, pikselowe pozycjonowanie** — DOT liczy layout automatycznie; do pełnej kontroli `drawio`/
  SVG wprost.

## 2. Ścieżki na serwerze

| Element | Ścieżka |
|---|---|
| `dot` (+ inne polecenia Graphviz) | `/usr/bin/dot` (pakiet systemowy, w PATH; bez nakładki) |
| Wersja | Graphviz 14.1.2 (`dot -V`) |
| Aktywna wtyczka układu | tylko `libgvplugin_dot_layout.so.8` (`dot -v` — sekcja 5b) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/grafika.json`, dział `grafika` |

Uwaga: rejestr wymienia `dot, neato, fdp, sfdp, circo, twopi` — ale EMPIRYCZNIE działa tylko `dot`
(sekcja 5b). Praca bez okna, CPU, bez sieci i modeli.

## 3. Pliki tymczasowe i cache

- `dot` jest bezstanowy — czyta `.dot`, pisze obraz. Pliki źródłowe `.dot` i wyniki trzymaj w
  **`$TMPDIR`** = `/danaco-nexus/danaco-cache/konta/admin/tmp` (próby) albo w katalogu projektu (źródło `.dot` w
  repozytorium, obraz generowany na żądanie). NIGDY w `~` (0750) ani `/danaco-nexus/danaco-programs`.
- **Wzorzec „kod jako diagram":** trzymaj `.dot` w repo, obraz (`.svg`/`.png`) generuj w buildzie/na
  żądanie, nie commituj wygenerowanego obrazu (jak artefaktu). Diff `.dot` jest czytelny, obrazu nie.
- Duże grafy renderowane do PNG w wysokim DPI potrafią zająć sporo — kieruj do `$TMPDIR`, sprzątaj.

## 4. Przegląd opcji

**Format wyjścia `-T`:** `svg`, `svg_inline`, `svgz` (skompresowany SVG), `png`, `pdf`, `json`/`json0`/
`dot_json` (struktura + współrzędne), `xdot` (DOT z danymi rysowania), `dot` (znormalizowany DOT).
**Wyjście:** `-o PLIK` (bez tego pisze na stdout).
**Atrybuty z wiersza poleceń:** `-G<atrybut>=<wartość>` (graf, np. `-Grankdir=LR`, `-Gdpi=150`,
`-Gbgcolor=white`), `-N<atrybut>=<wartość>` (wszystkie węzły, np. `-Nshape=box`), `-E<atrybut>=...`
(wszystkie krawędzie). **Układ:** `-K<silnik>` — na tym serwerze tylko `dot` (domyślny). **Diagnostyka:**
`-v` (m.in. lista aktywnych wtyczek), `-V` (wersja).

Kluczowe atrybuty w samym DOT: `rankdir` (TB domyślnie / LR / RL / BT — kierunek warstw),
`rank=same` (wymuś tę samą warstwę), `shape` (box, ellipse, record, plaintext, cylinder...),
`label`, `color`/`fillcolor`/`style=filled`, `fontname`/`fontsize`, `cluster_` podgrafy.

## 5. Przepisy krok po kroku (przetestowane)

Przed pracą: `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`. Próby: `$TMPDIR/dot/`.

### Przepis 1 — podstawowy graf skierowany → SVG — ZWERYFIKOWANE
```bash
cat > g.dot <<'DOT'
digraph G { rankdir=LR; node [shape=box, fontname="sans"];
  A -> B -> C; A -> C [label="skrót"]; B -> D; }
DOT
dot -Tsvg g.dot -o g.svg
```
Zweryfikowano: powstał poprawny SVG (nagłówek `<?xml ... <!DOCTYPE svg`). SVG jest skalowalny i
najlepszy do weba/osadzenia w dokumentacji. `rankdir=LR` układa warstwy od lewej do prawej (domyślnie
TB, z góry na dół) — częsty wybór dla grafów zależności, które są szersze niż wyższe.

### Przepis 2 — PNG w zadanym DPI (do dokumentu) — ZWERYFIKOWANE
```bash
dot -Tpng -Gdpi=150 g.dot -o g.png
```
Zweryfikowano: `-Gdpi=96` dał PNG 325×131; wyższe DPI = większy, ostrzejszy obraz do druku/dokumentu.
Rozmiar w pikselach zależy od rozmiaru grafu i DPI. Do weba wybieraj SVG (skalowalny), do wklejenia w
dokument/prezentację — PNG w 150 DPI.

### Przepis 3 — atrybuty z wiersza poleceń (bez edycji `.dot`) — ZWERYFIKOWANE (wzorzec z rejestru)
```bash
dot -Tsvg -Grankdir=LR -Nshape=box zaleznosci.dot -o zaleznosci.svg
```
`-G`/`-N`/`-E` nakładają atrybuty grafu/węzłów/krawędzi bez modyfikacji pliku `.dot` — wygodne, gdy
ten sam graf chcesz wyrenderować w kilku wariantach (poziomo/pionowo, różne kształty) albo gdy `.dot`
pochodzi z narzędzia (madge) i nie chcesz go edytować. To wzorzec wywołania z rejestru.

### Przepis 4 — JSON ze współrzędnymi po layoutcie — ZWERYFIKOWANE
```bash
dot -Tjson g.dot -o g.json
```
Zweryfikowano: JSON zawiera `name`, `directed`, `_draw_` z operacjami rysowania i współrzędnymi. Do
programistycznego odczytu POZYCJI węzłów po automatycznym layoutcie — np. gdy chcesz narysować graf
własnym rendererem, a Graphviz ma tylko policzyć rozmieszczenie. `dot_json`/`xdot` to warianty z
różnym poziomem szczegółu danych rysowania.

### Przepis 5 — klastry (podgrafy) — ZWERYFIKOWANE
```bash
cat > c.dot <<'DOT'
digraph { compound=true;
  subgraph cluster_0 { label="Moduł A"; a1 -> a2; }
  subgraph cluster_1 { label="Moduł B"; b1 -> b2; }
  a2 -> b1;
}
DOT
dot -Tsvg c.dot -o c.svg
```
Zweryfikowano (adv.svg 2558B). `subgraph cluster_NAZWA` rysuje ramkę wokół grupy węzłów z etykietą —
idealne do pokazania granic modułów/warstw architektury. `compound=true` pozwala rysować krawędzie do/
od granicy klastra (`lhead`/`ltail`). Nazwa podgrafu MUSI zaczynać się od `cluster`, inaczej ramka się
nie narysuje.

### Przepis 6 — kształt rekordowy do diagramów ER/struktur — ZWERYFIKOWANE
```bash
cat > er.dot <<'DOT'
digraph { node [shape=record];
  klient [label="{Klient|id: int|nazwa: text}"];
  zamowienie [label="{Zamówienie|id: int|klient_id: int}"];
  zamowienie -> klient [label="należy do"];
}
DOT
dot -Tsvg er.dot -o er.svg
```
Zweryfikowano `shape=record`. Rekordy (`{pole|pole|pole}`, `{}` obraca orientację) rysują tabelki —
do diagramów ER, struktur danych, klas. To sposób na czytelny diagram bazy/modelu bez osobnego
narzędzia UML. Dwukropki i `|` w etykietach rekordów mają znaczenie składniowe — escape'uj je `\`.

### Przepis 7 — PDF do druku/dokumentacji — ZWERYFIKOWANE 01.10.2026
```bash
dot -Tpdf g.dot -o g.pdf
```
Graf z przepisu 1 → strona 316×170 pt (rozmiar strony = rozmiar grafu, nie A4). PDF jest wektorowy (jak SVG) i nadaje się do osadzenia w dokumentacji składanej `tectonic`/`typst` albo
do druku. Sprawdź wynik `pdfinfo` (rozmiar strony) — duży graf może wyjść na nietypowo dużej stronie;
kontroluj `-Gsize="8,11"` (cale) i `-Gratio=compress`, by zmieścić na stronie.

### Przepis 8 — z wyjścia `madge`/`depcruise` — WZORZEC
```bash
madge --dot src/ > zaleznosci.dot            # madge eksportuje DOT
dot -Tsvg -Grankdir=LR zaleznosci.dot -o zaleznosci.svg
```
`madge` (zależności JS/TS) i `dependency-cruiser` eksportują graf w DOT; `dot` jest ostatnim ogniwem
zamieniającym go w obraz. Dla dużych projektów dodaj `-Grankdir=LR` (szerzej niż wyżej) i rozważ
filtrowanie zależności w samym `madge` przed renderem (czytelność).

### Przepis 9 — stylizacja (kolory, wypełnienie, czcionki) — ZWERYFIKOWANE 01.10.2026 (kod 0)
```bash
cat > s.dot <<'DOT'
digraph { bgcolor="white"; node [style=filled, fillcolor="#E8E8F0", fontname="sans"];
  A [fillcolor="#C8E6C9"]; A -> B [color="#6C5CE7", penwidth=2];
}
DOT
dot -Tsvg s.dot -o s.svg
```
`style=filled` + `fillcolor` koloruje węzły; `color`/`penwidth` stylizuje krawędzie; `bgcolor` tło.
Trzymaj paletę spójną z materiałem docelowym; do diagramu na jasny dokument ustaw `bgcolor=white` albo
`bgcolor=transparent` (SVG na dowolnym tle).

### Przepis 10 — wymuszenie warstw (`rank=same`) — ZWERYFIKOWANE 01.10.2026
```bash
cat > r.dot <<'DOT'
digraph { rankdir=TB;
  { rank=same; A; B; }        // A i B na tej samej warstwie
  Start -> A; Start -> B; A -> Koniec; B -> Koniec;
}
DOT
dot -Tsvg r.dot -o r.svg
```
Pozycje z `dot -Tjson`: `A 27,90`, `B 99,90` (ta sama współrzędna y), `Start 63,162`, `Koniec 63,18`.
`{ rank=same; ... }` wymusza wspólną warstwę dla wskazanych węzłów — najważniejsze narzędzie ręcznej
kontroli hierarchii `dot` (skoro silniki nieukierunkowane nie działają, `rank` to sposób „nagięcia"
layoutu do potrzeb). `rank=min`/`max`/`source`/`sink` przypinają węzły do skrajnych warstw.

### Przepis 11 — walidacja składni DOT (kod wyjścia) — ZWERYFIKOWANE
```bash
echo 'digraph { A -> }' | dot -Tsvg -o /dev/null; echo "kod=$?"
```
Zweryfikowano: błędny DOT → `Error: <stdin>: syntax error in line 1 near '}'`, **kod 1**. Dobra bramka
w skrypcie generującym `.dot` programistycznie: sprawdzaj kod wyjścia, by wychwycić błędny wygenerowany
graf, zanim trafi do dokumentacji. `-o /dev/null` sprawdza bez zapisu.

### Przepis 12 — kontrola rozmiaru dużego grafu — ZWERYFIKOWANE 01.10.2026 (patrz 5d: tekst robi się nieczytelny)
```bash
dot -Tpng -Gsize="10,8!" -Gdpi=100 duzy.dot -o duzy.png    # zmieść w 10x8 cali
```
Graf 200 węzłów → PNG 1000×294 px; czytelność sprawdź wg sekcji 5d. `-Gsize="szer,wys"` ogranicza wymiar (z `!` = wymuś skalowanie do rozmiaru). Dla dużych grafów łącz
z agregacją (klastry) w samym DOT — hierarchiczny layout traci czytelność powyżej kilkuset węzłów,
więc lepiej podsumować gałęzie niż renderować wszystko.

## 5a. Język DOT w pigułce (jak czytać i pisać źródło)

Minimalny graf to `digraph NAZWA { A -> B; }` (skierowany, strzałki) albo `graph { A -- B; }`
(nieskierowany, linie). Węzły powstają niejawnie przy pierwszym użyciu; jawnie deklarujesz je, by nadać
atrybuty: `A [shape=box, label="Start"];`. Krawędzie łączą węzły (`A -> B`) i też mają atrybuty
(`A -> B [label="tak", color=red]`). Atrybuty domyślne dla WSZYSTKICH kolejnych węzłów/krawędzi ustawia
się wierszem `node [shape=box];` / `edge [color=gray];` — stąd typowy nagłówek grafu ustawiający styl
raz. Średnik na końcu instrukcji jest opcjonalny, ale porządkuje źródło.

Trzy pojęcia rządzą hierarchicznym layoutem `dot`. **Ranga (rank)** to warstwa — `dot` przypisuje każdy
węzeł do warstwy tak, by strzałki szły w jednym kierunku (domyślnie w dół); `rankdir` obraca ten
kierunek (LR/RL/BT). **`rank=same`** łamie automatyczne warstwowanie, wymuszając wspólną warstwę
(przepis 10) — to główne narzędzie, gdy automatyczny układ nie odpowiada zamysłowi. **Klaster**
(`subgraph cluster_X`) grupuje węzły w widoczną ramkę, ale NIE zmienia rang — służy do pokazania granic,
nie do zmiany układu. Rozumiejąc te trzy, przewidzisz, jak `dot` ułoży graf, i nagniesz go bez walki
z algorytmem. Etykiety z polskimi znakami działają w UTF-8 bez dodatkowej konfiguracji; dla pewności
fontu ustaw `fontname="sans"` albo konkretny krój obecny w systemie.

## 5b. Ograniczenie serwera: tylko silnik `dot` (WERYFIKACJA)

To najważniejszy fakt o Graphviz na tym serwerze. `dot -v` pokazuje aktywne wtyczki: `Activated plugin
library: libgvplugin_dot_layout.so.8`, `Using layout: dot:dot_layout`, a plik konfiguracji wtyczek
rejestruje `layout: dot` — i TYLKO `dot`. W konsekwencji WSZYSTKIE pozostałe silniki układu zawodzą,
niezależnie od sposobu wywołania (zweryfikowane): `neato -Tsvg` → `There is no layout engine support for
"neato". Use one of: dot`; to samo dla `fdp`, `sfdp`, `twopi`, `circo`, `osage`, `patchwork`; a także
`dot -Kneato` (wybór silnika flagą) daje ten sam błąd. Binarki tych poleceń ISTNIEJĄ w systemie, ale
biblioteka wtyczki układu neato-family (`libgvplugin_neato_layout.so`) nie jest zainstalowana/aktywowana,
więc żaden układ poza hierarchicznym nie zadziała.

Praktyczne konsekwencje: (1) grafy sieciowe/siłowe, kołowe (twopi), radialne — na tym serwerze przez
Graphviz się NIE narysują; użyj `d2` (ma własny automatyczny layout obejmujący układy sieciowe) albo
`mmdc`/`plantuml`. (2) Rejestr programów wymienia `neato/fdp/...` w opisie — to opis możliwości pakietu
Graphviz, NIE stan tej instalacji; nie sugeruj się nim. (3) Brakuje pakietu systemowego
`libgvplugin-neato-layout8` (sprawdzone 01.10.2026: `dpkg -L libgvc7` ma tylko wtyczki `core` i `dot_layout`).
Pakiet systemowy zatwierdza wyłącznie właściciel serwera; po instalacji trzeba odświeżyć konfigurację wtyczek (`dot -c`). Projektuj
więc graf pod hierarchię `dot` (rangi, rankdir, rank=same) albo świadomie wybierz inne narzędzie od
razu, zamiast tracić czas na silnik, który tu nie działa.

## 5c. Praktyczny słownik atrybutów i kompletny przykład architektury

Najczęściej używane atrybuty warto mieć pod ręką. Węzły: `shape` (`box`, `ellipse`, `record`,
`plaintext`, `cylinder` dla baz, `folder`, `component`), `style` (`filled`, `rounded`, `dashed`,
`bold`), `fillcolor`/`color`, `fontname`/`fontsize`, `label` (etykieta; `\n` łamie wiersz, `\l`/`\r`
wyrównuje do lewej/prawej), `width`/`height`, `fixedsize`. Krawędzie: `label` (opis), `color`,
`penwidth` (grubość), `style` (`dashed`/`dotted`/`bold`), `dir` (`forward`/`back`/`both`/`none`),
`arrowhead`/`arrowtail` (kształt grotu), `constraint=false` (krawędź nie wpływa na warstwowanie —
przydatne dla „odsyłaczy" psujących układ). Graf: `rankdir`, `bgcolor`, `label` (tytuł całości),
`splines` (`ortho` dla kątów prostych, `curved`, `line`), `nodesep`/`ranksep` (odstępy),
`ratio`/`size` (dopasowanie do strony).

Kompletny, czytelny przykład diagramu architektury z klastrami, kolorami i krawędzią między granicami
klastrów — wzorzec do adaptacji:
```dot
digraph architektura {
  rankdir=LR; compound=true; bgcolor="white";
  node [shape=box, style="filled,rounded", fillcolor="#EEF", fontname="sans"];
  edge [color="#556", fontname="sans", fontsize=10];

  subgraph cluster_klient { label="Klient (Tauri)"; style=filled; fillcolor="#F7F7FF";
    ui [label="Interfejs\n(TypeScript)"]; }
  subgraph cluster_rdzen { label="Rdzeń (Go)"; style=filled; fillcolor="#F0FFF0";
    api [label="API"]; db [label="Baza", shape=cylinder]; api -> db; }

  ui -> api [label="WebSocket", lhead=cluster_rdzen];
}
```
Ten wzorzec pokazuje trzy techniki naraz: klastry z etykietą i tłem (granice modułów), styl domyślny
ustawiony raz w nagłówku (`node [...]`/`edge [...]`), kształt `cylinder` dla bazy i krawędź z `lhead`
celującą w GRANICĘ klastra (wymaga `compound=true`). Adaptuj kolory do palety materiału i renderuj do
SVG (web) albo PDF (dokumentacja). Ponieważ to wciąż layout `dot` (jedyny działający), całość układa
się hierarchicznie wg `rankdir` — co dla diagramu warstwowego klient→rdzeń jest dokładnie tym, czego
chcesz.

## 5d. Czytelność diagramu: kryteria i pomiar (sprawdzone 01.10.2026)

Diagram jest dobry, gdy odbiorca odczyta go **w docelowym rozmiarze** bez powiększania. `dot` zawsze coś
narysuje — ocena należy do Ciebie. Kryteria:

1. **Efektywny stopień pisma ≥ 8 pt w druku, ≥ 12 px na ekranie.** Liczy się po skalowaniu:
   `skala = szerokość docelowa / naturalna szerokość grafu`, `pismo = fontsize × skala`. Naturalną szerokość
   podaje nagłówek SVG (`<svg width="3090pt"`). Pomiar dla losowych drzew z dodatkowymi krawędziami
   (`fontsize` 14, domyślny):

   | Węzłów | Czas `-Tsvg` | Naturalny rozmiar | SVG | Po wciśnięciu w A4 (`-Gsize="8,11!"`) |
   |---|---|---|---|---|
   | 50 | 66 ms | 1277 pt szer. | 32 KB | czytelny |
   | 200 | 73 ms | 3090×908 pt | 133 KB (svgo: 103 KB) | strona 648×241 pt, skala 0,21 → **pismo 2,9 pt — nieczytelne** |
   | 1000 | 285 ms | 15 784 pt szer. | 728 KB | bez sensu |

   Wniosek: czas nie jest problemem, czytelność tak. Powyżej ok. 50 węzłów na jednym diagramie
   **dziel albo agreguj** (klastry zwinięte do jednego węzła, osobny diagram na moduł), zamiast skalować.
2. **Proporcje dopasowane do nośnika.** Szerokie, płytkie drzewo (200 węzłów: 3090×908 pt) po
   `rankdir=LR` ma 1142×2613 pt — pasuje do pionowej strony A4. Dla slajdu 16:9 odwrotnie. Narzędzia
   `unflatten`, `tred`, `ccomps` **nie są zainstalowane** (sprawdzone: brak w PATH; jest tylko `gvpr`).
3. **Jeden kierunek przepływu i mało skrzyżowań.** Krawędzie „pod prąd” (odsyłacze, zależności
   zwrotne) oznacz `constraint=false` i stylem `dashed`, żeby nie wywracały warstw.
4. **Etykiety krawędzi tylko tam, gdzie niosą informację.** `splines=ortho` (kąty proste) nie obsługuje
   `label` — `dot` wypisuje `Warning: Orthogonal edges do not currently handle edge labels. Try using
   xlabels.` (kod 0, etykieta ląduje byle gdzie); z `xlabel` ostrzeżenia nie ma.
5. **Krój jawny.** Bez `fontname` SVG dostaje `font-family="Times,serif"` — szeryfowy krój w diagramie
   technicznym wygląda przypadkowo. Ustaw `fontname="Noto Sans"` (to, co `fc-match sans` zwraca na
   serwerze) albo krój marki obecny w `fc-list`.
6. **Kolor koduje kategorię, nie dekorację**: najwyżej 4–5 kolorów wypełnień z legendą (osobny klaster
   `cluster_legenda`), kontrast tekstu na wypełnieniu ≥ 4,5:1 (skill `kontrola-jakosci-stron-web`,
   `apca-kontrast`).

**Szybka kontrola przed oddaniem** (SVG): `grep -o '<svg width="[0-9]*pt"' plik.svg` → policz skalę dla
docelowej szerokości i sprawdź pismo; obejrzyj PNG w docelowym rozmiarze
(`rsvg-convert -w 1200 plik.svg -o pod.png`).

## 6. Łączenie z innymi programami serwera

- **`d2`** — nowocześniejsza składnia, WŁASNY automatyczny layout (także sieciowy) — pierwszy wybór,
  gdy potrzebny układ inny niż hierarchiczny (którego `dot` tu nie ma).
- **`mmdc` (Mermaid)** / **`plantuml`** — diagramy z prostszej składni, sekwencje/Gantt/UML/mapy myśli.
- **`madge` / `dependency-cruiser`** — eksportują graf zależności w DOT; `dot` go renderuje (przepis 8).
- **`tectonic`/`typst`/`pandoc`** — osadzenie wygenerowanego SVG/PDF w składanej dokumentacji.
- **Poppler (`pdfinfo`)/`identify`/`rsvg-convert`** — kontrola i konwersja wyniku (rozmiar strony PDF,
  wymiary PNG, SVG→PNG w zadanej rozdzielczości).
- **`svgo`** — optymalizacja wynikowego SVG przed publikacją (Graphviz SVG bywa rozgadany).
- **`bramka`** — plik `.dot` to dane/tekst; skrypt generujący go programistycznie (Python/JS) przechodzi
  przez `bramka` jak każdy kod.
- **Weryfikacja wyniku:** kod wyjścia (przepis 11), `identify`/`pdfinfo` (wymiary), podgląd SVG/PNG.

## 7. Wydajność

- **Layout hierarchiczny jest szybki dla małych/średnich grafów** (dziesiątki–setki węzłów) — koszt
  rośnie z liczbą węzłów i krawędzi oraz z minimalizacją skrzyżowań. Tysiące węzłów = wolno i nieczytelnie.
- **SVG jest tańszy niż PNG w wysokim DPI** (brak rasteryzacji) — do weba SVG, PNG tylko gdy odbiorca
  wymaga rastra.
- **Agregacja przed renderem** (klastry, podsumowanie gałęzi) to najlepszy sposób na duży graf — i na
  czas, i na czytelność.
- **`-Gsize` z `!`** wymusza skalowanie do rozmiaru — użyteczne, by duży graf zmieścić bez ręcznego
  liczenia; bez `!` `size` to tylko górny limit.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `There is no layout engine support for "neato"` | tylko wtyczka `dot` aktywna (sekcja 5b) | użyj `dot` (hierarchia) albo `d2`/`mmdc` do innych układów |
| `syntax error ... near` | błędny DOT (brakujący węzeł/nawias) | popraw składnię; waliduj kod wyjścia (przepis 11) |
| klaster bez ramki | nazwa podgrafu nie zaczyna się od `cluster` | nazwij `subgraph cluster_NAZWA` |
| rekord `shape=record` wygląda źle | niewyescapowane `\|`/`:` w etykiecie | escape'uj `\|`, `\{`, `\}` w labelu rekordu |
| polskie znaki „krzaczą się" albo diagram w Times | brak `fontname` (SVG: `Times,serif`) | ustaw `fontname="Noto Sans"` albo krój marki z `fc-list` |
| etykiety krawędzi w złym miejscu przy `splines=ortho` | ortho nie obsługuje `label` | `xlabel` zamiast `label` |
| tekst nieczytelny po `-Gsize` z `!` | graf zbyt duży, skala < 0,5 | podziel/agreguj graf (sekcja 5d) |
| graf za duży na stronę PDF | brak ograniczenia rozmiaru | `-Gsize="8,11!"`, `-Gratio=compress` |
| diagram sieciowy wychodzi „drzewiasto" | wymuszono hierarchię na grafie bez hierarchii | to nie graf dla `dot`; użyj `d2` |
| SVG ogromny/rozgadany | Graphviz generuje pełny SVG | przepuść przez `svgo` przed publikacją |
| `Permission denied` przy zapisie | zapis do `~` (0750) | zapisuj do `$TMPDIR`/projektu |

## 9. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`; `.dot` i wyniki tam/w projekcie, nie w `~`.
2. Graf hierarchiczny? → `dot`. Sieciowy/kołowy? → `d2`/`mmdc` (silniki neato-family tu NIE działają).
3. Format: SVG (web, skalowalny), PNG `-Gdpi` (dokument), PDF (druk), JSON (współrzędne).
4. Kierunek: `rankdir=LR` dla szerokich grafów zależności; `rank=same` do ręcznej kontroli warstw.
5. Grupowanie: `subgraph cluster_NAZWA` (nazwa MUSI zaczynać się od `cluster`).
6. Font z polskimi znakami: `fontname="sans"`.
7. Walidacja wygenerowanego `.dot`: kod wyjścia (przepis 11) w skrypcie.
8. Duży graf: agreguj (klastry), `-Gsize` z `!`, rozważ SVG.
9. Z `madge`/`depcruise`: `--dot` → `dot -Tsvg`.
10. SVG do publikacji: `svgo`; wynik do `$TMPDIR`/projektu.

## 10. Ścieżka nauki

1. **Pierwszy graf.** Przepis 1: `digraph`, `->`, `rankdir`, render do SVG. Zobacz strukturę wyniku.
2. **Język DOT.** Sekcja 5a: węzły/krawędzie/atrybuty domyślne, ranga, `rank=same`, klastry. Zrozum, jak
   `dot` warstwuje — wtedy przewidzisz układ.
3. **Ograniczenie serwera.** Sekcja 5b: tylko `dot`; sprawdź `dot -v`. Nie trać czasu na neato/circo.
4. **Formaty.** Przepisy 2, 4, 7: PNG/DPI, JSON (współrzędne), PDF; kiedy który.
5. **Struktury.** Przepisy 5–6: klastry (moduły), rekordy (ER/struktury). Diagramy architektury i bazy.
6. **Automatyzacja.** Przepisy 8, 11: z `madge`/`depcruise`, walidacja kodu wyjścia generowanego `.dot`.
7. **Granice i wybór.** Sekcja 1/6: kiedy `dot`, a kiedy `d2`/`mmdc`/`plantuml`; `svgo` na wynik.

## Licencja

Graphviz: **Common Public License / Eclipse Public License** (permisywna, zgodna z użyciem komercyjnym)
— bez ograniczeń dla generowania i redystrybucji diagramów. Wygenerowane obrazy są w całości Twoje.
