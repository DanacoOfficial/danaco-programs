---
name: tailwindcss-language-server
description: "Serwer języka Tailwind CSS (LSP po stdio, @tailwindcss/language-server 0.16.0 z wbudowanym tailwindcss 4.1.18): podpowiedzi klas w HTML, JSX, Vue i CSS, podgląd wygenerowanego CSS pod kursorem z kolorem w oklch i hex, diagnostyka konfliktów klas (cssConflict, np. px-2 i px-4), wykrywanie projektu po CSS z @import \"tailwindcss\" albo tailwind.config. Skrypt paczki lsp-klient.py zadaje serwerowi pytania z wiersza poleceń (diagnostyka, hover, completion). Używaj zawsze, gdy edytor albo agent potrzebuje LSP dla Tailwinda, trzeba znaleźć sprzeczne klasy w szablonach, sprawdzić, jaki CSS daje klasa, albo uruchomić tailwindcss-language-server --stdio, także gdy użytkownik nie wymienia serwera. Zwykły CSS obsługuje css-language-server, sortowanie klas prettier z wtyczką Tailwind."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0895
  program: tailwindcss-language-server
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.16.0"
---

# tailwindcss-language-server

Serwer LSP rozszerzenia Tailwind CSS IntelliSense bez edytora. Po `initialize` szuka w katalogu
roboczym projektów Tailwinda; dopiero gdy jakiś znajdzie, podpowiada klasy i zgłasza konflikty.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/tailwindcss-language-server` → `node …/@tailwindcss/language-server/bin/tailwindcss-language-server` |
| wersja | 0.16.0; bez `tailwindcss` w projekcie używa wbudowanego v4.1.18 (log `Using bundled version`) |
| start | wyłącznie `--stdio`; `--version` i `--help` kończą się śladem błędu JavaScript |
| czas | inicjalizacja projektu kilka sekund — diagnostyka po ok. 8 s od startu |
| klient w paczce | `scripts/lsp-klient.py` |

## Kiedy tailwindcss-language-server, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| podpowiedzi klas, podgląd CSS klasy, konflikty klas | `tailwindcss-language-server` |
| diagnostyka zwykłego CSS (właściwości, składnia) | `css-language-server` |
| sortowanie i formatowanie klas w plikach | `prettier` z `prettier-plugin-tailwindcss` w projekcie |
| budowa CSS z klas | `tailwindcss` (CLI) albo `vite` |
| lint stylów jako kontrola w CI | `stylelint` |

## Zasady pracy

1. Projekt musi być rozpoznawalny: plik CSS z `@import "tailwindcss"` (v4) albo `tailwind.config.*`
   (v3) w katalogu roboczym klienta. Bez tego serwer milczy — zero diagnostyk to wtedy brak projektu,
   nie czysty kod.
2. Czekaj na inicjalizację: w skrypcie paczki `--czekaj 10`; edytor dostaje diagnostykę po zbudowaniu
   projektu.
3. Klient bez obserwacji plików dostaje komunikat `Your LSP client does not support watching files`
   — serwer sam włącza wbudowany watcher, to nie błąd.
4. Konflikty klas (`cssConflict`) są ostrzeżeniami; nieznana klasa w `@apply` w v4 nie jest
   zgłaszana — budowa CSS (`tailwindcss`, `vite build`) jest ostateczną kontrolą.

## Przepisy

### Konflikty klas w HTML i JSX

```bash przepis
printf '@import "tailwindcss";\n' > app.css
printf '<div class="px-2 px-4 text-red-500"></div>\n' > index.html
printf 'export const A = () => <div className="mt-2 mt-4 flex">x</div>;\n' > a.jsx
python3 "$SKILL_DIR/scripts/lsp-klient.py" --czekaj 10 diagnostyka index.html -- tailwindcss-language-server --stdio
python3 "$SKILL_DIR/scripts/lsp-klient.py" --czekaj 10 diagnostyka a.jsx -- tailwindcss-language-server --stdio
# oczekiwane: index.html:1:13: ostrzeżenie [tailwindcss:cssConflict] 'px-2' applies the same CSS properties as 'px-4'.
# oczekiwane: a.jsx:1:40: ostrzeżenie [tailwindcss:cssConflict] 'mt-2' applies the same CSS properties as 'mt-4'.
# limit: 120
```

### Podgląd CSS klasy i podpowiedzi

```bash przepis
printf '@import "tailwindcss";\n' > app.css
printf '<div class="text-red-500"></div>\n<p class="bg-"></p>\n' > index.html
python3 "$SKILL_DIR/scripts/lsp-klient.py" --czekaj 10 hover index.html 1 16 -- tailwindcss-language-server --stdio
python3 "$SKILL_DIR/scripts/lsp-klient.py" --czekaj 10 --filtr bg-red --limit 2 completion index.html 2 14 -- tailwindcss-language-server --stdio
# oczekiwane: color: var(--color-red-500) /* oklch(63.7% 0.237 25.331) = #fb2c36 */;
# oczekiwane: bg-red-50
# limit: 120
```

Hover pokazuje dokładny CSS klasy z kolorem w oklch i hex — szybki sposób sprawdzenia, co naprawdę
robi klasa w wersji 4.

### Bez projektu Tailwinda serwer milczy

```bash przepis
printf '<div class="px-2 px-4"></div>\n' > index.html
python3 "$SKILL_DIR/scripts/lsp-klient.py" --czekaj 8 diagnostyka index.html -- tailwindcss-language-server --stdio
# oczekiwane: diagnostyk: 0
# limit: 120
```

Ten sam plik w katalogu z `app.css` (`@import "tailwindcss"`) daje dwa ostrzeżenia `cssConflict`.

## Konfiguracja klienta

Polecenie `tailwindcss-language-server --stdio`, języki `html`, `javascriptreact`, `typescriptreact`,
`vue`, `svelte`, `css`. Ustawienia sekcji `tailwindCSS` w `workspace/configuration`, np.
`{"tailwindCSS": {"lint": {"cssConflict": "error"}, "classAttributes": ["class", "className", "ngClass"]}}`
— w skrypcie opcją `--ustawienia`. Klasy w funkcjach (`clsx`, `cva`) wymagają
`tailwindCSS.experimental.classRegex`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zero podpowiedzi i diagnostyk | brak CSS z `@import "tailwindcss"` albo `tailwind.config.*` | uruchom w katalogu projektu |
| pierwsza diagnostyka pusta | projekt jeszcze się buduje | dłuższe czekanie (`--czekaj 10`) |
| `--version` daje ślad błędu | serwer nie ma opcji informacyjnych | `jq -r .version …/@tailwindcss/language-server/package.json` |
| klasy w `clsx()` bez podpowiedzi | atrybuty spoza `classAttributes` | `experimental.classRegex` |
| inna wersja Tailwinda niż w projekcie | brak `node_modules/tailwindcss` | `npm install` w projekcie — serwer weźmie wersję projektu |

## Pliki paczki

- `scripts/lsp-klient.py [opcje] AKCJA PLIK [LINIA KOLUMNA [NOWA_NAZWA]] -- SERWER …` — uruchom, gdy
  trzeba zadać serwerowi jedno pytanie z wiersza poleceń: `capabilities`, `diagnostyka` (kod 1 przy
  błędach), `hover`, `completion` (`--filtr`, `--limit`), `definition`, `references`; `--ustawienia
  JSON` odpowiada na `workspace/configuration`, `--otworz PLIK` otwiera dodatkowe pliki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss-language-server` · danaco-id-0895 · plik `SKILL.md`
