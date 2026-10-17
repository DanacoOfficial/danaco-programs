---
name: caddy
description: "Caddy 2.11.4: trening wdrożenia strony i usług za serwerem WWW. Uczy zrobić to, czego model nie zrobi z głowy: Caddyfile ze ścisłym CSP wyliczonym ze strony, HSTS i siedmioma nagłówkami (kontrola 7 z 7), pliki pre-kompresowane brotli, zstd i gzip (330 kB JS: 29 kB), cache z odciskami i 304, przekierowania i SPA, odwrotne proxy z kontrolą zdrowia (0 błędów przy awarii zaplecza wobec 50% błędów 502), WebSocket, limity, TLS z certyfikatem wewnętrznym w próbach i pomiar testssl. Sięgaj po caddy przy „napisz Caddyfile”, „postaw stronę”, „wdróż za proxy”, „nagłówki bezpieczeństwa”, „CSP”, „kompresja i cache”, „SPA”, „WebSocket”. Serwer danaco-caddy i /etc/caddy należą do właściciela; próby tylko na portach powyżej 20000."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pomiary wymagają curl, ect, zstd, node, testssl; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0254
  program: caddy
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "2.11.4"
---

# Caddy: wdrożenie strony i usług za serwerem WWW

Model piszący Caddyfile z pamięci oddaje plik, który się ładuje i „wygląda dobrze”: `encode gzip`, CSP z `unsafe-inline`, `reverse_proxy` bez kontroli zdrowia, `immutable` na plikach bez odcisku, przekierowanie, które gubi port. Nic z tego nie jest zmierzone. Ta paczka uczy pętli: **napisz z wzorca, uruchom instancję próbną, zmierz, popraw, oddaj z liczbami.**

Zmierzone na tej paczce (Caddy 2.11.4, strona Nexus Home, 553 kB tekstu):

| Co | Z głowy | Według paczki |
|---|---|---|
| pakiet JS 330 kB po drodze | 46 008 B (`encode gzip`) | 29 415 B (brotli q11, plik `.br`) |
| awaria jednego z dwóch zaplecz | 10 z 20 odpowiedzi 502 | 0 z 20 (`lb_try_duration` + `health_uri`) |
| rewalidacja zasobu | 200 i pełna treść | 304, 0 B, mediana 1,7 ms |
| nagłówki | zależnie od pamięci | 7 z 7 (`kontrola-naglowkow.sh`), produkcja Nexusa: Observatory A+ (115 pkt) |
| CSP | `unsafe-inline` | `default-src 'none'` z wyjątkami wyliczonymi z kodu strony |

## 1. Zasady pracy na tym serwerze

- **Nie ruszaj produkcyjnego serwera.** Produkcyjny serwer obsługuje `danaco-caddy` (`/etc/caddy/Caddyfile`, porty 80 i 443). Nie edytujesz `/etc/caddy` i nie restartujesz usługi; nowa domena wymaga zgody Operatora. Oddajesz treść pliku witryny i dowód.
- **Próby tylko na portach powyżej 20000** (przepisy paczki: 21310–21399), `bind 127.0.0.1`, stan w katalogu próby (`XDG_DATA_HOME`, `XDG_CONFIG_HOME`), własne API (`admin off` albo gniazdo).
- **Zatrzymuj własne procesy po numerze.** Produkcyjny serwer Caddy działa na tej samej binarce: `pkill caddy` jej nie zabije (brak uprawnień), ale `pkill -f` trafia w twoją powłokę. Używaj numeru procesu z `$!`.
- **Wdrożenie** na maszyny robi `ansible-playbook`, stos kontenerów za proxy to `docker`, TLS ocenia `testssl-sh`, stronę w przeglądarce `lighthouse`, WebSocket `websockify`. Paczka odsyła, nie powtarza (`references/integracje.md`).

## 2. Przepływ pracy

