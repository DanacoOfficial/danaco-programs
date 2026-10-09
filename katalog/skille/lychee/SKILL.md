---
name: lychee
description: "lychee 0.24.2 (Rust) — równoległe sprawdzanie odnośników w HTML, Markdown i innych plikach oraz pod adresami URL: martwe linki (404, 403), brakujące pliki lokalne, kotwice #fragment (--include-fragments), przekierowania, przekroczenia czasu, e-maile (--include-mail); ścieżki od korzenia strony (--root-dir), tryb --offline, konfiguracja lychee.toml i .lycheeignore, raporty compact/detailed/json/markdown/junit, kody wyjścia 0/2 do bramki. Obowiązkowy dla materiałów web. Użyj, gdy pada „sprawdź linki w zbudowanej stronie”, „martwe odnośniki w dokumentacji/README”, „czy kotwice w spisie treści działają”, „raport linków do CI”, „linki przed publikacją”. Pełzanie po całej witrynie z serwera → linkinator; poprawność HTML → vnu; dostępność → achecker."
license: lychee — MIT lub Apache-2.0 (do wyboru) — bez ograniczeń użycia komercyjnego.
---

# lychee — sprawdzanie odnośników

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`lychee` wyciąga odnośniki z podanych wejść (pliki, katalogi, globy, URL-e, stdin) — z `<a href>`,
`<img src>`, `<link href>`, Markdownu `[tekst](url)` i gołych adresów w tekście — i sprawdza je
równolegle: URL-e sieciowe żądaniem HTTP (kod odpowiedzi, przekierowania, czas), pliki lokalne —
istnieniem na dysku, a z `--include-fragments` także istnieniem kotwicy `#id`. Wynik to raport
z miejscem błędu (`at wiersz:kolumna`) i kod wyjścia gotowy do bramki.

Rejestr oznacza lychee jako obowiązkowy dla materiałów web: po zbudowaniu strony i przed publikacją
dokumentacji.

Kiedy NIE — i czym to zrobić na tym serwerze:

