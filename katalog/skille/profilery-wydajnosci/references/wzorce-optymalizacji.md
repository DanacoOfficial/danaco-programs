# Typowe gorące punkty i ich naprawa (z pomiarami z tego serwera)

| Objaw w profilu | Przyczyna | Naprawa | Zmierzony efekt |
|---|---|---|---|
| Python: linia `x not in lista` na górze SELF, wykładnik ≈ 2 | wyszukiwanie liniowe w pętli | `set`/`dict` | `raport.py`: 229,5 → 21,3 ms (10,8×, t=174); wykładnik 1,89 → ~liniowy |
| Node: `Array.find`/`filter` w pętli + anonimowa strzałka wysoko | O(N) na element | `Map` zbudowana raz | `ceny.js` razem z formatterem: 337 → 32,5 ms (10,4×) |
| Node: `new Intl.NumberFormat`/`new RegExp` w funkcji wołanej tysiące razy | kosztowny konstruktor w pętli | utwórz raz poza pętlą | część wyniku wyżej (`formatuj` 11,3% → znika z profilu) |
| Go: `runtime.memmove`, GC wysoko, GB alokacji/op | `s += …` w pętli, `fmt.Sprintf` dla liczb | `strings.Builder` + `Grow`, `strconv.AppendFloat` | 274 ms → 0,645 ms/op (425×), 1,79 GB → 164 KB, 65 334 → 1 alokacja |
| Python: duże alokacje w memray przy składaniu tekstu | `s += …` | `"".join(lista)` / `io.StringIO` | 171 MB alokacji w `suma_kwot` |
| Node serwer: `Hash`/`digest`/JSON wysoko, rps niskie | synchroniczna praca CPU na pętli zdarzeń | worker_threads, cache wyników, praca asynchroniczna/wsadowa | (diagnoza; ~809 rps przy 2000 rund sha256 na żądanie) |
| dużo `(idle)`, mało CPU, wolno | czekanie na I/O, sieć, bazę | równoległość I/O, indeksy w bazie, mniej zapytań (N+1) | profil CPU tu nie pomoże – mierz czasy zapytań |
| regex wysoko, czas rośnie wykładniczo z długością | katastrofalne nawracanie | kotwice, bez zagnieżdżonych kwantyfikatorów, `re2` | – |

## Zasady

- Najpierw złożoność algorytmu (skalowanie), potem struktury danych, potem alokacje, na końcu
  mikrooptymalizacje.
- Cache tylko z polityką unieważniania i limitem.
- Równoległość dopiero po usunięciu marnotrawstwa (inaczej równolegle marnujesz).
- Każda optymalizacja z testem równoważności wyniku i pomiarem przed/po w opisie zmiany.