1. Rozpoznaj: statyka, SPA, usługa za proxy, strumień. Dane, których nie zgadujesz: katalog treści, port i ścieżka zdrowia zaplecza, odciski w nazwach zasobów, obce domeny, WebSocket (`references/przeplyw-pracy.md`).
2. `scripts/inline-csp.sh KATALOG`: ile skryptów i stylów inline, jakie obce domeny. To wejście do CSP (`references/naglowki-i-csp.md`).
3. Wzorzec: `assets/witryna-statyczna.Caddyfile`, `assets/witryna-spa.Caddyfile` albo `assets/proxy-zdrowie.Caddyfile`.
4. `scripts/prekompresja.sh KATALOG` (gzip z `ect`, brotli, zstd) na kopii wdrożeniowej.
5. `caddy fmt --diff`, `caddy validate`, instancja próbna.
6. Pomiar: `kontrola-naglowkow.sh`, `pomiar-kompresji.sh`, `czasy-odpowiedzi.sh`, `rozklad-zaplecza.sh`, `testssl`. Progi: `references/kryteria-jakosci.md`.
7. Popraw, zmierz ponownie, oddaj: treść pliku, tabela pomiarów, lista niesprawdzonego.

## 3. Pięć decyzji, które zmieniają wynik

| Decyzja | Dobry wybór | Skutek |
|---|---|---|
| CSP | wylicz z kodu, zacznij od `default-src 'none'` | blokuje wstrzyknięty skrypt zamiast udawać |
| kompresja | `precompressed br zstd gzip` + `encode zstd gzip` | −36% bajtów wobec gzip w locie na dużym JS |
| cache | `immutable` tylko z odciskiem, HTML `no-cache`, reszta godzina | poprawki widoczne, 304 zamiast pełnych pobrań |
| proxy | `lb_try_duration` + aktywna `health_uri` | awaria zaplecza nie widoczna dla klienta |
| próba | `tls internal` + `--cacert`, nie `curl -k` | sprawdzasz łańcuch i nazwę naprawdę |

## 4. Polecenia

| Polecenie | Do czego |
|---|---|
| `caddy version` | wersja |
| `caddy validate --config Caddyfile --adapter caddyfile` | wynik `Valid configuration` |
| `caddy adapt --config Caddyfile --adapter caddyfile` | JSON: co Caddy naprawdę zrobi |
| `caddy fmt Caddyfile` | `--overwrite` zapisuje, `--diff` pokazuje różnice, kod 1 gdy plik niesformatowany; tylko jeden plik naraz |
| `caddy run --config Caddyfile --adapter caddyfile` | start na pierwszym planie (w tle: `&` i `$!`) |
| `caddy reload --config Caddyfile --address ADRES` | bez przerwy; wymaga włączonego API, nie działa przy `admin off` |
| `caddy file-server --root KATALOG --listen ADRES` | podgląd katalogu |
| `caddy reverse-proxy --from http://ADRES --to ZAPLECZE` | szybkie proxy (schemat `http://` obowiązkowy w próbach) |
| `caddy respond --listen ADRES "TEKST" --status 200` | punkt kontrolny |
| `caddy hash-password --plaintext HASLO` | hash do `basic_auth` |
| `caddy list-modules` | co jest w tej binarce (np. brak `rate_limit`, brak `encode br`) |

Blok globalny prób: `admin off`, `auto_https off` (HTTP) albo `http_port`/`https_port`, `auto_https disable_redirects`, `skip_install_trust` (HTTPS z `tls internal`).

## 5. Przepisy

Przepisy używają instancji na portach 21310–21399 i katalogu bieżącego jako stanu. Skrypt `scripts/czekaj-na-gotowosc.sh PORT` czeka na odpowiedź.

### 5.1. Wersja

```bash przepis
caddy version
# oczekiwane: v2.11.4
```

### 5.2. Próba działania z rejestru

```bash przepis
caddy version > /dev/null 2>&1 && echo caddy-dziala
# oczekiwane: caddy-dziala
```

### 5.3. Walidacja wzorców

```bash przepis
for plik in witryna witryna-statyczna witryna-spa proxy-zdrowie zaplecze-zdrowie; do
  caddy validate --config "$SKILL_DIR/assets/$plik.Caddyfile" --adapter caddyfile 2>&1 | grep -c 'Valid configuration'
done | paste -sd+ | bc
# oczekiwane: 5
```

### 5.4. Formatowanie niechlujnego pliku

```bash przepis
printf ':18082{\nroot * www\nfile_server\n}\n' > brzydki.Caddyfile
caddy fmt brzydki.Caddyfile || echo "kod 1: plik wymagał formatowania"
# oczekiwane: :18082 {
# oczekiwane: kod 1: plik wymagał formatowania
```

### 5.5. Adaptacja Caddyfile do JSON

