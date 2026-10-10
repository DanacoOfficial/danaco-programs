---
name: chrome-debug
description: "chrome-debug uruchamia czysty Chrome for Testing 153 z portem zdalnego debugowania DevTools Protocol i zostawia go działającego, aby kilka narzędzi korzystało z jednej przeglądarki: lighthouse --port, puppeteer-core (connect), browser-use (BU_CDP_URL), własne skrypty CDP. Paczka daje skrypt startu i zamknięcia bez osieroconych procesów i profili, minimalnego klienta CDP w Node (karta, wyrażenie JS, zrzut, dowolna metoda protokołu, emulacja telefonu) oraz wzór podłączenia puppeteera. Używaj zawsze, gdy zadanie wymaga Chrome z portem CDP, podłączenia debugera DevTools, jednej przeglądarki współdzielonej przez kilka narzędzi albo gdy narzędzie pisze connection refused na porcie 9222, także gdy nikt nie wymienia chrome-debug. Jednorazowy zrzut to chrome albo shot-scraper, agent MCP to playwright-mcp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1066
  program: chrome-debug
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "13.4.1"
---

# chrome-debug

`chrome-debug` to skrypt z pakietu Lighthouse oparty na `chrome-launcher`: otwiera Chrome for Testing z portem DevTools, wypisuje `Chrome debugging port: N` i kończy pracę dopiero, gdy zabijesz proces. Przeglądarkę użyj, gdy kilka narzędzi ma pracować na tej samej sesji (zalogowana strona, ta sama karta, stan po interakcjach); do jednego zrzutu wystarczy `chrome`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/chrome-debug` (dowiązanie do skryptu Lighthouse 13.4.1 w `kod/node`) |
| przeglądarka | Chrome for Testing 153.0.8010.36 przez `CHROME_PATH` |
| port | podany `--port=N`; bez niego `chrome-launcher` losuje wolny port (np. 37671) |
| profil | katalog tymczasowy `$TMPDIR/lighthouse.*` zakładany przy starcie; usuwa go dopiero `scripts/cdp-chrome.sh stop` |
| start | ok. 1 s do odpowiedzi `/json/version` |
| ostrzeżenie | `chrome-debug --help` nie pokazuje pomocy, tylko uruchamia przeglądarkę |

## Przepływ pracy

1. **Start**: `PORT=$(sh $SKILL_DIR/scripts/cdp-chrome.sh start --port=20892)`. Skrypt dodaje `--headless=new --no-sandbox`, uruchamia przeglądarkę w tle bez `DISPLAY`, czeka na odpowiedź `/json/version` i wypisuje port. Wybieraj port powyżej 20000 z puli zadania; 9222 bywa zajęty przez cudzą sesję.
2. **Zamknięcie z góry**: w tej samej powłoce ustaw `trap 'sh $SKILL_DIR/scripts/cdp-chrome.sh stop PORT' EXIT`. Samo zabicie procesu `chrome-debug` zostawia Chrome (jest odłączony), a bez `stop` zostaje też profil.
3. **Podłączenie narzędzia**: `lighthouse URL --port=PORT`, `puppeteer.connect({browserURL})`, `BU_CDP_URL=http://127.0.0.1:PORT browser-use`, własny skrypt przez `scripts/cdp.mjs`. Szczegóły i gotowe fragmenty w `references/podlaczanie-narzedzi.md`.
4. **Sprawdzenie**: `curl -s http://127.0.0.1:PORT/json/version` zwraca `Browser` i `webSocketDebuggerUrl`; `curl -s http://127.0.0.1:PORT/json/list` karty.
5. **Koniec**: `cdp-chrome.sh stop PORT` zamyka Chrome i usuwa profil. Przeglądarka z pozostałych programów zostaje, jeśli jej port był inny.

## Przepisy

### Start, odczyt wersji i zamknięcie