| Zadanie | Narzędzie | Różnica (sprawdzone 29.09.2026) |
|---|---|---|
| pełzanie po witrynie od strony głównej | `linkinator` 8.1.0 (`linkinator dist --recurse`) | sam serwuje katalog i rozwiązuje `/css/…`; lychee sprawdza tylko linki z podanych plików |
| poprawność HTML | `vnu` (skill `vnu`) | lychee nie ocenia składni |
| dostępność, SEO, wydajność | `achecker`, `pa11y`, `lighthouse` | — |
| treść strony docelowej | `curl`, `playwright` | lychee patrzy tylko na status |
| linki w PDF, DOCX | najpierw tekst (`pdftotext`, `pandoc`) albo `--preprocess` | lychee czyta formaty tekstowe |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `lychee` → `/danaco-nexus/danaco-programs/bin/lychee` (dowiązanie) → `/danaco-nexus/danaco-programs/web/lychee/program/lychee` |
| Wersja | `lychee --version` → `lychee 0.24.2` |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/web.json`, `"polecenie": "lychee"`, `"obowiazkowy_dla": ["web"]` |
| Wywołanie z rejestru | `lychee --root-dir "$PWD/dist" --format markdown --output linki.md 'dist/**/*.html'` |
| Konfiguracja projektu | `lychee.toml` (wskazywany `--config`), `.lycheeignore` w bieżącym katalogu |
| Strona podręcznika | `lychee --generate man` (także uzupełnianie powłoki: `complete-bash` itd.) |

## 3. Pliki tymczasowe i cache

- Bez opcji `lychee` niczego nie zapisuje. Raporty kieruj `-o` do `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`
  albo do katalogu artefaktów CI — nie do repozytorium.
- `--cache` zapisuje plik **`.lycheecache` w bieżącym katalogu** (sprawdzone: 136 B, wiersze
  `url,status,znacznik czasu`). Uruchomiony w repozytorium zostawi tam plik — używaj `--cache` tylko
  z katalogu w `$TMPDIR` albo dopisz `.lycheecache` do `.gitignore`; `--max-cache-age` ogranicza wiek wpisów.
- Sprawdzanie adresów sieciowych to prawdziwy ruch do cudzych serwerów — podczas prób i iteracji nad
  skryptem używaj `--offline` lub lokalnego serwera testowego (przepis 1).

## 4. Przegląd opcji

| Opcja | Znaczenie |
|---|---|
| `-n, --no-progress` | bez paska postępu (CI, logi) |
| `--offline` | tylko odnośniki lokalne, bez sieci |
| `--root-dir /abs/ścieżka` | rozwiązywanie linków od korzenia (`/css/style.css`) w plikach lokalnych — bez tego błąd |
| `-b, --base-url URL` | baza dla linków względnych |
| `--index-files index.html` | link do katalogu wymaga pliku indeksu |
| `--fallback-extensions html,htm` | próbuj rozszerzeń dla plików bez rozszerzenia |
| `--include-fragments[=anchor-only\|text-only\|full]` | sprawdzaj kotwice `#id` (domyślnie nie) |
| `--include-mail` | sprawdzaj `mailto:` (domyślnie wykluczone) — wolne, łączy się z serwerem pocztowym |
| `--include-wikilinks`, `--include-verbatim` | linki `[[…]]`; linki w blokach kodu |
| `-a, --accept '200..=299,403'` | akceptowane kody |
| `--accept-timeouts` | przekroczenia czasu nie psują kodu wyjścia |
| `-t, --timeout S` (20), `--max-retries N`, `-r, --retry-wait-time` | czasy i ponowienia |
| `-m, --max-redirects N` | limit przekierowań (0 = 301 to błąd) |
| `-u, --user-agent`, `-H, --header K:W`, `--basic-auth`, `--cookie-jar`, `--github-token` | nagłówki i uwierzytelnianie |
| `--exclude REGEX`, `--exclude-file`, `--exclude-path`, `-E/--exclude-all-private`, `--exclude-private`, `--exclude-loopback`, `--exclude-link-local` | wykluczenia |
| `--include REGEX`, `-s, --scheme https` | zawężenie do wzorca/schematu |
| `--remap 'WZORZEC ZAMIANA'` | podmiana adresów przed sprawdzeniem (np. produkcja → staging) |
| `--require-https` | zgłaszaj `http://`, gdy dostępne `https://` |
| `--max-concurrency N`, `--host-concurrency N`, `--host-request-interval CZAS`, `-T, --threads` | tempo i równoległość |
| `-f compact\|detailed\|json\|junit\|markdown`, `-o PLIK`, `--mode plain\|color\|emoji\|task` | raport |
| `--dump`, `--dump-inputs` | wypisz linki / pliki wejściowe bez sprawdzania |
| `--files-from PLIK`, `--skip-missing`, `--hidden`, `--no-ignore`, `--glob-ignore-case`, `--default-extension` | wybór wejść |
| `-p, --preprocess POLECENIE` | przetwórz plik poleceniem przed wyciągnięciem linków |
| `--suggest` | propozycje zamienników z archiwum Wayback |
| `-c, --config lychee.toml`, `--cache` | konfiguracja, pamięć wyników |

Kody wyjścia (sprawdzone): **0** — brak błędów, **2** — błędne linki lub przekroczenia czasu
(z `--accept-timeouts` przekroczenia dają 0).

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Katalog prób: `P="$TMPDIR/lychee-proba"; mkdir -p "$P/dist/css" "$P/dist/blog"; cd "$P"`.

### Przepis 1. Lokalny serwer testowy zamiast cudzych domen

```bash
cat > serwer.py <<'EOF'
import http.server, time
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        p = self.path
        if p == '/ok': self.send_response(200); self.end_headers(); self.wfile.write(b'<h1 id="cel">ok</h1>')
        elif p == '/przekierowanie': self.send_response(301); self.send_header('Location', '/ok'); self.end_headers()
        elif p == '/wolno': time.sleep(4); self.send_response(200); self.end_headers()
        elif p == '/bot': self.send_response(403 if 'lychee' in self.headers.get('User-Agent','').lower() else 200); self.end_headers()
        else: self.send_response(404); self.end_headers()
    do_HEAD = do_GET
http.server.ThreadingHTTPServer(('127.0.0.1', 18780), H).serve_forever()
EOF
timeout 600 /usr/bin/python3 serwer.py &
```