```bash przepis
printf ':21310 {\n\troot * www\n\tfile_server\n}\n' > Caddyfile
caddy adapt --config Caddyfile --adapter caddyfile | awk '/file_server/ {print "jest-file-server"; exit}'
# oczekiwane: jest-file-server
```

### 5.6. Podgląd katalogu jako strony

```bash przepis
mkdir -p www xdg
printf 'strona probna\n' > www/index.txt
export XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg"
caddy file-server --root www --listen 127.0.0.1:21311 &
P=$!
trap 'kill $P 2>/dev/null' EXIT
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21311 /index.txt
curl -s -o /dev/null -w '%{http_code} %{content_type}\n' http://127.0.0.1:21311/index.txt
# oczekiwane: 200 text/plain
```

### 5.7. Własna instancja z Caddyfile

```bash przepis
mkdir -p xdg
export XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg"
cp "$SKILL_DIR/assets/proba-instancji.Caddyfile" Caddyfile
caddy run --config Caddyfile --adapter caddyfile &
P=$!
trap 'kill $P 2>/dev/null' EXIT
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21312 /
curl -s http://127.0.0.1:21312/
echo
# oczekiwane: dziala
```

### 5.8. Nagłówek bezpieczeństwa i zamknięta ścieżka

```bash przepis
mkdir -p xdg
export XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg"
cp "$SKILL_DIR/assets/proba-naglowkow.Caddyfile" Caddyfile
caddy run --config Caddyfile --adapter caddyfile &
P=$!
trap 'kill $P 2>/dev/null' EXIT
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21313 /
curl -sI http://127.0.0.1:21313/ | awk 'tolower($0) ~ /nosniff/ {print "naglowek-jest"}'
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:21313/tajne
# oczekiwane: naglowek-jest
# oczekiwane: 404
```

### 5.9. Punkt kontrolny i proxy

```bash przepis
mkdir -p xdg
export XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg"
caddy respond --listen 127.0.0.1:21314 "zaplecze-ok" --status 200 &
ZAPLECZE=$!
caddy reverse-proxy --from http://127.0.0.1:21315 --to 127.0.0.1:21314 &
PROXY=$!
trap 'kill $PROXY $ZAPLECZE 2>/dev/null' EXIT
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21314 /
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21315 /
curl -s http://127.0.0.1:21315/
echo
# oczekiwane: zaplecze-ok
```

### 5.10. Hash hasła do `basic_auth`

```bash przepis
caddy hash-password --plaintext probne-haslo | awk '{print substr($0, 1, 4)}'
# oczekiwane: $2a$
```

### 5.11. Strona statyczna: HTTPS, pre-kompresja, 7 z 7, przekierowanie, czyste adresy

```bash przepis
# limit: 150
bash "$SKILL_DIR/scripts/proba-statyki.sh"
# oczekiwane: wynik: 7/7
# oczekiwane: br        br
# oczekiwane: immutable
# oczekiwane: 301 https://localhost:21381/kontakt?x=1
# oczekiwane: czysty-adres 200
# oczekiwane: brak 404
```

### 5.12. Audyt TLS instancji próbnej

```bash przepis
# limit: 150
mkdir -p www xdg
export XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg"
printf 'strona probna\n' > www/index.txt
cp "$SKILL_DIR/assets/witryna-statyczna.Caddyfile" Caddyfile
caddy run --config Caddyfile --adapter caddyfile > serwer.log 2>&1 &
P=$!
trap 'kill $P 2>/dev/null' EXIT
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21380 /
sleep 1
testssl --quiet --color 0 --warnings batch -p localhost:21381 2>&1 | grep -E 'TLS 1.3|SSLv3'
# oczekiwane: TLS 1.3    offered (OK)
# oczekiwane: SSLv3      not offered (OK)
```

### 5.13. Proxy z awarią zaplecza: rozkład, 413, WebSocket

```bash przepis
# limit: 150
bash "$SKILL_DIR/scripts/proba-proxy.sh"
# oczekiwane: bez-502
# oczekiwane: duze 413
# oczekiwane: male 200
# oczekiwane: echo: ping-ws
```

### 5.14. SPA: fallback, cache, brak błędów

