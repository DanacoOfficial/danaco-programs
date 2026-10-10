---
name: jq
description: "jq 1.8.1 filtruje, przekształca i agreguje JSON własnym językiem zapytań: wybór pól, select, map, group_by, reduce, budowa nowego JSON z --arg i --argjson, eksport do CSV i TSV (@csv, @tsv), kod wyjścia z wyniku (-e), JSON Lines (-s, inputs), duże pliki strumieniowo (--stream). Sięgaj po ten skill, gdy trzeba wyciągnąć pole z odpowiedzi API lub pliku JSON, przefiltrować tablicę obiektów, policzyć sumę albo pogrupować rekordy, zamienić JSON na CSV, sprawdzić poprawność JSON w skrypcie albo użyć wyniku jako warunku. YAML, TOML i XML to yq, szukanie ścieżki w nieznanym JSON to gron, SQL na wielu plikach JSON to duckdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0146
  program: jq
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.8.1"
---

# jq

Język jq znasz; ten plik podaje różnice wersji 1.8.1 względem starszych przykładów z sieci, pułapki
z polskim tekstem i dużymi liczbami oraz sprawdzone wzorce do skryptów.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jq` → `/danaco-nexus/danaco-programs/bin/jq` → `/usr/bin/jq` (pakiet systemowy) |
| wersja | jq 1.8.1 |
| kody wyjścia | 0 sukces; z `-e`: 1 gdy ostatni wynik `false`/`null`, 4 gdy brak wyniku; 2 błąd użycia; 3 błąd kompilacji filtra; 5 błąd danych wejściowych |

Kiedy co innego: YAML, TOML, XML, edycja konfiguracji z zachowaniem komentarzy — `yq`; „gdzie w tym
JSON jest pole X” — `gron`; zapytania SQL, złączenia wielu plików, dane liczone w GB — `duckdb`;
CSV na wejściu — `mlr` albo `qsv`.

## Różnice wersji (1.8.1 kontra przykłady dla 1.6)

- `leaf_paths` nie istnieje (błąd kompilacji) — pisz `paths(scalars)`.
- Są nowe funkcje: `pick(.a.b)`, `trim`/`ltrimstr`/`rtrimstr`, `abs`, `limit`, `have_decnum`, `$__loc__`,
  `getpath`/`setpath`, `splits`.
- Liczby z wejścia przechodzą bez zmiany zapisu (`12345678901234567890`, `1.10`), ale każda
  arytmetyka zamienia je na double: `.id+0` daje `12345678901234567000`.
- `--raw-output0` (NUL po każdym wyniku, do `xargs -0`), `--args`/`--jsonargs`, `--rawfile`,
  `--slurpfile` są dostępne.

## Przepisy

### Pole, filtr i eksport do CSV

```bash przepis
cat > z.json <<'EOF'
{"zamowienia":[{"id":1,"klient":"Łukasz","kwota":700},{"id":2,"klient":"Ewa, Sp. z o.o.","kwota":300}]}
EOF
jq -r '.zamowienia[] | select(.kwota > 500) | [.id, .klient, .kwota] | @csv' z.json
jq -r '.zamowienia[] | [.klient, .kwota] | @tsv' z.json | tail -1
# oczekiwane: 1,"Łukasz",700
# oczekiwane: Ewa, Sp. z o.o.	300
```

`@csv` i `@tsv` przyjmują tylko tablice; `-r` usuwa zewnętrzny cudzysłów JSON.

### Grupowanie i suma z zabezpieczeniem pustej listy

```bash przepis
echo '[{"m":"A","k":2},{"m":"B","k":5},{"m":"A","k":3}]' > g.json
jq -c 'group_by(.m) | map({m: .[0].m, suma: (map(.k) | add)})' g.json
jq '[.[] | select(.k > 100) | .k] | add // 0' g.json
# oczekiwane: [{"m":"A","suma":5},{"m":"B","suma":5}]
# oczekiwane: 0
```

`add` na pustej tablicy daje `null`, nie `0`.

### Bezpieczne wstrzyknięcie wartości z powłoki

```bash przepis
nazwa='Żółw "zielony"'
jq -nc --arg n "$nazwa" --argjson ile 3 '{nazwa: $n, ile: $ile}'
# oczekiwane: {"nazwa":"Żółw \"zielony\"","ile":3}
```

Nigdy nie sklejaj JSON przez `echo "{\"n\":\"$x\"}"` — cudzysłów albo ukośnik w danych łamie składnię.

### Warunek w skrypcie (`-e`) i walidacja pliku

```bash przepis
echo '{"moduly":[{"usterki":0},{"usterki":2}]}' > r.json
if jq -e 'all(.moduly[]; .usterki == 0)' r.json >/dev/null; then echo czysto; else echo "są usterki"; fi
echo '{"a":' > zly.json
jq empty zly.json 2>/dev/null || echo "kod=$? — uszkodzony JSON"
# oczekiwane: są usterki
# oczekiwane: kod=5 — uszkodzony JSON
```

### Duże liczby i polskie litery

```bash przepis
echo '{"id":12345678901234567890}' | jq -c '.id, .id+0'
jq -n '"ŻÓŁW" | ascii_downcase'
jq -n '"ŻÓŁW" | test("żółw"; "i")'
jq -nc '["Łódź","Zabrze","antek"] | sort'
# oczekiwane: 12345678901234567890
# oczekiwane: 12345678901234567000
# oczekiwane: "ŻÓŁw"
# oczekiwane: true
# oczekiwane: ["Zabrze","antek","Łódź"]
```

`ascii_downcase`/`ascii_upcase` zmieniają tylko ASCII, a `sort` porządkuje po kodach znaków
(Ł po z). Wielkość liter polskiego tekstu zmieniaj poza jq (`sed 's/.*/\L&/'`, Python), polskie
sortowanie rób `sort` pod `pl_PL.UTF-8`. Do porównań bez wielkości liter wystarczy `test(…; "i")`.
Identyfikatory dłuższe niż 15 cyfr trzymaj jako napisy albo nie licz na nich.

### JSON Lines i zapis bez niszczenia wejścia

```bash przepis
printf '{"k":1}\n{"k":2}\n{"k":4}\n' > dane.jsonl
jq -s 'map(.k) | add' dane.jsonl
jq -n '[inputs.k] | max' dane.jsonl
jq -c '.k += 10' dane.jsonl > nowe.jsonl && mv nowe.jsonl dane.jsonl && head -1 dane.jsonl
# oczekiwane: 7
# oczekiwane: 4
# oczekiwane: {"k":11}
```

Bez `-s` filtr działa na każdym obiekcie osobno. `jq … plik > plik` zeruje plik, zanim jq go przeczyta —
pisz do nowego pliku i dopiero potem `mv`.

### Rozpoznanie nieznanej struktury

```bash przepis
echo '{"klient":{"adres":{"miasto":"Łódź"}},"poz":[{"sku":"A"}]}' > n.json
jq -r 'paths(scalars) | map(tostring) | join(".")' n.json
# oczekiwane: klient.adres.miasto
# oczekiwane: poz.0.sku
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brakujące pole daje `null`, skrypt idzie dalej | brak klucza to nie błąd | `-e` albo `// wartość` |
| `Cannot iterate over null` | `.[]` na brakującym polu | `(.pole // [])[]` albo `.pole[]?` |
| zmienna powłoki z cudzysłowami | brak `-r` | `jq -r` |
| `Cannot index array with "x"` | tablica tam, gdzie oczekiwany obiekt | `.[].x` albo `.[0].x` |
| ostatnie cyfry identyfikatora zmienione | arytmetyka na liczbie > 2^53 | trzymaj jako napis |
| pasek postępu w danych | `curl` bez `-s` | `curl -s … \| jq` |
| plik ma 0 bajtów | `jq … plik > plik` | nowy plik i `mv` |

Duży plik (setki MB): `jq -cn --stream 'fromstream(1 | truncate_stream(inputs))' plik.json` oddaje
elementy tablicy najwyższego poziomu bez wczytania całości; przy złożonej analityce przejdź na `duckdb`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jq` · danaco-id-0146 · plik `SKILL.md`
