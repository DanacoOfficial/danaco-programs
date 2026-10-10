---
skill: dot
danaco-id: danaco-id-0546
program: dot
plik: references/atrybuty-i-czytelnosc.md
temat: "Język DOT w pigułce, słownik atrybutów, wzorzec diagramu architektury, kryteria czytelności i pomiary dużych grafów, formaty wyjścia"
---

# dot — język, atrybuty i czytelność

Kiedy czytać ten plik: gdy piszesz albo generujesz źródło DOT od zera, gdy automatyczny układ nie
odpowiada zamysłowi (rangi, kierunek, odsyłacze), gdy graf jest duży i trzeba zdecydować, czy go dzielić,
oraz gdy dobierasz format wyjścia. Pomiary wykonane na danaco-nexus (Graphviz 14.1.2, 01 i 10.10.2026).

## Spis treści

1. Język DOT w pigułce
2. Słownik atrybutów
3. Wzorzec diagramu architektury
4. Czytelność i pomiary
5. Formaty wyjścia

## 1. Język DOT w pigułce

- `digraph NAZWA { A -> B; }` — graf skierowany (strzałki); `graph { A -- B; }` — nieskierowany.
- Węzeł powstaje przy pierwszym użyciu; deklarujesz go jawnie tylko po to, by nadać atrybuty:
  `A [shape=box, label="Start"];`.
- `node [...]`, `edge [...]`, `graph [...]` ustawiają atrybuty domyślne dla wszystkich kolejnych
  elementów — styl ustaw raz w nagłówku.
- **Ranga** to warstwa: `dot` przydziela węzły do warstw tak, by strzałki szły w jednym kierunku
  (domyślnie w dół). `rankdir=LR|RL|BT` obraca kierunek.
- **`{ rank=same; A; B; }`** wymusza wspólną warstwę; `rank=min|max|source|sink` przypina węzły do
  skrajnych warstw. To główne narzędzie ręcznej kontroli układu.
- **Klaster** `subgraph cluster_NAZWA { label="Moduł"; ... }` rysuje ramkę; nazwa musi zaczynać się od
  `cluster`, inaczej ramki nie ma. Klaster pokazuje granice, ale nie zmienia rang.
- `compound=true` w grafie i `lhead=cluster_X` / `ltail=cluster_X` na krawędzi kierują strzałkę do
  krawędzi ramki zamiast do węzła.
- `constraint=false` na krawędzi: krawędź nie wpływa na warstwowanie — oznacz tak odsyłacze
  i zależności zwrotne, które inaczej wywracają układ.
- Etykiety w UTF-8 działają bez konfiguracji; `\n` łamie wiersz, `\l` i `\r` wyrównują do lewej
  i prawej. Etykiety HTML: `label=<<b>API</b><br/>Go>`.

## 2. Słownik atrybutów

| Element | Atrybuty |
|---|---|
| węzeł | `shape` (`box`, `ellipse`, `record`, `plaintext`, `cylinder`, `folder`, `component`, `note`, `diamond`), `style` (`filled`, `rounded`, `dashed`, `bold`), `fillcolor`, `color`, `fontname`, `fontsize`, `fontcolor`, `width`, `height`, `fixedsize`, `margin` |
| krawędź | `label`, `xlabel`, `color`, `penwidth`, `style` (`dashed`, `dotted`, `bold`), `dir` (`forward`, `back`, `both`, `none`), `arrowhead`, `arrowtail`, `constraint`, `weight`, `minlen` |
| graf | `rankdir`, `bgcolor` (`white`, `transparent`), `label` (tytuł), `labelloc`, `splines` (`ortho`, `curved`, `line`, `polyline`), `nodesep`, `ranksep`, `size`, `ratio`, `dpi`, `pad`, `newrank`, `concentrate` |

