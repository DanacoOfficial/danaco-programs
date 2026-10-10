---
name: krita-mcp
description: "krita-mcp to serwer MCP (stdio, FastMCP 4.0.10) z 15 narzędziami do malowania w Kricie przez agenta: płótno, kolor, pędzel z presetów, pociągnięcia z listy punktów, kształty, koło wypełnione kolorem, cofnij i ponów, otwarcie pliku, zapis PNG. Wymaga działającego mostu Krity z krita-mcp-krita. Paczka daje klient MCP bez hosta AI (klient-mcp.py), który traktuje błąd połączenia jako porażkę mimo isError=false, skrypt sesja-malowania.py do odtwarzania scenariuszy JSON w jednym wywołaniu oraz opis wszystkich narzędzi z parametrami. Używaj, gdy agent ma narysować szkic lub prostą ilustrację w prawdziwej Kricie albo gdy trzeba zdiagnozować połączenie. Obróbkę wsadową robią magick i gimp, wektory inkscape-mcp, eksport plików Krity krita."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: serwer MCP po stdio (/danaco-nexus/danaco-programs/bin/krita-mcp, KRITA_URL domyślnie http://localhost:5678); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0576
  program: krita-mcp
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "FastMCP 4.0.10"
---

# krita-mcp

Serwer MCP tłumaczy narzędzia (`krita_new_canvas`, `krita_stroke`, …) na polecenia mostu HTTP w Kricie. Jest zbudowany na FastMCP i nie ma własnego parsera argumentów: `krita-mcp --help` nie wypisuje pomocy,
tylko startuje serwer stdio i czeka na wejściu, więc sondowanie idzie zawsze przez `</dev/null` albo `timeout`. Jeśli narzędzia są już podłączone w sesji agenta jako `mcp__krita__*`, używaj ich wprost; skrypty paczki służą do
diagnostyki, scenariuszy i pracy bez hosta MCP.

## Kiedy krita-mcp, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| agent maluje szkic lub prostą ilustrację w Kricie | `krita-mcp` z mostem `krita-mcp-krita` |
| eksport lub konwersja gotowego pliku `.kra` | `krita` z `--export` |
| wsadowa obróbka i kompozycja obrazów | `magick`, `gimp`, `vips` |
| grafika wektorowa przez agenta | `inkscape-mcp`, `inkscape` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/krita-mcp` (serwer MCP po stdio; `serverInfo` raportuje wersję FastMCP 4.0.10) |
| most | Krita z wtyczką na `127.0.0.1:5678`, uruchamiana `krita-mcp-krita` (adres w `KRITA_URL`) |
| `tools/list` | 15 narzędzi, działa także bez Krity |
| błąd połączenia | tekst `Cannot connect to Krita…` z `isError=false`, czytaj treść |
| czas sesji | cały scenariusz kilku kroków około 4 s |
| wyniki | `krita_save` pod podaną ścieżką, `krita_get_canvas` do `KRITA_MCP_OUTPUT` |

## Przepisy

### Lista narzędzi bez uruchomionej Krity

```bash przepis
python3 $SKILL_DIR/scripts/klient-mcp.py /danaco-nexus/danaco-programs/bin/krita-mcp lista > narzedzia.txt
wc -l < narzedzia.txt
grep -E "^krita_(draw_shape|stroke)" narzedzia.txt
# oczekiwane: 15
# oczekiwane: krita_draw_shape - shape, x, y, width, height, fill, stroke, x2, y2
# oczekiwane: krita_stroke - points, pressure
```

`tools/list` jest zawsze bezpieczny i tani: pierwszy krok planowania, zanim wystartuje Krita.

### Bez mostu każde narzędzie zgłasza ten sam błąd

```bash przepis
python3 $SKILL_DIR/scripts/klient-mcp.py /danaco-nexus/danaco-programs/bin/krita-mcp wywolaj krita_health '{}' || echo "kod=$?"
# oczekiwane: Cannot connect to Krita
# oczekiwane: kod=1
```

Sam serwer odpowiada tu `isError=false`; klient paczki traktuje tekst zaczynający się od `Cannot connect` albo `Error` jako porażkę. Przed serią wywołań wystarczy jedno `krita_health`.

### Scenariusz malowania z pliku JSON

```bash przepis
# limit: 300
cp $SKILL_DIR/assets/szkic-wzor.json .
SK=$SKILL_DIR/scripts
$SKILL_DIR/scripts/most-krita.sh start wyniki > /dev/null || { echo "most nie wstał"; exit 1; }
python3 $SK/sesja-malowania.py szkic-wzor.json $PWD/szkic.png
magick szkic.png -format '%wx%h %[pixel:p{280,210}] %[pixel:p{60,50}]\n' info:
$SKILL_DIR/scripts/most-krita.sh stop > /dev/null
# oczekiwane: OK
# oczekiwane: 400x300 srgba(208,32,32,1) srgba(30,58,138,1)
```

Scenariusz to lista kroków `{"narzedzie": …, "argumenty": …}`: płótno 400×300, czerwona elipsa, granatowy prostokąt i pociągnięcie pędzlem `Basic`. Skrypt dodaje `krita_health` na początku i `krita_save` na końcu.

### Wypełnienie kołem, cofnięcie i ponowienie

```bash przepis
# limit: 300
$SKILL_DIR/scripts/most-krita.sh start wyniki > /dev/null || { echo "most nie wstał"; exit 1; }
python3 $SKILL_DIR/scripts/klient-mcp.py /danaco-nexus/danaco-programs/bin/krita-mcp wywolaj krita_new_canvas '{"width":200,"height":200,"background":"#ffffff"}' krita_set_color '{"color":"#00aa00"}' krita_fill '{"x":100,"y":100,"radius":30}' krita_save '{"path":"'$PWD'/z-kolem.png"}' krita_undo '{}' krita_save '{"path":"'$PWD'/po-cofnieciu.png"}' > /dev/null
magick z-kolem.png -format '%[pixel:p{100,100}]\n' info:
magick po-cofnieciu.png -format '%[pixel:p{100,100}]\n' info:
$SKILL_DIR/scripts/most-krita.sh stop > /dev/null
# oczekiwane: srgba(0,170,0,1)
# oczekiwane: srgba(255,255,255,1)
```

`krita_fill` maluje wypełnione koło o promieniu `radius`, nie wypełnia obszaru; `krita_undo` cofa ostatnią operację.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot connect to Krita` przy `isError=false` | most nie działa | `krita-mcp-krita`, `krita_health`, czytaj treść odpowiedzi |
| `krita-mcp --help` zawisa | nie ma parsera, startuje serwer | `timeout 10 … </dev/null` |
| `krita_get_color_at` kończy się `unsupported format string` | błąd tej wersji wtyczki | odczytaj piksel z zapisanego PNG |
| elipsa w złym miejscu | `x`, `y` to lewy górny róg kształtu | środek = x + width/2, y + height/2 |
| tło ciemnogranatowe | domyślne `#1a1a2e` | `background` jawnie w `krita_new_canvas` |
| plik poza katalogiem wyników | `krita_get_canvas` przyjmuje `../` w nazwie | zwykła nazwa bez ukośników |

Parametry wszystkich narzędzi, współrzędne i zapis: `references/narzedzia.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/most-krita.sh` | start, stan i zatrzymanie mostu Krity (`krita-mcp-krita`) z kontrolą portu 5678, katalogiem wyników i zatrzymaniem całej grupy procesów |
| `scripts/klient-mcp.py` | wywołania narzędzi i lista z wiersza poleceń, błąd połączenia jako porażka |
| `scripts/sesja-malowania.py` | scenariusz kroków z JSON w jednej sesji MCP z kontrolą mostu i zapisem PNG |
| `assets/szkic-wzor.json` | wzorcowy scenariusz: płótno, elipsa, prostokąt i pociągnięcie pędzlem |
| `references/narzedzia.md` | 15 narzędzi z parametrami, układ współrzędnych, zapis, pułapki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `krita-mcp` · danaco-id-0576 · plik `SKILL.md`