```bash przepis
mkdir -p www xdg
export XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg"
printf '<!doctype html><html lang="pl"><meta charset="utf-8"><title>SPA</title><p>spa</p></html>\n' > www/index.html
for i in $(seq 1 100); do printf 'export const d%s=%s;\n' "$i" "$i"; done > www/app.3f9a1c.js
cp "$SKILL_DIR/assets/witryna-spa.Caddyfile" Caddyfile
caddy run --config Caddyfile --adapter caddyfile > serwer.log 2>&1 &
P=$!
trap 'kill $P 2>/dev/null' EXIT
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21398 /
curl -s -o /dev/null -D - http://127.0.0.1:21398/trasa/w/aplikacji | awk 'NR==1 {print "fallback", $2} tolower($1)=="cache-control:" {print "trasa", $2}'
curl -s -o /dev/null -D - http://127.0.0.1:21398/app.3f9a1c.js | awk 'tolower($1)=="cache-control:" {print "odcisk", $0}'
# oczekiwane: fallback 200
# oczekiwane: trasa no-cache
# oczekiwane: odcisk Cache-Control: public, max-age=31536000, immutable
```

### 5.15. Wyliczenie wymagań CSP ze strony

```bash przepis
mkdir -p dist
printf '<!doctype html><title>x</title><script>var a=1;</script><p style="color:red" onclick="f()">x</p>\n' > dist/index.html
bash "$SKILL_DIR/scripts/inline-csp.sh" dist
# oczekiwane: skrypty inline (script bez src):  1
# oczekiwane: atrybuty style=:                  1
# oczekiwane: obsługa zdarzeń onclick= itp.:    1
```

### 5.16. Ocena nagłówków domeny publicznej

```bash przepis-bez-uruchomienia
# powód: wymaga sieci i publicznej domeny na porcie 443 (skaner odrzuca localhost i ignoruje port)
mdn-http-observatory-scan danaco-nexus.pl | jq '.scan | {grade, score, testsPassed, testsQuantity}'
```

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| start pada: `listening on :80 … permission denied` | automatyczne HTTPS i przekierowanie z :80 | `http://` w adresie, `auto_https off` lub `disable_redirects` |
| przekierowanie z HTTP gubi port | automat zna tylko 80/443 | jawny `redir https://host:PORT{uri} permanent` |
| `admin endpoint … already in use` | dwie instancje na `localhost:2019` | `admin off` albo gniazdo |
| `reload`: connection refused | `admin off` | restart po numerze procesu |
| `curl -I` pokazuje dziwną długość | HEAD przy kompresji w locie | pomiar GET-em |
| klient `br` bez kompresji | rdzeń nie ma `encode br` | pliki `.br` z `prekompresja.sh` |
| `immutable` zniknęło | późniejszy `header` na to samo pole | rozłączne wzorce, `curl -sI` |
| 502 co N-te żądanie | martwe zaplecze bez kontroli zdrowia | `lb_try_duration`, `health_uri` |
| WebSocket nie wraca (`websockify`) | zaplecze chce podprotokołu `binary` i ramek binarnych | `klient-ws.mjs` |
| Observatory: `hostname must have at least a host and TLD` | skaner nie bierze `localhost` ani portu | `kontrola-naglowkow.sh` w próbie |
| `too many unflagged arguments` | status pozycyjnie w `respond` | `--status 200` |
| stan w `~` | domyślne XDG | `XDG_DATA_HOME`, `XDG_CONFIG_HOME` |

Więcej: `references/diagnoza.md`, `references/bledy-typowe-agenta.md`.

## 7. Wynik przed oddaniem

