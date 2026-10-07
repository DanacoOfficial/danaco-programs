# Wektoryzacja, agregacja, format RDS i dodatkowe wykresy

Uzupełnienie SKILL.md — cztery dodatkowe, przetestowane techniki: operacje wektoryzowane zamiast
pętli, agregacja przez notację formuły, natywny format zapisu obiektów R (RDS) i wykres pudełkowy.

## Wektoryzacja zamiast pętli — `sapply`/`apply`/`lapply` (przetestowane)

```
Rscript -e 'wyniki <- sapply(1:5, function(x) x^2); print(wyniki); cat("Suma kwadratow:", sum(wyniki), "\n")'
```
Wynik: `[1]  1  4  9 16 25` / `Suma kwadratow: 55` — `sapply` stosuje funkcję do KAŻDEGO elementu
wektora i zwraca wynik jako wektor/macierz (upraszcza wynik do najprostszej możliwej struktury),
`lapply` zwraca zawsze listę, `apply` działa wierszami/kolumnami macierzy/ramki danych
(`apply(macierz, 1, sum)` = suma każdego WIERSZA, `2` = suma każdej KOLUMNY). To idiomatyczny
odpowiednik pętli `for` w R — działa szybciej i czytelniej dla operacji element-po-elemencie na
całych strukturach danych, zamiast ręcznego iterowania i budowania wyniku krok po kroku.

## Agregacja grupowana przez notację formuły — `aggregate`

```
Rscript -e 'data(mtcars); wynik <- aggregate(mpg ~ cyl, data=mtcars, FUN=mean); print(wynik)'
```
Wynik:
```
  cyl      mpg
1   4 26.66364
2   6 19.74286
3   8 15.10000
```
`aggregate(wartość ~ grupa, dane, FUN=funkcja)` — odpowiednik `stats1 -a mean -f wartość -g grupa` z
Millera (skill `mlr`), wyrażony notacją formuły charakterystyczną dla R. Dla wielu funkcji agregujących
naraz wygodniejsze bywa `dplyr::summarise` — ALE `dplyr` NIE jest zainstalowany w tej bazowej
instalacji (patrz SKILL.md sekcja 2), więc `aggregate` z pakietu bazowego `stats` jest domyślnym,
zawsze dostępnym narzędziem do tego zadania bez potrzeby instalacji czegokolwiek.

## Format RDS — natywny zapis obiektów R z zachowaniem PEŁNEJ struktury/typów

```
Rscript -e 'model <- lm(mpg~wt, data=mtcars); saveRDS(model, "model.rds");
  model2 <- readRDS("model.rds"); cat("Wspolczynnik wt:", coef(model2)[["wt"]], "\n")'
```
Wynik: `Wspolczynnik wt: -5.344472` — model regresji (obiekt złożony R, nie tylko liczby) zapisany do
pliku `model.rds` (2390 B) i odczytany W CAŁOŚCI z zachowaniem wszystkich metadanych (współczynniki,
reszty, wywołanie funkcji, formuła) — w przeciwieństwie do CSV (który zachowuje TYLKO dane
tabelaryczne, nie obiekty złożone jak dopasowany model), RDS jest właściwym formatem, gdy zadanie
wymaga zapisania WYNIKU ANALIZY (nie tylko surowych danych) do ponownego użycia w kolejnym uruchomieniu
skryptu — np. wytrenowany model, żeby nie liczyć go od nowa przy każdym wywołaniu.

## Wykres pudełkowy (boxplot) — kolejny typ wykresu bazowego, ten sam wzorzec `png()`/`dev.off()`

```
Rscript -e 'png("boxplot.png", width=500, height=400);
  boxplot(mpg ~ cyl, data=mtcars, main="Spalanie wg liczby cylindrow",
          xlab="Cylindry", ylab="Mile/galon"); dev.off()'
```
Wynik: `boxplot.png` (12 012 B) — `boxplot(wartość ~ grupa, ...)` przyjmuje TĘ SAMĄ notację formuły co
`aggregate`/`lm`, dając rozkład wartości (mediana, kwartyle, wartości odstające) per grupa jednym
poleceniem — dobre uzupełnienie zwykłego `plot()` (SKILL.md przepis 6) przy pytaniu klienta o
ROZKŁAD wartości w kategoriach, nie tylko zależność dwóch zmiennych ciągłych.

## Podsumowanie — notacja formuły `~` jako wspólny wątek R

Cztery różne funkcje bazowego R przyjmują TĘ SAMĄ notację formuły `wynik ~ predyktory`: `lm()` (model
regresji, SKILL.md przepis 4), `t.test()` częściowo (grupowanie przez indeksowanie, nie formułę wprost
w tym przykładzie), `aggregate()` (ta strona), `boxplot()` (ta strona). Opanowanie tej jednej notacji
odblokowuje większość typowych zadań statystycznych zgłaszanych przez klienta bez potrzeby uczenia się
osobnej składni dla każdej funkcji.

## Szybka ściągawka typów danych R

`numeric` (liczby zmiennoprzecinkowe), `integer` (całkowite, sufiks `L`: `5L`), `character` (tekst),
`logical` (`TRUE`/`FALSE`), `factor` (kategoria z ustalonym zbiorem poziomów — ważne przy modelach:
`lm`/`aggregate` traktują `factor` inaczej niż zwykły tekst, automatycznie tworząc zmienne wskaźnikowe
dla każdego poziomu). Sprawdzenie typu: `class(x)`/`str(x)` (ta druga pokazuje strukturę całego obiektu,
bardzo przydatna przy diagnozowaniu ramki danych klienta o nieznanej wcześniej strukturze).
