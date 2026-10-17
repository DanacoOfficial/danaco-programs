---
skill: caddy
danaco-id: danaco-id-0254
program: caddy
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do dowodu: kolejność kroków przy witrynie, proxy i wdrożeniu za Caddy, decyzje na każdym etapie"
---

# Przepływ pracy: od zlecenia do dowodu

**Kiedy czytać ten plik.** Na początku każdego zlecenia „postaw stronę”, „wdróż usługę za Caddy”, „napisz Caddyfile”. Model pisze Caddyfile z pamięci w pięć minut i oddaje go bez uruchomienia. Ta paczka każe zrobić odwrotnie: zbudować instancję próbną, zmierzyć ją i dopiero wtedy oddać plik z liczbami.

## Kolejność

1. **Rozpoznaj, co jest czym.** Statyka (katalog z buildu), SPA (jeden `index.html` plus API), usługa za proxy (port aplikacji), strumień (WebSocket, SSE). Od tego zależą cztery dalsze decyzje: cache, fallback, kontrola zdrowia, limity.
2. **Ustal dane wejściowe**, których nie wolno zgadywać: katalog treści, port zaplecza i jego ścieżka zdrowia, czy zasoby mają odciski w nazwie, jakie obce źródła woła strona (czcionki, API, analityka), czy aplikacja używa WebSocket.
3. **Policz, co łamie CSP**, zanim napiszesz nagłówek: `scripts/inline-csp.sh KATALOG` wylicza skrypty inline, bloki `<style>`, atrybuty `style=` i `on…=` oraz obce domeny. Zero inline i zero obcych źródeł pozwala na `default-src 'none'` z jawnymi wyjątkami; każde „inline” to decyzja: przenieść do pliku (dobrze) albo dopuścić (zły wybór, patrz `naglowki-i-csp.md`).
4. **Napisz Caddyfile z wzorca**: `assets/witryna-statyczna.Caddyfile` (statyka), `assets/witryna-spa.Caddyfile` (SPA z API), `assets/proxy-zdrowie.Caddyfile` (równoważenie). Wzorce są sprawdzone na realnej stronie, nie szkice.
5. **Pre-kompresja** katalogu: `scripts/prekompresja.sh KATALOG` (gzip z `ect`, brotli q11, zstd 19). Tylko na wdrażanej kopii, nigdy na źródłach.
6. **Format i walidacja:** `caddy fmt --diff`, `caddy validate`. Dopiero potem start.
7. **Instancja próbna** na porcie powyżej 20000, ze stanem w katalogu próby (`XDG_DATA_HOME`, `XDG_CONFIG_HOME`), z `skip_install_trust` i `tls internal`, jeśli sprawdzasz HTTPS.
8. **Pomiar** (progi w `kryteria-jakosci.md`): `kontrola-naglowkow.sh`, `pomiar-kompresji.sh`, `czasy-odpowiedzi.sh`, dla proxy `rozklad-zaplecza.sh` z wyłączonym jednym zapleczem. TLS: `testssl`. Nagłówki domeny publicznej: `mdn-http-observatory-scan`.
9. **Poprawa i powtórka pomiaru**, aż progi przejdą. Wynik „działa u mnie” bez liczb nie jest dowodem.
10. **Oddanie:** treść pliku witryny, tabela pomiarów, lista tego, czego nie sprawdzono. Wdrożenie do `/etc/caddy` należy do właściciela.

## Rozwidlenia

| Sytuacja | Decyzja |
|---|---|
| zasoby bez odcisków w nazwie | krótki cache (godzina) i `ETag`; nie dawać `immutable`; zalecić dodanie odcisków w buildzie |
| strona woła obce domeny | wymień je w CSP wprost (`connect-src https://api…`), nie dawaj gwiazdki |
| usługa za proxy ma ścieżkę zdrowia | aktywna kontrola `health_uri`; nie ma jej: tylko pasywna z `lb_try_duration` |
| jedno zaplecze | kontrola zdrowia nie pomoże; dodaj `lb_try_duration`, żeby krótki restart nie dawał 502 |
| ruch przez Cloudflare | `trusted_proxies` dla jego zakresów, inaczej adres klienta jest nieprawdziwy |
| potrzebny limit liczby żądań | rdzeń Caddy go nie ma (brak modułu `rate_limit`); sprawdź `caddy list-modules`, zgłoś właścicielowi potrzebę wtyczki, a do tego czasu ogranicz rozmiar i czasy |
| PHP | `frankenphp` |
| plik ma trafić do `/etc/caddy` | przygotuj treść i dowód, nie zapisuj |

## Czego nie robić na tym serwerze

- Nie ruszaj `/etc/caddy`, nie restartuj `danaco-caddy`. Instancje próbne mają porty powyżej 20000 (przepisy tej paczki: 21310–21399).
- Nie zabijaj procesów po nazwie (`pkill caddy`, `pkill -f`): produkcyjny serwer Caddy działa na tej samej binarce, a `pkill -f` trafia też w twoją własną powłokę. Zapisuj numer procesu przy starcie albo filtruj po `pgrep -u "$(id -u)" -x caddy`.
- Nie trzymaj stanu w `~`: certyfikaty i `autosave.json` idą do `XDG_DATA_HOME`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `references/przeplyw-pracy.md`
