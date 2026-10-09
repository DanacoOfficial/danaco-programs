---
name: jq
description: Filtruje, przekształca i wyciąga dane z JSON w wierszu poleceń — własny język zapytań do selekcji pól, filtrowania tablic, mapowania struktur, agregacji i budowania nowego JSON z danych wejściowych. Sięgaj po ten skill przy „wyciągnij pole X z tej odpowiedzi API/tego pliku JSON", „przefiltruj listę po warunku", „przekształć JSON do CSV/TSV", „policz sumę/średnią z tablicy w JSON", „połącz kilka plików JSON w jeden", „sprawdź, czy ten JSON jest poprawny", „użyj wyniku JSON jako bramki w skrypcie" (`-e`). Naturalny partner każdego narzędzia zwracającego JSON na tym serwerze (`gh --json`, `exiftool -j`, `bramka --json`, `sd-cpp -M metadata`, `curl` do API).
license: jq — MIT — bez ograniczeń użycia komercyjnego.
---

# jq — przetwarzanie danych JSON

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`jq` to interpreter własnego, deklaratywnego języka do przekształcania JSON — od prostego wyciągnięcia
pola (`jq '.pole'`) po złożone potoki filtrowania, mapowania i agregacji. Działa jak `sed`/`awk`, ale
rozumie strukturę JSON zamiast operować na liniach tekstu, więc nie rozjedzie się na zagnieżdżonych
obiektach ani na wartościach zawierających przecinki, cudzysłowy czy znaki nowej linii.

**Mocne strony na tym serwerze:**
- Zwięzła składnia typowych operacji: `.pole`, `.tablica[]`, `select(warunek)`, `map(...)`, `group_by`.
- Bezpieczne budowanie nowego JSON ze zmiennych zewnętrznych (`--arg`, `--argjson`) — bez ręcznego
  sklejania stringów, które psuje się na znakach specjalnych i polskich literach.
- Eksport do CSV/TSV (`@csv`/`@tsv`) bez pośredniego kroku w innym języku.
- Kod wyjścia sterowany wynikiem (`-e`) — jq staje się bramką warunkową w skrypcie powłoki.
- Standardowy odbiorca wyjścia `--json` z prawie każdego narzędzia CLI serwera (`gh`, `exiftool -j`,
  `bramka --json`, `sd-cpp -M metadata --metadata-format json`).

**Kiedy NIE używać i czym zastąpić:**
- **YAML, XML, TOML** → `yq` (ta sama filozofia składni, inne formaty). jq czyta wyłącznie JSON.
- **Złożona logika biznesowa** (wiele warunków, stan między rekordami, wywołania zewnętrzne) → prościej
  i czytelniej w Pythonie z modułem `json` (`python-narzedzia`) niż wyginać język jq.
- **Naprawdę wielkie pliki** (setki MB–GB), gdzie wczytanie całości do pamięci jest problemem → tryb
  `--stream` (przepis 12) albo przycięcie danych bliżej źródła (paginacja API), zamiast ładować wszystko.
- **Edycja pliku w miejscu** — jq jest filtrem, nie ma `-i` jak `sed`; zapis idzie przez przekierowanie
  do nowego pliku (przepis 11, pułapka nadpisania).

## 2. Ścieżki na serwerze

```
jq --version        # jq-1.8.1
command -v jq        # /usr/bin/jq
```

`jq` to **pakiet systemowy** `/usr/bin/jq`, poza drzewem `/danaco-nexus/danaco-programs`. Nie ma nakładki w
`/danaco-nexus/danaco-programs/bin` i migracja układu katalogów serwera go nie dotyczy. Wersja **1.8.1** to aktualna
gałąź — pełne wsparcie dla `--argjson`, `try/catch`, `@csv`/`@tsv`, `--slurpfile`, `$ENV`, `getpath`,
`walk` i operatora alternatywy `//`, których starsze dystrybucyjne paczki jq 1.6 nie miały lub miały inne.

Rejestr: `/danaco-nexus/danaco-programs/katalog/rejestr/dane.json`, wpis `jq`, status „dziala". Próba zdrowia:
`echo '{"a":{"b":1}}' | jq -e '.a.b == 1'`.

## 3. Pliki tymczasowe i cache

- jq **nie ma pamięci podręcznej ani plików tymczasowych** — czyta ze standardowego wejścia albo z
  podanych plików, a wynik wypisuje na standardowe wyjście. Nic nie zapisuje samo z siebie.
