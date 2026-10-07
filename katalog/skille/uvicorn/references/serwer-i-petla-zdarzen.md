---
skill: uvicorn
danaco-id: danaco-id-0359
program: uvicorn
plik: references/serwer-i-petla-zdarzen.md
temat: "Pętla zdarzeń uvicorn, blokowanie, pomiary k6 i dobór liczby procesów"
---

# Pętla zdarzeń, blokowanie i liczba procesów

**Kiedy czytać ten plik.** Sięgnij po niego, gdy usługa na `uvicorn` zwalnia pod równoległym obciążeniem, gdy wybierasz między `async def` a zwykłą funkcją w endpoincie, gdy decydujesz o `--workers` albo gdy musisz zmierzyć wydajność aplikacji ASGI i odczytać wynik. Pomiary wykonano 02.10.2026 na danaco-nexus, jednym procesem `uvicorn`, z aplikacją z `scripts/aplikacja.py` i obciążeniem z `scripts/obciazenie.js` (k6, 20 użytkowników wirtualnych przez 5 s).

## Wiedza kluczowa

`uvicorn` obsługuje wszystkie żądania jednego procesu w jednej pętli zdarzeń. Wynikają z tego cztery zasady:

1. **`async def` z wywołaniem blokującym zatrzymuje wszystkie żądania.** `time.sleep`, `requests.get`, ciężkie obliczenia albo synchroniczny sterownik bazy w funkcji `async def` blokują pętlę, więc żadne inne żądanie nie jest obsługiwane, dopóki wywołanie się nie skończy.
2. **Zwykła funkcja `def` jako endpoint Starlette lub FastAPI idzie do puli wątków.** Czekanie na I/O w takiej funkcji nie blokuje pętli.
3. **Obliczenia CPU skaluje tylko wiele procesów.** Wątki nie pomagają z powodu blokady GIL, więc ciężki endpoint wymaga `--workers N`.
4. **Każdy proces ma osobną pamięć.** Stanu współdzielonego (sesje, liczniki) nie trzymaj w zmiennej globalnej, bo każdy proces ma własną kopię.

## Pomiar: endpointy w jednym procesie i w czterech

Endpointy z opóźnieniem 0,2 s (aplikacja `scripts/aplikacja.py`):

| Endpoint | Proces | Żądań na sekundę | Mediana | p95 |
|---|---|---|---|---|
| `async def` z `await asyncio.sleep` (`/async`) | 1 | 98,9 | 202 ms | 203 ms |
| `async def` z `time.sleep` (`/blok`), błąd | 1 | 5,0 | 3,4 s | 6,2 s |
| `def` z `time.sleep`, pula wątków (`/sync`) | 1 | 98,2 | 202 ms | 203 ms |
| obliczenia CPU, pętla 2 mln (`/cpu`) | 1 | 31 | 606 ms | 868 ms |
| obliczenia CPU, `--workers 4` | 4 | 125 | 157 ms | 220 ms |
| `time.sleep` w `async def`, `--workers 4` | 4 | 16 | 602 ms | 2,44 s |

Wnioski z tabeli:

- Jedno blokujące wywołanie w `async def` dzieli przepustowość przez około 20: z 99 żądań na sekundę zostaje 5.
- Dodanie procesów tylko maskuje błąd: cztery procesy dały 16 żądań na sekundę zamiast 99, które daje poprawna implementacja w jednym procesie.
- Zwykła funkcja `def` jest odporna na to samo czekanie, bo pula wątków oddaje pętlę.
- Obliczenia CPU skalują się z liczbą procesów: cztery procesy dały prawie czterokrotnie więcej żądań na sekundę (125 wobec 31) i krótsze opóźnienia.

## Jak rozpoznać blokowanie pętli w wyniku pomiaru

Objaw: **mediana czasu odpowiedzi jest wielokrotnie większa od czasu pracy endpointu i rośnie z liczbą równoczesnych użytkowników**. Endpoint, który sam trwa 0,2 s, a odpowiada w 3,4 s, nie jest wolny, tylko czeka w kolejce za innymi blokującymi żądaniami. W poprawnej implementacji mediana jest bliska czasowi pracy endpointu (202 ms dla 0,2 s). Dodatkowy sygnał to bardzo duże p95 względem mediany (6,2 s wobec 3,4 s).

Porównaj więc zawsze dwie liczby: czas pracy endpointu mierzony pojedynczym żądaniem i medianę pod obciążeniem. Duża różnica oznacza blokowanie pętli albo przeciążoną kolejkę.

