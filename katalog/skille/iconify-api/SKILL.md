---
name: iconify-api
description: "Uruchamia lokalny serwer Iconify API 3.2.0 na 243 zestawach ikon z dysku serwera (Lucide, Phosphor, Material Symbols, Tabler, MDI i inne), bez internetu, na 127.0.0.1: wyszukiwanie ikon po nazwie z zawężeniem do zestawów, pojedyncza ikona SVG w kolorze i rozmiarze marki przez adres, dane JSON dla komponentów Iconify i metadane zestawów. Używaj zawsze, gdy trzeba znaleźć ikonę pasującą do opisu w wielu zestawach naraz, zbudować stronę lub prototyp z komponentami Iconify bez api.iconify.design, pobrać ikony w kolorze marki albo sprawdzić metadane zestawu ikon, także gdy użytkownik nie wymienia programu. Jedną ikonę do pliku bez serwera da danaco-ikona, sprite svg-sprite, optymalizację svgo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, serwer HTTP tylko na 127.0.0.1, bez sieci zewnętrznej; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0571
  program: iconify-api
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "3.2.0"
---

# iconify-api — lokalny serwer ikon

`iconify-api [port]` uruchamia serwer HTTP zgodny z `api.iconify.design` na zestawach
z `/danaco-nexus/danaco-programs/zasoby/web/ikony` (pakiet `@iconify/json`). To proces długożyjący:
nie kończy się sam, nawet `iconify-api --help` startuje pełny serwer na porcie 3100.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `iconify-api` → `/danaco-nexus/danaco-programs/bin/iconify-api` → `web/iconify-api/program/iconify-api.sh` (Node) |
| wersja | iconify/api 3.2.0, 243 zestawy (Lucide 1853 ikony) |
| port | pierwszy argument, domyślnie 3100; nasłuch tylko 127.0.0.1 |
| pamięć podręczna | `ICONIFY_API_KATALOG`, domyślnie `~/.cache/iconify-api` — ustaw `$TMPDIR/iconify-api` (katalog domowy nie służy na dane, pamięć zajmuje około 450 MB) |
| start | od kilku do kilkudziesięciu sekund (indeksowanie; pod obciążeniem serwera do minuty) |

Zawsze uruchamiaj serwer w tle, czekaj w pętli na `/collections`, a po pracy zatrzymaj go (`kill PID`).
Skrypt `scripts/sesja-iconify.sh` robi to za ciebie: wolny port, pamięć w `$TMPDIR/iconify-api`,
oczekiwanie, polecenie z adresem w `$IKONY`, zatrzymanie także po błędzie.

Kiedy co innego: jedna ikona do pliku projektu — `danaco-ikona`; sprite z wybranych ikon —
`svg-sprite`; optymalizacja i kontrola — `svgo`, `svglint`; font ikon — `fantasticon`.

## Adresy

| Adres | Wynik |
|---|---|
| `/search?query=słowo&prefixes=lucide,tabler` | lista `zestaw:nazwa`; `prefixes` zawęża zestawy |
| `/zestaw/nazwa.svg?color=%23HEX&height=N` | gotowy SVG z kolorem i rozmiarem (`#` jako `%23`) |
| `/zestaw.json?icons=a,b,c` | dane do komponentu (`body` z `currentColor`) |
| `/collections` | 243 zestawy: `name`, `total`, `author`, `license` (`title`, `spdx`, `url`), `samples` |
| nieistniejąca ikona | kod 404, treść `Not found` |

`limit` w `/search` nie ogranicza listy (dla „calendar” przy `limit=5` wróciło 32 trafień) — przycinaj
wynik po stronie odbiorcy.

## Przepisy

### 1. Wyszukiwanie w wybranym zestawie

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/sesja-iconify.sh" 'curl -s "$IKONY/search?query=calendar&prefixes=lucide"' > wynik.json
python3 -c "import json; d = json.load(open('wynik.json')); print(d['icons'][0]); print('tylko lucide:', all(i.startswith('lucide:') for i in d['icons']))"
# oczekiwane: lucide:calendar
# oczekiwane: tylko lucide: True
```

### 2. Ikony SVG w kolorze marki i ikona nieistniejąca

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/sesja-iconify.sh" '
for n in house mail; do curl -s -o "$n.svg" "$IKONY/lucide/$n.svg?color=%236d5ce8&height=48"; done
curl -s -o /dev/null -w "brak: %{http_code}\n" "$IKONY/lucide/nie-ma-takiej-ikony.svg"'
grep -o 'stroke="#6d5ce8"' house.svg
grep -o 'height="48"' mail.svg
# oczekiwane: brak: 404
# oczekiwane: stroke="#6d5ce8"
# oczekiwane: height="48"
```

### 3. Wykaz zestawów i dane do komponentu

Dane JSON zachowują `currentColor`, więc kolor ustala CSS; `/collections` daje wykaz wszystkich zestawów.

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/sesja-iconify.sh" 'curl -s "$IKONY/collections" > zestawy.json; curl -s "$IKONY/lucide.json?icons=house,mail" > lucide.json'
python3 -c 'import json; print("zestawów:", len(json.load(open("zestawy.json"))))'
python3 -c 'import json; d = json.load(open("lucide.json")); print(sorted(d["icons"]), "currentColor" in d["icons"]["house"]["body"])'
# oczekiwane: zestawów: 243
# oczekiwane: ['house', 'mail'] True
```

### Serwer na czas pracy nad stroną

```bash przepis-bez-uruchomienia
# powód: serwer działa do zatrzymania; wzorzec do pracy interaktywnej, nie do testu
export ICONIFY_API_KATALOG="$TMPDIR/iconify-api"
iconify-api 23100 > "$TMPDIR/iconify-api.log" 2>&1 &
PID=$!
until curl -sf -m 2 http://127.0.0.1:23100/collections > /dev/null; do sleep 1; done
# w kodzie strony: addAPIProvider('', { resources: ['http://127.0.0.1:23100'] })
kill "$PID"; wait "$PID"
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sesja wisi | serwer bez `&`, także przy `--help` | tło i `kill`, albo `scripts/sesja-iconify.sh` |
| `Connection refused` tuż po starcie | indeksowanie trwa | pętla na `/collections`, nie stały `sleep` |
| osierocony proces na porcie | brak `kill` po pracy | `kill PID`; proces to `node … iconify-api/program/lib/index.js` |
| kolor zignorowany | `#` w adresie | `%23` |
| za dużo wyników | `limit` nie działa | przytnij listę u odbiorcy |
| ikony różnych stylów w projekcie | wyszukiwanie we wszystkich zestawach | `prefixes` z zestawami systemu projektowego |

## Pliki paczki

- `scripts/sesja-iconify.sh` — uruchamia serwer na wolnym porcie, czeka na gotowość, wykonuje
  polecenie z `$IKONY` i zatrzymuje serwer; używaj do każdej jednorazowej pracy z API.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `iconify-api` · danaco-id-0571 · plik `SKILL.md`
