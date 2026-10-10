---
name: netlify
description: "Buduje, uruchamia lokalnie i wdraża projekty Netlify (netlify-cli 27.10.2): budowa według netlify.toml bez konta (build --offline), lokalny serwer z regułami nagłówków i przekierowań (dev --offline), funkcje, zmienne i wdrożenie z tokenem NETLIFY_AUTH_TOKEN (deploy, deploy --prod). Używaj zawsze, gdy projekt klienta jest hostowany albo ma być hostowany na Netlify, trzeba sprawdzić netlify.toml, _redirects albo _headers przed wdrożeniem, przygotować wdrożenie w CI albo ocenić, czego brakuje do publikacji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0312
  program: netlify
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "27.10.2"
---

# netlify

Netlify CLI odtwarza lokalnie potok platformy: `build` uruchamia polecenie z `[build]`, wtyczki
i pakowanie funkcji; `dev` serwuje wynik z regułami nagłówków i przekierowań; `deploy` wysyła
katalog publikacji na konto.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `netlify` → nakładka (Node 26, `NETLIFY_TELEMETRY_DISABLED=1`); alias `ntl` |
| wersja | netlify-cli/27.10.2 |
| bez konta | `build --offline`, `dev --offline` |
| z kontem | `deploy`, `deploy --prod`, `env:set`, `sites:*` — `NETLIFY_AUTH_TOKEN` i `NETLIFY_SITE_ID` od właściciela |
| stan | katalog `.netlify/` w projekcie |

**Wdrożenie tylko na polecenie i z tokenem ze zlecenia.** `deploy --allow-anonymous` publikuje
stronę na cudzym koncie bez kontroli Danaco — nie używaj go zamiast tokenu.

Kiedy co innego: Cloudflare — `wrangler`; Vercel — `vercel`; sama budowa strony statycznej —
narzędzie projektu (`hugo`, `npm run build`); hosting na serwerze Danaco — `caddy`.

## Przepisy

### Budowa bez konta

```bash przepis
mkdir -p public && echo '<h1>Sklep</h1>' > public/index.html
cp "$SKILL_DIR/assets/netlify.toml" .
netlify build --offline > budowa.log 2>&1
grep -c 'Netlify Build Complete' budowa.log
grep -x budowa budowa.log
# oczekiwane: 1
# oczekiwane: budowa
```

Bez `command` w `[build]` CLI wykrywa framework i pyta interaktywnie — w skrypcie kończy się
błędem readline (kod 13). `build --offline` **nie sprawdza** reguł nagłówków ani przekierowań.

### Nagłówki i przekierowania lokalnie

```bash przepis
mkdir -p public && echo '<h1>Sklep</h1>' > public/index.html
cp "$SKILL_DIR/assets/netlify.toml" .
netlify dev --offline --dir public --port 38511 > dev.log 2>&1 & d=$!
trap 'kill $d 2>/dev/null; wait $d 2>/dev/null || true' EXIT
for _ in $(seq 150); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38511/ && break; sleep 0.2; done
curl -sI --noproxy '*' http://127.0.0.1:38511/ | grep -i '^x-frame-options' | tr -d '\r'
curl -sI --noproxy '*' http://127.0.0.1:38511/stara | grep -iE '^(HTTP|location)' | tr -d '\r'
# oczekiwane: X-Frame-Options: DENY
# oczekiwane: HTTP/1.1 301 Moved Permanently
# oczekiwane: Location: /
```

`dev` stosuje `[[headers]]`, `[[redirects]]` oraz pliki `_headers` i `_redirects` z katalogu
publikacji. Przy frameworku z własnym serwerem: `netlify dev -c "hugo server" --target-port 1313`.

### Brak tokenu przy wdrożeniu

```bash przepis
mkdir -p public && echo '<h1>Sklep</h1>' > public/index.html
cp "$SKILL_DIR/assets/netlify.toml" .
env -u NETLIFY_AUTH_TOKEN netlify deploy --dir=public > wdrozenie.log 2>&1 || echo "kod=$?"
grep -o 'NETLIFY_AUTH_TOKEN is not set' wdrozenie.log
# oczekiwane: kod=1
# oczekiwane: NETLIFY_AUTH_TOKEN is not set
```

`netlify status` bez logowania kończy się kodem 0 — o gotowości świadczy treść, nie kod.

## Wdrożenie z tokenem

```bash przepis-bez-uruchomienia
# powód: wymaga tokenu Netlify klienta i publikuje stronę
NETLIFY_AUTH_TOKEN="$TOKEN" NETLIFY_SITE_ID="$STRONA" netlify deploy --dir=public --message "wydanie 1.4"
NETLIFY_AUTH_TOKEN="$TOKEN" NETLIFY_SITE_ID="$STRONA" netlify deploy --dir=public --prod
NETLIFY_AUTH_TOKEN="$TOKEN" netlify env:set API_URL https://api.sklep.pl --context production
```

Bez `--prod` powstaje wdrożenie podglądowe z osobnym adresem — sprawdź je (`curl -sI`, test
przeglądarkowy), dopiero potem `--prod`. Po wdrożeniu sprawdź na prawdziwym adresie nagłówki
i przekierowania.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd readline, kod 13 | brak `command` w `[build]` | wpisz polecenie budowy |
| `_redirects` nie działa po wdrożeniu | `build --offline` go nie sprawdza | `netlify dev` i `curl -sI` przed wdrożeniem |
| `NETLIFY_AUTH_TOKEN is not set` | brak tokenu | token od właściciela |
| `dev` koliduje z innym serwerem | domyślny port | zawsze `--port` |
| `DeprecationWarning: util._extend` | Node 26 | ostrzeżenie nieszkodliwe |
| proces `dev` zostaje | serwer bez końca | `kill $!` w `trap` |

## Pliki paczki

- `assets/netlify.toml` — sięgaj po niego jako wzorzec konfiguracji: budowa, nagłówek
  bezpieczeństwa i przekierowanie 301.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `netlify` · danaco-id-0312 · plik `SKILL.md`
