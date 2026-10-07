# scip-indeksowanie-kodu — schemat nazw symboli SCIP i wzorce integracji

## Anatomia nazwy symbolu SCIP (potwierdzone przykładami z `scip print`/`scip snapshot`)

Każdy symbol w indeksie SCIP ma unikalną, w pełni kwalifikowaną nazwę tekstową o ustalonej strukturze
— potwierdzone bezpośrednio z wyniku `scip snapshot` na testowym projekcie Go:

```
scip-go gomod nexusdemo . nexusdemo/Dodaj().
│       │     │         │ │
│       │     │         │ └─ deskryptor: nazwa symbolu + rodzaj (().= metoda/funkcja)
│       │     │         └─── ścieżka pakietu wewnątrz modułu
│       │     └───────────── wersja pakietu (. = brak/lokalny)
│       └─────────────────── nazwa menedżera pakietów/schematu (gomod, maven, pip, npm...)
└─────────────────────────── narzędzie, które wygenerowało symbol (scip-go, scip-java...)
```

Dla zależności zewnętrznej (przykład z tego samego testu):
```
scip-go gomod github.com/golang/go/src go1.22 fmt/
```
Ten sam schemat pozwala jednoznacznie odróżnić symbol WŁASNEGO kodu projektu od symbolu BIBLIOTEKI
zewnętrznej tej samej nazwy — kluczowe przy analizie programowej indeksu (np. "policz, ile razy kod
projektu odwołuje się do zależności zewnętrznych" jako metryka powiązania z bibliotekami trzecimi).

## Format wyjścia `scip stats --from` — pełny schemat pól

Potwierdzone bezpośrednio z testu (`projgo/index.scip`):

```json
{
  "documents": 1,
  "documentSizes": {"Percentiles": {...}, "mean": 802, "stddev": 0, "max": 802, "sum": 802},
  "linesOfCode": 0,
  "occurrences": 11,
  "occurrenceCounts": {"Percentiles": {...}, "mean": 11, ...},
  "definitions": 5,
  "definitionCounts": {"Percentiles": {...}, "mean": 5, ...}
}
```
`linesOfCode: 0` w tym teście wynika z ostrzeżenia `Couldn't count lines of code: stat : no such file
or directory` — `scip stats` próbuje dodatkowo zliczyć linie kodu **czytając oryginalne pliki
źródłowe ze ścieżki zapisanej w indeksie**, co zawodzi, gdy indeks jest przenoszony/czytany z innego
katalogu niż ten, w którym powstał (ścieżka względna traci sens). Dla poprawnego `linesOfCode`
uruchamiaj `scip stats` w TYM SAMYM katalogu (albo z `--project-root` wskazującym oryginalną
lokalizację), w którym indeks został zbudowany.

## Konwersja SCIP → LSIF (interoperacyjność z narzędziami starszymi)

SCIP jest następcą starszego formatu LSIF (Language Server Index Format, JSON-owy, używany m.in.
przez wcześniejsze wersje code intelligence GitHub/Sourcegraph). Migracja narzędzi w stronę SCIP
trwa, ale część starszej infrastruktury nadal oczekuje LSIF — sprawdź `scip --help` pod kątem
podkomendy konwersji (w wersji zainstalowanej na tym serwerze widoczna jest `expt-convert`, oznaczona
jako EXPERIMENTAL, do SQLite, nie do LSIF wprost — dla konwersji SCIP→LSIF sprawdź narzędzia
towarzyszące projektowi `scip` na GitHub, poza zakresem programów zainstalowanych na tym serwerze).

## Wzorzec: indeksowanie wielu modułów Go w monorepo

```bash
for modul in service-a service-b service-c; do
  (cd "$modul" && scip-go --output "../indeksy/${modul}.scip")
done
```
Każdy moduł Go (osobny `go.mod`) potrzebuje własnego przebiegu `scip-go` — narzędzie nie przechodzi
rekurencyjnie przez wiele niezależnych modułów w jednym wywołaniu. Dla monorepo z wieloma modułami
zbuduj indeksy osobno, potem analizuj zbiorczo przez `scip stats`/skrypt własny czytający wszystkie
pliki `.scip` na raz.

## Wzorzec: porównanie dwóch wersji indeksu (przed/po refaktoryzacji)

```bash
scip stats --from przed.scip > stats-przed.json
scip stats --from po.scip > stats-po.json
diff <(jq -S . stats-przed.json) <(jq -S . stats-po.json)
```
`jq -S` (sortowanie kluczy) przed `diff` daje stabilne, czytelne porównanie niezależnie od kolejności
pól w wyjściowym JSON — szybki sposób odpowiedzi na pytanie "czy ta refaktoryzacja zmieniła liczbę
publicznych definicji/odwołań w sposób, którego się nie spodziewaliśmy" bez ręcznego przeglądania
całego kodu.

## Ograniczenia praktyczne każdego indeksera (z testów tej sesji)

- **`scip-go`**: wymaga poprawnego `go.mod`; nie testowano na module z wieloma pakietami zagnieżdżonymi
  głębiej niż jeden poziom — na dużym, realnym module Go spodziewaj się dłuższego czasu
  `Loading Packages` proporcjonalnie do liczby zależności.
- **`scip-python`**: pod spodem używa silnika Pyright — te same ograniczenia dotyczące typowania
  dynamicznego Pythona (kod bez adnotacji typów da uboższy indeks niż w pełni otypowany).
- **`scip-typescript`**: najszybszy w testach; wymaga poprawnego `tsconfig.json` z sekcją `include`.
- **`scip-clang`**: wymaga DOKŁADNEGO `compile_commands.json` (ten sam wymóg co inne narzędzia
  analizy C/C++ na tym serwerze) — dla realnego projektu generuj go automatycznie przez CMake
  (`-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`) zamiast pisać ręcznie.
- **`scip-java`**: jedyny wymagający sieci i realnej kompilacji (przepis 4.6/4.10 głównego pliku) —
  planuj więcej czasu i zawsze `MAVEN_OPTS` z własnym repozytorium lokalnym; dla projektów Gradle
  (nie Maven) sprawdź, czy `scip-java` ma odpowiednik wsparcia Gradle w zainstalowanej wersji przed
  założeniem identycznego wzorca wywołania.

## Bezpieczeństwo i higiena: repozytorium lokalne Maven per zadanie

Skoro `scip-java` (i każde inne narzędzie Maven w piaskownicy) wymaga własnego
`-Dmaven.repo.local`, zawsze twórz je W KATALOGU ROBOCZYM ZADANIA (`$PWD/.m2repo`), nigdy w katalogu
domowym trwałym między zadaniami — piaskownica i tak zniknie po zadaniu, ale pobrane zależności
Mavena potrafią zająć setki MB; nie ma sensu ich przechowywać poza cyklem życia pojedynczego zadania,
a próba użycia jednego, stałego repozytorium między niezależnymi zadaniami różnych klientów byłaby
niepotrzebnym mieszaniem kontekstów.

## Dlaczego SCIP zamiast LSIF do nowych integracji

SCIP (Protocol Buffers, binarny) jest znacząco bardziej zwarty niż LSIF (JSON, jeden wpis na linię) —
dla porównywalnej zawartości plik `.scip` bywa rzędu kilkukrotnie mniejszy niż odpowiadający mu LSIF,
i szybszy do sparsowania programowo dzięki schematowi Protocol Buffers zamiast generycznego JSON.
Ekosystem narzędzi (Sourcegraph i pochodne) aktywnie migruje w stronę SCIP jako formatu docelowego —
dla nowych integracji budowanych przez agenta na tym serwerze, SCIP jest właściwym wyborem domyślnym,
LSIF traktuj jako format do zgodności wstecznej z istniejącą, starszą infrastrukturą klienta, jeśli
taka jest jedynym akceptowanym wejściem.

## Podsumowanie decyzji: który indekser na jaki projekt klienta

| Sytuacja | Polecenie |
|---|---|
| Repozytorium Go z `go.mod` | `scip-go` w katalogu modułu |
| Pakiet/aplikacja Python | `scip-python index KATALOG --output PLIK` |
| Projekt TypeScript/JavaScript z `tsconfig.json` | `scip-typescript index --output PLIK` |
| Projekt Maven (Java) | `scip-java index --output PLIK` z `MAVEN_OPTS` ustawionym |
| Kod C/C++ z systemem budowania CMake | `cmake -DCMAKE_EXPORT_COMPILE_COMMANDS=ON` → `scip-clang --compdb-path=compile_commands.json` |
| Gotowy plik `.scip` do przejrzenia/zweryfikowania | `scip stats`/`scip snapshot`/`scip print` |
| Wiele modułów/języków w jednym repozytorium | osobny przebieg odpowiedniego indeksera per moduł, zbiorcza analiza przez `scip stats` na każdym pliku wynikowym |