- Zapis wyniku to zwykłe przekierowanie powłoki (`jq '…' in.json > out.json`). **Nigdy nie przekierowuj
  do tego samego pliku, który czytasz** — powłoka obcina plik do zera, zanim jq go przeczyta (przepis 11).
- Dane testowe i pliki pośrednie trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nie w projekcie
  ani `~`. jq jako filtr w potoku nie zostawia śladu na dysku, więc do prób wystarczy `echo '…' | jq`.

## 4. Przegląd opcji i składni

| Opcja | Działanie |
|---|---|
| `-r, --raw-output` | wyjście stringów bez cudzysłowów (do zmiennych powłoki, `@csv`) |
| `-c, --compact-output` | jedna linia zamiast formatowania z wcięciami (logi, potoki) |
| `-n, --null-input` | nie czytaj wejścia — buduj JSON „od zera" z `--arg`/`--argjson`/`range` |
| `-e, --exit-status` | kod wyjścia z wartości: `0` prawda, `1` `false`/`null`, `4` brak wyjścia |
| `-s, --slurp` | wczytaj **wszystkie** wejścia jako jedną tablicę |
| `-R, --raw-input` | traktuj wejście jako surowy tekst (linie), nie JSON |
| `-S, --sort-keys` | posortuj klucze obiektów w wyjściu (stabilne diffy) |
| `--arg N W` | wstrzyknij zmienną tekstową `$N` (bezpiecznie, bez interpolacji) |
| `--argjson N J` | jak wyżej, ale wartość interpretowana jako JSON (liczba/bool/obiekt) |
| `--slurpfile N PLIK` | wczytaj plik(i) JSON do zmiennej `$N` jako tablicę wartości |
| `--rawfile N PLIK` | wczytaj plik jako jeden string do `$N` |
| `--stream` | strumieniowo: pary `[ścieżka, wartość]` bez wczytania całości do pamięci |
| `--tab` | wcięcia tabulatorem zamiast spacjami |

Elementy języka filtra:

| Zapis | Znaczenie |
|---|---|
| `.pole`, `.a.b.c`, `.pole?` | dostęp; `?` nie rzuca błędu, gdy pola brak |
| `.tablica[]`, `.[0]`, `.[-1]`, `.[2:5]` | rozwinięcie / indeks / od końca / wycinek |
| `select(W)` / `map(W)` / `map_values(W)` | filtr / przekształcenie elementów / wartości obiektu |
| `{k: .v}`, `{k}` | budowa obiektu; `{k}` = `{k: .k}` |
| `add`, `length`, `keys`, `has("k")`, `in(obj)` | agregacja i introspekcja |
| `group_by(W)`, `sort_by(W)`, `unique_by(W)`, `min_by`/`max_by` | grupowanie i sortowanie |
| `to_entries` / `from_entries` / `with_entries` | obiekt ↔ tablica par `{key,value}` |
| `del(.p)`, `.p // domyslna`, `reduce .[] as $x (0; .+$x)` | usunięcie / alternatywa / redukcja |
| `..`, `paths`, `getpath/setpath`, `walk(f)` | rekurencja i praca po ścieżkach |
| `@csv`, `@tsv`, `@base64`, `@base64d`, `@json`, `@sh` | formatery wyjścia |
| `env`, `$ENV.NAZWA`, `input`, `inputs`, `$__loc__` | środowisko i strumień wejścia |

**Kody wyjścia (sprawdzone):** `0` sukces; z `-e` `1` gdy ostatni wynik to `false`/`null`, `4` gdy brak
wyjścia; `2` błąd użycia; `3` błąd kompilacji filtra; `5` błąd parsowania wejścia JSON.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Plik testowy `dane.json`: `{"projekt":"Danaco","moduly":[{"nazwa":"portal","status":"ok","usterki":0,
"tagi":["web","pilne"]},{"nazwa":"api","status":"blad","usterki":5,"tagi":["backend"]},{"nazwa":
"raporty","status":"ostrzezenie","usterki":2,"tagi":["backend","web"]}]}`.

### Przepis 1. Formatowanie i walidacja
```bash
jq . dane.json          # czytelny pretty-print (najszybsze sprawdzenie, czy to poprawny JSON)
jq empty dane.json      # sama walidacja: nic nie wypisuje, exit 0 gdy OK, 5 gdy błąd
```
`jq empty` to najtańsza bramka poprawności przed dalszym przetwarzaniem pliku z innego kroku potoku.

