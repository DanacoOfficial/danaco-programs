# Przykład 01: bramka wydajności API w CI (test dymny + obciążenie z progami)

**Zadanie.** Przed wdrożeniem sprawdzić, że `/api/produkty` przy spodziewanym ruchu 150 żądań/s ma
p95 < 100 ms, < 1 % błędów, a generator nadąża (brak pominiętych iteracji). Wynik ma być
kodem wyjścia dla CI i raportem JUnit.

**Usługa.** `../serwer_pojemnosc.py` – 4 pracowników × 20 ms = teoretycznie 200 żądań/s.

**Polecenia (sprawdzone 02.10.2026, k6 v2.2.0).**
```bash
K=/danaco-nexus/danaco-programs/katalog/skille/k6
python3 $K/examples/serwer_pojemnosc.py 19020 & SRV=$!
$K/scripts/bramka-k6.sh http://127.0.0.1:19020 --wyniki dym                                  # TYP=dym: 5/s × 10 s
$K/scripts/bramka-k6.sh http://127.0.0.1:19020 --wyniki w1 -e TYP=obciazenie -e RPS=150 -e CZAS=20s -e P95=100
$K/scripts/bramka-k6.sh http://127.0.0.1:19029 -e TYP=dym                                    # zły port
kill $SRV
```

**Wyniki.**
```
dym:        żądania 50 (5,0/s), p95 20,9 ms → kod 0
obciążenie: żądania 4129 (118,0/s średnio z rampą), błędy 0,00 %, pominięte 0, maks. VU 15
            czas [ms]: med 20,9  p90 21,6  p95 22,4  p99 29,5  max 49,2
            OK ×4 progi → BRAMKA K6: progi spełnione, kod 0
zły port:   BRAMKA K6: cel http://127.0.0.1:19029 nieosiągalny – nie uruchamiam testu, kod 3
```
Raporty: `w1/k6.txt` (podsumowanie), `w1/k6.json` (pełne dane `handleSummary`), `w1/k6.junit.xml`
(próg = przypadek testowy), `w1/k6-export.json` (`--summary-export`: w progach `true` = PRZEKROCZONY).

**Pułapka sprawdzona przy tym przykładzie.** Bez działającego serwera k6 rejestruje czasy 0 ms –
próg `http_req_duration p(95)<300` „przechodzi”, łapie to tylko `http_req_failed`. Dlatego szablon
mierzy `http_req_duration{expected_response:true}` (tylko udane odpowiedzi), a bramka sprawdza cel
`curl`-em przed testem.
