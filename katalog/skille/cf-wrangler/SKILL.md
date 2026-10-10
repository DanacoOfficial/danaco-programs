---
name: cf-wrangler
description: "cf-wrangler (Wrangler 4.142, tryb delegowany): dwa podpolecenia dla projektów Cloudflare w nowym formacie konfiguracji cloudflare.config.ts — dev (lokalny serwer Workera na silniku workerd: --local, --host, --port, --mode) i build (wynik w .cloudflare/output/v0: --mode); każde inne wywołanie, także --help, kończy się kodem 2. Używaj, gdy projekt ma cloudflare.config.ts zamiast wrangler.toml, gdy narzędzie nadrzędne Cloudflare woła cf-wrangler, gdy trzeba lokalnie uruchomić Worker z KV i zmiennymi bez konta albo zbudować paczkę wyjściową. Projekty z wrangler.toml lub wrangler.jsonc, wdrożenie, KV i D1 z wiersza poleceń obsługuje wrangler."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0256
  program: cf-wrangler
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "wrangler 4.142.0"
---

# cf-wrangler

`cf-wrangler` to plik wykonywalny pakietu Wrangler przeznaczony dla narzędzi nadrzędnych Cloudflare.
Ma tylko `dev` i `build`, nie ma pomocy i zawsze pracuje w nowym formacie konfiguracji: czyta
`cloudflare.config.ts` z bieżącego katalogu (odpowiednik `--experimental-new-config` Wranglera).
Bez tego pliku `dev` kończy się błędem, nawet gdy obok leży `wrangler.toml`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cf-wrangler` → `kod/node/bin/cf-wrangler` → `lib/node_modules/wrangler/bin/cf-wrangler.js` |
| wersja | ta sama co `wrangler` 4.142.0 (nie ma `--version`) |
| silnik | `workerd` z pakietu Wranglera; bez konta Cloudflare i bez sieci |
| stan lokalny | `.wrangler/state/v3` (KV, D1, R2, cache) i `.cloudflare/` (typy, wynik budowy) w katalogu projektu |
| kody | 0 sukces; 1 błąd konfiguracji lub wykonania; 2 nieznane podpolecenie albo opcja |

Kiedy co innego: projekt z `wrangler.toml`/`wrangler.jsonc`, wdrożenie (`deploy`), sekrety, KV i D1
z wiersza poleceń — `wrangler`; Netlify i Vercel — `netlify`, `vercel`; strona na serwerze Danaco —
`caddy`.

## Wywołanie

```
cf-wrangler dev [--local] [--host ADRES] [--port N] [--mode TRYB]
cf-wrangler build [--mode TRYB]
```

`--local` jest jedynym sensownym trybem bez konta (`--no-local` to błąd opcji, kod 2). `--mode`
przekazuje tryb do funkcji konfiguracji (`({ mode }) => …`). Podgląd budowy (`isPreview`) włącza
zmienna `CLOUDFLARE_PREVIEW_BUILD=true`.

## Przepisy

### Tylko dev i build, kod 2 dla reszty

```bash przepis
# opcja-spoza-pomocy: --nieznana — celowo błędna opcja, sprawdza kod 2
cf-wrangler --help > p.txt 2>&1 || echo "--help: kod=$?"
cat p.txt
cf-wrangler dev --nieznana > o.txt 2>&1 || echo "nieznana opcja: kod=$?"
cat o.txt
# oczekiwane: --help: kod=2
# oczekiwane: Usage: cf-wrangler <dev|build> [args]
# oczekiwane: nieznana opcja: kod=2
# oczekiwane: Unknown option '--nieznana'
```

### Lokalny Worker z pliku wzorcowego

```bash przepis
# limit: 150
cp "$SKILL_DIR/assets/worker/index.js" "$SKILL_DIR/assets/worker/cloudflare.config.ts" .
bash "$SKILL_DIR/scripts/serwer-dev.sh" start
python3 -c "import urllib.request as u; print(u.urlopen('http://127.0.0.1:$(cat dev.port)/faktury/12').read().decode())"
bash "$SKILL_DIR/scripts/serwer-dev.sh" stop
# oczekiwane: Worker gotowy: http://127.0.0.1:
# oczekiwane: "sciezka":"/faktury/12"
# oczekiwane: zatrzymano
```

`serwer-dev.sh` bierze wolny port, uruchamia `cf-wrangler dev --local --host 127.0.0.1`, czeka na
wiersz `Ready on` w `dev.log` i zapisuje PID. `stop` wysyła SIGINT do tego PID — Wrangler zamyka
wtedy także procesy `workerd`. Serwer był gotowy po ok. 3 s.

### Zmienne, KV i tryb z funkcji konfiguracji

```bash przepis
# limit: 150
cp "$SKILL_DIR/assets/kv/index.js" "$SKILL_DIR/assets/kv/cloudflare.config.ts" .
bash "$SKILL_DIR/scripts/serwer-dev.sh" start --mode staging > /dev/null
python3 -c "import urllib.request as u; print(u.urlopen('http://127.0.0.1:$(cat dev.port)/').read().decode())"
bash "$SKILL_DIR/scripts/serwer-dev.sh" stop > /dev/null
grep -E 'env\.(TRYB|MAGAZYN)' dev.log | tr -s ' '
# oczekiwane: {"tryb":"staging","kv":"wartosc-kv"}
# oczekiwane: env.MAGAZYN KV Namespace local
```

Powiązania deklaruje pole `worker.env` (`{ type: "text", value }`, `{ type: "kv" }`, `secret`, `queue`,
`worker` i inne). KV w trybie lokalnym zapisuje się w `.wrangler/state/v3/kv` i przetrwa restart.

### Budowa paczki wyjściowej

```bash przepis
# limit: 150
cp "$SKILL_DIR/assets/worker/index.js" "$SKILL_DIR/assets/worker/cloudflare.config.ts" .
cf-wrangler build && echo "build: kod 0"
cat .cloudflare/output/v0/config.json; echo
python3 -c "import json; w=json.load(open('.cloudflare/output/v0/workers/default/worker.config.json')); print(w['name'], w['manifest']['mainModule'])"
# oczekiwane: build: kod 0
# oczekiwane: {"buildContext":{"isPreview":false}}
# oczekiwane: worker-wzorcowy index.js
```

`build` nic nie wypisuje przy sukcesie. Wynik: `.cloudflare/output/v0/config.json`,
`workers/default/worker.config.json` (nazwa, data zgodności, manifest modułów) i `bundle/` z kodem.

### Brak cloudflare.config.ts

```bash przepis
# limit: 120
# opcja-spoza-pomocy: --local, --port — parser parseDevArgs w wrangler-dist/cli.js (cf-wrangler nie ma pomocy)
echo 'name = "stary"' > wrangler.toml
timeout 90 cf-wrangler dev --local --port 0 > e.txt 2>&1 || echo "kod=$?"
head -1 e.txt
# oczekiwane: kod=1
# oczekiwane: cloudflare.config.ts is required
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `cloudflare.config.ts is required…` | projekt w starym formacie | `wrangler dev` albo dopisz `cloudflare.config.ts` |
| kod 2 przy `--help`, `--version`, `deploy` | tylko `dev` i `build` | opcje i wdrożenie: `wrangler` |
| `Invalid cloudflare.config.ts` | pole spoza schematu (np. `main`, `vars`) | `entrypoint`, `compatibilityDate`, `env` — `references/konfiguracja.md` |
| `Ready on http://localhost:PORT` | komunikat podaje `localhost` | nasłuch zgodny z `--host 127.0.0.1` |
| serwer działa po zakończeniu skryptu | proces w tle | `serwer-dev.sh stop` (SIGINT po PID), nigdy `pkill -f` |
| stan KV z poprzedniej próby | `.wrangler/state` w katalogu projektu | usuń katalog stanu albo pracuj w nowym katalogu |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/serwer-dev.sh` | start lokalnego Workera na wolnym porcie z czekaniem na gotowość i zatrzymanie po PID |
| `scripts/wolny-port.py` | wolny port na 127.0.0.1 bez zderzeń z innymi agentami |
| `assets/worker/index.js` | najprostszy Worker do sprawdzenia, że żądanie przechodzi przez kod |
| `assets/worker/cloudflare.config.ts` | minimalna konfiguracja w nowym formacie (obiekt z polem `worker`) |
| `assets/kv/index.js` | Worker zapisujący i czytający KV oraz zwracający tryb ze zmiennej |
| `assets/kv/cloudflare.config.ts` | konfiguracja jako funkcja trybu ze zmienną tekstową i KV |
| `references/konfiguracja.md` | pola `cloudflare.config.ts`, powiązania `env`, `wrangler.config.ts`, wynik budowy, przejście z `wrangler.toml` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cf-wrangler` · danaco-id-0256 · plik `SKILL.md`
