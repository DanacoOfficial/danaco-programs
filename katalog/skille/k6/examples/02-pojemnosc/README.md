# Przykład 02: ile wytrzyma usługa – test przełomu i analiza „kolana”

**Zadanie.** Wyznaczyć pojemność `/api/produkty` (bez znajomości implementacji) i bezpieczne tempo
robocze. Teoria do porównania: 4 pracowników / 20 ms = 200 żądań/s.

**Polecenia (sprawdzone 02.10.2026).**
```bash
K=/danaco-nexus/danaco-programs/katalog/skille/k6
python3 $K/examples/serwer_pojemnosc.py 19020 & SRV=$!
K6_NO_USAGE_REPORT=true k6 run --quiet -e BAZA=http://127.0.0.1:19020 -e TYP=przelom -e RPS=400 \
  -e CZAS=40s -e P95=1000 -e WYNIK=wyniki/przelom --out csv=wyniki/przelom.csv $K/scripts/scenariusz.js
python3 $K/scripts/analiza-przelomu.py wyniki/przelom.csv --okno 4 --p95 100
kill $SRV
```

**Wynik k6** (rampa liniowa do 400/s, przerwana `abortOnFail` po 32 s, kod 99):
`żądania 4384, pominięte iteracje 357, maks. VU 397, p95 1344,8 ms, p99 1525 ms`.

**Analiza okien 4-sekundowych (0,11 s, CSV 5,8 MB):**
```
od [s]  żądań/s pominięte/s błędy %   p50 ms   p95 ms    VU
    12    134.2         0.0    0.00     20.2     20.3     3
    16    174.0         0.0    0.00     20.1     20.7     4
    20    196.2         4.8    0.00     77.1    253.8    51  ← KOLANO
    24    198.0        28.0    0.00    447.1    693.6   154
    28    199.5        47.5    0.00   1045.7   1406.1   339
KOLANO po 20 s: osiągnięte 196 żądań/s, p95 254 ms … Ostatnie zdrowe okno: 174 żądań/s.
```
**Interpretacja.** Przepustowość zatrzymała się na ~198–200/s (zgodnie z teorią), a powyżej czas
rośnie lawinowo: kolejka, nie błędy (0 %). Rosnąca liczba VU przy stałym tempie = prawo Little’a
(VU ≈ tempo × czas odpowiedzi). Pojemność robocza do deklaracji: 70–80 % × 174 ≈ **120–140 żądań/s**.
Ostatnie okno (30,5/s) to wygaszanie po przerwaniu – pomijaj je w wnioskach.
