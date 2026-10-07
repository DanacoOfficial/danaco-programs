# Typowe błędy, wydajność generatora, diagnoza

Tabela łączy obserwacje z 29.09.2026 i 02.10.2026 (k6 v2.2.0).

## 1. Objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod wyjścia 99 | przekroczone progi | czytaj sekcję `█ THRESHOLDS` (`✗` z wartością) |
| `"thresholds":{"p(95)<150":true}` w JSON uznane za sukces | w `--summary-export` `true` = przekroczony | interpretuj odwrotnie; w `handleSummary` pole `ok` |
| test obciąża zewnętrzny serwis | szablon `k6 new` (quickpizza.grafana.com) lub zły `BAZA` | `-e BAZA=…`, `--block-hostnames` |
| `open()` nie działa w funkcji domyślnej | pliki czyta się tylko w kodzie inicjalizacji | `SharedArray` + `open()` na poziomie modułu |
| mniej żądań/s niż zadane w `constant-arrival-rate` | za mało `preAllocatedVUs` przy wolnej usłudze | zwiększ `preAllocatedVUs`/`maxVUs`; sprawdź metrykę `dropped_iterations` |
| p95 w µs, a próg „nie działa” | próg liczony w ms | `p(95)<1` = 1 ms |
| wyniki niestabilne między przebiegami | rozgrzewanie, współdzielony CPU | etap rozgrzewki w `stages`, kilka przebiegów, `delayAbortEval` |
| raport zawiera wysłane statystyki użycia | domyślne raportowanie anonimowe | `K6_NO_USAGE_REPORT=true` |
| błędy połączeń przy wielu VU | limit usługi lub plików (ulimit) po stronie testowanej | zmniejsz VU, zbadaj usługę; to też wynik testu |
| p95 = 0 ms i próg czasu „OK”, choć usługa nie działa | nieudane połączenia mają czas 0 ms | próg na `http_req_duration{expected_response:true}` + `http_req_failed`; sprawdź cel `curl`-em przed testem (`scripts/bramka-k6.sh`) |
| `Insufficient VUs, reached N active VUs and cannot initialize more` | usługa zwolniła, model otwarty potrzebuje więcej VU (prawo Little’a) | to WYNIK (zatkanie usługi); podnieś `maxVUs` tylko gdy chcesz zmierzyć głębiej; próg na `dropped_iterations` |
| kod 107 | wyjątek w skrypcie (składnia, `throw` w init, brak `-e BAZA`) | `k6 inspect skrypt.js`, przeczytaj pierwszy błąd w logu |
| „tempo średnie” niższe niż RPS | w średniej jest rampa i wygaszanie | patrz tempo w oknach (`scripts/analiza-przelomu.py`) |
| wnioski z ostatniego okna po `abortOnFail` | okno wygaszania po przerwaniu | pomijaj ostatnie okno |

## 2. Kody wyjścia k6

| Kod | Znaczenie (sprawdzone) |
|---|---|
| 0 | progi spełnione |
| 99 | progi przekroczone (także po `abortOnFail`) |
| 107 | błąd skryptu: składnia, wyjątek w kodzie inicjalizacji |
| inne | błąd uruchomienia/konfiguracji – czytaj log |

`scripts/bramka-k6.sh` tłumaczy je na 0/1/2/3/4 (3 = cel nieosiągalny przed startem).

## 3. Wydajność samego generatora

- k6 sam jest lekki: 50 VU bez `sleep` przeciw serwerowi testowemu — 957 żądań/s, k6 13% CPU i 55 MB;
  wąskim gardłem był serwer Pythona (p95 42 ms). Przy testach wyników za tysiące żądań/s sprawdź
  najpierw, czy to nie generator albo sieć są ograniczeniem (`top`, `--discard-response-bodies`).
- `--discard-response-bodies` oszczędza pamięć przy dużych odpowiedziach (tu bez zmiany RPS: 966/s).
- Na współdzielonym serwerze długie testy dużej skali uzgodnij: generator i usługa testowana na tym
  samym hoście konkurują o CPU i zaburzają wynik.
- Surowe `--out json` przy dużym ruchu to setki MB — tylko do krótkich diagnoz.

## 4. Diagnoza wolnej usługi (co dalej po k6)

1. Rozbij czas: `http_req_waiting` (serwer) vs `http_req_connecting`/`tls_handshaking` (sieć, TLS,
   brak keep-alive) vs `http_req_receiving` (duże odpowiedzi).
2. Osobne progi i tagi `name` dla operacji – która ścieżka jest wąskim gardłem.
3. Profil usługi pod obciążeniem: `profilery-wydajnosci` (py-spy, perf, pprof, flamegraph).
4. Baza: wolne zapytania (`administracja-baz-danych`, `EXPLAIN ANALYZE`), pula połączeń.
5. Po poprawce – ten sam scenariusz, porównanie (przykład 03).
