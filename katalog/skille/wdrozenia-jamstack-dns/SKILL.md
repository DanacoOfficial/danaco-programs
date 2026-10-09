---
name: wdrozenia-jamstack-dns
description: "Strefy DNS jako kod (dnscontrol 5.2: import istniejącej strefy, check, preview, push, SPF/DMARC/CAA) oraz lokalny build i test stron JAMstack przed wdrożeniem na Cloudflare Workers/Pages (wrangler 4.142 z silnikiem workerd), Netlify (netlify-cli 27.10) i Vercel (CLI 60.1). Sięgaj po ten skill, gdy trzeba przygotować lub zmienić rekordy DNS domeny klienta z podglądem różnic, przenieść strefę do repozytorium, sprawdzić stronę statyczną z nagłówkami bezpieczeństwa w lokalnym Workerze, zbudować projekt Netlify/Vercel bez konta albo ocenić, co jest potrzebne do prawdziwego wdrożenia (tokeny)."
---

# Wdrożenia JAMstack i DNS jako kod

## 1. Do czego służy i jak wybrać drogę

| Zadanie | Narzędzie | Bez konta/tokenu |
|---|---|---|
| rekordy DNS: przygotowanie, przegląd zmian, plik strefy | `dnscontrol` | tak (dostawca `BIND` = plik na dysku) |
| zmiana u prawdziwego dostawcy DNS (Cloudflare, OVH…) | `dnscontrol` z `creds.json` | nie — klucz API od właściciela |
| Worker / strona na Cloudflare: lokalny test | `wrangler dev` (workerd) | tak |
| build Netlify / Vercel | `netlify build --offline`, `vercel build` | Netlify tak; Vercel wymaga ważnego tokenu nawet do build |
| wdrożenie na platformę | `netlify deploy`, `vercel deploy`, `wrangler deploy` | nie — `NETLIFY_AUTH_TOKEN`, `VERCEL_TOKEN`, `CLOUDFLARE_API_TOKEN` |
| strona na własnym serwerze Danaco | — | skill `caddy` (to tam działają witryny Danaco) |

**Zasada:** wdrożenie na cudzą platformę tylko na wyraźne polecenie i z tokenem dostarczonym przez
zlecenie. Tryby anonimowe (`netlify deploy --allow-anonymous`, `vercel deploy --temporary`,
`wrangler deploy --temporary`) tworzą prawdziwą, publiczną usługę poza kontrolą Danaco — nie używaj
ich jako obejścia braku tokenu. Tokenów nie zgaduj, nie wypisuj, nie wpisuj do plików projektu.

## 2. Uruchamianie

```bash
dnscontrol version     # v5.2.0
wrangler --version     # 4.142.0
netlify --version      # netlify-cli/27.10.0 linux-x64 node-v26.8.2
vercel --version       # 60.1.3
```

Wszystkie w PATH (`/danaco-nexus/danaco-programs/bin`), lekkie. Serwery deweloperskie (`wrangler dev`,
`netlify dev`) słuchają tylko na `127.0.0.1` i porcie z przydzielonego zakresu (`--ip 127.0.0.1
--port …`); zatrzymuj je po PID z `ss -ltnp 'sport = :PORT'`. Katalogi stanu `.wrangler/`,
`.netlify/`, `.vercel/` należą do projektu — każdy projekt we własnym katalogu.

## 3. DNS jako kod — dnscontrol

### Kryteria jakości strefy