## Naprawa blokowania

Trzy sposoby, od najlepszego:

- **`await` na bibliotece asynchronicznej:** `httpx.AsyncClient` zamiast `requests`, `asyncpg` zamiast synchronicznego sterownika. Pętla pozostaje wolna w czasie oczekiwania.
- **`def` zamiast `async def`:** jeśli endpoint wywołuje kod blokujący, którego nie da się zastąpić, zadeklaruj go jako zwykłą funkcję. Starlette wykona ją w puli wątków.
- **`await run_in_threadpool(funkcja)`:** gdy endpoint musi być `async def`, a tylko jedna jego część blokuje, wywołaj ją przez `starlette.concurrency.run_in_threadpool`. Przykład jest w `scripts/aplikacja.py` (endpoint `/cpu-pula`).

Ciężkie obliczenia CPU nie zyskują na puli wątków (GIL); dla nich właściwą odpowiedzią są procesy.

## Dobór liczby procesów

| Obciążenie | Zalecenie |
|---|---|
| zadania I/O (sieć, baza), kod poprawnie asynchroniczny | 1 proces wystarcza |
| obliczenia CPU | tyle procesów, ile rdzeni przeznaczonych dla usługi; na serwerze współdzielonym 2–4 |
| kod blokujący w `async def` | najpierw napraw kod; procesy go tylko maskują |

Każdy dodatkowy proces to osobna pamięć i osobny stan. Aplikacja uruchomiona z `--workers N` ładuje moduł N razy, więc inicjalizacja (połączenia, wczytane modele) wykonuje się w każdym procesie.

## Opcje chroniące przed przeciążeniem

- `--limit-concurrency N` odrzuca nadmiar żądań kodem 503, zamiast kolejkować je w nieskończoność. Daje szybką, jawną porażkę i chroni pamięć.
- `--timeout-graceful-shutdown 10` daje dziesięć sekund na dokończenie żądań przy zatrzymaniu serwera.
- `--proxy-headers` z `--forwarded-allow-ips 127.0.0.1` jest potrzebne za `caddy`, żeby aplikacja widziała prawdziwy adres klienta i schemat.

## Przeprowadzenie pomiaru krok po kroku

1. Skopiuj `scripts/aplikacja.py` i `scripts/obciazenie.js` do katalogu roboczego (`$TMPDIR`).
2. Uruchom serwer na `127.0.0.1` z portem powyżej 20000 i poczekaj na gotowość skryptem `czekaj-na-gotowosc.sh`.
3. Dla każdej ścieżki wykonaj `PORT=... SCIEZKA=/async k6 run -q obciazenie.js` i odczytaj z podsumowania `http_reqs` (liczba żądań i żądań na sekundę), `http_req_duration` (mediana `med` i `p(95)`) oraz `http_req_failed`.
4. Zatrzymaj serwer po numerze procesu i sprawdź, że port jest wolny.

```bash przepis
# limit: 180
cp "$SKILL_DIR/scripts/aplikacja.py" "$SKILL_DIR/scripts/obciazenie.js" .
uvicorn aplikacja:app --host 127.0.0.1 --port 20821 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20821
PORT=20821 SCIEZKA=/sync k6 run -q obciazenie.js 2>&1 | grep -o 'http_req_failed'
kill $P; wait $P 2>/dev/null
# oczekiwane: http_req_failed
```

Przepis uruchamia obciążenie na endpoincie `/sync` (zwykła funkcja w puli wątków) i potwierdza, że podsumowanie zawiera metrykę odsetka błędów. Wartości liczbowe zależą od obciążenia serwera i nie są wzorcem.

## Obliczenia w puli wątków i w procesach

```bash przepis
# limit: 120
cp "$SKILL_DIR/scripts/aplikacja.py" .
uvicorn aplikacja:app --host 127.0.0.1 --port 20822 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20822
curl -s http://127.0.0.1:20822/cpu-pula; echo
kill $P; wait $P 2>/dev/null
# oczekiwane: "s":1999999000000
```

Endpoint `/cpu-pula` wykonuje to samo obliczenie co `/cpu`, ale przez `run_in_threadpool`: wynik jest taki sam, a pętla zdarzeń pozostaje wolna dla innych żądań. Przyspieszenia obliczeń to nie daje; do tego służą procesy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uvicorn` · danaco-id-0359 · plik `references/serwer-i-petla-zdarzen.md`