### Przepis 2. Pole z cudzysłowami i bez
```bash
jq '.projekt' dane.json      # "Danaco" (wciąż JSON)
jq -r '.projekt' dane.json   # Danaco (surowy tekst do zmiennej powłoki)
```
`-r` jest kluczowe przy `NAZWA=$(jq -r '.projekt' dane.json)` — bez niego zmienna miałaby dosłowne cudzysłowy.

### Przepis 3. Filtrowanie tablicy po warunku
```bash
jq -c '.moduly[] | select(.usterki > 0) | .nazwa' dane.json
```
Wynik: `"api"` i `"raporty"`. Wzorzec `.tablica[] | select(...)` to najczęstsza kombinacja: rozwiń
tablicę, przepuść przez filtr.

### Przepis 4. Eksport do CSV/TSV
```bash
jq -r '.moduly[] | [.nazwa, .status, .usterki] | @csv' dane.json
```
Wynik: `"portal","ok",0` / `"api","blad",5` / `"raporty","ostrzezenie",2`. `@csv` bezpiecznie ujmuje
stringi w cudzysłowy i escapuje przecinki; `-r` usuwa zewnętrzny cudzysłów JSON. `@tsv` analogicznie z tabulatorami.

### Przepis 5. Agregacja i grupowanie
```bash
jq '[.moduly[].usterki] | add' dane.json                                   # 7
jq -c '.moduly | group_by(.status) | map({status:.[0].status, ile:length})' dane.json
```
`add` sumuje pole liczbowe (wynik `7` = 0+5+2). `group_by` + `map` liczy wystąpienia po kategorii bez
ręcznej pętli. **Uwaga:** `add` na pustej tablicy zwraca `null`, nie `0` — dopisz `// 0` (sekcja 8).

### Przepis 6. Budowa nowego JSON z argumentów zewnętrznych
```bash
jq -nc --arg nazwa "Nowy moduł" --argjson usterki 0 '{nazwa:$nazwa, usterki:$usterki}'
```
Wynik: `{"nazwa":"Nowy moduł","usterki":0}`. `--arg` wstrzykuje string (bezpiecznie escapowany, w tym
polskie znaki), `--argjson` wartość natywną (liczbę, bool, obiekt). Bezpieczniejsze niż `echo "{\"n\":\"$x\"}"`.

### Przepis 7. Kod wyjścia jako bramka w skrypcie (`-e`)
```bash
if jq -e '.moduly | all(.usterki == 0)' dane.json >/dev/null; then echo "czysto"; else echo "są usterki"; fi
```
Sprawdzono: `-e` daje `0` gdy ostatni wynik prawdziwy, `1` gdy `false`/`null`, `4` gdy filtr nic nie
wypisał. To zamienia jq w warunek powłoki — np. „przerwij wdrożenie, jeśli w raporcie JSON są błędy".

### Przepis 8. Przekształcenie obiektu przez `to_entries`
```bash
echo '{"a":1,"b":2}' | jq -c 'to_entries | map({(.key):(.value*10)}) | add'   # {"a":10,"b":20}
```
`to_entries` zamienia obiekt na tablicę par `{key,value}`, którą da się mapować i filtrować po kluczach;
`from_entries`/`with_entries` wraca do obiektu. Wzorzec do masowego przemianowania lub przeliczenia pól.

### Przepis 9. Usuwanie pól i wartości domyślne
```bash
jq -c '.moduly[0] | del(.tagi)' dane.json                       # bez pola tagi
jq -c '.moduly[] | {nazwa, opis: (.opis // "brak")}' dane.json  # // podstawia domyślną
```
`del(.pole)` usuwa klucz; operator alternatywy `//` podstawia wartość, gdy pole jest `null`/`false`/nieobecne
— bezpieczne przy danych o niepewnej strukturze (odpowiedzi API, pliki od klienta).

### Przepis 10. Łączenie wielu plików i wczytanie konfiguracji z pliku
```bash
jq -s 'add' a.json b.json                                       # scalenie obiektów (ostatni wygrywa)
jq --slurpfile c cfg.json '[.moduly[] | select(.usterki < $c[0].limit)] | length' dane.json
```
`-s`/`--slurp` wczytuje wszystkie wejścia jako tablicę; `add` scala obiekty. `--slurpfile c cfg.json`
wczytuje `cfg.json` do `$c` (tablica) — tu przy `{"limit":3}` wynik `2` (moduły z usterkami < 3).

