---
name: penpot-mcp
description: "penpot-mcp — oficjalny serwer Model Context Protocol dla Penpota (otwartoźródłowe narzędzie do projektowania UI/UX): agent czyta i zmienia żywy projekt Penpot (warstwy, układy flex/grid, teksty, biblioteki kolorów i typografii, tokeny projektowe, komponenty) kodem JavaScript wykonywanym przez wtyczkę w przeglądarce połączoną mostem WebSocket. Sięgaj po ten skill, gdy pada „połącz agenta z projektem Penpot”, „zmień/zbuduj ekran w Penpocie przez MCP”, „wprowadź tokeny marki do Penpota”, „uruchom serwer MCP dla Penpota” — skill opisuje procedurę połączenia (serwer na Nexusie + wtyczka w przeglądarce człowieka przez tunel SSH), wzorce kodu Plugin API z pułapkami i diagnostykę. Bez otwartej przeglądarki z wtyczką agent może tylko uruchomić serwer i czytać dokumentację API."
license: penpot-mcp — licencja MPL 2.0 (Mozilla Public License), tak jak sam Penpot. Użycie komercyjne bez ograniczeń.
---

# penpot-mcp — agent w projekcie Penpot

## 1. Jak to działa i czego wymaga

```
klient AI (Claude) ──HTTP /mcp──► penpot-mcp (Nexus) ◄──WebSocket── wtyczka „Penpot MCP Plugin”
                                                                      w karcie Penpota (przeglądarka człowieka,
                                                                      otwarty konkretny plik projektu)
```
- Serwer: `/danaco-nexus/danaco-programs/bin/penpot-mcp` (Node, katalog `web/penpot-mcp/program/packages/server`).
  Domyślnie `127.0.0.1:4401/mcp` (Streamable HTTP) i WebSocket `4402`.
- **Każde narzędzie działające na projekcie** (`execute_code`, `export_shape`, `import_image`) wymaga
  podłączonej wtyczki; bez niej: `Tool execution failed: Error: No Penpot plugin instances are
  currently connected`. Bez wtyczki działają tylko `high_level_overview` i `penpot_api_info`.
- Penpot nie jest zainstalowany na serwerze — projekt jest na design.penpot.app albo instancji klienta,
  otwarty w przeglądarce człowieka. Agent nie zaloguje się do Penpota sam.

Nie do: edycji plików `.penpot` offline, eksportu gotowych projektów bez człowieka (eksport z UI →
dalej `resvg`, `magick`, `svgo`).

## 2. Uruchomienie serwera (sprawdzone 02.10.2026)

Porty ustawia się **zmiennymi środowiskowymi** (`--help` zna tylko `--multi-user`):
```bash
PENPOT_MCP_SERVER_HOST=127.0.0.1 PENPOT_MCP_SERVER_PORT=12130 PENPOT_MCP_WEBSOCKET_PORT=12131 \
  penpot-mcp > penpot-mcp.log 2>&1 &
sleep 3; ss -ltnp | /usr/bin/grep -E ":1213[01]"        # oba LISTEN, zanotuj PID
```
Log: `Modern Streamable HTTP endpoint: http://127.0.0.1:12130/mcp`, `WebSocket server URL:
ws://127.0.0.1:12131`, `Multi-user mode: false`. Start < 1 s. Inne zmienne:
`PENPOT_MCP_TOOL_TIMEOUT_S` (limit wykonania kodu), `PENPOT_MCP_LOG_LEVEL`, `PENPOT_MCP_LOG_DIR`;
REPL wyłączony (`PENPOT_MCP_REPL_ENABLE=true` włącza). Porty wybieraj z zakresu przydzielonego
zadaniu; nasłuch tylko 127.0.0.1. Zatrzymanie: `kill PID` (log: `Penpot MCP Server stopped`) — nie
`pkill -f`.

`--multi-user` włącza tryb zdalny i **usuwa `import_image`** (4 narzędzia zamiast 5).

Wtyczkę (manifest + kod) trzeba też podać przeglądarce — serwer jej nie serwuje:
```bash
cd /danaco-nexus/danaco-programs/web/penpot-mcp/program/packages/plugin/dist
python3 -m http.server 12132 --bind 127.0.0.1 > /dev/null 2>&1 &
curl -s http://127.0.0.1:12132/manifest.json | head -3      # "name": "Penpot MCP Plugin"
```
Uprawnienia wtyczki (manifest): `content:read/write`, `library:read/write`, `comment:read/write`.

## 3. Połączenie człowieka (procedura do przekazania użytkownikowi)

