# Przykład 2: Node.js – wycena koszyków i serwer pod obciążeniem

**Skrypt** (`pliki/ceny_przed.js`, 2000 koszyków × 20 pozycji, cennik 3000 SKU):
```bash
bash scripts/profil-node.sh wyn --0x -- node ceny_przed.js
```
SELF: `wycen ceny.js:5` 63,4%, `(anonimowa) ceny.js:7` 19,0% (strzałka w `find`), `formatuj
ceny.js:10` 11,3% (nowy `Intl.NumberFormat` przy każdym wywołaniu); `flamegraph.html` z 0x.
Zmiany (`pliki/ceny_po.js`): `Map` SKU→cena zbudowana raz, jeden formatter.
`porownaj-czasy.sh`: **337,2 → 32,5 ms, 10,36× (10,00–10,72×), t = 76,5**, wyjście identyczne.
Po zmianie w profilu dominuje start (`(anonimowa) ceny2.js:1` 26%, idle 22%) – dalsza optymalizacja
kodu nie ma sensu.

**Serwer** (`pliki/serwer.js`, port 19052, 2000 rund sha256 na żądanie):
```bash
node --cpu-prof --cpu-prof-dir=srv serwer.js &  autocannon -c 10 -d 5 http://127.0.0.1:19052/x;  kill -INT %1
python3 scripts/top-cpuprofile.py srv/*.cpuprofile --n 6
```
autocannon: ~809 żądań/s, opóźnienie średnie 11,8 ms (maks. 96 ms). Profil: `Hash` 23,5%,
GC 23,2%, `digest` 13,9%, `update` 11,9% – całe żądanie to synchroniczne haszowanie na pętli
zdarzeń. Kierunek: przenieść do `worker_threads` / zmniejszyć liczbę rund / cache podpisów.
