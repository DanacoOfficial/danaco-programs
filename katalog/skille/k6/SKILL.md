---
name: k6
description: "Pakiet kompetencji: testy obciążeniowe i wydajnościowe usług HTTP w Grafana k6 2.2.0 na serwerze Danaco Nexus (także WebSocket, gRPC). Uczy dobrać rodzaj testu (dymny, obciążenie, stres, skok, wytrzymałość, przełom), stosować model otwarty (arrival-rate) i prawo Little’a, zapisywać SLO jako progi (p95/p99 tylko udanych odpowiedzi, błędy, checks, pominięte iteracje, abortOnFail), znaleźć pojemność i „kolano” z surowych metryk, porównać wersje tym samym scenariuszem i zbudować bramkę CI z kodami wyjścia i raportem JUnit. Zawiera uniwersalny scenariusz parametryzowany -e, bramkę z kontrolą celu i blokadą obcych adresów, analizę przełomu z CSV oraz usługę o znanej pojemności do ćwiczeń. Użyj przed wdrożeniem API/strony, gdy pada „ile żądań na sekundę wytrzyma”, „p95 poniżej X ms jako bramka”, „czy nowa wersja jest szybsza”, „symuluj kampanię/skok ruchu”. Tylko wobec własnych usług (localhost/staging) lub za zgodą właściciela; czas polecenia – hyperfine; jedno żądanie – curl."
---

# k6 – testy obciążeniowe i pojemność usług

k6 wykonuje scenariusz JavaScript równolegle (wirtualni użytkownicy, VU, albo zadane tempo
iteracji/s) i mierzy czasy odpowiedzi (p50…p99), tempo, błędy, wyniki `check`. Progi (`thresholds`)
zamieniają pomiar w test: przekroczenie → kod wyjścia **99**. Na Nexusie: `k6 v2.2.0`
(`/danaco-nexus/danaco-programs/bin/k6`), zawsze z `K6_NO_USAGE_REPORT=true`.

## 1. Kiedy i po co

| Pytanie | Test (`-e TYP=` w `scripts/scenariusz.js`) |
|---|---|
| Czy scenariusz i cel działają? (każdy PR) | `dym` |
| Czy przy spodziewanym ruchu spełniamy SLO? | `obciazenie` |
| Co się dzieje powyżej planu? Łagodna degradacja czy zapaść? | `stres` |
| Czy wytrzymamy kampanię/mailing (nagły skok) i wrócimy do normy? | `skok` |
| Wycieki, rosnące kolejki przy długiej pracy | `wytrzymalosc` |
| Jaka jest pojemność i gdzie jest kolano? | `przelom` + `scripts/analiza-przelomu.py` |
| Która wersja szybsza? | ten sam scenariusz na obu (przykład 03) |

Nie k6: czas polecenia/programu – `hyperfine`; wydajność strony w przeglądarce (LCP, CLS) – `lhci`,
`lighthouse`, `sitespeed.io`; poprawność kontraktu API – `hurl`; profil CPU usługi –
`profilery-wydajnosci`; szybki „ile wytrzyma jeden adres” bez scenariusza – `autocannon`
(`references/opcje-i-przepisy.md` §3). **Nigdy** cudze serwisy bez zgody.

## 2. Model mentalny specjalisty

1. **Test odpowiada na pytanie biznesowe**, nie „puszczamy 1000 VU”. Najpierw: ruch spodziewany,
   szczytowy, SLO (np. p95 < 300 ms, błędy < 1 %).
2. **Model otwarty dla ruchu z internetu.** `ramping/constant-arrival-rate`: klienci przychodzą
   niezależnie od tego, czy usługa nadąża. Model zamknięty (stałe VU) sam zwalnia razem z usługą
   i ukrywa problem.
3. **Percentyle, nie średnia; tylko udane odpowiedzi.** Przy „connection refused” czasy = 0 ms
   i próg czasu przechodzi – liczy się `http_req_duration{expected_response:true}` + `http_req_failed`.
