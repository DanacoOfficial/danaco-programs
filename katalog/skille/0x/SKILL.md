---
name: 0x
description: "Profiluje CPU procesu Node.js (0x 6.0.0, profil V8, Node 26) i buduje interaktywny wykres płomieniowy (flame graph) w jednym pliku HTML: skrypt od startu do końca, serwer pod obciążeniem przez -P z autocannon na $PORT, gotowy plik .cpuprofile przez --visualize-cpu-profile, drzewo stosów JSON przez --tree-debug, które skrypt paczki zamienia na tabelę SELF i TOTAL w terminalu. Używaj zawsze, gdy pada „co spowalnia serwer Node”, „zrób flame graph”, „gdzie skrypt JS traci czas”, „profil CPU pod obciążeniem” albo trzeba dowieść liczbami, którą funkcję JavaScript warto przepisać, także gdy użytkownik nie wymienia 0x. Python profiluje py-spy, Go pprof, kod natywny perf, a sam pomiar przepustowości daje autocannon."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0627
  program: 0x
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.0.0"
---

# 0x

Uruchamia proces Node z profilerem V8 (`--prof`), po jego zakończeniu przetwarza log i zapisuje
`flamegraph.html` — samodzielną stronę z wykresem płomieniowym. Szerokość ramki to udział czasu,
wierzchołek ramki (kolor jaśniejszy) to czas własny funkcji.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/0x` — nakładka `sh` na `kod/0x/srodowisko/node_modules/.bin/0x`, Node 26.8.2 w PATH |
| wersja | 0x 6.0.0 |
| wynik | katalog `-D` z `flamegraph.html` (~0,5 MB), `meta.json` i surowymi logami V8 (kilka MB) |
| przeglądarki brak | `--open` nic nie da; HTML pobierz albo opublikuj, liczby czytaj skryptem paczki |
| `--kernel-tracing` | wymaga `perf` przez sudo (`perf_event_paranoid=4`) |

## Kiedy 0x, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| flame graph skryptu albo serwera Node | `0x` |
| sam profil CPU bez narzędzi zewnętrznych | `node --cpu-prof` (plik `.cpuprofile`) |
| przepustowość i opóźnienia serwera HTTP | `autocannon`, `k6` |
| profil Pythona, Go, JVM, kodu natywnego | `py-spy`, `pprof`, `asprof`, `perf` |
| porównanie czasu przed i po zmianie | `hyperfine` |

## Zasady pracy

1. Zawsze `-D katalog` w `$TMPDIR` albo projekcie; bez niego powstaje `<pid>.0x` w bieżącym
   katalogu. Po analizie usuń surowe logi `isolate-*` — zostaw `flamegraph.html`.
2. Profil powstaje po zakończeniu procesu. Skrypt musi się skończyć; serwer przy `-P` dostaje
   SIGINT po zakończeniu polecenia obciążenia — obciążenie musi mieć czas (`autocannon -d 5`).
3. W `-P` adres pisz w apostrofach (`'…:$PORT/'`), żeby powłoka nie podstawiła pustej zmiennej.
   Serwer słucha na `127.0.0.1`, port `0` (wolny), 0x podstawia pierwszy otwarty.
4. Do wniosków potrzeba setek próbek — krótki skrypt powtórz w pętli albo zwiększ dane.
5. Ciężkie profile uruchamiaj z `nice -n 10` i `timeout`.

## Przepisy

### Flame graph skryptu i tabela najgorętszych funkcji

```bash przepis
printf 'function wolna(n) { let s = 0; for (let i = 0; i < n; i++) s += Math.abs(Math.sqrt(i) * Math.sin(i)); return s; }\nfunction szybka(n) { return n * 2; }\nlet w = 0;\nfor (let k = 0; k < 40; k++) { w += wolna(200000) + szybka(k); }\nconsole.log(w > 0 ? "policzono" : "zero");\n' > p.js
timeout 120 nice -n 10 0x -q --tree-debug -D wyn -- node p.js > /dev/null 2>&1
ls wyn | grep -E '^(flamegraph.html|meta.json)$'
python3 "$SKILL_DIR/scripts/top-0x.py" wyn --ile 1 --bez-node | tail -1 | grep -o 'wolna .*p.js'
# oczekiwane: flamegraph.html
# oczekiwane: meta.json
# oczekiwane: wolna
```

`top-0x.py` czyta `stacks.*.json` z `--tree-debug` i wypisuje SELF% (czas w samej funkcji)
i TOTAL% (z wywołanymi). Zaczynaj od góry SELF — tam przepisanie da najwięcej (prawo Amdahla).

### Serwer pod obciążeniem

```bash przepis
printf 'const http = require("http");\nfunction licz() { let s = 0; for (let i = 0; i < 20000; i++) s += Math.sqrt(i); return s; }\nhttp.createServer((q, r) => r.end(String(licz()))).listen(0, "127.0.0.1");\n' > srv.js
timeout 120 nice -n 10 0x -q --tree-debug -D wyn -P 'autocannon -c 4 -d 3 http://127.0.0.1:$PORT/' -- node srv.js > obciazenie.txt 2>&1
grep -o 'requests in' obciazenie.txt | head -1
python3 "$SKILL_DIR/scripts/top-0x.py" wyn --bez-node --ile 3 | grep -o 'licz .*srv.js' | head -1
# oczekiwane: requests in
# oczekiwane: licz
# limit: 300
```

### Gotowy plik .cpuprofile

```bash przepis
printf 'let s = 0; for (let i = 0; i < 3e6; i++) s += Math.sqrt(i); console.log(s > 0);\n' > c.js
node --cpu-prof --cpu-prof-dir=prof c.js > /dev/null
0x --visualize-cpu-profile prof/*.cpuprofile 2>&1 | grep -o 'prof/flamegraph.html'
# oczekiwane: prof/flamegraph.html
```

`--visualize-cpu-profile` zapisuje `flamegraph.html` obok pliku profilu (opcja `-D` jest pomijana).
Tak narysujesz profil z Chrome DevTools albo z procesu uruchomionego bez 0x.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| katalog `<pid>.0x` w projekcie | brak `-D` | `-D "$TMPDIR/profil"` |
| brak wykresu serwera, proces wisi | serwer nie kończy się na SIGINT albo `-P` bez `-d` | `autocannon -d N`; w serwerze `process.on("SIGINT", () => process.exit())` |
| `$PORT` puste w poleceniu obciążenia | cudzysłów podwójny | apostrofy w `-P` |
| kilkadziesiąt próbek, wnioski losowe | za krótki przebieg | więcej danych, pętla, dłuższe obciążenie |
| dominują ramki `node:internal`, `[CODE:…]` | start Node w krótkim skrypcie | `top-0x.py --bez-node`, dłuższy przebieg |
| katalog wyniku zajmuje megabajty | surowe logi V8 | usuń `isolate-*`, zostaw HTML |

## Pliki paczki

- `scripts/top-0x.py KATALOG [--ile N] [--bez-node]` — uruchom po `0x --tree-debug`, gdy potrzebujesz
  tabeli najgorętszych funkcji w terminalu zamiast oglądania HTML.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `0x` · danaco-id-0627 · plik `SKILL.md`
