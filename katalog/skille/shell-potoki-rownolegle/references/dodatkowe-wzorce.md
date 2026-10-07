# Dodatkowe wzorce: parallel i pv w codziennej pracy agenta

## parallel kontra xargs -P — kiedy który

`xargs -P N` jest zawsze dostępny (część coreutils, zero zależności) i wystarcza do najprostszego
przypadku „uruchom to samo polecenie na liście argumentów równolegle”:

```
find katalog -name '*.png' -print0 | xargs -0 -P 4 -I{} cwebp -q 82 {} -o {}.webp
```

`parallel` wygrywa, gdy potrzeba więcej niż to: log zadań z czasami (`--joblog`), tryb próbny
(`--dry-run`), podstawienie w wielu miejscach polecenia naraz, grupowanie po N argumentów (`-N`),
kombinowanie kilku list argumentów (`:::`, `:::+`, `::::`), albo zbieranie wyników każdego zadania
osobno (`--results`). Dla jednorazowego, prostego poleceniowego potoku bez potrzeby diagnostyki
`xargs -P` jest szybszy do napisania i nie wymaga instalacji dodatkowego pakietu — na tym serwerze
oba są dostępne, więc wybór to kwestia tego, ile diagnostyki/kontroli potrzebuje dana partia.

## Plik konfiguracyjny `~/.parallel/config`

`parallel` czyta domyślne opcje z `~/.parallel/config` (jedna opcja na wiersz, bez `parallel` na
początku) — przydatne, by raz na koncie ustawić `--will-cite` (pomiń notkę cytowania) i domyślne
`-j 50%` (świadome ograniczenie na współdzielonym serwerze), zamiast dopisywać te flagi w każdym
wywołaniu:

```
mkdir -p ~/.parallel
cat > ~/.parallel/config <<'EOF'
--will-cite
-j50%
EOF
```

Po utworzeniu tego pliku każde kolejne wywołanie `parallel` w tej samej sesji/koncie dziedziczy te
ustawienia bez potrzeby ich powtarzania — dobra praktyka przy pracy agenta na jednym koncie usługowym
przez dłuższy czas.

## Kombinowanie dwóch list argumentów: iloczyn kartezjański kontra powiązanie pozycyjne

```
# iloczyn kartezjański — każda kombinacja z każdą (3x2 = 6 wywołań)
parallel echo {1} {2} ::: a b c ::: X Y

# powiązanie pozycyjne — element i-ty z pierwszej listy z elementem i-tym z drugiej (3 wywołania)
parallel echo {1} {2} ::: a b c :::+ X Y Z
```

Rozróżnienie `:::` (iloczyn) i `:::+` (powiązanie 1:1) jest źródłem częstych pomyłek — przy
łączeniu np. listy plików wejściowych z listą odpowiadających im nazw wyjściowych **zawsze**
używaj `:::+` dla drugiej listy, inaczej `parallel` wygeneruje każdą kombinację plik×nazwa zamiast
zamierzonych par.

## pv jako licznik linii/rekordów zamiast bajtów

```
generuj_dane | pv -l -s 10000 > wynik.csv
```

Flaga `-l` (line mode) liczy **linie**, nie bajty — przydatne przy przetwarzaniu strumieniowym
danych tekstowych/CSV, gdzie sensowniejszą miarą postępu jest liczba przetworzonych rekordów niż
surowy rozmiar w bajtach (który przy zmiennej długości wiersza słabo koreluje z „ile procent pracy
zostało”).

## pv do pomiaru rzeczywistej przepustowości dysku/sieci serwera

```
dd if=/dev/zero bs=1M count=200 2>/dev/null | pv > /dev/null
```

Szybki, przybliżony test przepustowości zapisu do `/dev/null` (czyli realnie: szybkości, z jaką
system dostarcza dane ze strumienia — użyteczne jako punkt odniesienia przed i po throttlingu innym
poleceniem, np. sprawdzenie, czy `-L 5m` faktycznie ogranicza do ok. 5 MB/s w praktyce, nie tylko
w teorii).

## Bezpieczne łączenie parallel z poleceniami modyfikującymi pliki w miejscu

Przy równoległym uruchamianiu poleceń, które **nadpisują** pliki wejściowe (np. `mogrify` bez
`-format`, patrz pułapka w skillu `magick`), zawsze najpierw `--dry-run`, potem rozważ pracę na
kopii katalogu — równoległość nie chroni przed błędem w samym poleceniu, tylko przyspiesza jego
(ewentualnie błędne) powtórzenie na wielu plikach naraz, co przy pomyłce **mnoży szkodę** zamiast
jej unikać.

## Ograniczenie pamięci/obciążenia przy bardzo dużej liczbie argumentów

```
parallel --memfree 500M -j50% polecenie ::: bardzo_duzo_argumentow...
```

`--memfree` wstrzymuje uruchamianie nowych zadań, gdy wolna pamięć spada poniżej progu — dodatkowe
zabezpieczenie na serwerze ze wspólną pamięcią (patrz warunki pracy agenta: „pamięć serwera jest
wspólna, więc duże dane dzielisz na części”), przydatne przy partiach operujących na dużych plikach
(obrazy, audio) gdzie samo `-j` liczone od rdzeni CPU nie uwzględnia zużycia RAM per zadanie.