Rekord (`shape=record`): `label="{Klient|id: int|nazwa: text}"` — `|` dzieli pola, `{}` obraca
orientację; znaki `|`, `{`, `}`, `<`, `>` w treści poprzedź `\`. Do tabel z kolorami komórek lepsze są
etykiety HTML (`shape=plaintext`, `label=<<table>...</table>>`).

## 3. Wzorzec diagramu architektury

```dot
digraph architektura {
  rankdir=LR; compound=true; bgcolor="white";
  node [shape=box, style="filled,rounded", fillcolor="#EEF2FF", fontname="Noto Sans"];
  edge [color="#475569", fontname="Noto Sans", fontsize=10];
  subgraph cluster_klient { label="Klient"; style=filled; fillcolor="#F8FAFC"; ui [label="Interfejs"]; }
  subgraph cluster_rdzen { label="Rdzeń"; style=filled; fillcolor="#F0FDF4";
    api [label="API"]; db [label="Baza", shape=cylinder]; api -> db; }
  ui -> api [label="WebSocket", lhead=cluster_rdzen];
}
```

Wzorzec łączy klastry z tłem (granice modułów), styl domyślny w nagłówku, `cylinder` dla bazy
i krawędź do ramki klastra (`lhead` wymaga `compound=true`).

## 4. Czytelność i pomiary

Diagram jest dobry, gdy odbiorca odczyta go w docelowym rozmiarze bez powiększania. `dot` zawsze coś
narysuje — ocena należy do Ciebie.

1. **Pismo po skalowaniu** co najmniej 8 pt w druku i 12 px na ekranie:
   `skala = szerokość docelowa / naturalna szerokość`, `pismo = fontsize × skala`. Naturalną szerokość
   podaje nagłówek SVG (`<svg width="8735pt"`).

   | Węzłów | Czas `-Tsvg` | Naturalna szerokość | Po wciśnięciu w A4 (`-Gsize="8,11!"`) |
   |---|---|---|---|
   | 50 | 66 ms | 1277 pt | czytelny |
   | 200 (drzewo binarne) | 73 ms | 8735 pt | PNG 800×52 px — pismo poniżej 2 pt, nieczytelne |
   | 1000 | 285 ms | 15 784 pt | bez sensu |

   Czas nie jest problemem, czytelność tak. Powyżej około 50 węzłów dziel diagram albo agreguj
   (gałąź zwinięta do jednego węzła, osobny diagram na moduł), zamiast skalować.
2. **Proporcje do nośnika**: szerokie, płytkie drzewo po `rankdir=LR` staje się wysokie — pasuje do
   pionowej strony A4; slajd 16:9 odwrotnie.
3. **Jeden kierunek przepływu**: odsyłacze z `constraint=false` i `style=dashed`.
4. **Etykiety krawędzi tylko z informacją**. Przy `splines=ortho` zwykłe `label` daje ostrzeżenie
   `Orthogonal edges do not currently handle edge labels` (kod 0, etykieta w przypadkowym miejscu);
   `xlabel` działa bez ostrzeżenia.
5. **Krój jawny**: bez `fontname` SVG dostaje `font-family="Times,serif"`. Ustaw `fontname="Noto Sans"`
   (to zwraca `fc-match sans` na serwerze) albo krój marki z `fc-list`.
6. **Kolor koduje kategorię**: najwyżej 4–5 wypełnień z legendą (osobny `cluster_legenda`), kontrast
   tekstu na wypełnieniu co najmniej 4,5:1.

Narzędzia `unflatten`, `tred` i `ccomps` nie są zainstalowane; jest `gvpr` (przekształcenia grafu
skryptem).

## 5. Formaty wyjścia

| `-T` | Zastosowanie |
|---|---|
| `svg` | strona WWW, dokumentacja; renderer `core`, mały plik, tekst jako `<text>` |
| `svg:cairo` | SVG z krzywymi zamiast tekstu (wygląd niezależny od krojów odbiorcy), około 4× większy |
| `svg_inline`, `svgz` | SVG bez nagłówka XML do osadzenia w HTML, SVG skompresowany |
| `png` (z `-Gdpi=150`) | dokument, prezentacja |
| `pdf` | druk; rozmiar strony = rozmiar grafu, nie A4 (sprawdź `pdfinfo`) |
| `json`, `json0`, `dot_json`, `xdot_json` | współrzędne po układzie do własnego renderera |
| `dot`, `xdot`, `canon`, `plain` | znormalizowany DOT, DOT z danymi rysowania, prosty tekst z pozycjami |
| `cmapx`, `imap` | mapa obrazu HTML do klikalnych diagramów |

Pełna lista formatów: komunikat po podaniu nieznanego, np. `dot -Txyz plik.dot`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dot` · danaco-id-0546 · plik `references/atrybuty-i-czytelnosc.md`