```bash przepis
P=$(sh "$SKILL_DIR/scripts/cdp-chrome.sh" start --port=20892)
trap 'sh "$SKILL_DIR/scripts/cdp-chrome.sh" stop 20892 > /dev/null' EXIT
echo "port $P"
curl -s "http://127.0.0.1:$P/json/version" | jq -r '.Browser'
curl -s "http://127.0.0.1:$P/json/list" | jq -r '.[].type' | sort -u
# oczekiwane: port 20892
# oczekiwane: Chrome/153
# oczekiwane: page
```

### Karta, wyrażenie JavaScript i zrzut przez własny klient

```bash przepis
cp "$SKILL_DIR"/assets/strona-probna.html .
python3 -m http.server 20893 --bind 127.0.0.1 > /dev/null 2>&1 &
SERWER=$!
P=$(sh "$SKILL_DIR/scripts/cdp-chrome.sh" start --port=20894)
trap 'sh "$SKILL_DIR/scripts/cdp-chrome.sh" stop 20894 > /dev/null; kill $SERWER 2>/dev/null || true' EXIT
node "$SKILL_DIR/scripts/cdp.mjs" karta "$P" http://127.0.0.1:20893/strona-probna.html
node "$SKILL_DIR/scripts/cdp.mjs" ewaluuj "$P" 'document.querySelector("#pole").textContent'
node "$SKILL_DIR/scripts/cdp.mjs" zrzut "$P" strona.png
python3 -c 'import struct; print("png", *struct.unpack(">II", open("strona.png", "rb").read(24)[16:24]))'
# oczekiwane: Strona próbna
# oczekiwane: "Zawartość dodana skryptem po załadowaniu."
# oczekiwane: png 780 437
```

Domyślny kadr okna headless ma 780×437 pikseli (zmierzone); stały kadr ustaw metodą `Emulation.setDeviceMetricsOverride`.

### Emulacja telefonu w jednym połączeniu

```bash przepis
cp "$SKILL_DIR"/assets/strona-probna.html .
python3 -m http.server 20895 --bind 127.0.0.1 > /dev/null 2>&1 &
SERWER=$!
P=$(sh "$SKILL_DIR/scripts/cdp-chrome.sh" start --port=20896)
trap 'sh "$SKILL_DIR/scripts/cdp-chrome.sh" stop 20896 > /dev/null; kill $SERWER 2>/dev/null || true' EXIT
node "$SKILL_DIR/scripts/cdp.mjs" karta "$P" http://127.0.0.1:20895/strona-probna.html > /dev/null
node "$SKILL_DIR/scripts/cdp.mjs" seria "$P" '[["Emulation.setDeviceMetricsOverride",{"width":390,"height":844,"deviceScaleFactor":2,"mobile":true}],["Runtime.evaluate",{"expression":"document.querySelector(\"#szerokosc\").textContent","returnByValue":true}]]' | jq -r '.[1].result.value'
node "$SKILL_DIR/scripts/cdp.mjs" metoda "$P" Nieznana.metoda || echo "kod=$?"
# oczekiwane: 390
# oczekiwane: 'Nieznana.metoda' wasn't found
# oczekiwane: kod=1
```

### Lighthouse na działającej przeglądarce

```bash przepis
# limit: 240
cp "$SKILL_DIR"/assets/strona-probna.html .
python3 -m http.server 20897 --bind 127.0.0.1 > /dev/null 2>&1 &
SERWER=$!
P=$(sh "$SKILL_DIR/scripts/cdp-chrome.sh" start --port=20898)
trap 'sh "$SKILL_DIR/scripts/cdp-chrome.sh" stop 20898 > /dev/null; kill $SERWER 2>/dev/null || true' EXIT
nice -n 10 lighthouse http://127.0.0.1:20897/strona-probna.html --port="$P" --only-categories=seo --output=json --output-path=lh.json --quiet
jq -r '.categories.seo.score, .audits["meta-description"].score' lh.json
curl -s "http://127.0.0.1:$P/json/version" | jq -r '.Browser'
# oczekiwane: Chrome/153
```

