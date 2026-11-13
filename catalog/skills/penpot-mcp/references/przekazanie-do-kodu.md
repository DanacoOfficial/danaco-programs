---
skill: penpot-mcp
danaco-id: danaco-id-0589
program: penpot-mcp
plik: references/przekazanie-do-kodu.md
temat: "Od pliku Penpot do kodu: tokeny, struktura, odesłania do shadcn, tailwindcss, python-ocena i playwright"
---

# Przekazanie do kodu

Kiedy czytać ten plik: gdy zlecenie obejmuje wdrożenie makiety. Ta paczka kończy się na pliku `.penpot` i eksportach. Wdrożenie prowadzą gotowe paczki,
tu tylko to, co z Penpota przechodzi do nich bez straty.

| Co przechodzi | Jak | Dokąd |
|---|---|---|
| paleta i odstępy | `penpot.library.local.tokens` odczytane `execute_code` (nazwy i wartości) → plik tokenów DTCG → `style-dictionary` | zmienne CSS i motyw |
| motyw komponentów React | wartości kolorów ról wpisujesz do `src/index.css` (`:root`, `@theme inline`) | paczka `shadcn` (`references/themes-and-tokens.md`, `kontrast-tokenow.py`) |
| układ (flex, odstępy) | plansza flex `column` z `gap: 24` to `flex flex-col gap-6` | paczka `tailwindcss` (skala odstępów i pisma) |
| komponenty | nazwy ścieżek (`Znacznik statusu/Pilna`) są nazwami komponentów i wariantów w kodzie | `shadcn`: dobór komponentów |
| obrazy i ikony | `export_shape` w SVG lub PNG | `ikony-eksport`, `svgo` |
| ocena wdrożenia | zrzut strony w 1280 i 390, porównanie z eksportem z Penpota | `playwright` (`ocena-wizualna.mjs`), `python-ocena` (`regresja-wizualna.py`) |

## Kolejność

1. Eksport PNG planszy z Penpota to **wzorzec**; zapisz go w projekcie obok kodu.
2. Wdrożenie według `shadcn` lub `tailwindcss`, z tokenami z kroku wyżej, bez wartości wpisywanych „na oko”.
3. Zrzut wdrożenia w tej samej szerokości (`playwright`), porównanie obok wzorca (`python-ocena`: `regresja-wizualna.py`) i oglądanie obu obrazów.
4. Różnice kolorów i odstępów poprawiasz w tokenach, nie w pojedynczych klasach.

Klient ma Figmę zamiast Penpota: `figma-mcp`. Szkic bez pliku: `excalidraw-mcp`. Diagram: `drawio`, `mermaid`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `references/przekazanie-do-kodu.md`
