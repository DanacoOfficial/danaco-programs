---
skill: excalidraw-canvas
danaco-id: danaco-id-0550
program: excalidraw-canvas
plik: references/elementy-json.md
temat: "Elementy sceny Excalidraw w JSON: pola, typy, etykiety i strzałki"
---

# Elementy sceny Excalidraw w JSON: pola, typy, etykiety i strzałki

## Kiedy czytać ten plik

Czytaj go, gdy piszesz tablicę elementów dla `add` lub poprawkę dla `apply`: dostępne typy, wymagane pola, etykieta w kształcie, strzałka przyklejona do dwóch kształtów, kolory i układ, a także gdy `add` odrzuca JSON.
Gotowe wzory: `assets/schemat-zamowienia.json`, `assets/ksztalty-i-tekst.json` (obiekty z kluczem `elementy` i polami `_plik`, `_stopka` paczki; samą tablicę wypisuje `scripts/elementy-z-wzoru.py`) oraz `assets/poprawka.json` (poprawka dla `apply`).

## Typy i pola

| Typ | Wymagane pola | Uwagi |
|---|---|---|
| `rectangle`, `ellipse`, `diamond` | `x`, `y`, `width`, `height` | opcjonalnie `backgroundColor`, `strokeColor`, `text` (etykieta związana z kształtem) |
| `text` | `x`, `y`, `text` | opcjonalnie `fontSize` (np. 24) |
| `arrow` | `x`, `y` oraz `startElementId` i `endElementId` albo `points` | `endArrowhead: "arrow"`; końce same dociągają się do krawędzi kształtów (x 200 na 208) |
| `line` | `x`, `y`, `points: [[0,0],[200,0]]` | punkty względem `x`, `y` |

Każdy element może mieć `id` (własny, stały: potrzebny strzałkom i `apply`); bez `id` serwer nada losowy. Współrzędne w pikselach, początek w lewym górnym rogu sceny.

## Etykiety i tekst

`text` w prostokącie, elipsie albo rombie zamienia się na etykietę związaną z kształtem (osobny element tekstowy w eksporcie). Polskie znaki działają. Samodzielny napis to element typu `text`.

## Układ i kolory

Kolory w zapisie `#rrggbb`: `backgroundColor` wypełnia, `strokeColor` obrysowuje. Czytelny diagram to stałe odstępy (320 px między kolumnami przy szerokości 200 px), jedna rola koloru na jeden rodzaj kroku i strzałki
między kształtami o jawnych `id`. Wyrównanie po fakcie: `arrange align --ids a,b --to top`.

## Błędy

`add` z JSON-em, który nie jest tablicą, kończy się kodem 1 z komunikatem serwera; przy nieistniejącym `id` w strzałce element powstaje bez przyklejenia końców. Po każdej serii poleceń sprawdź `describe`
(liczba i typy elementów, ramka sceny, etykiety) zamiast zakładać sukces z samego kodu 0.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `excalidraw-canvas` · danaco-id-0550 · plik `references/elementy-json.md`