### Przepis 11. Zapis wyniku bez zniszczenia wejścia
```bash
jq 'del(.moduly[0])' dane.json > dane.nowe.json && mv dane.nowe.json dane.json
```
jq nie ma `-i` (edycji w miejscu). `jq '…' plik > plik` **wyzeruje plik**, bo powłoka obcina go przed
uruchomieniem jq. Zawsze pisz do nowego pliku i dopiero potem `mv`.

### Przepis 12. Bardzo duży plik strumieniowo (`--stream`)
```bash
jq -c '.moduly' dane.json > lista.json    # plik = tablica rekordów na najwyższym poziomie
jq -cn --stream 'fromstream(1 | truncate_stream(inputs)) | select(.usterki > 0) | .nazwa' lista.json
```
Wynik: `"api"`, `"raporty"`. `--stream` zwraca pary `[ścieżka, wartość]` i przetwarza tablicę rekord po
rekordzie bez wczytania całości do pamięci; `truncate_stream(1)` + `fromstream` odtwarza kolejne elementy
najwyższego poziomu. Dla plików liczonych w setkach MB, gdy zwykły tryb załadowałby całość. Dla typowych
rozmiarów danych serwera niepotrzebne. **Uwaga:** głębokość w `truncate_stream` zależy od kształtu — dla
tablicy na najwyższym poziomie to `1`, dla `{"klucz":[...]}` odpowiednio głębiej.

### Przepis 13. Kodowanie base64 i praca na tekście
```bash
echo '{"s":"Danaco"}' | jq -r '.s | @base64'          # RGFuYWNv
echo "RGFuYWNv" | jq -Rr '@base64d'                    # Danaco
echo '{"t":"BLAD Krytyczny"}' | jq -r '.t | ascii_downcase | gsub(" ";"_")'   # blad_krytyczny
```
`@base64`/`@base64d`, `ascii_downcase`, `gsub(re; str)` — przetwarzanie tekstu wewnątrz JSON bez
wychodzenia do `sed`/`base64`. `-R` czyta surowy tekst wejścia zamiast JSON.

