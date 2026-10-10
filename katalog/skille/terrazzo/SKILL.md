---
name: terrazzo
description: "Waliduje i buduje tokeny projektowe w standardzie DTCG (W3C Design Tokens) programem Terrazzo 2.7.1 z wtyczkami CSS, JS z typami, Sass i Tailwind: aliasy, tryby jasny i ciemny oraz marki z selektorami, reguły jakości (kontrast WCAG, nazewnictwo, wymagane tryby) z kodem 1, formatowanie, import zmiennych z Figmy. Używaj zawsze, gdy pada tokens.json, design tokens, DTCG, zmienne CSS z palety marki, tryb ciemny ze zmiennych, white-label dla kilku marek albo kontrola tokenów od projektanta przed wdrożeniem."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (Node, wtyczki w TERRAZZO_WTYCZKI); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0615
  program: terrazzo
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "2.7.1"
---

# terrazzo — tokeny projektowe DTCG

Tokeny to nazwane decyzje projektowe (kolor marki, odstęp, krój, cień) w jednym pliku `tokens.json`
zgodnym z DTCG. Terrazzo sprawdza je (składnia, aliasy, reguły jakości) i buduje pliki dla platform:
zmienne CSS z trybami, moduł JS z typami, Sass, motyw Tailwind. Zmiana koloru marki to zmiana jednej
wartości w źródle, nigdy w wygenerowanym CSS.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `terrazzo` → `node …/grafika/terrazzo/program/node_modules/@terrazzo/cli/bin/cli.js` |
| wersja | 2.7.1, wtyczki `plugin-css`, `plugin-js`, `plugin-sass`, `plugin-tailwind` 2.7.1 |
| wtyczki w konfiguracji | `TERRAZZO_WTYCZKI` (ustawia nakładka) — projekt nie potrzebuje `node_modules` |
| konfiguracja | domyślnie `./terrazzo.config.*` z katalogu bieżącego (także `.mjs`), inna przez `-c` |
| czas | milisekundy na budowę, ok. 0,5 s startu Node |

Kiedy co innego: formaty Android i iOS, stary format bez `$`, własne transformacje — `style-dictionary`;
skala kolorów z koloru marki — `okolors`, `pastel`; kontrast APCA — `apca-kontrast`; odczyt projektu
Figmy — `figma-mcp`; plik marki dla Pythona i Quarto — `python-brand-yml`.

## Polecenia

| Polecenie | Działanie |
|---|---|
| `terrazzo check [plik]` | parser, aliasy i reguły lint z konfiguracji; kod 1 przy błędzie |
| `terrazzo build [-c plik] [-w] [--no-lint]` | pliki wtyczek do `outDir` |
| `terrazzo format plik -o wynik.json` | porządek pliku (pomoc pokazuje `--o`, które kończy się błędem Node) |
| `terrazzo init` | startowy `tokens.json` |
| `terrazzo import URL -o tokens.json` | zmienne i style z Figmy (wymaga `FIGMA_ACCESS_TOKEN`) |
| `terrazzo lab` | edytor WWW — tylko 127.0.0.1 przez tunel, na czas pracy człowieka |

## Przepisy

Przepisy tworzą pliki tokenów same; `assets/terrazzo.config.mjs` to wzór konfiguracji z trybem ciemnym,
modułem JS i regułami nazewnictwa oraz kontrastu AA dla pary `color.tekst` / `color.tlo`.

### Zmienne CSS z trybem ciemnym i moduł JS

