---
skill: caddy
danaco-id: danaco-id-0254
program: caddy
plik: references/kryteria-jakosci.md
temat: "Progi liczbowe jakości konfiguracji Caddy: nagłówki, kompresja, cache, proxy, TLS; lista kontrolna przed oddaniem"
---

# Kryteria jakości

**Kiedy czytać ten plik.** Przed oddaniem pliku witryny i przy ocenie cudzego Caddyfile. Progi pochodzą z pomiarów na realnej stronie (Nexus Home, 553 kB tekstu w 34 plikach) i pakietu 330 kB JS; polecenia pomiarowe są w nawiasach.

## Progi

| Obszar | Dobrze | Słabo | Pomiar |
|---|---|---|---|
| nagłówki bezpieczeństwa | 7 z 7: HSTS (min. rok), CSP bez `unsafe-*`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`, COOP, brak `Server` | brak któregokolwiek, `unsafe-inline`, gwiazdka w `script-src` | `scripts/kontrola-naglowkow.sh` |
| ocena publiczna | MDN Observatory A+ (produkcja Nexusa: 115 pkt, 12/12 testów) | poniżej A | `mdn-http-observatory-scan domena` |
| TLS | tylko 1.2 i 1.3, forward secrecy, KEM `X25519MLKEM768` | TLS 1.0/1.1, szyfry bez FS | `testssl -p -f host:port` |
| kompresja tekstu | brotli i zstd dostępne; JS/CSS/HTML pre-kompresowane; stosunek ≤ 15% dla JS, ≤ 30% dla HTML | tylko `encode gzip` dynamicznie | `scripts/pomiar-kompresji.sh` |
| pre-kompresja a dynamiczna | brotli q11 mniejszy od dynamicznego gzip o ≥ 30% na dużym JS (330774 → 29415 B wobec 46008 B) | brak wariantów `.br` | j.w. |
| cache zasobów | odcisk w nazwie: `public, max-age=31536000, immutable`; HTML: `no-cache`; reszta ≤ 1 h | `immutable` na plikach bez odcisku; HTML z długim `max-age` | `kontrola-naglowkow.sh`, `curl -sI` |
| rewalidacja | `If-None-Match` daje 304, 0 B, mediana ≈ 2 ms | zawsze 200 | `czasy-odpowiedzi.sh … -H 'If-None-Match: ETAG'` |
| proxy z awarią jednego zaplecza | 0% błędów po 2 s od awarii (aktywna kontrola) | 50% odpowiedzi 502 przy dwóch zapleczach i martwym jednym | `scripts/rozklad-zaplecza.sh URL 30` |
| limit treści | 413 przy przekroczeniu `max_size`, 200 poniżej | brak limitu na ścieżce wysyłki | `curl --data-binary` |
| WebSocket | echo wraca przez proxy w ≤ 500 ms | zerwanie przy `Upgrade` | `node assets/klient-ws.mjs ws://…/ws` |
| czas odpowiedzi statyki (localhost) | mediana ≤ 10 ms, p95 ≤ 25 ms | powyżej | `scripts/czasy-odpowiedzi.sh URL 50` |

Czasy lokalne mierzą procesor serwera, nie łącze. Zysk kompresji liczy się w bajtach: 330 kB to 264 ms na łączu 10 Mb/s, 29 kB to 24 ms.

## Lista kontrolna przed oddaniem

- [ ] `caddy fmt --diff` pusty, `caddy validate` daje `Valid configuration`.
- [ ] `kontrola-naglowkow.sh` pokazuje wynik `7/7` (HTTPS) na stronie próbnej.
- [ ] CSP wyliczone z `inline-csp.sh`, a nie przepisane z innej witryny; strona została sprawdzona, że niczego nie blokuje.
- [ ] Pre-kompresja wykonana, `pomiar-kompresji.sh` pokazuje `br`, `zstd`, `gzip` zwracane przez serwer.
- [ ] Zasoby z odciskiem mają `immutable`, HTML ma `no-cache`, pozostałe krótki cache; 304 sprawdzone.
- [ ] Przekierowania (HTTP na HTTPS, `www` na domenę bez `www`, stare adresy) sprawdzone `curl -o /dev/null -w '%{http_code} %{redirect_url}'`, z zachowanym zapytaniem.
- [ ] Proxy: wyłączone jedno zaplecze, rozkład odpowiedzi bez błędów.
- [ ] Limity: rozmiar treści, rozmiar nagłówków, czasy odczytu ustawione i jedno żądanie przekraczające limit sprawdzone.
- [ ] WebSocket sprawdzony klientem, jeśli aplikacja go używa.
- [ ] Instancje próbne zatrzymane po numerze procesu, katalog próby usunięty.
- [ ] W raporcie: co zmierzono, co nie (np. Observatory działa tylko na publicznej domenie na porcie 443).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `references/kryteria-jakosci.md`
