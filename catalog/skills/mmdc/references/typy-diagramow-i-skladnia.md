---
skill: mmdc
danaco-id: danaco-id-0582
program: mmdc
plik: references/typy-diagramow-i-skladnia.md
temat: "Typy diagramów Mermaid obsługiwane przez mmdc, krótkie wzory składni, czasy renderu i kryteria czytelności"
---

# Typy diagramów i składnia

## Kiedy czytać ten plik

Czytaj go, gdy trzeba napisać źródło diagramu `.mmd` dla `mmdc` (przepływ, sekwencja, klasy, relacje encji, stany,
harmonogram, wykres kołowy), gdy wybierasz typ diagramu do zlecenia albo gdy diagram wychodzi nieczytelny i trzeba
ocenić go według kryteriów redakcyjnych.

## Spis treści

1. Dobór typu diagramu
2. Przepływ (flowchart)
3. Sekwencja
4. Klasy
5. Relacje encji (ER)
6. Stany
7. Harmonogram (Gantt)
8. Wykres kołowy
9. Czasy renderu
10. Kryteria czytelności
11. Gdzie Mermaid się nie sprawdza

## 1. Dobór typu diagramu

Mermaid CLI 11.17 renderuje m.in. flowchart, sequence, class (UML), state, ER, Gantt, pie i mindmap; silnik
biblioteki zna też gitGraph, journey, quadrant, timeline i sankey. Wybierz typ według pytania, na które diagram
odpowiada:

| Pytanie | Typ |
|---|---|
| jak przebiega proces i gdzie są decyzje | `flowchart` |
| kto z kim rozmawia i w jakiej kolejności | `sequenceDiagram` |
| jakie są klasy i relacje między nimi | `classDiagram` |
| jakie są encje danych i ich krotności | `erDiagram` |
| jakie stany ma obiekt i co je zmienia | `stateDiagram-v2` |
| kiedy co się dzieje w czasie | `gantt` |
| jakie są proporcje | `pie` |
| jak podzielić temat na gałęzie | `mindmap` |

## 2. Przepływ (flowchart)

```mermaid
flowchart TD
    A[Klient PWA] -->|WebSocket| B[Serwer]
    B --> C{Zadanie?}
    C -->|grafika| D[Program graficzny]
    C -->|agent| E[Orkiestracja]
    D --> F[Wynik]
    E --> F
```

Kierunek: `TD` (z góry na dół) dla drzew i dokumentów A4, `LR` (z lewej do prawej) dla procesów na slajdzie lub
stronie poziomej. Prostokąt `[tekst]` to krok, romb `{tekst?}` to decyzja, etykieta krawędzi `|tekst|` stoi przy
rozgałęzieniach. Podprocesy grupuje `subgraph`.

## 3. Sekwencja

```mermaid
sequenceDiagram
    participant U as Użytkownik
    participant A as Agent
    participant S as Serwer
    U->>A: polecenie
    A->>S: wywołanie programu
    S-->>A: wynik
    A-->>U: podsumowanie
```

Strzałka `->>` to wywołanie, `-->>` to odpowiedź. Polskie znaki w etykietach i aliasach działają, a PNG z tekstem
„Zażółć gęślą jaźń” ma poprawne znaki.

## 4. Klasy

```mermaid
classDiagram
    class Agent {
        +String rola
        +wykonaj()
    }
    class Zadanie {
        +String opis
    }
    Agent --> Zadanie : przetwarza
```

Widoczność pól: `+` publiczne, `-` prywatne, `#` chronione. Notacja wystarcza do dokumentacji; pełną, ścisłą
notację UML (przypadki użycia, komponenty) obsługuje `plantuml`.

## 5. Relacje encji (ER)

```mermaid
erDiagram
    UZYTKOWNIK ||--o{ ZAMOWIENIE : sklada
    ZAMOWIENIE ||--|{ POZYCJA : zawiera
```

Krotności: `||` dokładnie jeden, `o{` zero lub wiele, `|{` jeden lub wiele. Dobre do szkicu relacji w dokumentacji
bazy danych.

## 6. Stany

```mermaid
stateDiagram-v2
    [*] --> Oczekuje
    Oczekuje --> Wykonuje : start
    Wykonuje --> Zakonczone : sukces
    Wykonuje --> Blad : awaria
    Blad --> Oczekuje : ponow
    Zakonczone --> [*]
```

## 7. Harmonogram (Gantt)

```mermaid
gantt
    title Harmonogram wdrożenia
    dateFormat YYYY-MM-DD
    section Pilotaż
    Pierwsza partia :a1, 2026-09-28, 3d
    section Partie
    Reszta programów :after a1, 10d
```

Gantt Mermaid wystarcza do poglądowego harmonogramu w dokumentacji. Do realnego planowania z zależnościami,
zasobami i kamieniami milowymi użyj narzędzia zarządzania projektem.

## 8. Wykres kołowy

```mermaid
pie title Rozkład programów wg działu
    "Grafika" : 45
    "Dźwięk" : 20
    "Dane" : 30
    "Devops" : 15
```

## 9. Czasy renderu

Pomiary na serwerze (jedno wywołanie, w tym start Chromium):

| Diagram | Czas | Wynik |
|---|---|---|
| flowchart do SVG | 0,69 s | SVG około 11 do 18 KB |
| sekwencja do PNG, motyw ciemny, 900x500 | 1,22 s | PNG 685x355 px |
| Gantt | 1,56 s | najwolniejszy z typów |
| klasy | 0,90 s | SVG |
| ER | 0,69 s | SVG |
| pie | 0,70 s | SVG |
| stan | 0,68 s | SVG |
| flowchart do PDF z `-f` | 0,70 s | PDF jedna strona |
| Markdown z jednym blokiem | około 1 s | SVG i zaktualizowany Markdown |

Narzut startu Chromium (od 0,4 do 0,6 s) dominuje przy prostych diagramach.

## 10. Kryteria czytelności

- Flowchart do 15 lub 20 węzłów; większy podziel na podprocesy (`subgraph`) albo osobne diagramy.
- Etykieta węzła ma od jednego do czterech słów: czasownik z rzeczownikiem dla kroku, pytanie z „?” dla decyzji.
- Etykiety krawędzi tylko przy rozgałęzieniach (`tak`, `nie`).
- PNG do dokumentu w skali 2 (`-s 2`): diagram o szerokości 675 px daje plik 1350x340 px, ostry przy 100 i 200 procent.
- Domyślne 800x600 bywa za małe dla dużej liczby węzłów; dobierz `-w`, `-H` lub `-s`.
- Kontrola: `grep -c foreignObject plik.svg` równe 0 dla plików poza WWW, tekst PDF czytelny w `pdftotext`, obejrzenie
  PNG w docelowej szerokości.

## 11. Gdzie Mermaid się nie sprawdza

| Sytuacja | Zamiast |
|---|---|
| diagram UML z rozbudowaną notacją (przypadki użycia, komponenty) | `plantuml` |
| architektura z automatycznym, dopracowanym układem | `d2` lub `dot` |
| diagram do ręcznej edycji | `drawio` |
| bardzo duży diagram (dziesiątki węzłów z gęstą siatką połączeń) | `d2` |
| realny harmonogram projektu | narzędzie zarządzania projektem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mmdc` · danaco-id-0582 · plik `references/typy-diagramow-i-skladnia.md`
