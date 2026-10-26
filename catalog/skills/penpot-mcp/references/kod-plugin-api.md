---
skill: penpot-mcp
danaco-id: danaco-id-0589
program: penpot-mcp
plik: references/kod-plugin-api.md
temat: "Kod JavaScript dla execute_code: sprawdzone na żywym Penpocie 2.17.0, pułapki, tokeny, komponenty, warianty"
---

# Kod Plugin API dla penpot-mcp

Kiedy czytać ten plik: przed pierwszym `execute_code` i za każdym razem, gdy kod kończy się komunikatem „Value not valid”.
Wszystko poniżej uruchomiono 10.10.2026 na Penpocie 2.17.0; wzorzec całego ekranu: `assets/ekran-rejestr-spraw.js`.

## Reguły podstawowe

- Kod to ciało funkcji asynchronicznej: `return` zwraca wynik. Obiekty: `penpot`, `penpotUtils`, `storage` (trwałe między wywołaniami).
  Nie loguj tego, co zwracasz.
- `x`, `y` zapisywalne (współrzędne strony); `width`/`height` tylko do odczytu: `resize(w, h)`.
- `fills`, `strokes`, `shadows`: przypisuj całą tablicę; kolory HEX wielkimi literami.
- Układ flex: `board.addFlexLayout()`, potem `dir`, `rowGap`, `columnGap`, `topPadding`/`rightPadding`/`bottomPadding`/`leftPadding`,
  `alignItems`, `justifyContent`, `horizontalSizing`/`verticalSizing` (`fix`, `auto`, `fill`). Dziecko w układzie: `layoutChild.horizontalSizing`.
  Kontener, który ma rosnąć z treścią: `auto`; dziecko wypełniające rodzica: `layoutChild.* = "fill"`.
- Kolejność dzieci w flex = kolejność `appendChild`. Wołaj `appendChild` w kolejności wizualnej.

## Pułapki sprawdzone w 2.17.0 (dokumentacja serwera bywa nieaktualna)

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `penpot.waitForLayoutUpdate is not a function` | funkcji nie ma, choć `high_level_overview` ją opisuje | `await new Promise(r => setTimeout(r, 600))` przed odczytem wymiarów |
| `Cannot set properties of null (setting 'fontFamily')` | `createText("")` zwraca `null` dla pustego napisu | nie twórz tekstu z pustego napisu; sprawdzaj wynik |
| `Value not valid. Code: :applyToText` | `font.applyToText(text, wariant)` odrzucone dla części wywołań | ustaw wprost `t.fontFamily`, `t.fontWeight = "600"`, `t.fontStyle = "normal"`, `t.fontSize = "16"` (łańcuchy) |
| `A set with the same name already exists` | ponowne uruchomienie skryptu, który dodaje zestaw tokenów | `kat.sets.find(s => s.name === "x") ?? kat.addSet(...)`; pisz skrypty powtarzalne |
| komponent znika z biblioteki, instancje „wiszą” | `remove()` na kształcie wzorca (main) kasuje komponent | trzymaj wzorce na planszy poza ekranem (np. y = 900), nigdy ich nie usuwaj |
| `c.name` komponentu nie zawiera całej nazwy | nazwa ze „/” to ścieżka: `path` = „Znacznik statusu”, `name` = „Pilna” | filtruj biblioteki po `c.path`; planszy źródłowej nie nazywaj ścieżką |
| `createVariantFromComponents` → `Value not valid. Code: :shapes` | podano komponenty zamiast kształtów | `penpot.createVariantFromComponents(komponenty.map(c => c.mainInstance()))` zwraca planszę wariantów |
| wymiary po budowie inne niż oczekiwane | odczyt przed przeliczeniem układu | odczyt po `setTimeout` i `export_shape` (oko jest ostatecznym pomiarem) |

## Tokeny i biblioteka

```js
const kat = penpot.library.local.tokens;
const zestaw = kat.sets.find(s => s.name === "marka") ?? kat.addSet({ name: "marka" });
if (!zestaw.active) zestaw.toggleActive();
zestaw.addToken({ type: "color", name: "kolor.tusz", value: "#16213A" });      // także "spacing", "sizing", "borderRadius"...
const t = zestaw.tokens.find(x => x.name === "kolor.tusz");
ksztalt.applyToken(t, ["fill"]);   // po ok. 0,5 s ksztalt.fills ma wartość tokenu, a ksztalt.tokens = { fill: "kolor.tusz" }
```

`applyToken` jest asynchroniczne. Kolory biblioteki (panel zasobów): `penpot.library.local.createColor()` z `name` i `color`.
Nazwy tokenów z kropką tworzą grupy (`kolor.tusz`, `odstep.m`); referencje `{kolor.tusz}` w wartościach innych tokenów.

## Komponenty i warianty

```js
const komp = penpot.library.local.createComponent([plansza]);   // plansza staje się wzorcem (main)
komp.name = "Znacznik statusu/Pilna";                           // ścieżka/nazwa
const egzemplarz = komp.instance();                             // wstaw do układu: rodzic.appendChild(egzemplarz)
const kontenerWariantow = penpot.createVariantFromComponents(trzyKomponenty.map(c => c.mainInstance()));
```

## Praca w cudzym projekcie

1. Najpierw czytaj: strony, nazwy plansz, biblioteka kolorów i typografii, tokeny (`penpotUtils.tokenOverview()`); zwracaj streszczenia, nie drzewa.
2. Zmieniaj na nowej planszy, dopóki człowiek nie zaakceptuje; nazywaj semantycznie („Przycisk/Główny”, nie „Rectangle 12”).
3. Używaj kolorów i typografii z biblioteki i tokenów projektu, nie wartości wpisanych na sztywno. Brakuje wartości: zapytaj.
4. Po każdej zmianie `export_shape` i obejrzyj PNG; długie operacje dziel na kroki (limit czasu jednego wywołania).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `references/kod-plugin-api.md`
