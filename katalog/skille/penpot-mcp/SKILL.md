---
name: penpot-mcp
description: "Prowadzi projektowanie interfejsów i makiet w Penpocie sterowanym przez MCP (penpot-mcp 2.17): koncepcja ekranu przed kształtami, siatka 8 i tokeny, komponenty i warianty, układy flex, eksport PNG obejrzany narzędziem Read, ocena maszynowa i przekazanie do kodu (shadcn, tailwindcss). Stawia jednorazowego Penpota 2.17.0 w podman z wtyczką w bezokienkowej przeglądarce i zapisuje plik .penpot do katalogu projektu. Używaj, gdy pada: zrób makietę lub ekran w Penpocie, przygotuj edytowalny plik dla klienta, wprowadź tokeny marki do Penpota, zmień ekran w cudzym projekcie Penpot, makieta aplikacji do przekazania programiście, także gdy użytkownik nie wymienia MCP ani Penpota."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; jednorazowy Penpot przez podman-compose (obrazy z docker.io, kilka minut przy pierwszym starcie); Node i Playwright serwera dla wtyczki"
metadata:
  danaco-id: danaco-id-0589
  program: penpot-mcp
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "2.17.0"
---

# penpot-mcp — ekrany, które projektant otworzy i poprawi

Penpot daje to, czego nie da makieta w HTML ani obraz: **plik z planszami, układami flex, tokenami i komponentami**, który klient
edytuje dalej. Model Claude zwykle buduje w nim ekran domyślny (jeden Inter, szarości, niebieski przycisk, kolory wpisane
w kod, kopie zamiast komponentów, tylko stan idealny) i ogłasza sukces bez obejrzenia wyniku. Ta paczka uczy trzech rzeczy:
**koncepcja przed kształtami, struktura pliku zamiast pikseli, pętla eksport-oko-pomiar**. Ten program jest wzmacniaczem, bo
daje eksport rendererem Penpota (widzisz to, co klient), tokeny i komponenty jako strukturę oraz pomiar `python-ocena`.

## Jak myśleć o zadaniu

1. **Najpierw przegląd wzorców i koncepcja.** `wzorce-przegladaj` (3 arkusze), rdzeń jednym zdaniem, trzy różne idee, test
   (`references/koncepcja-ekranu.md`). Ekran bez idei przejdzie pomiar i nadal będzie płaski.
2. **Struktura jest produktem.** Tokeny, kolory biblioteki, komponenty ze stanami, plansze nazwane rolami, flex zamiast `x/y`
   (`references/siatka-i-tokeny.md`, `references/komponenty-i-warianty.md`).
3. **Skrypt, nie ręczne wywołania.** Cały ekran to jeden powtarzalny plik `.js` (wzór `assets/ekran-rejestr-spraw.js`).
4. **Dowód to eksport.** Sukces `execute_code` plus PNG obejrzany Read-em plus pomiar; wymiary z API tuż po zmianie bywają nieaktualne
   (`references/ocena-i-eksport.md`).
5. **Wynik to plik `.penpot` w katalogu projektu**, zapisany przed zatrzymaniem instancji.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `penpot-mcp` (Node, `/danaco-nexus/danaco-programs/web/penpot-mcp/program/packages/server`); porty `PENPOT_MCP_SERVER_PORT` (HTTP `/mcp`) i `PENPOT_MCP_WEBSOCKET_PORT` |
| wtyczka | `/danaco-nexus/danaco-programs/web/penpot-mcp/program/packages/plugin/dist`; łączy się z `ws://localhost:4402` (zaszyte), instalowana z `http://localhost:4400/manifest.json` |
| narzędzia | `execute_code`, `high_level_overview`, `penpot_api_info`, `export_shape`, `import_image` |
| Penpot | **brak na stałe**; jednorazowy 2.17.0 przez `scripts/penpot-jednorazowy.sh` (podman-compose, `127.0.0.1:19001`) |
| projekt klienta | `design.penpot.app` albo jego instancja: człowiek z wtyczką i tunelem SSH do portów serwera |

`--multi-user` usuwa `import_image`. Wartości `PENPOT_MCP_SERVER_HOST` nie zmieniaj (127.0.0.1).

## Przepływ w skrócie