Odtwarza typowe przypadki (200, 301, 403 dla botów, 404, wolna odpowiedź) bez ruchu do internetu.

### Przepis 2. Pierwsze sprawdzenie zbudowanej strony

```bash
cat > dist/index.html <<'EOF'
<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>Start</title><link rel="stylesheet" href="/css/style.css"></head>
<body>
<a href="o-nas.html#zespol">Zespół</a>
<a href="o-nas.html#nie-ma">Brak kotwicy</a>
<a href="cennik.html">Cennik (brak pliku)</a>
<a href="/blog/">Blog</a>
<a href="http://127.0.0.1:18780/ok">OK</a>
<a href="http://127.0.0.1:18780/brak">404</a>
<a href="http://127.0.0.1:18780/przekierowanie">301</a>
<a href="http://127.0.0.1:18780/bot">bot</a>
<a href="mailto:biuro@danaco-group.pl">Mail</a>
<img src="logo.png" alt="logo">
</body></html>
EOF
printf '<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>O nas</title></head><body><h2 id="zespol">Zespół</h2></body></html>\n' > dist/o-nas.html
printf 'body{margin:0}\n' > dist/css/style.css
printf '<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>Blog</title></head><body></body></html>\n' > dist/blog/index.html
lychee --no-progress dist/index.html; echo $?
# [ERROR] error: (at 1:109) | Cannot resolve root-relative link '/css/style.css': To resolve root-relative links in local files, provide a root dir
# [ERROR] error: (at 6:10) | Cannot resolve root-relative link '/blog/': …
# [ERROR] file:///…/dist/cennik.html (at 5:10) | File not found. Check if file exists and path is correct
# [ERROR] file:///…/dist/logo.png (at 12:11) | File not found. …
# [403] http://127.0.0.1:18780/bot (at 10:10) | Rejected status code: 403 Forbidden
# [404] http://127.0.0.1:18780/brak (at 8:10) | Rejected status code: 404 Not Found
# 🔍 11 Total 🔗 10 Unique ✅ 4 OK 🚫 6 Errors 👻 1 Excluded 🔀 1 Redirects
# 2
```

`mailto:` jest domyślnie wykluczony, przekierowanie 301 → 200 liczy się jako poprawne (z podpowiedzią,
żeby zamienić adres na docelowy), a kotwica `#nie-ma` nie jest sprawdzana bez `--include-fragments`.

### Przepis 3. Strona z linkami od korzenia i kotwicami

```bash
lychee --no-progress --root-dir "$P/dist" --include-fragments dist/index.html
# [ERROR] file:///…/dist/cennik.html … | File not found …
# [ERROR] file:///…/dist/logo.png … | File not found …
# [ERROR] file:///…/dist/o-nas.html#nie-ma (at 4:10) | Cannot find fragment
# [403] …/bot   [404] …/brak
# 🔍 11 Total ✅ 5 OK 🚫 5 Errors
```

`--root-dir` musi być ścieżką bezwzględną (`"$PWD/dist"`). Kotwice w spisach treści, przypisach
i menu to najczęstsze ciche usterki dokumentacji — w bramce zawsze `--include-fragments`.

### Przepis 4. Katalogi i pliki indeksu

```bash
lychee --no-progress --offline --root-dir "$P/dist" --index-files index.html dist/index.html
# /blog/ poprawny tylko, gdy istnieje dist/blog/index.html
```

Bez `--index-files` wystarczy istnienie katalogu; generatory stron publikują „ładne adresy” jako
`katalog/index.html`, więc warto wymagać pliku indeksu.

### Przepis 5. Serwisy blokujące boty i kody do zaakceptowania

```bash
lychee --no-progress --root-dir "$P/dist" -u "Mozilla/5.0 (Danaco QA)" dist/index.html   # /bot → 200
lychee --no-progress --root-dir "$P/dist" -a '200..=299,403' dist/index.html              # 403 akceptowany
```

