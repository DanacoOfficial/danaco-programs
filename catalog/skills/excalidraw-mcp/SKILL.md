---
name: excalidraw-mcp
description: "Serwer MCP żywej kanwy Excalidraw (mcp-excalidraw-server 2.0.0, 26 narzędzi): agent tworzy i układa elementy schematu, przepływu albo makiety low-fi (prostokąty z etykietą, strzałki dociągane do kształtów, grupy, wyrównanie), opisuje scenę tekstowo i zapisuje ją jako plik .excalidraw, który excalidraw-eksport zamienia na PNG lub SVG. Używaj, gdy agent ma narysować szkic procesu, architektury albo ekranu do omówienia z klientem i scena ma być edytowalna w Excalidraw — także gdy użytkownik nie wymienia MCP. Obraz wprost z kanwy i konwersja Mermaid wymagają przeglądarki; diagram z tekstu z automatycznym układem: d2, mmdc, dot."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie jako serwer MCP stdio; backend kanwy na porcie z PORT i EXPRESS_SERVER_URL"
metadata:
  danaco-id: danaco-id-0552
  program: excalidraw-mcp
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "2.0.0"
---

# excalidraw-mcp — kanwa Excalidraw dla agenta

Serwer MCP mówi JSON-RPC po stdio i przy pierwszym połączeniu sam uruchamia backend kanwy (Node,
Express). Elementy żyją w backendzie, więc kolejne wywołania w jednej sesji budują jedną scenę.
Obraz z kanwy rysuje dopiero frontend w przeglądarce — na serwerze bez przeglądarki scenę zapisuje
się do `.excalidraw` i renderuje programem `excalidraw-eksport`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `excalidraw-mcp` (stdio), `serverInfo`: `mcp-excalidraw-server 2.0.0`, 26 narzędzi |
| backend kanwy | startuje sam, domyślnie `127.0.0.1:3000`; **zostaje po zakończeniu sesji** |
| porty | `PORT`, `HOST`, `EXPRESS_SERVER_URL` — ustawiaj zawsze, żeby nie zająć 3000 |
| bez przeglądarki | działa tworzenie, zmiana, opis i zapis sceny; `export_to_image`, `get_canvas_screenshot`, `create_from_mermaid` zwracają „No frontend client connected” |

W kliencie AI (Danaco Code CLI): `{"command": "/danaco-nexus/danaco-programs/bin/excalidraw-mcp",
"env": {"PORT": "…", "HOST": "127.0.0.1", "EXPRESS_SERVER_URL": "http://127.0.0.1:…"}}`. Gdy narzędzia
są już podłączone w sesji jako `mcp__excalidraw__*`, nie uruchamiaj drugiej instancji.

## Narzędzia, z których korzystasz najczęściej

| Narzędzie | Działanie |
|---|---|
| `clear_canvas` | czyści scenę (zacznij od niego — backend pamięta poprzednie elementy) |
| `batch_create_elements` | wiele elementów naraz; `text` w kształcie staje się etykietą, strzałka z `startElementId`/`endElementId` dociąga się do krawędzi |
| `update_element`, `delete_element`, `group_elements`, `align_elements`, `distribute_elements` | edycja i układ |
| `describe_scene` | tekstowy opis geometrii — samokontrola układu bez obrazu |
| `export_scene` | zapis `.excalidraw` pod ścieżką bezwzględną `filePath` |

## Przepisy

Skrypt `scripts/mcp-stdio.py` wysyła kilka wywołań w jednej sesji; po pracy przepis zatrzymuje backend
po numerze procesu z `ss`.

### 1. Lista narzędzi na wolnym porcie

```bash przepis
export PORT=$((20000 + RANDOM % 20000)) HOST=127.0.0.1
export EXPRESS_SERVER_URL=http://127.0.0.1:$PORT
python3 "$SKILL_DIR/scripts/mcp-stdio.py" excalidraw-mcp lista | head -2
sleep 1; kill $(ss -ltnp | grep ":$PORT " | grep -o 'pid=[0-9]*' | cut -d= -f2 | sort -u) 2>/dev/null || true
# oczekiwane: serwer: mcp-excalidraw-server 2.0.0
# oczekiwane: narzędzi: 26
```

### 2. Schemat procesu: elementy, zapis sceny, obraz

```bash przepis
export PORT=$((20000 + RANDOM % 20000)) HOST=127.0.0.1
export EXPRESS_SERVER_URL=http://127.0.0.1:$PORT
python3 "$SKILL_DIR/scripts/mcp-stdio.py" excalidraw-mcp wywolaj clear_canvas '{}' \
  batch_create_elements '{"elements":[
    {"id":"a","type":"rectangle","x":0,"y":0,"width":200,"height":80,"backgroundColor":"#a5d8ff","text":"Zamówienie"},
    {"id":"b","type":"rectangle","x":320,"y":0,"width":200,"height":80,"backgroundColor":"#b2f2bb","text":"Wysyłka"},
    {"id":"s","type":"arrow","x":200,"y":40,"startElementId":"a","endElementId":"b","endArrowhead":"arrow"}]}' \
  export_scene "{\"filePath\":\"$PWD/proces.excalidraw\"}" | grep -E 'elements created|Scene exported'
env -u DISPLAY excalidraw-eksport proces.excalidraw -o proces.png --skala 2 2>/dev/null
magick identify -format '%wx%h\n' proces.png
sleep 1; kill $(ss -ltnp | grep ":$PORT " | grep -o 'pid=[0-9]*' | cut -d= -f2 | sort -u) 2>/dev/null || true
# oczekiwane: 3 elements created successfully
# oczekiwane: Scene exported
# oczekiwane: 1136x256
```

Strzałka sama przesuwa początek do krawędzi kształtu (x 200 → 208). Obraz obejrzyj (Read na PNG) przed
oddaniem.

### 3. Obraz wprost z kanwy wymaga przeglądarki

```bash przepis
export PORT=$((20000 + RANDOM % 20000)) HOST=127.0.0.1
export EXPRESS_SERVER_URL=http://127.0.0.1:$PORT
python3 "$SKILL_DIR/scripts/mcp-stdio.py" excalidraw-mcp wywolaj export_to_image '{"format":"png"}' || echo "kod=$?"
sleep 1; kill $(ss -ltnp | grep ":$PORT " | grep -o 'pid=[0-9]*' | cut -d= -f2 | sort -u) 2>/dev/null || true
# oczekiwane: No frontend client connected
# oczekiwane: kod=1
```

Zamiast `export_to_image` — `export_scene` i `excalidraw-eksport` (przepis 2); zamiast
`create_from_mermaid` — `mmdc` z Mermaid wprost do SVG.

## Pułapki

- Backend przeżywa sesję MCP i trzyma port — po pracy zatrzymaj go po numerze procesu
  (`ss -ltnp | grep :PORT`); bez `PORT` zajmie 3000 i zablokuje innych.
- Scena jest współdzielona przez wszystkie sesje tego backendu — zawsze `clear_canvas` na początku.
- `filePath` w `export_scene` musi być bezwzględny (serwer ma inny katalog roboczy).
- Narzędzia odpowiadają tekstem z JSON w środku; sukces sprawdzaj skutkiem (plik, `describe_scene`).

## Pliki paczki

- `scripts/mcp-stdio.py` — klient MCP po stdio: `lista` albo `wywolaj NARZĘDZIE JSON …` w jednej sesji;
  sięgnij przy pracy bez klienta AI i przy diagnozie serwera.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `excalidraw-mcp` · danaco-id-0552 · plik `SKILL.md`