```bash przepis
cp "$SKILL_DIR/assets/terrazzo.config.mjs" .
printf '%s' '{"color":{"$type":"color","marka":{"$value":{"colorSpace":"srgb","components":[0.294,0.231,1]}},"tlo":{"$value":{"colorSpace":"srgb","components":[1,1,1]},"$extensions":{"mode":{"jasny":{"colorSpace":"srgb","components":[1,1,1]},"ciemny":{"colorSpace":"srgb","components":[0.07,0.067,0.165]}}}},"tekst":{"$value":{"colorSpace":"srgb","components":[0.07,0.067,0.165]}},"akcent":{"$value":"{color.marka}"}}}' > tokens.json
terrazzo build > build.log 2>&1
cat dist/tokens.css; ls dist
# oczekiwane: --color-akcent: var(--color-marka);
# oczekiwane: @media (prefers-color-scheme: dark)
# oczekiwane: index.d.ts
```

### Alias do nieistniejącego tokenu kończy się kodem 1

```bash przepis
printf '%s' '{"color":{"$type":"color","a":{"$value":"{color.brak}"}}}' > tokens.json
terrazzo check tokens.json > wynik.txt 2>&1 || echo "kod=$?"
cat wynik.txt
# oczekiwane: Could not resolve alias {color.brak}
# oczekiwane: kod=1
```

### Zbyt niski kontrast zatrzymuje kontrolę

```bash przepis
cp "$SKILL_DIR/assets/terrazzo.config.mjs" .
printf '%s' '{"color":{"$type":"color","tekst":{"$value":{"colorSpace":"srgb","components":[0.73,0.73,0.73]}},"tlo":{"$value":{"colorSpace":"srgb","components":[1,1,1]}}}}' > tokens.json
terrazzo check > wynik.txt 2>&1 || echo "kod=$?"
cat wynik.txt
# oczekiwane: lint:a11y/min-contrast: Pair 1 failed; expected 4.5
# oczekiwane: kod=1
```

### Błędne wartości przechodzą kontrolę bez reguł

```bash przepis
printf '%s' '{"color":{"$type":"color","a":{"$value":"nie-kolor"}},"space":{"$type":"dimension","s":{"$value":"abc"}}}' > tokens.json
terrazzo check tokens.json > wynik.txt 2>&1; echo "kod=$?"
cat wynik.txt
# oczekiwane: No errors
# oczekiwane: kod=0
```

Parser zgłasza tylko ostrzeżenie o zapisie tekstowym koloru. Wartości sprawdzają dopiero reguły
`core/valid-color`, `core/valid-dimension` w konfiguracji — w CI zawsze uruchamiaj `check` z regułami.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No config file found` przy `build` | brak `terrazzo.config.*` | `assets/terrazzo.config.mjs` |
| `Cannot find package '@terrazzo/plugin-css'` | import po nazwie pakietu | import ze ścieżki `TERRAZZO_WTYCZKI` |
| `The above dynamic import cannot be analyzed by Vite` | import bez komentarza | `import(/* @vite-ignore */ …)` |
| `Unknown option '--o'` | opcja z pomocy | `-o` |
| `Token color.tekst does not exist` przy cudzym pliku | w katalogu leży konfiguracja z regułami innego zestawu | `-c` z właściwą konfiguracją albo inny katalog |
| kontrast „OK”, tryb ciemny nieczytelny | `a11y/min-contrast` liczy tylko `$value` | osobna kontrola trybu (`references/konfiguracja.md`) |
| kod wyjścia 0 mimo błędów w potoku | `terrazzo check … \| tail` | kod sprawdzaj bez potoku |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [assets/terrazzo.config.mjs](assets/terrazzo.config.mjs) | na starcie projektu: wzór konfiguracji (CSS z trybem ciemnym, JS, reguły nazewnictwa i kontrastu) |
| [references/format-dtcg.md](references/format-dtcg.md) | gdy piszesz `tokens.json`: typy, aliasy, tryby, tokeny złożone, nazewnictwo, migracja ze Style Dictionary |
| [references/konfiguracja.md](references/konfiguracja.md) | gdy dodajesz Sass, Tailwind, marki, reguły lint, import z Figmy, watch albo kontrolę w CI |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `terrazzo` · danaco-id-0615 · plik `SKILL.md`