Serwisy (np. sieci społecznościowe) odpowiadają 403/999 na nieznane klienty — zmień nagłówek
`User-Agent` albo zaakceptuj kod **tylko dla konkretnych domen** (przepis 8), a nie globalnie.

### Przepis 6. Przekierowania i przekroczenia czasu

```bash
lychee --no-progress -m 0 --root-dir "$P/dist" dist/index.html
# [301] http://127.0.0.1:18780/przekierowanie (at 9:10) | Rejected status code: 301 Moved Permanently
printf '[wolny](http://127.0.0.1:18780/wolno)\n' > wolny.md
lychee --no-progress -t 2 --max-retries 0 wolny.md; echo $?
# [TIMEOUT] http://127.0.0.1:18780/wolno (at 1:1) | Request timed out   … ⏳ 1 Timeouts   → 2
lychee --no-progress -t 2 --max-retries 0 --accept-timeouts wolny.md; echo $?     # 0
```

`-m 0` wyłapuje linki, które warto zaktualizować do adresu docelowego (stare http, zmienione ścieżki).
Wolne serwery nie powinny blokować wydania — `--accept-timeouts` plus osobny raport.

### Przepis 7. Raporty: JSON, Markdown, JUnit

```bash
lychee --no-progress --root-dir "$P/dist" --format json dist/index.html | jq -c '{total, successful, errors, excludes, redirects, timeouts}'
# {"total":11,"successful":6,"errors":4,"excludes":1,"redirects":1,"timeouts":0}
lychee --no-progress --root-dir "$P/dist" --format json dist/index.html \
  | jq -r '.error_map | to_entries[] | .value[] | "\(.status.code // "-")\t\(.url)"'
# -  file:///…/dist/cennik.html   404  http://127.0.0.1:18780/brak   403 …/bot
lychee --no-progress --root-dir "$P/dist" --format markdown -o "$TMPDIR/linki.md" dist/index.html   # „# Summary” + tabela
lychee --no-progress --root-dir "$P/dist" --format junit dist/index.html > "$TMPDIR/linki-junit.xml"
# <testsuites name="lychee link check results" tests="5" failures="4" errors="0">
```

JUnit czyta większość systemów CI; Markdown nadaje się do komentarza w przeglądzie zmian lub raportu
dla klienta.

### Przepis 8. Konfiguracja projektu i wyjątki

```bash
cat > lychee.toml <<'EOF'
max_concurrency = 16
timeout = 10
max_retries = 1
accept = ["200..=299", "403"]
exclude = ["^mailto:"]
include_fragments = "anchor-only"
no_progress = true
EOF
lychee --config lychee.toml --root-dir "$P/dist" dist/index.html       # 403 zaakceptowany, kotwice sprawdzone
printf 'http://127.0.0.1:18780/brak\n' > .lycheeignore                 # wzorce wyjątków, wiersz na wzorzec
lychee --no-progress --root-dir "$P/dist" dist/index.html               # 👻 2 Excluded (mailto + brak)
```

`lychee.toml` i `.lycheeignore` trzymaj w repozytorium; każdy wyjątek z komentarzem w historii zmian.

### Przepis 9. Globy — cudzysłów jest obowiązkowy

```bash
lychee --no-progress --offline dist/**/*.html     # 🔍 0 Total   ← powłoka rozwinęła ** jak *, zostały pliki bez linków
lychee --no-progress --offline 'dist/**/*.html'   # 🔍 11 Total — glob rozwija lychee (rekurencyjnie)
lychee --dump-inputs 'dist/**/*.html'             # dist/blog/index.html dist/index.html dist/o-nas.html
```

Zawsze sprawdź `--dump-inputs`, gdy wynik wygląda „za dobrze”. Katalog też jest poprawnym wejściem
(`lychee dist/`).

### Przepis 10. Tylko lista linków, bez sprawdzania

```bash
lychee --dump --root-dir "$P/dist" dist/index.html | head -3
# file:///…/dist/css/style.css   file:///…/dist/o-nas.html#zespol   file:///…/dist/o-nas.html#nie-ma
lychee --dump '/danaco-nexus/danaco-programs/katalog/skille/*/SKILL.md'
# https://api.przyklad-nexus.local/v1%E2%80%9D   ← zamykający cudzysłów „” doklejony do adresu
```

