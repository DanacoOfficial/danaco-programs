---
name: penpot-mcp
description: "Uruchamia oficjalny serwer MCP Penpota 2.17 (penpot-mcp): agent czyta i zmienia żywy projekt Penpot — plansze, układy flex i grid, teksty, biblioteki kolorów i typografii, tokeny, komponenty, eksport kształtów — kodem Plugin API wykonywanym przez wtyczkę w przeglądarce człowieka, połączoną z serwerem przez tunel SSH. Używaj, gdy pada: połącz agenta z projektem Penpot, zbuduj lub zmień ekran w Penpocie, wprowadź tokeny marki do Penpota, makieta edytowalna dla klienta w Penpot — także gdy użytkownik nie wymienia MCP. Penpota nie ma na serwerze: potrzebny projekt na design.penpot.app albo instancji klienta i otwarta przeglądarka z wtyczką; bez niej działają tylko narzędzia dokumentacji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; projekt Penpot w przeglądarce człowieka z wtyczką i tunelem SSH do portów serwera"
metadata:
  danaco-id: danaco-id-0589
  program: penpot-mcp
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "2.17.0"
---

# penpot-mcp — agent w projekcie Penpot

```
klient AI ──HTTP /mcp──► penpot-mcp (Nexus) ◄──WebSocket── wtyczka „Penpot MCP Plugin”
                                                             w karcie Penpota u człowieka
```

Serwer działa na Nexusie, ale projekt żyje w przeglądarce: na design.penpot.app albo instancji klienta,
otwarty przez człowieka z wczytaną wtyczką. Agent nie loguje się do Penpota sam. Wynik pracy jest
edytowalnym plikiem projektu, który klient dalej rozwija — tego nie da makieta w HTML ani obraz.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `penpot-mcp` (Node, `/danaco-nexus/danaco-programs/web/penpot-mcp/program/packages/server`) |
| porty | zmienne `PENPOT_MCP_SERVER_PORT` (domyślnie 4401, HTTP `/mcp`) i `PENPOT_MCP_WEBSOCKET_PORT` (4402) |
| wtyczka | `/danaco-nexus/danaco-programs/web/penpot-mcp/program/packages/plugin/dist` (serwer jej nie serwuje) |
| narzędzia | `execute_code`, `high_level_overview`, `penpot_api_info`, `export_shape`, `import_image` |
| bez wtyczki | działają tylko `high_level_overview` i `penpot_api_info`; reszta: „No Penpot plugin instances are currently connected”, kod 1 |
| Penpot | **nie ma go na serwerze** (instalacja w Dockerze ok. 2 GB czeka na decyzję właściciela) |

Inne zmienne: `PENPOT_MCP_SERVER_HOST` (zostaw 127.0.0.1), `PENPOT_MCP_TOOL_TIMEOUT_S`, `PENPOT_MCP_LOG_LEVEL`.
`--multi-user` usuwa `import_image`.

## Połączenie człowieka

1. Serwer i wtyczka na Nexusie (porty dowolne z wolnych, tylko 127.0.0.1):
   `PENPOT_MCP_SERVER_PORT=12130 PENPOT_MCP_WEBSOCKET_PORT=12131 penpot-mcp &` oraz
   `python3 -m http.server 12132 --bind 127.0.0.1` w katalogu `plugin/dist`.
2. Na komputerze użytkownika tunel na domyślne porty wtyczki:
   `ssh -N -L 4400:127.0.0.1:12132 -L 4402:127.0.0.1:12131 danaco-nexus`.
3. W Penpocie: plik projektu → Plugins → `http://localhost:4400/manifest.json` → Connect to MCP server.
   Chromium pyta o dostęp do sieci lokalnej — zezwolić; karty Penpota nie usypiać, UI wtyczki nie zamykać.
4. Klient AI: `claude mcp add --transport http penpot http://127.0.0.1:12130/mcp`.

Kod dla `execute_code` (model obiektów, pułapki, szkielet zadania): `references/kod-plugin-api.md`.

## Przepisy

Przepisy uruchamiają serwer na losowym wolnym porcie z `timeout`, więc nic nie zostaje w tle.

### 1. Serwer startuje i rejestruje narzędzia

```bash przepis
P=$((20000 + RANDOM % 20000))
PENPOT_MCP_SERVER_HOST=127.0.0.1 PENPOT_MCP_SERVER_PORT=$P PENPOT_MCP_WEBSOCKET_PORT=$((P + 1)) \
  timeout 30 penpot-mcp > serwer.log 2>&1 &
sleep 4
"$SKILL_DIR/scripts/mcp-klient.py" "http://127.0.0.1:$P/mcp" lista
# oczekiwane: execute_code - ['code']
# oczekiwane: export_shape - ['shapeId', 'format', 'mode', 'filePath']
```

### 2. Bez wtyczki narzędzia projektu kończą się kodem 1

```bash przepis
P=$((20000 + RANDOM % 20000))
PENPOT_MCP_SERVER_HOST=127.0.0.1 PENPOT_MCP_SERVER_PORT=$P PENPOT_MCP_WEBSOCKET_PORT=$((P + 1)) \
  timeout 30 penpot-mcp > serwer.log 2>&1 &
sleep 4
"$SKILL_DIR/scripts/mcp-klient.py" "http://127.0.0.1:$P/mcp" wywolaj execute_code '{"code":"return 1"}' || echo "kod=$?"
# oczekiwane: No Penpot plugin instances are currently connected
# oczekiwane: kod=1
```

Sukces `execute_code` bez tego komunikatu to jedyny dowód, że zmiana dotarła do projektu — nie zgłaszaj
użytkownikowi zmian przed jego otrzymaniem.

### 3. Dokumentacja API bez projektu

```bash przepis
P=$((20000 + RANDOM % 20000))
PENPOT_MCP_SERVER_HOST=127.0.0.1 PENPOT_MCP_SERVER_PORT=$P PENPOT_MCP_WEBSOCKET_PORT=$((P + 1)) \
  timeout 30 penpot-mcp > serwer.log 2>&1 &
sleep 4
"$SKILL_DIR/scripts/mcp-klient.py" "http://127.0.0.1:$P/mcp" wywolaj penpot_api_info '{"type":"FlexLayout"}' | grep -o 'rowGap' | head -1
# oczekiwane: rowGap
```

`penpot_api_info` przyjmuje `type` (opcjonalnie `member`) — sygnatury sprawdzaj tak, zanim napiszesz kod.

## Pułapki

- Porty tylko przez zmienne środowiskowe (`--help` zna wyłącznie `--multi-user`).
- Odpowiedzi serwera są w formacie SSE (`data: {…}`) — zwykły `curl` z `jq` ich nie przeczyta; służy
  do tego skrypt paczki.
- Wtyczka łączy się z `ws://localhost:4402` po stronie przeglądarki — bez tunelu do portów serwera
  nie połączy się nigdy, niezależnie od ustawień na Nexusie.
- Serwer zatrzymuj `kill PID`, nie `pkill -f` (zabija także inne sesje).
- Zmiany rób na kopii planszy, kolory i kroje bierz z biblioteki projektu — zasady w references.

## Pliki paczki

- `scripts/mcp-klient.py` — minimalny klient MCP (lista narzędzi, wywołanie z argumentami JSON);
  sięgnij przy diagnozie serwera i przy pracy bez klienta AI.
- `references/kod-plugin-api.md` — Plugin API, układy flex, teksty, tokeny i praca w cudzym projekcie;
  czytaj przed pierwszym `execute_code`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `SKILL.md`