### Przepis 14. Sklejenie strumienia rekordów (`inputs`)
```bash
printf '1\n2\n3\n' | jq -n '[inputs] | add'            # 6
```
`-n` + `inputs` czyta cały strumień wielu wartości JSON (typowe wyjście API „JSON Lines") i zbiera go w
tablicę do agregacji — alternatywa dla `-s`, gdy chcesz kontrolować moment wczytania.

### Przepis 15. Eksploracja nieznanego JSON (co w ogóle jest w środku)
```bash
jq -c 'keys' dane.json                              # ["moduly","projekt"] — klucze najwyższego poziomu
jq -rc 'paths(scalars) | join(".")' dane.json | head    # projekt / moduly.0.nazwa / moduly.0.status …
```
`keys` pokazuje pola obiektu, `paths(scalars)` wypisuje **każdą ścieżkę do wartości prostej** w całej
strukturze — najszybszy sposób rozpoznania kształtu odpowiedzi API, zanim napiszesz właściwy filtr.
**Uwaga wersji:** `leaf_paths` z jq 1.6 w wersji 1.8.1 **nie istnieje** (błąd kompilacji) — używaj
`paths(scalars)`.

### Przepis 16. Ranking i interpolacja tekstu
```bash
jq -c '.moduly | sort_by(-.usterki) | map({(.nazwa):.usterki}) | add' dane.json
jq -r '.moduly[] | "\(.nazwa): \(.usterki) usterek"' dane.json
```
Wynik: `{"api":5,"raporty":2,"portal":0}` oraz linie `portal: 0 usterek` itd. `sort_by(-.pole)` sortuje
malejąco (priorytet naprawy), a interpolacja `"\(.wyrażenie)"` buduje czytelny raport tekstowy z pól JSON.

### Przepis 17. Zbiór unikalnych wartości z zagnieżdżonych tablic
```bash
jq -c '[.moduly[].tagi[]] | unique' dane.json         # ["backend","pilne","web"]
```
`[.tablica[].podtablica[]]` spłaszcza wszystkie tagi wszystkich modułów w jedną listę, a `unique`
zwraca posortowany zbiór bez powtórzeń. `unique_by(.pole)` robi to samo po wybranym kluczu obiektów.

### Przepis 18. Odporny potok na danych o zmiennej strukturze (`try`/`?`)
```bash
echo '[{"n":1},{"n":"x"},{"n":3}]' | jq -c '[.[] | .n | (tonumber? // null)]'   # [1,null,3]
```
Postfiks `?` (i `try WYRAŻENIE catch ...`) połyka błąd pojedynczego elementu, zamiast przerywać cały
potok — kluczowe przy danych z zewnątrz, gdzie jeden rekord bywa innego typu. Tu `tonumber?` zwraca
`null` dla `"x"` zamiast wywrócić całe zapytanie.

### Przepis 19. Własna funkcja i logika warunkowa (`def`, `if/elif/else`)
```bash
jq -c 'def priorytet: if .usterki>3 then "wysoki" elif .usterki>0 then "sredni" else "niski" end;
       .moduly[] | {nazwa, p: priorytet}' dane.json
```
Wynik: `portal→niski`, `api→wysoki`, `raporty→sredni`. `def nazwa: CIAŁO;` definiuje wielokrotnie
używany filtr, a `if/elif/else/end` daje klasyfikację bez wyjścia do zewnętrznego języka. Długi program
jq trzymaj w pliku i uruchamiaj `jq -f program.jq dane.json` (czytelniej niż jednolinijkowiec w cudzysłowach).

### Przepis 20. Bezpieczne przekazanie do powłoki (`@sh`) i chirurgiczna zmiana (`setpath`)
```bash
jq -r '.moduly[] | @sh "echo \(.nazwa) ma \(.usterki)"' dane.json    # echo 'portal' ma 0 …
jq -c 'setpath(["moduly",0,"usterki"]; 9) | .moduly[0].usterki' dane.json   # 9
```
`@sh` cytuje wartości bezpiecznie do wklejenia w polecenie powłoki (chroni przed wstrzyknięciem ze
złośliwych danych). `setpath(ŚCIEŻKA; WARTOŚĆ)` (i `getpath`) modyfikuje jedno miejsce po ścieżce
wyliczonej dynamicznie — wygodne, gdy ścieżka jest zmienną, a nie stałym `.a.b`.

### Przepis 21. Stabilny diff dwóch plików JSON (`-S`)
```bash
diff <(jq -S . k1.json) <(jq -S . k2.json)
```
`-S`/`--sort-keys` normalizuje kolejność kluczy, więc `diff` pokazuje wyłącznie **realne różnice
wartości**, a nie przetasowanie pól (dwa równoważne obiekty `{"b":2,"a":1}` i `{"a":1,"b":2}` dają
pusty diff). Podstawowe narzędzie do porównywania konfiguracji, odpowiedzi API przed/po zmianie i
zrzutów stanu. Do samego debugowania strumienia wielu wartości przydaje się `input_line_number`
(numer linii wejścia przy każdym rekordzie).

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `gh` | `gh pr list --json number,title | jq -r '.[] | "\(.number): \(.title)"'` — formatowanie wyjścia GitHuba |
| `bramka` | `bramka --json | jq '.'` — bramka jakości drukuje JSON „dla agentów" na stdout; jq wyciąga np. `.pokrycie`, listę przeżyłych mutantów, kod wyniku, zanim skrypt zdecyduje o scaleniu |
| `exiftool` | `exiftool -j *.jpg | jq -r '.[] | select(.GPSLatitude) | .SourceFile'` — pliki z danymi GPS |
| `sd-cpp` | `sd-cpp -M metadata --image x.png --metadata-format json | jq '.entries[]...'` — audyt parametrów generowania (skill `sd-cpp`, przepis 5) |
| `curl` / API | `curl -s URL | jq '.pole'` — zawsze `-s`, żeby pasek postępu nie zanieczyścił wejścia |
| `yq` | dla YAML/XML/TOML; `yq -o=json plik.yaml | jq '…'` przepuszcza YAML przez jq |
| weryfikacja | `jq empty plik.json` jako bramka poprawności pliku z poprzedniego kroku potoku |

`bramka` to jedyny „kodowy" partner jq tutaj: sama jq nie jest testowana przez bramkę (to narzędzie
danych, nie projekt kodu), ale jest standardowym parserem jej maszynowego wyjścia `--json`.

## 7. Wydajność

- jq jest napisane w C i działa w pamięci. Pomiar: plik **2,0 MB** (50 000 obiektów), filtr
  `[.[]|select(.v%3==0)]|length` — **0,06 s**, szczyt **33 MB RAM**. Dla konfiguracji, wyników
  `gh --json` i list plików czas jest pomijalny.
- Tryb domyślny wczytuje całe wejście do pamięci. Przy plikach liczonych w setkach MB rośnie zużycie
  RAM — wtedy `--stream` (przepis 12) albo przycięcie danych u źródła (paginacja zamiast pełnego zrzutu).