`--dump` pokazuje, co lychee faktycznie wyciągnął. W polskich tekstach cudzysłów drukarski tuż za
adresem trafia do URL-a (`%E2%80%9D`) — zostaw spację albo użyj składni Markdown `<URL>`/`[tekst](URL)`.

### Przepis 11. Wiele plików, lista z innego narzędzia, stdin

```bash
fd -e md -e html . docs dist > "$TMPDIR/wejscia.txt"
lychee --no-progress --files-from "$TMPDIR/wejscia.txt"
printf '# Doc\n[ok](http://127.0.0.1:18780/ok) [zly](./nie-ma.md)\n' | lychee --no-progress -   # 🔍 1 Total
```

Z stdin lychee nie zna katalogu bazowego, więc linki względne (`./nie-ma.md`) nie są sprawdzane —
dokumenty z linkami względnymi podawaj jako pliki.

### Przepis 12. Przegląd skilli i dokumentacji na tym serwerze (offline)

```bash
lychee --no-progress --offline --format json -o "$TMPDIR/skille.json" '/danaco-nexus/danaco-programs/katalog/skille/*/SKILL.md'
jq -c '{total, successful, errors, excludes}' "$TMPDIR/skille.json"    # {"total":9,"successful":0,"errors":1,"excludes":8}
jq -r '.error_map[][] | .url' "$TMPDIR/skille.json"                     # file:///…/skille/codeql/1
```

Cały katalog skilli sprawdzony w 0,02 s: 9 linków, 8 sieciowych pominiętych (`--offline`), jeden
zepsuty link względny w `codeql/SKILL.md`.

### Przepis 13. Podmiana adresów: produkcja → środowisko testowe

```bash
lychee --no-progress --remap 'https://danaco.pl https://staging.danaco.pl' 'dist/**/*.html'
lychee --no-progress --remap 'http://127.0.0.1:18780/brak http://127.0.0.1:18780/ok' --root-dir "$P/dist" dist/index.html  # sprawdzone
```

Sprawdza linki bezwzględne do własnej domeny na wersji przedpremierowej, zanim trafi ona pod
docelowy adres.

### Przepis 14. Pamięć wyników dla powtarzanych przebiegów

```bash
cd "$TMPDIR/lychee-proba" && lychee --no-progress --cache --max-cache-age 1d --root-dir "$P/dist" dist/index.html
head -2 .lycheecache      # http://127.0.0.1:18780/przekierowanie,200,…  http://127.0.0.1:18780/ok,200,…
```

Przy dużych dokumentacjach z tymi samymi linkami zewnętrznymi skraca kolejne przebiegi i odciąża
cudze serwery. Plik powstaje w bieżącym katalogu (rozdz. 3).

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `vnu` | poprawność HTML przed sprawdzaniem linków (skill `vnu`, przepis bramki wdrożenia) |
| `achecker`, `pa11y` | dostępność po linkach |
| `linkinator` | pełzanie po witrynie serwowanej z katalogu (`linkinator dist --recurse --skip 'mailto:'`) |
| `fd` | lista wejść (`--files-from`) |
| `jq` | raport JSON (przepis 7) |
| `lefthook`, CI | krok `lychee --no-progress --offline --include-fragments 'docs/**/*.md'` przed commitem; pełny (z siecią) w CI raz dziennie |
| `pandoc`, `pdftotext` | linki w DOCX/PDF: najpierw tekst, albo `--preprocess` ze skryptem |
| `bramka` | nie sprawdza linków (Python/JS/Go/Rust) — lychee dodaj jako osobny krok |

## 7. Wydajność

- Lokalnie: 11 odnośników ze stroną testową i serwerem na 127.0.0.1 — ok. 0,15 s; 9 linków z całego
  katalogu skilli w trybie `--offline` — 0,02 s, 19 MB RAM.
