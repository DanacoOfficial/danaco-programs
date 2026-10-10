---
name: valkey-benchmark
description: "Mierzy wydajność serwera Valkey 9.1.2 albo Redis: żądania na sekundę i opóźnienia (p50, p95, p99) przy wielu równoległych klientach (-c), liczba żądań (-n) albo czas (--duration), wybrane testy (-t set,get,incr,lpush), potokowanie (-P), losowe klucze (-r), własne polecenia z __rand_int__, wynik -q albo --csv. Używaj zawsze, gdy trzeba sprawdzić, ile operacji wytrzyma pamięć podręczna lub kolejka, porównać ustawienia serwera (polityka pamięci, AOF, potokowanie) przed wdrożeniem, zmierzyć opóźnienie przy obciążeniu albo wypełnić instancję testową kluczami. Test aplikacji po HTTP to k6, bazy SQL pgbench, a polecenia do instancji valkey-cli."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie valkey-benchmark; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0234
  program: valkey-benchmark
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "9.1.2"
---

# valkey-benchmark

Generator obciążenia Valkey 9.1.2: otwiera `-c` połączeń, wysyła `-n` żądań wybranych testów i podaje
żądania na sekundę oraz rozkład opóźnień. Testy **zapisują** klucze (`key:__rand_int__`, `mylist`,
`myset`), dlatego uruchamiaj go wyłącznie na własnej instancji testowej.

## Kiedy valkey-benchmark, a kiedy inny program

| Zadanie | Program |
|---|---|
| żądania na sekundę i opóźnienia serwera Valkey lub Redis | `valkey-benchmark` |
| obciążenie całej aplikacji po HTTP | `k6`, `locust` |
| wydajność PostgreSQL | `pgbench` |
| opóźnienie istniejącej instancji bez generowania zapisu | `valkey-cli --latency` |
| uruchomienie instancji testowej | `valkey-server` |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-h`, `-p`, `-s`, `-u` | cel; domyślnie `127.0.0.1:6379` — zawsze podawaj port własnej instancji |
| `-a HASŁO` | hasło (widoczne w `ps`; używaj na instancji testowej) |
| `-c N` | liczba równoległych połączeń (domyślnie 50) |
| `-n N` / `--duration S` | liczba żądań (domyślnie 100000) albo czas; wykluczają się |
| `-t set,get,incr,lpush,…` | wybrane testy (nazwy jak w wyniku) |
| `-P N` | potokowanie: N żądań przed czekaniem na odpowiedź |
| `-d BAJTY` | rozmiar wartości SET/GET (domyślnie 3) |
| `-r N` | losowe klucze z zakresu 0…N-1; bez `-r` wszystkie żądania trafiają w jeden klucz |
| `--sequential` | `__rand_int__` kolejno zamiast losowo (dokładnie N kluczy) |
| `-q` / `--csv` | jeden wiersz na test / CSV z p50, p95, p99 |
| `--threads N` | wątki generatora (najwyżej 4 na współdzielonym serwerze) |
| `--warmup S`, `--rps N`, `--seed N` | rozgrzewka, limit żądań na sekundę, powtarzalne losowanie |

Po `--` podajesz własne polecenie: `-- SET 'k:__rand_int__' __data__`.

## Zasady i pułapki

1. **Nigdy na instancji z danymi.** `127.0.0.1:16379` i usługa `danaco-nexus-valkey` to produkcja;
   testy nadpisują klucze, a `-r` duże zapełnia pamięć.
2. **Bez `-r` mierzysz jeden klucz.** Wynik jest zawyżony (gorąca pamięć podręczna procesora); do
   realnego obrazu podaj `-r` zbliżone do liczby kluczy aplikacji.
3. **Serwer jest współdzielony.** Wyniki wahają się między przebiegami (zmierzone: SET bez potoku
   76–136 tys./s); porównuj co najmniej trzy przebiegi tych samych ustawień i ogranicz klientów
   oraz `--threads`.
4. **Potokowanie zmienia rząd wielkości.** `-P 16` podniosło SET z ok. 136 tys./s do ok. 390 tys./s.
   Wniosek dla aplikacji: grupuj operacje (pipeline, `MGET`, `MSET`) zamiast pętli pojedynczych wywołań.
5. **`-q` w potoku zostawia wiersze postępu** zakończone `\r`; do dalszej obróbki używaj `--csv`.

## Przepisy

Instancja próbna ze skryptu `scripts/valkey-probny.sh` (porty 17420–17423, tylko 127.0.0.1, bez zapisu
na dysk), zatrzymywana pułapką `trap … EXIT`. Małe `-n` i `-c` oszczędzają współdzielony serwer.

### Przepis 1: SET i GET, wynik w CSV

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17420' EXIT
sh $S/valkey-probny.sh start 17420
valkey-benchmark -p 17420 -t set,get -n 5000 -c 4 --csv
# oczekiwane: "test","rps","avg_latency_ms","min_latency_ms","p50_latency_ms","p95_latency_ms","p99_latency_ms","max_latency_ms"
# oczekiwane: "SET",
# oczekiwane: "GET",
```