- W długim potoku dawaj jq blisko źródła, żeby wcześnie odfiltrować niepotrzebne dane i nie przepychać
  ich przez kolejne narzędzia.
- `-c` (kompakt) przyspiesza dalsze przetwarzanie i zmniejsza rozmiar plików pośrednich w potoku.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zmienna powłoki zawiera dosłowne `"..."` | brak `-r` | `jq -r` przy wyciąganiu stringów |
| `Cannot index null with "podpole"` | `.a.b` gdy `.a` jest `null` | `.a?.b`, `.a.b?` albo `.a // {} | .b` |
| `add` zwraca `null` zamiast `0` | pusta tablica po `select` | `[…] | add // 0` |
| `jq: error … Cannot iterate over ... (null)` | `.[]` na `null`/nie-tablicy | `.pole? // [] | .[]` albo `(.pole // []) []` |
| plik wejściowy się wyzerował | `jq '…' plik > plik` | pisz do nowego pliku + `mv` (przepis 11) |
| `parse error: Invalid numeric literal` (exit 5) | uszkodzony JSON wejściowy | `jq empty plik.json` wskaże linię/kolumnę |
| `jq: error: syntax error` (exit 3) | błąd w treści filtra, nie w danych | czytaj komunikat — dotyczy filtra, nie wejścia |
| `-e` daje 1, choć „nic złego" | ostatni wynik to `false`/`null` | to zamierzone; do samego istnienia użyj `4` = brak wyjścia |
| pasek postępu `curl` w danych | brak `-s` w `curl` | `curl -s URL | jq …` |

## 9. Checklista

- [ ] `-r` przy wyciąganiu stringów do zmiennych powłoki i przed `@csv`.
- [ ] Pola o niepewnej strukturze: `?`, `// domyślna`, `// []` przed iteracją.
- [ ] `add` na potencjalnie pustej liście → `// 0`.
- [ ] Zapis wyniku do NOWEGO pliku, nigdy `plik > plik`.
- [ ] Walidacja obcego JSON przez `jq empty` przed dalszym przetwarzaniem.
- [ ] `--arg`/`--argjson` zamiast sklejania stringów z danymi.
- [ ] `-e` jako bramka warunkowa w skryptach (0/1/4).
- [ ] Bardzo duże pliki → `--stream` albo przycięcie u źródła.
- [ ] Próby przez `echo '…' | jq`; dane testowe w `$TMPDIR`.

## 10. Ścieżka nauki

1. **Podstawa (10 min).** Przepisy 1–3: `.pole`, `-r`, `.tablica[] | select`, walidacja `empty`.
2. **Kształtowanie wyniku.** Przepisy 4–5: `@csv`/`@tsv`, `map`, `add`, `group_by`, pułapka `add`/pustej tablicy.
3. **Budowa i bezpieczeństwo.** Przepisy 6, 9: `--arg`/`--argjson`, `del`, operator `//`.
4. **Skrypty i bramki.** Przepis 7: `-e` i kody wyjścia; wpięcie jq w warunki powłoki.
5. **Wiele źródeł.** Przepisy 10, 14: `-s`, `--slurpfile`, `inputs`; łączenie plików i strumieni.
6. **Eksploracja i odporność.** Przepisy 15, 18: `keys`, `paths(scalars)` (nie `leaf_paths`) do
   rozpoznania nieznanego JSON; `?`/`try` do potoków na danych o zmiennej strukturze.
7. **Zaawansowane.** Przepisy 8, 12–13, 16–17, 19–20: `to_entries`/`with_entries`, `--stream`,
   `@base64`, `unique`, `sort_by`, interpolacja `"\(...)"`, `def`, `if/elif/else`, `@sh`,
   `getpath`/`setpath`; program w pliku `jq -f`; integracja z `gh`, `bramka --json`, `exiftool`,
   `sd-cpp -M metadata`.

## 11. Licencja

jq — **MIT**: bez ograniczeń użycia komercyjnego, dowolna modyfikacja i redystrybucja pod warunkiem
zachowania noty licencyjnej. Wersja 1.8.1 na tym serwerze to aktualna gałąź rozwojowa z pełnym wsparciem
składni używanej w przepisach powyżej (`--argjson`, `--slurpfile`, `$ENV`, `try/catch`, `@base64d`),
w odróżnieniu od starszych paczek jq 1.6.