4. **Generator też bywa wąskim gardłem.** `dropped_iterations` > 0 albo „Insufficient VUs” = wynik
   o usłudze (zatkana), ale też sygnał, że zadane tempo nie zostało przyłożone.
5. **Pojemność to kolano, nie maksimum.** Tempo przestaje rosnąć, p95 rośnie lawinowo, VU rosną
   (prawo Little’a: VU ≈ tempo × czas). Deklaruj 70–80 % ostatniego zdrowego tempa.
6. **Porównania tylko w identycznych warunkach** – ten sam scenariusz, maszyna, dane, kilka przebiegów.

## 3. Środowisko Nexusa (sprawdzone 02.10.2026)

- `k6 version` → v2.2.0 (go1.26.5); konfiguracji domyślnej w `~` nie ma (i `~` jest zamknięty) –
  opcje w skrypcie albo `-c plik.json`.
- Usługa i generator na tym samym, współdzielonym hoście (32 rdzenie, 8 agentów): testy > 1 min
  i > 500 żądań/s uzgadniaj; `nice`; jeden ciężki test naraz.
- Porty testowe 127.0.0.1 z przydziału; serwer zatrzymuj po PID.
- `k6 new` generuje szablon celujący w `quickpizza.grafana.com` – zmień adres;
  `scripts/bramka-k6.sh` blokuje `*.grafana.com`, `*.k6.io` i sieci prywatne przy celu lokalnym.
- Surowe `--out csv/json`: 40 s testu przy ~150/s = 5,8 MB – tylko do analizy, potem `rm`.

## 4. Przepisy

### A. Bramka wydajności dla API przed wdrożeniem
1. Ustal SLO i ruch: spodziewane RPS, p95/p99, błędy (od klienta/umowy).
2. `scripts/bramka-k6.sh BAZA` (dym) – cel odpowiada, scenariusz działa, `checks` 100 %.
3. `scripts/bramka-k6.sh BAZA -e TYP=obciazenie -e RPS=… -e P95=… [-e SCIEZKI=/a,/b]` – kod 0/1,
   raporty `wyniki/k6.txt|json|junit.xml`.
4. Jeśli progi spełnione – stres (`TYP=stres`), żeby znać zapas; jeśli nie – §4C (diagnoza).
5. Wzorzec: `examples/01-bramka-api`.

### B. Ile wytrzyma? (pojemność)
1. `k6 run -e TYP=przelom -e RPS=<2× spodziewanego> -e CZAS=40s -e P95=<luźny> --out csv=wyniki/przelom.csv scripts/scenariusz.js`.
2. `scripts/analiza-przelomu.py wyniki/przelom.csv --okno 4 --p95 <SLO>` – tabela okien i KOLANO.
3. Raportuj: tempo ostatniego zdrowego okna, tempo nasycenia, zachowanie po kolanie (kolejka vs błędy),
   pojemność roboczą 70–80 %. Wzorzec: `examples/02-pojemnosc` (kolano ~196/s przy teorii 200/s).

### C. Usługa nie spełnia progów
Rozbij czas (`http_req_waiting` vs `connecting`/`tls_handshaking`/`receiving`), osobne progi z tagiem
`name` na operacje, profil usługi pod obciążeniem (`profilery-wydajnosci`), zapytania DB, potem ten sam
test po poprawce (`references/bledy-i-diagnoza.md` §4).

### D. Porównanie wersji / regresja wydajności
Ten sam scenariusz i parametry na obu wersjach (osobne porty), obciążenie + stres, 3 przebiegi; tabela
p50/p95/p99, pominięte iteracje, maks. VU, kod. Wzorzec: `examples/03-porownanie-wersji` (przy 150/s
obie zielone, przy 300/s wersja 1 – p95 3 s i 1365 pominiętych, wersja 2 – p95 7,7 ms).

### E. Realistyczny scenariusz własny
Mieszanka operacji (osobne `scenarios` z `exec` i tempami), dane z CSV (`SharedArray`), logowanie
w `setup()`, `check` na treść, tagi i progi per operacja – przepis 6 w `references/opcje-i-przepisy.md`;
zasady realizmu – `references/metodyka-testow-wydajnosci.md` §5.

