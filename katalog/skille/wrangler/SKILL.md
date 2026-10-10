---
name: wrangler
description: "Buduje, uruchamia lokalnie i wdraża projekty Cloudflare (Wrangler 4.147 z silnikiem workerd): Workers, strony statyczne z Workerem przed plikami, bazy D1, KV i R2 w trybie lokalnym, paczka wdrożeniowa bez konta (--dry-run) i wdrożenie z tokenem API. Używaj zawsze, gdy projekt klienta działa albo ma działać na Cloudflare Workers lub Pages, trzeba sprawdzić Workera, nagłówki bezpieczeństwa, przekierowania albo zapytania D1 przed wdrożeniem, przygotować wdrożenie w CI albo ocenić, czego brakuje do prawdziwego wdrożenia."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0367
  program: wrangler
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.147.0"
---

# wrangler

Wrangler czyta `wrangler.toml` (albo `wrangler.jsonc`), buduje kod Workera esbuildem i uruchamia
go lokalnie w `workerd` — tym samym silniku, który działa w sieci Cloudflare. Ten sam plik opisuje
wiązania: pliki statyczne (`[assets]`), D1, KV, R2, zmienne.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `wrangler` → nakładka (Node 26, `WRANGLER_SEND_METRICS=false`); alias `wrangler2` |
| wersja | 4.147.0 |
| bez konta | `dev`, `deploy --dry-run`, `d1 … --local`, `kv … --local`, `r2 … --local` |
| z kontem | `deploy`, `pages deploy`, `secret put`, `tail` — `CLOUDFLARE_API_TOKEN` i `CLOUDFLARE_ACCOUNT_ID` od właściciela |
| stan lokalny | katalog `.wrangler/` w projekcie (bazy D1, KV, pamięć budowania) |
| dzienniki | `~/.config/.wrangler/logs` |

**Wdrożenie tylko na polecenie i z tokenem ze zlecenia.** `wrangler deploy --temporary` tworzy
publiczny Worker na koncie tymczasowym poza kontrolą Danaco — nie używaj go jako obejścia braku
tokenu.

Kiedy co innego: projekt na Netlify — `netlify`; na Vercel — `vercel`; rekordy DNS w Cloudflare —
`dnscontrol`; strona na serwerze Danaco — `caddy`; testy przeglądarkowe lokalnego adresu —
`playwright`, `lighthouse`.

## Przepisy

### Worker przed plikami statycznymi: lokalny podgląd

```bash przepis
mkdir -p public src && echo '<h1>Sklep</h1>' > public/index.html
cp "$SKILL_DIR/assets/wrangler.toml" . && cp "$SKILL_DIR/assets/index.js" src/
wrangler dev --ip 127.0.0.1 --port 38411 --local-protocol http > dev.log 2>&1 & w=$!
trap 'kill $w 2>/dev/null; wait $w 2>/dev/null || true' EXIT
for _ in $(seq 150); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38411/ && break; sleep 0.2; done
curl -sI --noproxy '*' http://127.0.0.1:38411/ | grep -iE '^(strict-transport|x-content-type)' | tr -d '\r'
curl -s --noproxy '*' http://127.0.0.1:38411/api/czas; echo
curl -s --noproxy '*' -o /dev/null -w 'brak: %{http_code}\n' http://127.0.0.1:38411/brak
# oczekiwane: Strict-Transport-Security: max-age=31536000
# oczekiwane: {"ok":true}
# oczekiwane: brak: 404
```

`run_worker_first = true` w `[assets]` jest konieczne, żeby Worker widział także żądania o pliki
statyczne — bez tego pliki idą z pominięciem kodu i nagłówki się nie dodają. Serwer startuje
w około 2 s. Zatrzymuj po PID z `$!` (zabija też `workerd`), nigdy `pkill -f`, które trafia we
własną powłokę.

### Paczka wdrożeniowa bez konta

```bash przepis
mkdir -p public src && echo '<h1>Sklep</h1>' > public/index.html
cp "$SKILL_DIR/assets/wrangler.toml" . && cp "$SKILL_DIR/assets/index.js" src/
wrangler deploy --dry-run --outdir dist > suchy.log 2>&1
grep -c 'dry-run: exiting now' suchy.log
ls dist | grep -x index.js
# oczekiwane: 1
# oczekiwane: index.js
```