Lighthouse sam otwiera kartę i sprząta po sobie, a przeglądarka zostaje, więc po audycie odpowiada na `/json/version`.

### puppeteer-core podłączony do tej samej przeglądarki

```bash przepis
cp "$SKILL_DIR"/assets/strona-probna.html .
python3 -m http.server 20899 --bind 127.0.0.1 > /dev/null 2>&1 &
SERWER=$!
P=$(sh "$SKILL_DIR/scripts/cdp-chrome.sh" start --port=20900)
trap 'sh "$SKILL_DIR/scripts/cdp-chrome.sh" stop 20900 > /dev/null; kill $SERWER 2>/dev/null || true' EXIT
puppeteer-node "$SKILL_DIR/scripts/puppeteer-podlacz.cjs" "$P" http://127.0.0.1:20899/strona-probna.html
curl -s "http://127.0.0.1:$P/json/version" | jq -r '.Browser'
# oczekiwane: Strona próbna | szerokość
# oczekiwane: Chrome/153
```

### Zbyt długi TMPDIR kończy start bez portu

```bash przepis
D="$PWD/$(printf 'a%.0s' $(seq 1 70))/$(printf 'b%.0s' $(seq 1 50))"
mkdir -p "$D"
TMPDIR="$D" timeout 40 sh "$SKILL_DIR/scripts/cdp-chrome.sh" start --port=20901 > wynik.txt 2>&1 || echo "kod=$?"
grep -o "chrome-debug nie wystawił portu CDP" wynik.txt
# oczekiwane: kod=1
# oczekiwane: chrome-debug nie wystawił portu CDP
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `connection refused` na 9222 | domyślny port narzędzia, a Chrome stoi na innym | przekaż port: `lighthouse --port=N`, `BU_CDP_URL=http://127.0.0.1:N` |
| skrypt startowy: `nie wystawił portu CDP` | `$TMPDIR` dłuższy niż ok. 100 znaków (gniazdo Unix) | `TMPDIR=/tmp` na czas startu |
| po `kill` chrome-debug Chrome nadal działa | przeglądarka jest odłączona od procesu startowego | `cdp-chrome.sh stop PORT` |
| pozostają katalogi `lighthouse.*` w `$TMPDIR` | zabity proces bez sprzątania | `stop` usuwa tylko profil swojego portu; resztę czyści wygaśnięcie `$TMPDIR` po 2 dniach |
| okno nie otwiera się, błąd piaskownicy | brak `--headless=new --no-sandbox` | skrypt `start` dodaje obie flagi |

## Pliki paczki

- `references/podlaczanie-narzedzi.md` — gotowe podłączenia lighthouse, puppeteer, browser-use i własnych skryptów, zachowanie przy kilku klientach naraz; sięgnij, gdy łączysz narzędzie z działającą przeglądarką.
- `references/protokol-cdp.md` — przegląd domen i metod protokołu przydatnych w pracy (nawigacja, emulacja, sieć, wejście, DOM); sięgnij, gdy piszesz własne wywołania przez `cdp.mjs metoda`.
- `references/flagi-i-profil.md` — flagi Chrome przekazywane przez `chrome-debug`, profil, rozszerzenia, limity ścieżek; sięgnij, gdy start się nie udaje albo potrzebujesz niestandardowej przeglądarki.
- `scripts/cdp-chrome.sh` — start (wypisuje port) i stop (zamyka Chrome, usuwa profil).
- `scripts/cdp.mjs` — klient CDP bez zależności: `karta`, `ewaluuj`, `zrzut`, `adresy`, `metoda`, `seria` (kilka kroków w jednym połączeniu).
- `scripts/puppeteer-podlacz.cjs` — wzór podłączenia puppeteer-core do działającej przeglądarki.
- `assets/strona-probna.html` — strona z licznikiem szerokości okna do prób połączenia i emulacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `chrome-debug` · danaco-id-1066 · plik `SKILL.md`