## 5. Kryteria jakości efektu

- Test odpowiada na nazwane pytanie, a raport zawiera: cel, typ, kształt ruchu, środowisko, wynik vs
  progi, tempo osiągnięte vs zadane, pominięte iteracje, p95/p99, pojemność/kolano, wąskie gardło.
- Progi: czas tylko udanych odpowiedzi + błędy + checks + `dropped_iterations`.
- Model otwarty dla ruchu zewnętrznego; rozgrzewka poza oceną; dane zróżnicowane.
- Wynik powtarzalny (≥ 2 przebiegi, rozrzut podany przy porównaniach).
- Zero ruchu do obcych adresów (blokady, cel z `-e`).

## 6. Lista kontrolna przed oddaniem pracy

- [ ] Cel własny/uzgodniony, adres z `-e BAZA`, `K6_NO_USAGE_REPORT=true`.
- [ ] Najpierw `dym` zielony (checks 100 %), potem właściwy test.
- [ ] Wyniki wklejone z bieżącego przebiegu (żądania, tempo, p95/p99, błędy, pominięte, maks. VU, kod).
- [ ] Interpretacja: kolano/zapas/wąskie gardło, rekomendacja z liczbą (pojemność robocza).
- [ ] Serwery testowe zatrzymane (`ss -ltn`), duże pliki metryk usunięte (`rm`), raporty zachowane.

## 7. Łańcuchy z innymi programami katalogu

- **Backend:** `vitest`/pytest → `hurl` (kontrakt) → **k6** (wydajność) → `zap` (bezpieczeństwo).
- **Diagnoza:** **k6** (objaw) → `profilery-wydajnosci` (py-spy/perf/pprof, flamegraph) →
  `administracja-baz-danych` (wolne zapytania) → ponownie **k6**.
- **Front:** **k6** mierzy API; `lhci`/`lighthouse`/`sitespeed.io` – wydajność renderowania strony.
- **Analiza danych:** `--out csv` → `duckdb`/`qsv`/`mlr`; `--summary-export`/`handleSummary` → `jq`.
- **Ruch z produkcji:** `mitmproxy` / logi serwera → mieszanka operacji w scenariuszu.

## 8. Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| Rodzaje testów, model otwarty/zamknięty, prawo Little’a, progi = SLO, realizm, interpretacja, raport | `references/metodyka-testow-wydajnosci.md` |
| Opcje `k6 run`, API skryptu, 12 sprawdzonych przepisów (checks, progi, handleSummary, scenariusze, CSV, archive, http-debug, blokady), autocannon | `references/opcje-i-przepisy.md` |
| Objaw → przyczyna → naprawa, kody wyjścia, wydajność generatora, diagnoza wolnej usługi | `references/bledy-i-diagnoza.md` |
| Uniwersalny scenariusz (TYP, RPS, CZAS, P95, BLEDY, SCIEZKI, WYNIK) z raportami txt/json/JUnit | `scripts/scenariusz.js` (`k6 run -e BAZA=… -e TYP=… scenariusz.js`) |
| Bramka CI z kontrolą celu i blokadami | `scripts/bramka-k6.sh BAZA [--skrypt S] [--wyniki W] [-e K=W …]` (0/1/2/3/4) |
| Kolano przepustowości z surowych metryk | `python3 scripts/analiza-przelomu.py plik.csv [--okno 5] [--p95 300] [--bledy 0.01]` |
| Usługa o znanej pojemności do ćwiczeń (200/s; `WERSJA=2` ~800/s) | `examples/serwer_pojemnosc.py PORT` |
| Bramka przed wdrożeniem | `examples/01-bramka-api/` |
| Pojemność i kolano | `examples/02-pojemnosc/` |
| Porównanie wersji | `examples/03-porownanie-wersji/` |

Licencja: rdzeń k6 AGPL-3.0 (uruchamianie do testów własnych usług nie rodzi obowiązków dla skryptów
i aplikacji); `k6 cloud` – osobna usługa komercyjna, nie używać bez zlecenia.