Lista kontrolna z progami: `references/kryteria-jakosci.md`. W skrócie: `fmt` i `validate` czyste; `kontrola-naglowkow.sh` 7/7; `pomiar-kompresji.sh` pokazuje `br`/`zstd`/`gzip`; cache i 304 sprawdzone; przekierowania z zachowanym zapytaniem; proxy z wyłączonym zapleczem bez błędów; limity i WebSocket sprawdzone; `testssl` bez ustaleń poniżej TLS 1.2; instancje zatrzymane, katalog próby usunięty; w raporcie to, czego nie zmierzono.

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/przeplyw-pracy.md](references/przeplyw-pracy.md) | na początku zlecenia: kolejność kroków, rozwidlenia, czego nie robić na serwerze |
| [references/kryteria-jakosci.md](references/kryteria-jakosci.md) | przed oddaniem: progi liczbowe i lista kontrolna |
| [references/bledy-typowe-agenta.md](references/bledy-typowe-agenta.md) | po napisaniu Caddyfile: 14 błędów, zapis zły i dobry |
| [references/naglowki-i-csp.md](references/naglowki-i-csp.md) | przy HSTS, CSP i ocenie nagłówków skanerami |
| [references/kompresja-i-cache.md](references/kompresja-i-cache.md) | przy kompresji, plikach `.br`, `.zst`, `.gz` i `Cache-Control` |
| [references/proxy-zdrowie-websocket-limity.md](references/proxy-zdrowie-websocket-limity.md) | przy proxy: zdrowie, równoważenie, WebSocket, limity, nagłówki zaufania |
| [references/tls-przekierowania-spa.md](references/tls-przekierowania-spa.md) | przy `tls internal`, przekierowaniach, czystych adresach i SPA |
| [references/diagnoza.md](references/diagnoza.md) | gdy coś nie startuje albo odpowiada inaczej niż Caddyfile |
| [references/integracje.md](references/integracje.md) | gdy zadanie dotyka `docker`, `ansible-playbook`, `testssl-sh`, `lighthouse`, `websockify` |
| [references/instancje-proby-i-api.md](references/instancje-proby-i-api.md) | przy instancji próbnej, API administracyjnym, `reload` i pułapce portu 80 |
| [references/witryna-naglowki-i-zaplecze.md](references/witryna-naglowki-i-zaplecze.md) | przy fragmentach z argumentami, kolejności dyrektyw, haśle i dzienniku bez sekretów |
| [assets/witryna-statyczna.Caddyfile](assets/witryna-statyczna.Caddyfile) | wzorzec strony statycznej: HTTPS próbne, CSP, pre-kompresja, cache, przekierowania, czyste adresy |
| [assets/witryna-spa.Caddyfile](assets/witryna-spa.Caddyfile) | wzorzec SPA z API, limitami i czasami |
| [assets/proxy-zdrowie.Caddyfile](assets/proxy-zdrowie.Caddyfile) | wzorzec proxy z kontrolą zdrowia, limitem treści i WebSocket |
| [assets/zaplecze-zdrowie.Caddyfile](assets/zaplecze-zdrowie.Caddyfile) | trzy zaplecza próbne do pomiaru awarii |
| [assets/klient-ws.mjs](assets/klient-ws.mjs) | klient WebSocket do prób |
| [assets/witryna.Caddyfile](assets/witryna.Caddyfile) | wzorzec z fragmentami, dziennikiem bez sekretów i filtrem zapytań |
| [assets/proba-instancji.Caddyfile](assets/proba-instancji.Caddyfile) | najmniejsza instancja próbna (port 21312) |
| [assets/proba-naglowkow.Caddyfile](assets/proba-naglowkow.Caddyfile) | nagłówek, usunięty `Server` i zamknięta ścieżka (port 21313) |
| [scripts/prekompresja.sh](scripts/prekompresja.sh) | tworzy `.gz` (ect), `.br`, `.zst` obok plików tekstowych |
| [scripts/pomiar-kompresji.sh](scripts/pomiar-kompresji.sh) | rozmiar i kodowanie dla identity, gzip, br, zstd |
| [scripts/kontrola-naglowkow.sh](scripts/kontrola-naglowkow.sh) | wynik N z M dla nagłówków bezpieczeństwa |
| [scripts/czasy-odpowiedzi.sh](scripts/czasy-odpowiedzi.sh) | mediana i p95 czasu odpowiedzi |
| [scripts/rozklad-zaplecza.sh](scripts/rozklad-zaplecza.sh) | rozkład odpowiedzi proxy w N żądaniach |
| [scripts/inline-csp.sh](scripts/inline-csp.sh) | co w HTML łamie ścisłe CSP i jakie obce domeny |
| [scripts/proba-statyki.sh](scripts/proba-statyki.sh) | gotowa próba strony statycznej od pre-kompresji do pomiaru nagłówków i przekierowań |
| [scripts/proba-proxy.sh](scripts/proba-proxy.sh) | gotowa próba proxy: awaria zaplecza, limit 413, WebSocket |
| [scripts/czekaj-na-gotowosc.sh](scripts/czekaj-na-gotowosc.sh) | czeka, aż serwer odpowie na wskazanym porcie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `SKILL.md`
