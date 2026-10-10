---
name: inkscape-mcp
description: "Serwer MCP operacji Inkscape bez okna (inkscape-mcp, FastMCP, 18 narzędzi z parametrem operation): analiza i walidacja SVG, podgląd PNG, tekst na krzywe, łączenie ścieżek, dopasowanie płótna do rysunku, eksport DXF, warstwy i animacja SVG — jako narzędzia klienta AI. Używaj, gdy agent pracuje na SVG przez MCP i potrzebuje kontroli pliku albo pojedynczej operacji Inkscape, także gdy użytkownik nie wymienia MCP. Uwaga: apply_boolean i trace_image zgłaszają sukces, a pliku nie tworzą — boolean rób w inkscape --actions, trasowanie w vtracer lub potrace. Seria operacji, eksport logo i druk: inkscape (CLI)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie jako serwer MCP stdio (nakładka czyści DISPLAY); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0573
  program: inkscape-mcp
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "pakiet 2.7.0 (serwer 3.4.7, Inkscape 1.4.3)"
---

# inkscape-mcp — operacje Inkscape jako narzędzia MCP

Serwer wystawia Inkscape 1.4.3 (wywoływany w tle bez okna) jako narzędzia MCP. Narzędzia grupują
operacje w parametrze `operation`; dozwolone wartości wypisuje błąd walidacji. Odpowiedź zawsze ma
`"success"`, ale **nie każda operacja zapisująca naprawdę tworzy plik** — sukces sprawdzaj plikiem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `inkscape-mcp` (stdio; `--mode stdio\|http\|dual`), `serverInfo`: `Inkscape MCP Server 3.4.7`, 18 narzędzi |
| nakładka | czyści `DISPLAY` — z odziedziczonym wspólnym ekranem wywołania kończyły się po 30 s |
| ścieżki | zawsze bezwzględne (serwer ma inny katalog roboczy) |

| Operacja | Wynik próby |
|---|---|
| `inkscape_validation` / `check_viewbox`, `inkscape_analysis` / `dimensions` | poprawne dane (wymiary rysunku, nie płótna) |
| `inkscape_render` / `export_preview` | PNG powstaje |
| `inkscape_vector` / `text_to_path` | plik bez `<text>` |
| `inkscape_vector` / `path_combine`, `fit_canvas_to_drawing`, `export_dxf` | pliki powstają |
| `inkscape_vector` / `apply_boolean` | `success:true`, **pliku nie ma** |
| `inkscape_vector` / `trace_image` | `success:true`, **pliku nie ma** |
| `generate_svg`, `llm_ops`, `agentic_*`, `inkscape_fleet` | zakładają zewnętrzne modele i usługi — nie używaj |

Zamiast fałszywych operacji: boolean — `inkscape plik.svg --actions="select-by-id:a,b;path-union;export-filename:wynik.svg;export-do"`
(skill `inkscape`); trasowanie — `vtracer` (kolor), `potrace` (jeden kolor), `autotrace -centerline` (linia).

## Przepisy

Plik próbny `assets/proba.svg`: dwa nakładające się prostokąty `r1`, `r2` i napis „Żó”.

### 1. Lista narzędzi

```bash przepis
MCP_LIMIT_S=120 python3 "$SKILL_DIR/scripts/mcp-stdio.py" inkscape-mcp lista | head -2
# oczekiwane: serwer: Inkscape MCP Server 3.4.7
# oczekiwane: narzędzi: 18
```

### 2. Tekst na krzywe i płótno dopasowane do rysunku

```bash przepis
# limit: 300
cp "$SKILL_DIR/assets/proba.svg" a.svg
MCP_LIMIT_S=200 python3 "$SKILL_DIR/scripts/mcp-stdio.py" inkscape-mcp wywolaj \
  inkscape_vector "{\"operation\":\"text_to_path\",\"input_path\":\"$PWD/a.svg\",\"output_path\":\"$PWD/krzywe.svg\"}" \
  inkscape_vector "{\"operation\":\"fit_canvas_to_drawing\",\"input_path\":\"$PWD/krzywe.svg\",\"output_path\":\"$PWD/przyciete.svg\"}" > wynik.txt
echo "text w krzywe.svg: $(grep -c '<text' krzywe.svg || true)"
grep -o 'viewBox="[^"]*"' przyciete.svg
# oczekiwane: text w krzywe.svg: 0
# oczekiwane: viewBox="0 0
```

### 3. Fałszywy sukces operacji logicznej

```bash przepis
# limit: 300
cp "$SKILL_DIR/assets/proba.svg" a.svg
MCP_LIMIT_S=200 python3 "$SKILL_DIR/scripts/mcp-stdio.py" inkscape-mcp wywolaj \
  inkscape_vector "{\"operation\":\"apply_boolean\",\"input_path\":\"$PWD/a.svg\",\"output_path\":\"$PWD/suma.svg\",\"object_ids\":[\"r1\",\"r2\"],\"operation_type\":\"union\"}" \
  | grep -o '"success":true' | head -1
test -e suma.svg && echo "plik jest" || echo "pliku brak mimo sukcesu"
# oczekiwane: "success":true
# oczekiwane: pliku brak mimo sukcesu
```

Po każdej operacji zapisującej sprawdzaj plik (`test -s`, `grep`, render `resvg`), nie pole `success`.

## Pułapki

- Pierwsze wywołanie trwa kilka sekund (start Inkscape); seria operacji w jednej sesji jest szybsza
  niż osobne procesy.
- `dimensions` zwraca obwiednię rysunku, nie płótna (plik 200×100 z prostokątami daje 130×80).
- Brakujący plik: `success:false`, `FileNotFoundError`, serwer działa dalej.
- Baner FastMCP i komunikaty idą na stderr (`mcp-stderr.log`), stdout zawiera tylko JSON-RPC.
- W kliencie AI: `claude mcp add inkscape -- /danaco-nexus/danaco-programs/bin/inkscape-mcp`.

## Pliki paczki

- `scripts/mcp-stdio.py` — klient MCP po stdio (`lista`, `wywolaj` w jednej sesji); sięgnij przy pracy
  bez klienta AI i przy sprawdzaniu, które operacje naprawdę działają.
- `assets/proba.svg` — plik próbny z dwoma prostokątami i napisem (przepisy 2–3).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape-mcp` · danaco-id-0573 · plik `SKILL.md`