- Apeks domeny (`@`) ma A/AAAA, nigdy CNAME (dnscontrol odrzuca — przepis 3).
- Każdy cel MX ma rekord A/AAAA (nie CNAME), host wysyłający pocztę ma zgodny PTR.
- Dokładnie jeden rekord SPF (`v=spf1 …`) na nazwę, najwyżej 10 zapytań DNS w rozwinięciu.
- DMARC na `_dmarc`: `p=none` tylko na okres obserwacji raportów, docelowo `quarantine`/`reject`.
- CAA wskazuje urzędy faktycznie używane (Let's Encrypt dla Caddy) — inaczej certyfikat nie powstanie.
- TTL: 300 s przed planowaną zmianą (dobę wcześniej), 3600+ w stanie stabilnym.
- Każda zmiana przechodzi `check` → `preview` (przegląd różnicy) → `push`; `preview` po `push` = 0 zmian.

### Przepis 1. Przeniesienie istniejącej strefy do kodu

```bash
mkdir -p zones   # plik strefy od dostawcy (eksport BIND) jako zones/DOMENA.zone
echo '{"bind":{"TYPE":"BIND","directory":"zones"}}' > creds.json
dnscontrol get-zones --format=js --out=dnsconfig.js bind DOMENA
```

Sprawdzone 01.10.2026 na strefie testowej (A, CNAME www, MX, SPF, DMARC, CAA): powstał
`dnsconfig.js` z rekordami `A("@", …)`, `CNAME("www", …)`, `MX("@", 1, …)`, `TXT(…)`, `CAA(…)` —
podpisany „a decent first draft and requires editing”. Składnia z nazwą typu jest przestarzała
(ostrzeżenie: użyj `dnscontrol get-zones bind DOMENA`), wynik ten sam.

**Pułapka znaleziona w teście:** szkic ma `SOA(…)` i `NAMESERVER(…)` zakomentowane oraz
`{no_ns: "true"}`. Pierwszy `preview` na takim szkicu chciał:
`MODIFY SOA … -> (default_not_set. default_not_set. 1 …)` i `DELETE … NS ns1…` — czyli zepsuć SOA i
skasować serwery nazw. Przed pierwszym `push` odkomentuj `SOA` i `NAMESERVER`, usuń `no_ns`; dopiero
`preview` pokazujący wyłącznie zamierzone zmiany jest gotowy do `push`.

Bez eksportu od dostawcy: zbierz rekordy `dig` (skill `narzedzia-archiwa-siec`, przepis 6) i zapisz
je w pliku strefy ręcznie — wtedy porównaj wynik `dig` przed i po migracji.

### Przepis 2. Zmiana z przeglądem różnicy (DMARC z `none` na `quarantine`)

```js
DMARC_BUILDER({policy: "quarantine", rua: ["mailto:postmaster@DOMENA"]}),
```
```bash
dnscontrol check            # No errors.
dnscontrol preview          # 1 correction: MODIFY _dmarc TXT ("…p=none…") -> ("…p=quarantine…")
dnscontrol push             # SUCCESS!, kod 0; numer seryjny SOA 2026100101 -> 2026100102
dnscontrol preview          # Done. 0 corrections.
```

Sprawdzone. `preview` to dokument do akceptacji — wklej go klientowi/właścicielowi przed `push`.
`DMARC_BUILDER` z `percent: 100` daje ostrzeżenie `DMARC pct tag depracated` — pomiń `percent`.
Podobnie `SPF_BUILDER` (spłaszcza `include:` poniżej limitu 10 zapytań) i `CAA_BUILDER`.

### Przepis 3. Walidacja łapie błędy, zanim trafią do dostawcy

```bash
# dodany CNAME("@", "inny.example.com.") obok A, MX, TXT, CAA na apeksie:
dnscontrol check   # kod 1, 5 błędów:
# ERROR: cannot create CNAME record for bare domain. Use ALIAS
# ERROR: cannot have CNAME and A record with same name … (oraz MX, TXT, CAA)
```

`check` nie łączy się z dostawcą — uruchamiaj go po każdej edycji. Zamiast CNAME na apeksie: A/AAAA
albo `ALIAS`/spłaszczanie po stronie dostawcy (Cloudflare `CF_PROXY`/CNAME flattening).

### Przepis 4. Pierwsze uruchomienie z dostawcą BIND — kod 1 mimo sukcesu

Gdy katalog `zones/` nie istnieje, `preview` i `push` kończą się kodem 1 (`zoneList failed:
directory "zones" does not exist`), choć `push` zapisuje plik (`SUCCESS!`). Kolejne uruchomienia —
kod 0. W automatyzacji zakładaj `zones/` przed pierwszym przebiegiem.

### Przepis 5. Prawdziwy dostawca

```json
{"cloudflare": {"TYPE": "CLOUDFLAREAPI", "apitoken": "$CLOUDFLARE_API_TOKEN"}}
```

Struktura `dnsconfig.js` się nie zmienia, zmienia się `NewDnsProvider("cloudflare")` i
`creds.json` (wartości ze zmiennych środowiskowych — `creds.json` nie trafia do repozytorium).
`preview` u prawdziwego dostawcy tylko czyta; `push` zmienia produkcję — wyłącznie po akceptacji
`preview`. Po `push`: `dig @<serwer NS dostawcy> rekord` (odpowiedź autorytatywna), potem resolvery
publiczne po upływie TTL.

## 4. Cloudflare Workers lokalnie — wrangler

### Przepis 6. Strona statyczna + Worker dodający nagłówki bezpieczeństwa

```toml
# wrangler.toml
name = "proba"
main = "src/index.js"
compatibility_date = "2026-09-01"
[assets]
directory = "public"
binding = "ASSETS"
run_worker_first = true
```
```js
export default {
  async fetch(req, env) {
    const odp = await env.ASSETS.fetch(req);
    const h = new Headers(odp.headers);
    h.set("Strict-Transport-Security", "max-age=31536000");
    h.set("X-Content-Type-Options", "nosniff");
    h.set("Content-Security-Policy", "default-src 'self'");
    return new Response(odp.body, { status: odp.status, headers: h });
  }
};
```
```bash
wrangler dev --port 16020 --ip 127.0.0.1 --local-protocol http &
curl -sI http://127.0.0.1:16020/        # 200, Content-Type text/html, Cache-Control: public, max-age=0, must-revalidate,
                                        # ETag, Strict-Transport-Security, Content-Security-Policy, X-Content-Type-Options
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:16020/brak    # 404
```

Sprawdzone 01.10.2026: serwer gotowy po ~1 s, bez konta Cloudflare (prawdziwy silnik `workerd`).
`run_worker_first = true` jest konieczne, żeby Worker widział też żądania o pliki statyczne —
bez tego zasoby idą z pominięciem kodu i nagłówki się nie dodadzą. Kryteria przed wdrożeniem:
statusy (200/404/301 zgodnie z oczekiwaniem), `Content-Type` z `charset`, nagłówki bezpieczeństwa,
polityka cache (HTML krótko, zasoby z odciskiem w nazwie długo), test w przeglądarce (skill
`chrome-for-testing`) i dostępności (`pa11y`/`lighthouse`) na lokalnym adresie.

**Pułapka sprawdzona boleśnie:** zatrzymanie przez `pkill -f 'wrangler dev …'`/pętlę po `pgrep -f`
zabiło własną powłokę (wzorzec pasuje do jej wiersza poleceń). Zatrzymuj po PID z
`ss -ltnp 'sport = :16020'` (proces `workerd`) i PID procesu `wrangler` zapisanym przy starcie.

### Przepis 7. Wdrożenie (gdy jest token i polecenie)

```bash
CLOUDFLARE_API_TOKEN="$TOKEN" wrangler deploy      # bez tokenu: błąd, kod 1
wrangler whoami                                    # bez logowania: „You are not authenticated”, kod 0
```

`whoami`/`status` kończą się kodem 0 także bez logowania — o gotowości do wdrożenia świadczy treść,
nie kod. Zasoby danych (`wrangler d1 … --local`, `kv … --local`) działają lokalnie na plikach w
`.wrangler/`.

## 5. Netlify i Vercel

### Przepis 8. Build Netlify bez konta

```toml
# netlify.toml
[build]
publish = "public"
command = "npm run build"
```
```bash
netlify build --offline     # „Netlify Build Complete”, ~1,9 s dla projektu statycznego; funkcje z functions.directory pakowane
```

`--offline` NIE sprawdza `_redirects` ani `_headers` (sprawdzone: plik z regułą `301` i nagłówkiem
przeszedł bez żadnego komunikatu) — reguły przekierowań i nagłówków testuj lokalnie przez
`netlify dev` albo po wdrożeniu `curl -sI`. Wdrożenie: `NETLIFY_AUTH_TOKEN="$TOKEN" netlify deploy
--dir=public --prod` (bez tokenu: `Authentication required. NETLIFY_AUTH_TOKEN is not set`, kod 1).

### Przepis 9. Vercel — build wymaga ważnych poświadczeń

`vercel build --yes` bez tokenu kończy się `Error: The specified token is not valid` (kod 1), a
`vercel deploy --yes` — `No existing credentials found` (kod 1). Lokalnie bez konta zbudujesz
projekt jego własnym narzędziem (`npm run build`, `next build`) i sprawdzisz wynik statycznie;
`vercel build` ma sens dopiero z `--token` i powiązanym projektem (`.vercel/project.json`).

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `preview` chce zmienić SOA na `default_not_set` i skasować NS | szkic z `get-zones` ma SOA/NS zakomentowane | odkomentuj, usuń `no_ns` (przepis 1) |
| `cannot create CNAME record for bare domain` | CNAME na `@` | A/AAAA albo ALIAS |
| kod 1 przy pierwszym `push` mimo `SUCCESS!` | brak katalogu `zones/` | `mkdir zones` przed pierwszym przebiegiem |
| `DMARC pct tag depracated` | parametr `percent` | pomiń |
| Worker nie dodaje nagłówków plikom statycznym | zasoby obsłużone przed Workerem | `run_worker_first = true` |
| `deploy` wymaga tokenu | brak `*_TOKEN` | token od właściciela; nie tryby anonimowe |
| własna powłoka zabita przy sprzątaniu | `pkill -f`/`pgrep -f` po wierszu poleceń | zatrzymuj po PID |
| `_redirects` nie działa po wdrożeniu | `build --offline` go nie sprawdza | `netlify dev` + `curl -sI` |

## 7. Weryfikacja i łączenie

DNS: `dnscontrol preview` = 0 zmian po `push`; `dig` u serwera autorytatywnego i publicznego;
`checkdmarc` (skill `bezpieczenstwo-poczty-i-biura`) dla SPF/DMARC; `testssl-sh` po zmianie CAA lub
adresu. Strony: `curl -sI` (statusy, nagłówki), `chrome-for-testing` (zrzut), `lighthouse`/`pa11y`.
Hosting na własnym serwerze — skill `caddy`.

## 8. Licencja

dnscontrol — MIT; wrangler i workerd — Apache-2.0/MIT; netlify-cli — MIT; vercel CLI — Apache-2.0.
Konta i usługi platform podlegają ich własnym regulaminom.