| # | Krok | Plik |
|---|---|---|
| 0 | przegląd wzorców, 3 cechy i 3 banały | skill `wzorce-przegladaj` |
| 1 | karta koncepcji | `references/koncepcja-ekranu.md` |
| 2 | `penpot-jednorazowy.sh start NAZWA` | `references/instancja-penpot.md` |
| 3 | siatka, tokeny, kolory | `references/siatka-i-tokeny.md` |
| 4 | komponenty, warianty, instancje | `references/komponenty-i-warianty.md` |
| 5 | ekran skryptem: `mcp-klient.py URL kod ekran.js` | `references/kod-plugin-api.md` |
| 6 | eksport PNG, Read, osiem pytań, pomiar | `references/ocena-i-eksport.md` |
| 7 | poprawa jednej wady (najwyżej trzy iteracje) | `references/bledy-typowe-agenta.md` |
| 8 | `penpot-jednorazowy.sh eksport PLIK.penpot`, potem `stop` | `references/instancja-penpot.md` |
| 9 | wdrożenie: tokeny do `shadcn` i `tailwindcss`, ocena `python-ocena`, `playwright` | `references/przekazanie-do-kodu.md` |

Ogólny przepływ i decyzje: `references/przeplyw-pracy.md`.

## Szybki start

```bash
$SKILL_DIR/scripts/penpot-jednorazowy.sh start Rejestr-spraw           # ok. 1 min; wypisuje MCP i identyfikator pliku
K="$SKILL_DIR/scripts/mcp-klient.py http://127.0.0.1:12130/mcp"
$K kod $SKILL_DIR/assets/ekran-rejestr-spraw.js                        # wzór: tokeny, komponenty, ekran 1280
$K eksport ID_PLANSZY ekran.png                                        # Read na ekran.png
$SKILL_DIR/scripts/penpot-jednorazowy.sh eksport $PROJEKT/ekran.penpot
$SKILL_DIR/scripts/penpot-jednorazowy.sh stop
```

Obejrzyj `assets/ekran-rejestr-spraw.png` (wynik wzoru: kancelaria, papier i granat, jedna cegła na pilne) i dopiero potem własny ekran;
wzór jest poziomem odniesienia i materiałem do przeróbki, nie szablonem do podmiany tekstów. Jego znane braki: puste dolne pół ekranu, brak
stanów pustego i błędu.

## Przepisy

Przepisy 1–3 uruchamiają serwer na losowym wolnym porcie z `timeout`, więc nic nie zostaje w tle.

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

### 3. Dokumentacja API bez projektu

```bash przepis
P=$((20000 + RANDOM % 20000))
PENPOT_MCP_SERVER_HOST=127.0.0.1 PENPOT_MCP_SERVER_PORT=$P PENPOT_MCP_WEBSOCKET_PORT=$((P + 1)) \
  timeout 30 penpot-mcp > serwer.log 2>&1 &
sleep 4
"$SKILL_DIR/scripts/mcp-klient.py" "http://127.0.0.1:$P/mcp" wywolaj penpot_api_info '{"type":"FlexLayout"}' | grep -o 'rowGap' | head -1
# oczekiwane: rowGap
```

### 4. Pełny cykl: jednorazowy Penpot, ekran wzorcowy, eksport PNG i pliku, sprzątanie

Wymaga sieci przy pierwszym pobraniu obrazów i wolnych portów 4400, 4402, 12130, 19001.

```bash przepis
# limit: 900
export PENPOT_ROBOCZY="$PWD/penpot-sesja"
"$SKILL_DIR/scripts/penpot-jednorazowy.sh" start Przepis > start.log 2>&1 || { cat start.log; "$SKILL_DIR/scripts/penpot-jednorazowy.sh" stop; exit 1; }
K="$SKILL_DIR/scripts/mcp-klient.py http://127.0.0.1:12130/mcp"
$K kod "$SKILL_DIR/assets/ekran-rejestr-spraw.js" | tr -d ' \n'; echo
ID=$($K wywolaj execute_code '{"code":"return penpot.root.children.find(c => c.name.startsWith(\"Rejestr\")).id"}' | python3 -I -c 'import json,sys; print(json.load(sys.stdin)["result"])')
$K eksport "$ID" ekran.png
"$SKILL_DIR/scripts/penpot-jednorazowy.sh" eksport wynik.penpot
"$SKILL_DIR/scripts/penpot-jednorazowy.sh" stop
python3 -I -c 'import struct; d=open("ekran.png","rb").read(24); print("png", struct.unpack(">II", d[16:24]))'
python3 -I -c 'import zipfile; z=zipfile.ZipFile("wynik.penpot"); print("plik-penpot", any(n.startswith("files/") for n in z.namelist()))'
# oczekiwane: "dzieci":2
# oczekiwane: png (1280, 800)
# oczekiwane: plik-penpot True
```