Wtyczka w przeglądarce łączy się domyślnie z `http://localhost:4402`, a manifest wczytuje się z
`http://localhost:4400/manifest.json`. Najprościej przekierować te domyślne porty komputera
użytkownika na porty serwera tunelem SSH:
```bash
# na komputerze użytkownika
ssh -N -L 4400:127.0.0.1:12132 -L 4402:127.0.0.1:12131 danaco-nexus
```
Potem w Penpocie: otwórz plik projektu → menu **Plugins** → wczytaj
`http://localhost:4400/manifest.json` → otwórz UI wtyczki → **Connect to MCP server** (status
„Connected to MCP server”). Uwagi z dokumentacji programu:
- Chromium ≥ 142 pyta o dostęp do sieci lokalnej (strona design.penpot.app → localhost) — zezwolić;
  Brave: wyłączyć Shield dla Penpota; w razie oporu przeglądarki — Firefox.
- **Nie zamykać UI wtyczki** i trzymać kartę Penpota aktywną (Chrome: Ustawienia → Wydajność →
  „Zawsze utrzymuj aktywne”) — uśpiona karta = serwer odrzuca zadania.

Klient AI po stronie Nexusa (Claude Code):
`claude mcp add --transport http penpot http://127.0.0.1:12130/mcp`.

## 4. Diagnostyka bez klienta AI — `references/mcp_klient.py`

Odpowiedzi serwera są w formacie SSE (`data: {...}`), nie zwykłym JSON. Klient (sprawdzony):
```bash
K=/danaco-nexus/danaco-programs/katalog/skille/penpot-mcp/references/mcp_klient.py
python3 $K http://127.0.0.1:12130/mcp lista
# execute_code - ['code']
# high_level_overview - []
# penpot_api_info - ['type', 'member']
# export_shape - ['shapeId', 'format', 'mode', 'filePath']
# import_image - ['filePath', 'x', 'y', 'width', 'height']
python3 $K http://127.0.0.1:12130/mcp wywolaj high_level_overview > przeglad.txt    # ~30 tys. znaków
python3 $K http://127.0.0.1:12130/mcp wywolaj penpot_api_info '{"type":"Text"}'
python3 $K http://127.0.0.1:12130/mcp wywolaj execute_code '{"code":"return penpot.currentPage.name"}'
# kod wyjścia 1 + "No Penpot plugin instances…" = wtyczka niepodłączona
```
Parametr `penpot_api_info` to `type` (opcjonalnie `member`), nie `name`/`query`.
`curl -i http://127.0.0.1:12131/` → `426 Upgrade Required` = most WebSocket żyje.

## 5. Pisanie kodu dla `execute_code` — najważniejsze zasady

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

## 6. Dobra praktyka pracy w cudzym projekcie

1. Najpierw **czytaj**: struktura strony, nazwy plansz, biblioteka kolorów/typografii, tokeny
   (`penpotUtils.tokenOverview()`). Zwracaj zwięzłe podsumowania, nie całe drzewa.
2. Zmieniaj **na kopii lub nowej planszy**, dopóki człowiek nie zaakceptuje; nazywaj elementy
   semantycznie („Przycisk/Główny”, nie „Rectangle 12”).
3. Używaj kolorów i typografii **z biblioteki/tokenów** projektu, nie wpisanych na sztywno —
   inaczej projekt traci spójność. Brakuje wartości → zapytaj, nie zgaduj (zasada z dokumentacji serwera).
4. Po każdej zmianie **obejrzyj wynik**: `export_shape` (PNG) i porównaj z intencją; sprawdź kontrast
   tekstu (APCA, skill `narzedzia-koloru-i-tekstur`).
5. Duże operacje dziel na kroki i zapisuj stan w `storage` — jedno wywołanie ma limit czasu.

## 7. Kontrola i porządek

```bash
python3 $K http://127.0.0.1:12130/mcp lista                   # serwer żyje
python3 $K http://127.0.0.1:12130/mcp wywolaj execute_code '{"code":"return penpot.currentFile?.name"}'
ss -ltnp | /usr/bin/grep -E ":1213[0-2]"; kill <PID serwera> <PID http.server>   # po pracy
```
Sukces `execute_code` (bez komunikatu o braku wtyczki) to jedyny dowód, że zmiana dotarła do projektu
— nie deklaruj użytkownikowi zmian przed jego otrzymaniem.

## 8. Licencja

penpot-mcp i Penpot: MPL-2.0 (użycie komercyjne; modyfikacje plików programu przy redystrybucji —
udostępnić). Projekty w Penpocie należą do ich właścicieli.
