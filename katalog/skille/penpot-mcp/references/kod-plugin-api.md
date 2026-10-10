---
skill: penpot-mcp
danaco-id: danaco-id-0589
program: penpot-mcp
plik: references/kod-plugin-api.md
temat: "Kod JavaScript dla execute_code: Plugin API Penpota, układy flex, teksty, biblioteki, tokeny, dobra praktyka"
---

# Kod Plugin API dla penpot-mcp

Kiedy czytać ten plik: zanim wyślesz pierwsze `execute_code` do podłączonego projektu Penpot — opisuje
model obiektów, pułapki zapisu właściwości i szkielet typowego zadania.

## Zasady kodu dla `execute_code`

Poniższe wzorce pochodzą z dokumentacji zwracanej przez serwer (`high_level_overview`, odczyt
02.10.2026); bez podłączonej wtyczki nie zostały uruchomione na żywym projekcie — przed masową zmianą
wykonaj je na jednym elemencie i obejrzyj (`export_shape`).

- Kod to ciało funkcji asynchronicznej: `return` zwraca wynik; **nie loguj tego, co zwracasz**
  (dublowanie). Obiekty: `penpot` (API), `penpotUtils` (pomocnicze), `storage` (trwałe między
  wywołaniami — trzymaj tam funkcje pomocnicze i wyniki pośrednie).
- Zmiany są asynchroniczne: odczyt po zmianie w tym samym wywołaniu — `await penpot.waitForLayoutUpdate();`.
- Pozycja: `x`, `y` zapisywalne (współrzędne strony); `width`/`height`/`bounds` **tylko do odczytu** —
  `shape.resize(w, h)`; względem rodzica: `penpotUtils.setParentXY(shape, px, py)`.
- `fills`/`strokes`/`shadows` to tablice **niemodyfikowalne element po elemencie** — zawsze przypisz
  całą tablicę: `shape.fills = [{ fillColor: "#7C5CFF", fillOpacity: 1 }]`; kolory HEX wielkimi literami.
- Tekst: treść w `characters`; wielkość przez `fontSize` (nie `resize` — on tylko zmienia ramkę i
  ustawia `growType="fixed"`; po `resize` przywróć `growType = "auto-width"`/`"auto-height"`).
  Kroje: `penpot.fonts.findByName("Inter").variants`, `font.applyToText(text, wariant)`.
- Układy: `board.addFlexLayout()` → `board.flex.dir/rowGap/columnGap/…`; **na planszy, która ma już
  dzieci, użyj `penpotUtils.addFlexLayout(board, "column")`** (inaczej kolejność dzieci się pomiesza).
  Dzieci w układzie pozycjonuje układ — zmieniaj odstępy (`rowGap`, padding), nie `x/y`;
  `horizontalSizing/verticalSizing = "auto"` gdy kontener ma rosnąć z treścią.
- Biblioteka: `penpot.library.local.colors/typographies/components`, `createColor()`; zewnętrzne:
  `penpot.library.connected`.
- Tokeny: `const t = penpot.library.local.tokens; const s = t.addSet({name: "marka"});
  if (!s.active) s.toggleActive(); s.addToken({type: "color", name: "color.primary", value: "#7C5CFF"});`
  potem `shape.applyToken(token, ["fill"])` (asynchronicznie). Referencje: `value: "{color.primary}"`.
- Zaznaczenie użytkownika: `penpot.selection`; bieżąca strona: `penpot.currentPage`, korzeń `page.root`.

Szkielet typowego zadania („zbuduj kartę produktu w układzie flex”):
```js
const b = penpot.createBoard(); b.name = "Karta produktu"; b.resize(360, 10);
b.fills = [{ fillColor: "#FFFFFF", fillOpacity: 1 }];
const f = b.addFlexLayout(); f.dir = "column"; f.rowGap = 12;
f.verticalPadding = 24; f.horizontalPadding = 24; f.verticalSizing = "auto";
const tytul = penpot.createText("Nazwa produktu"); tytul.fontSize = 24; b.appendChild(tytul);
await penpot.waitForLayoutUpdate();
return { id: b.id, wys: b.height };
```
Sygnatury potwierdzone w `penpot_api_info` (02.10.2026): `createBoard(): Board`, `createText(text): Text | null`
(sprawdzaj `null`), `FlexLayout.verticalSizing: "fill" | "auto" | "fix"`, `rowGap`, `verticalPadding`.
`waitForLayoutUpdate` opisuje `high_level_overview` (nie ma go w typie `Penpot` — jest dodawane przez środowisko wtyczki).

## Praca w cudzym projekcie

1. Najpierw **czytaj**: struktura strony, nazwy plansz, biblioteka kolorów/typografii, tokeny
   (`penpotUtils.tokenOverview()`). Zwracaj zwięzłe podsumowania, nie całe drzewa.
2. Zmieniaj **na kopii lub nowej planszy**, dopóki człowiek nie zaakceptuje; nazywaj elementy
   semantycznie („Przycisk/Główny”, nie „Rectangle 12”).
3. Używaj kolorów i typografii **z biblioteki/tokenów** projektu, nie wpisanych na sztywno —
   inaczej projekt traci spójność. Brakuje wartości → zapytaj, nie zgaduj (zasada z dokumentacji serwera).
4. Po każdej zmianie **obejrzyj wynik**: `export_shape` (PNG) i porównaj z intencją; sprawdź kontrast
   tekstu (`apca-kontrast`).
5. Duże operacje dziel na kroki i zapisuj stan w `storage` — jedno wywołanie ma limit czasu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `references/kod-plugin-api.md`
