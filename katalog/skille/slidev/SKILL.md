---
name: slidev
description: "Buduje prezentacje z Markdown na Vue i Vite (Slidev 53): animacje krokowe v-click, komponenty Vue, podświetlany kod, notatki i tryb prezentera; eksport do PDF (także z każdym kliknięciem osobno), PNG, PPTX, notatek do PDF oraz statycznej strony SPA do wdrożenia; serwer MCP do edycji slajdów przez agenta. Używaj zawsze, gdy pada: prezentacja z animacjami, slajdy z kodem na żywo, prezentacja jako strona internetowa, notatki prowadzącego, tryb prezentera, slajdy dla programistów. Proste slajdy tekstowe w kolorach marki szybciej zrobi marp, edytowalny PPTX python-pptx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (Node, Vite, Chrome bez okna, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0453
  program: slidev
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "53.0.0"
---

# slidev

Slidev traktuje plik `slides.md` jak aplikację Vue: każdy slajd może mieć komponenty, animacje
kliknięć (`<v-click>`), kod z podświetlaniem Shiki i notatki prowadzącego. Eksport do PDF, PNG
i PPTX robi Chrome bez okna, a `slidev build` daje statyczną stronę gotową do wdrożenia.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/slidev` → `dokumenty/slidev/program/node_modules/.bin/slidev` |
| wersja | 53.0.0, motyw `@slidev/theme-default`, silnik CSS UnoCSS |
| czas | eksport PDF 2 slajdów: 11 s; `build`: 8,5 s (40 plików w `dist/`) |
| format slajdu | w PDF 735 × 414 pt (16:9) |
| zapis obok slajdów | nakładka tworzy `vite.config.mjs` (gdy go brak), Vite zakłada `node_modules/.vite-slidev` |

## Polecenia

| Polecenie | Działanie |
|---|---|
| `slidev export slides.md --output w.pdf` | PDF, po jednej stronie na slajd |
| `… --with-clicks` | osobna strona dla każdego kroku `v-click` |
| `… --format png --output katalog` | PNG każdego slajdu (`1.png`, `2.png`…) |
| `… --format pptx --output w.pptx` | PPTX ze slajdów jako obrazów |
| `slidev export-notes slides.md --output n.pdf` | notatki prowadzącego do PDF |
| `slidev build slides.md --out dist` | statyczna strona SPA (`index.html`, `assets/`, `404.html`, `_redirects`) |
| `slidev format slides.md` | porządkuje plik (puste wiersze, podwójne separatory) |
| `slidev theme eject` | kopiuje motyw do projektu do pełnej edycji |
| `slidev mcp slides.md` | serwer MCP po stdio: agent czyta i zmienia slajdy |
| `slidev slides.md` | serwer podglądu z trybem prezentera (`/presenter`) |

Uruchamiaj z `env -u DISPLAY`. Komunikaty „Try the new browser exporter” i „Failed to patch
FloatingVue” na wyjściu nie przerywają eksportu — o wyniku świadczy „exported to” i plik.

## Marp czy slidev

Slidev wybieraj, gdy potrzebne są animacje kroków, komponenty, kod na żywo, tryb prezentera albo
strona WWW prezentacji. Do prostych slajdów tekstowych w kolorach marki szybszy i lżejszy jest
`marp` (3 s zamiast 11 s, jeden plik zamiast pakietu JS). PPTX z edytowalnym tekstem — `python-pptx`.

## Przepisy

### Eksport do PDF, także z każdym kliknięciem

```bash przepis
printf -- '---\ntitle: Test\n---\n\n# Koszt spadł o 18%%\n\nZażółć gęślą jaźń\n\n---\n\n## Drugi\n\n<v-click>\n\n- punkt\n\n</v-click>\n\n<!--\nNotatka prowadzącego\n-->\n' > slides.md
env -u DISPLAY slidev export slides.md --output prezentacja.pdf 2>&1 | grep -o 'exported to.*'
pdfinfo prezentacja.pdf | grep -E 'Pages|Page size'
env -u DISPLAY slidev export slides.md --with-clicks --output klikniecia.pdf > /dev/null 2>&1
pdfinfo klikniecia.pdf | grep Pages
# oczekiwane: exported to
# oczekiwane: Pages:           2
# oczekiwane: 735.12 x 414 pts
# oczekiwane: Pages:           3
# limit: 600
```

### Notatki prowadzącego i PNG slajdów

```bash przepis
printf -- '# Slajd\n\n<!--\nNotatka: zacznij od pytania do sali\n-->\n\n---\n\n# Drugi\n' > slides.md
env -u DISPLAY slidev export-notes slides.md --output notatki.pdf > /dev/null 2>&1
pdftotext notatki.pdf - | grep -o 'zacznij od pytania'
env -u DISPLAY slidev export slides.md --format png --output png > /dev/null 2>&1
ls png
# oczekiwane: zacznij od pytania
# oczekiwane: 1.png
# oczekiwane: 2.png
# limit: 600
```

Notatką jest komentarz HTML na końcu slajdu — widać go w trybie prezentera, nie na slajdzie.

### Strona WWW prezentacji

```bash przepis
printf -- '# Prezentacja online\n\n---\n\n# Drugi slajd\n' > slides.md
env -u DISPLAY slidev build slides.md --out dist > /dev/null 2>&1
ls dist
# oczekiwane: index.html
# oczekiwane: assets
# oczekiwane: 404.html
# limit: 600
```

Katalog `dist/` wdrażasz jako statyczną stronę (np. `caddy`); `_redirects` obsługuje Netlify.
Bundle ma dziesiątki plików i setki KB JavaScriptu nawet dla dwóch slajdów.

## Składnia, która się przydaje

- Nagłówek pierwszego slajdu (YAML) ustawia całość: `title`, `theme`, `transition`, `fonts`.
- `layout: center`, `layout: two-cols` (z `::right::`) w nagłówku slajdu zmieniają układ.
- `<v-click>…</v-click>` albo `v-clicks` na liście — elementy pojawiają się po kolei.
- Blok kodu z `{2,3}` po nazwie języka podświetla wiersze; `{1|2-3|all}` — krokami.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| w katalogu slajdów pojawia się `vite.config.mjs` i `node_modules/` | nakładka i pamięć podręczna Vite | trzymaj slajdy w katalogu projektu, dopisz `node_modules/` do `.gitignore` |
| „Failed to patch FloatingVue” na wyjściu | komunikat klienta Slidev | nieszkodliwy, sprawdź plik wyniku |
| PDF ma mniej stron niż kroków animacji | domyślnie jedna strona na slajd | `--with-clicks` |
| PPTX bez edytowalnego tekstu | slajdy eksportowane jako obrazy | `python-pptx` |
| zawieszony eksport | Chrome łączy się ze wspólnym ekranem | `env -u DISPLAY` |
| długi eksport | start Vite i Chrome przy każdym wywołaniu | jeden plik ze wszystkimi slajdami zamiast wielu wywołań |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `slidev` · danaco-id-0453 · plik `SKILL.md`