### 5. Plik wzorcowy `.penpot` w paczce jest archiwum z ekranem

```bash przepis
python3 -I -c 'import zipfile, sys; z = zipfile.ZipFile(sys.argv[1]); print("plansz-json", sum(n.endswith(".json") and "/pages/" in n for n in z.namelist()) > 0)' "$SKILL_DIR/assets/ekran-rejestr-spraw.penpot"
# oczekiwane: plansz-json True
```

## Pułapki

- Porty tylko przez zmienne środowiskowe (`--help` zna wyłącznie `--multi-user`); wtyczka ma zaszyte 4400 i 4402.
- Odpowiedzi serwera są w formacie SSE; służy do nich `scripts/mcp-klient.py`.
- Serwer zatrzymuj `kill PID`, nie `pkill -f` (zabija inne sesje).
- Penpot jednorazowy: `eksport` **przed** `stop` (`stop` usuwa woluminy z plikiem). Nie używaj demona `docker` (produkcyjny), tylko podman.
- `waitForLayoutUpdate` nie istnieje w 2.17.0, `createText("")` zwraca `null`, `remove()` wzorca kasuje komponent: `references/kod-plugin-api.md`.
- Zmiany w cudzym projekcie na nowej planszy; kolory i kroje z biblioteki projektu.

## Pliki paczki

### references/

- `references/przeplyw-pracy.md` — sięgnij na początku zlecenia: kroki, bramki, decyzje (Penpot czy HTML, trzy kierunki).
- `references/koncepcja-ekranu.md` — sięgnij przed pierwszym kodem: rdzeń, złoża, trzy idee, test, karta; wzór kancelarii.
- `references/siatka-i-tokeny.md` — sięgnij przy tokenach, skali pisma, kolorach i odstępach (z liczonym kontrastem).
- `references/komponenty-i-warianty.md` — sięgnij, gdy element się powtarza albo klient chce bibliotekę; pułapka usuwania wzorców.
- `references/kod-plugin-api.md` — sięgnij przed `execute_code` i przy „Value not valid”: pułapki sprawdzone w 2.17.0.
- `references/instancja-penpot.md` — sięgnij, gdy stawiasz albo naprawiasz jednorazowego Penpota; decyzje i sprzątanie.
- `references/ocena-i-eksport.md` — sięgnij po każdej budowie: eksport, osiem pytań, progi, lista kontrolna.
- `references/bledy-typowe-agenta.md` — sięgnij, gdy wynik jest poprawny, ale płaski, albo gdy coś nie działa (objaw, przyczyna, naprawa).
- `references/przekazanie-do-kodu.md` — sięgnij, gdy zlecenie obejmuje wdrożenie: tokeny, `shadcn`, `tailwindcss`, `python-ocena`, `playwright`.

### scripts/

- `scripts/penpot-jednorazowy.sh` — start, status, eksport pliku i stop jednorazowego Penpota z serwerem MCP i wtyczką.
- `scripts/mcp-klient.py` — klient MCP: lista narzędzi, wywołanie, `kod` z pliku, `eksport` kształtu do PNG lub SVG.
- `scripts/penpot-pomocnik.py` — konto, plik i eksport `.penpot` przez API (używa go skrypt jednorazowy).
- `scripts/przegladarka-penpot.js` — bezokienkowy Chromium: logowanie, otwarcie pliku, instalacja i połączenie wtyczki.
- `scripts/serwer-wtyczki.py` — serwer plików wtyczki z nagłówkami CORS (wymaga go instalacja wtyczki).

### assets/

- `assets/ekran-rejestr-spraw.js` — wzorzec: zestaw tokenów, kolory biblioteki, komponent z trzema stanami, ekran 1280 w układach flex; powtarzalny.
- `assets/ekran-rejestr-spraw.png` — eksport wzorca (poziom odniesienia, obejrzyj przed własnym ekranem).
- `assets/ekran-rejestr-spraw.penpot` — plik wzorca do otwarcia w Penpocie (import).
- `assets/penpot-compose.yaml` — plik podman-compose dla Penpota 2.17.0 (obrazy z `docker.io/`, bez konsoli administratora).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `SKILL.md`