`--dry-run` buduje dokładnie to, co poszłoby do Cloudflare, i wypisuje wiązania — błędy importów
i składni wychodzą tu, nie w CI.

### Baza D1 lokalnie

```bash przepis
mkdir -p public src && cp "$SKILL_DIR/assets/wrangler.toml" . && cp "$SKILL_DIR/assets/index.js" src/
printf '[[d1_databases]]\nbinding = "DB"\ndatabase_name = "sklep"\ndatabase_id = "00000000-0000-0000-0000-000000000000"\n' >> wrangler.toml
wrangler d1 execute sklep --local --command "CREATE TABLE zam (id INTEGER PRIMARY KEY, kwota INTEGER); INSERT INTO zam (kwota) VALUES (120), (80);" > /dev/null 2>&1
wrangler d1 execute sklep --local --json --command "SELECT SUM(kwota) AS suma FROM zam" 2>/dev/null | python3 -c 'import json, sys; print(json.load(sys.stdin)[0]["results"])'
# oczekiwane: [{'suma': 200}]
```

Migracje: `wrangler d1 migrations create sklep nazwa`, `… apply sklep --local`, a po akceptacji
`… apply sklep --remote` z tokenem. `--local` pracuje na pliku SQLite w `.wrangler/state`.

### Brak tokenu przy wdrożeniu

```bash przepis
mkdir -p public src && echo '<h1>Sklep</h1>' > public/index.html
cp "$SKILL_DIR/assets/wrangler.toml" . && cp "$SKILL_DIR/assets/index.js" src/
env -u CLOUDFLARE_API_TOKEN wrangler deploy > wdrozenie.log 2>&1 || echo "kod=$?"
grep -o "necessary to set a CLOUDFLARE_API_TOKEN" wdrozenie.log
wrangler whoami 2>&1 | grep -o 'You are not authenticated'
# oczekiwane: kod=1
# oczekiwane: necessary to set a CLOUDFLARE_API_TOKEN
# oczekiwane: You are not authenticated
```

`whoami` kończy się kodem 0 także bez logowania — o gotowości świadczy treść, nie kod.

## Wdrożenie z tokenem

```bash przepis-bez-uruchomienia
# powód: wymaga tokenu API Cloudflare klienta i publikuje Workera
CLOUDFLARE_API_TOKEN="$TOKEN" CLOUDFLARE_ACCOUNT_ID="$KONTO" wrangler deploy
echo -n "$SEKRET_STRIPE" | CLOUDFLARE_API_TOKEN="$TOKEN" wrangler secret put STRIPE_KEY
CLOUDFLARE_API_TOKEN="$TOKEN" wrangler pages deploy public --project-name sklep --branch main
```

Sekrety tylko przez `secret put` ze standardowego wejścia — nigdy w `wrangler.toml` (`[vars]` są
jawne). Po wdrożeniu: `curl -sI https://domena/` (statusy, nagłówki, cache).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Worker nie dodaje nagłówków plikom statycznym | pliki obsłużone przed Workerem | `run_worker_first = true` |
| port 8787 zajęty, serwer słucha szerzej | domyślne `dev` | `--ip 127.0.0.1 --port PORT` |
| `necessary to set a CLOUDFLARE_API_TOKEN` | brak tokenu w środowisku nieinteraktywnym | token od właściciela |
| własna powłoka zabita przy sprzątaniu | `pkill -f` po wierszu poleceń | PID z `$!` |
| dane D1 „zniknęły” | `--local` i `--remote` to różne bazy | świadomie wybieraj tryb |

## Pliki paczki

- `assets/wrangler.toml` — sięgaj po niego jako wzorzec projektu: Worker z plikami statycznymi
  i `run_worker_first`.
- `assets/index.js` — wzorcowy Worker: trasa API i nagłówki bezpieczeństwa dla każdej odpowiedzi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wrangler` · danaco-id-0367 · plik `SKILL.md`