### Przepis 2: potokowanie

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17421' EXIT
sh $S/valkey-probny.sh start 17421
for p in 1 16; do
  echo "P=$p $(valkey-benchmark -p 17421 -t set -n 20000 -c 4 -P "$p" --csv | awk -F'"' '/"SET"/ {print $4}')"
done
# oczekiwane: P=1 
# oczekiwane: P=16 
```

Porównaj wartości rps obu wierszy; na tym serwerze potok daje kilkukrotnie więcej żądań na sekundę.

### Przepis 3: własne polecenie, losowe i kolejne klucze

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17422' EXIT
sh $S/valkey-probny.sh start 17422
valkey-benchmark -p 17422 -n 2000 -c 4 -t set -q > /dev/null
echo "bez -r: $(valkey-cli -p 17422 --scan --pattern 'key:*' | wc -l) klucz"
valkey-benchmark -p 17422 -n 2000 -c 4 -r 500 --sequential --csv -- SET 'sesja:__rand_int__' __data__ > /dev/null
echo "sequential: $(valkey-cli -p 17422 --scan --pattern 'sesja:*' | wc -l) kluczy"
# oczekiwane: bez -r: 1 klucz
# oczekiwane: sequential: 500 kluczy
```

### Przepis 4: wpływ polityki pamięci i rozmiaru wartości

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17423' EXIT
sh $S/valkey-probny.sh start 17423 --maxmemory 2mb --maxmemory-policy allkeys-lru
valkey-benchmark -p 17423 -t set -n 20000 -c 4 -r 100000 -d 200 --csv > /dev/null
valkey-cli -p 17423 info stats | grep -E '^evicted_keys:[1-9]' > /dev/null && echo "klucze wyrzucane, zapis trwa"
valkey-cli -p 17423 info memory | grep '^maxmemory_human'
# opcja-spoza-pomocy: --maxmemory — dyrektywa valkey.conf przekazana do valkey-server przez skrypt
# opcja-spoza-pomocy: --maxmemory-policy — dyrektywa valkey.conf przekazana do valkey-server przez skrypt
# oczekiwane: klucze wyrzucane, zapis trwa
# oczekiwane: maxmemory_human:2.00M
```

Ten sam przebieg z `--maxmemory-policy noeviction` kończy zapisy błędem OOM — tak zachowa się
aplikacja po przekroczeniu limitu.

## Raport z pomiaru

Podaj: wersję (`valkey-benchmark --version`), ustawienia serwera (`maxmemory`, polityka, AOF), `-c`, `-n`,
`-r`, `-d`, `-P`, medianę rps z trzech przebiegów oraz p50 i p99 z `--csv`, a także obciążenie
serwera w chwili pomiaru (`uptime`).

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/valkey-probny.sh` | gdy potrzebujesz instancji testowej: `start PORT [opcje valkey-server]`, `stop PORT` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `valkey-benchmark` · danaco-id-0234 · plik `SKILL.md`