- Czas sieciowy wyznaczają najwolniejsze serwery: `-t` (domyślnie 20 s) i `--max-retries` decydują,
  ile może trwać przebieg; `--accept-timeouts` + osobny raport zamiast blokowania wydania.
- Domyślnie wiele równoległych żądań; przy wielu linkach do jednej domeny (własny serwis, API)
  ogranicz `--host-concurrency 2`–`4` i `--host-request-interval 200ms`, żeby nie wyglądać jak atak.
- `--cache` pomija ponowne sprawdzanie adresów poprawnych w oknie `--max-cache-age`.
- `--include-mail` łączy się z serwerami pocztowymi — sekundy na adres; tylko w osobnym, rzadkim przebiegu.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot resolve root-relative link '/css/style.css': … provide a root dir` | linki od korzenia w plikach lokalnych | `--root-dir "$PWD/dist"` (ścieżka bezwzględna) |
| `🔍 0 Total` mimo wielu plików | glob rozwinięty przez powłokę | glob w cudzysłowie; `--dump-inputs` |
| zepsute kotwice nie są zgłaszane | fragmenty domyślnie niesprawdzane | `--include-fragments` |
| `[403] … Rejected status code: 403 Forbidden` dla działającej strony | serwis blokuje klienty automatyczne | `-u` z nagłówkiem przeglądarki albo `-a …,403` dla tej domeny |
| `[TIMEOUT] … Request timed out`, kod 2 | wolny serwer | `-t`, `--max-retries`; `--accept-timeouts` |
| `[301] … Moved Permanently` przy `-m 0` | adres przekierowuje | zamień link na adres docelowy |
| w repozytorium pojawił się `.lycheecache` | `--cache` pisze do bieżącego katalogu | uruchamiaj z `$TMPDIR` lub dopisz do `.gitignore` |
| URL kończy się `%E2%80%9D` | cudzysłów „” sklejony z adresem | spacja przed cudzysłowem albo `<URL>` |
| linki względne ze stdin nie są sprawdzane | brak katalogu bazowego | podaj plik zamiast stdin albo `--base-url` |
| e-maile „nie są sprawdzane” | `mailto:` domyślnie wykluczone | `--include-mail` (wolne, osobny przebieg) |
| fałszywe błędy dla linków do `localhost` w dokumentacji | przykładowe adresy | `--exclude-loopback`, `--exclude-all-private` |

## 9. Checklista

- [ ] Wejście jako katalog lub glob w cudzysłowie; `--dump-inputs` przy wątpliwości.
- [ ] Zbudowana strona: `--root-dir "$PWD/dist" --include-fragments [--index-files index.html]`.
- [ ] Iteracje i haki: `--offline`; pełny przebieg z siecią w CI.
- [ ] Wyjątki w `lychee.toml`/`.lycheeignore`, nie w długich opcjach wiersza poleceń.
- [ ] Raport: JSON/JUnit do CI, Markdown dla ludzi; pliki w `$TMPDIR` lub artefaktach.
- [ ] Tempo do własnych domen ograniczone (`--host-concurrency`).
- [ ] Po naprawie ponowny przebieg: kod 0.

## 10. Ścieżka nauki

1. **Podstawy (15 min).** Przepisy 1–2: serwer testowy, pierwszy raport, kody wyjścia.
2. **Strony statyczne.** Przepisy 3–4, 9: `--root-dir`, kotwice, pliki indeksu, globy.
3. **Sieć.** Przepisy 5–6, 13: User-Agent, akceptowane kody, przekierowania, czasy, `--remap`.
4. **Automatyzacja.** Przepisy 7–8, 11, 14: raporty, konfiguracja, wyjątki, lista wejść, cache.
5. **Kontrola treści.** Przepisy 10, 12: `--dump`, przegląd dokumentacji całego repozytorium lub serwera.
6. **Całość.** Połączenie z `vnu` (poprawność), `achecker` (dostępność), `linkinator` (pełzanie)
   w jednej bramce wydania strony.

## 11. Licencja

lychee — MIT lub Apache-2.0 (do wyboru). Sprawdzanie linków sieciowych wysyła zapytania do cudzych
serwerów — szanuj ich limity (`--host-concurrency`, `--host-request-interval`).
