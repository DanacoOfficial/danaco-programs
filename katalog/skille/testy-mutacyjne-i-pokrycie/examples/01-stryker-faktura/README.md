# Przykład 01: StrykerJS na module faktur – od 100 % pokrycia do 100 % mutacji

**Zadanie.** Moduł `faktura.ts` (skill `vitest`, `examples/01-modul-faktur`) ma 20 testów i 100 %
pokrycia linii i gałęzi. Sprawdzić, czy testy naprawdę łapią błędy, i domknąć luki.

**Polecenia (sprawdzone 01.10.2026; StrykerJS 10.0.0, vitest 4.1.10 w kopii roboczej).**
```bash
M=/danaco-nexus/danaco-programs/katalog/skille/testy-mutacyjne-i-pokrycie
W=$TMPDIR/sm && mkdir -p $W && cp -a /danaco-nexus/danaco-programs/katalog/skille/vitest/examples/01-modul-faktur/. $W/
# etap 0: bez testów brzegowych
mv $W/src/faktura.brzegi.test.ts $W/odlozone.ts
$M/scripts/mutacje-js.sh $W
# etap 1: z testami brzegowymi (pokrycie 100/100)
mv $W/odlozone.ts $W/src/faktura.brzegi.test.ts
$M/scripts/mutacje-js.sh $W --prog 90
# etap 2: + testy granic napisane na podstawie przetrwałych mutantów
cp $M/examples/01-stryker-faktura/faktura.granice.test.ts $W/src/
$M/scripts/mutacje-js.sh $W --prog 90
```

**Wyniki.**
| Etap | Testy | Pokrycie gałęzi | Mutanty (82) | Wynik mutacyjny | Czas |
|---|---|---|---|---|---|
| 0 | 14 | 82,6 % | 65 zabitych, 12 przetrwałych, 5 bez pokrycia | **79,27 %** | 5,8 s |
| 1 | 20 | **100 %** | 79 zabitych, 3 przetrwałe | **96,34 %** | 4,9 s |
| 2 | 23 | 100 % | 82 zabite | **100 %** | ok. 5 s |

Przetrwałe mutanty etapu 1 (przy 100 % pokrycia!):
```
[Survived] src/faktura.ts:12 EqualityOperator: if (p.cenaNetto < 0) …  →  p.cenaNetto <= 0
[Survived] src/faktura.ts:19 EqualityOperator: if (rabatProc < 0 || rabatProc > 100) …  →  rabatProc >= 100
[Survived] src/faktura.ts:19 StringLiteral: … throw new RangeError('Rabat poza zakresem 0–100')  →  ""
```
Każdy to konkretne brakujące wymaganie: „cena 0 zł (gratis) jest dozwolona”, „rabat 100 % jest
dozwolony”, „komunikat błędu rabatu ma treść”. `faktura.granice.test.ts` dodaje dokładnie te 3 testy.

**Pułapka odkryta przy tym przykładzie.** Ta sama konfiguracja z vitest 5.0.0 (globalnym albo
lokalnym) daje `Ran 0.00 tests per mutant`, 82 × Survived, wynik **0 %** – fałszywy. Stąd
`mutacje-js.sh` instaluje w kopii roboczej `vitest@4.1.10`, a nakładka `stryker` ostrzega.

**Tryb PR.** `mutacje-js.sh $W --tylko-zmienione HEAD` po dopisaniu nowej funkcji bez testu:
`wynik=92.13% … przetrwale=1 bez_pokrycia=6` – wszystkie 7 wskazań w nowej linii 53.
