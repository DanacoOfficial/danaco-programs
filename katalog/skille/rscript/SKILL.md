---
name: rscript
description: "Analiza statystyczna w R bez okna poleceniem Rscript (R 4.5.2, sama instalacja bazowa: 14 pakietów, biblioteka konta na pakiety CRAN): testy istotności z doborem do pytania i danych, wielkość efektu i przedziały ufności, moc testu i liczebność próby, korekta wielokrotnych porównań, regresja liniowa i logistyczna z diagnostyką, polskie CSV (read.csv2), wykresy PNG i PDF, skrypty R od klienta. Używaj zawsze, gdy pada test istotności, czy różnica jest istotna, regresja, korelacja, ANOVA, chi-kwadrat, analiza statystyczna albo skrypt R. Czyszczenie i złączenia dużych danych szybciej zrobi duckdb lub python-dane, profil zbioru python-analiza."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0106
  program: Rscript
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "4.5.2"
---

# Rscript

`Rscript plik.R arg…` albo `Rscript -e 'kod'` wykonuje kod R bez konsoli. R wybieraj, gdy zadanie jest
statystyczne: testy, modele z formułą `y ~ x1 + x2`, przedziały ufności, moc — wszystko w pakiecie `stats`
bez instalacji.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `Rscript` → nakładka → `/usr/bin/Rscript`; małe `rscript` nie istnieje; alias `R` |
| wersja | `Rscript --version` → `Rscript (R) version 4.5.2 (2025-10-31)` |
| pakiety | 14 bazowych (base, stats, graphics, grDevices, utils, methods, parallel, splines, stats4, grid, tools, tcltk, compiler, datasets); brak ggplot2, tidyverse, data.table, rmarkdown, jsonlite |
| biblioteka konta | nakładka ustawia `R_LIBS_USER=/danaco-nexus/danaco-cache/konta/<konto>/R/library` (pierwsza w `.libPaths()`), więc `install.packages("x")` instaluje tam bez `lib=` |
| grafika | `png(type = "cairo")` i `pdf()` działają bez X11 |
| kody wyjścia | `stop()` → 1; `quit(status = N)` → N; `warning()` → 0 (skrypt idzie dalej); `options(warn = 2)` zamienia ostrzeżenia w błędy |

Komunikaty R są po polsku (`Błąd w poleceniu`, `Komunikat ostrzegawczy`); do parsowania logów
`LANGUAGE=en Rscript …`.

| Zadanie | Wybór |
|---|---|
| test, ANOVA, regresja z interpretacją, moc | `Rscript` |
| czyszczenie i złączenia dużych CSV, Parquet | `duckdb`, `mlr`, `qsv`, `python-dane` |
| uczenie maszynowe | `python-dane` (scikit-learn) |
| profil eksploracyjny zbioru | `python-analiza` |
| raport z kodem i tekstem | `quarto` albo Markdown z R i `pandoc` |

## Zasady dobrej analizy

1. Test dobrany do pytania i typu danych **przed** obejrzeniem wyniku (tabela w `references/testy-i-modele.md`).
2. Wielkość efektu z 95% przedziałem ufności, nie samo p.
3. Założenia sprawdzone i opisane; niezależność obserwacji wynika z planu badania, test jej nie wykryje.
4. Wynik nieistotny przy małej próbie to brak dowodu — podaj moc albo potrzebną liczebność.
5. Wiele porównań — korekta Holma (BH przy dziesiątkach testów eksploracyjnych).
6. Odtwarzalność: `set.seed()`, `sessionInfo()` do pliku, skrypt i dane wejściowe zachowane.

## Przepisy

### Polskie CSV z Excela

```bash przepis
printf 'grupa;wynik\nA;63,71\nB;70,5\n' > pl.csv
Rscript -e 'print(names(read.csv("pl.csv")))'
Rscript -e 'd <- read.csv2("pl.csv"); str(d)'
# oczekiwane: "grupa.wynik"
# oczekiwane: $ wynik: num  63.7 70.5
```

`read.csv` na pliku ze średnikiem daje jedną kolumnę bez błędu; `read.csv2` (separator `;`, przecinek
dziesiętny) — poprawne typy. Po wczytaniu zawsze `str(d)` i `colSums(is.na(d))`; plik z Excela bywa
w CP1250: `fileEncoding = "CP1250"`. Zapis dla polskiego Excela: `write.csv2`.

### Kody wyjścia i ostrzeżenia

```bash przepis
Rscript -e 'warning("uwaga")' 2>/dev/null && echo "ostrzezenie kod=0"
Rscript -e 'stop("blad")' 2>/dev/null || echo "stop kod=$?"
Rscript -e 'options(warn = 2); as.numeric("1,5")' 2>/dev/null || echo "warn2 kod=$?"
# oczekiwane: ostrzezenie kod=0
# oczekiwane: stop kod=1
# oczekiwane: warn2 kod=1
```

Gdy `NA` z konwersji ma zatrzymać potok, ustaw `options(warn = 2)` albo `stopifnot(is.finite(...))`.

### Regresja liniowa i logistyczna

```bash przepis
Rscript -e 'm <- lm(mpg ~ wt + hp, data = mtcars); cat("adjR2", round(summary(m)$adj.r.squared, 3), "\n"); print(round(confint(m)["wt", ], 3))'
Rscript -e 'g <- glm(am ~ mpg, data = mtcars, family = binomial); print(round(exp(cbind(OR = coef(g), confint.default(g)))[2, ], 3))'
# oczekiwane: adjR2 0.815
# oczekiwane: -5.172 -2.584
# oczekiwane: 1.359  1.085  1.703
```

Iloraz szans 1,36 znaczy, że każda mila/galon zwiększa szanse (nie prawdopodobieństwo) o około 36%.
Diagnostyka (reszty, VIF, odległość Cooka, przedział predykcji): `references/testy-i-modele.md`.

### Tabela liczebności, korekta, liczebność próby

```bash przepis
Rscript -e 'tab <- matrix(c(8, 2, 3, 7), 2); print(chisq.test(tab)$expected[1, ]); cat("fisher", round(fisher.test(tab)$p.value, 3), "\n")' 2>/dev/null
Rscript -e 'print(round(p.adjust(c(0.01, 0.02, 0.03, 0.04, 0.05), "holm"), 2)); cat("n na grupe", ceiling(power.t.test(delta = 0.5, sd = 1, power = 0.8)$n), "\n")'
# oczekiwane: 5.5 5.5
# oczekiwane: fisher 0.07
# oczekiwane: 0.05 0.08 0.09 0.09 0.09
# oczekiwane: n na grupe 64
```

Oczekiwana liczebność poniżej 5 w którejkolwiek komórce — raportuj `fisher.test`; ostrzeżenie
`Aproksymacja chi-kwadrat może być niepoprawna` jest sygnałem do zmiany testu.

### Wykres do pliku odporny na błąd

```bash przepis
cp "$SKILL_DIR/scripts/wykres.R" .
Rscript wykres.R wykres.png
file wykres.png
# oczekiwane: PNG image data, 1600 x 1000
```

`on.exit(dev.off())` zamyka urządzenie także przy błędzie; `res = 200` daje czytelne napisy, `type = "cairo"`
polskie znaki. Do druku `pdf("w.pdf", width = 8, height = 5)` (wektorowo).

## Pakiety spoza bazy

```bash
Rscript -e 'install.packages("R6", repos = "https://cloud.r-project.org", quiet = TRUE); library(R6)'
Rscript -e 'if (!requireNamespace("ggplot2", quietly = TRUE)) quit(status = 4)'
```

Pakiety trafiają do biblioteki konta — bez `lib=` i bez `sudo`. Pakiety z kodem C/C++ kompilują się minutami;
uruchamiaj z `nice`. Do jednorazowego zadania, gdy wystarczy baza, nie instaluj nic.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| jedna kolumna `grupa.wynik` | `read.csv` na pliku ze średnikiem | `read.csv2` |
| kolumna liczbowa `chr`, średnia `NA` | przecinek dziesiętny, spacja tysięcy, „b.d.” | `read.csv2`, `na.strings = c("", "b.d.")` |
| `nie ma pakietu o nazwie 'ggplot2'` | tylko 14 pakietów bazowych | `install.packages` albo grafika bazowa |
| pusty plik PNG | brak `dev.off()` po błędzie | `on.exit(dev.off())` |
| skrypt „przeszedł”, wynik z `NA` | ostrzeżenie daje kod 0 | `options(warn = 2)` |
| `lm` po cichu usunął wiersze | `NA` w predyktorach | porównaj `nobs(m)` z `nrow(d)` |
| różne wyniki przy każdym uruchomieniu | losowanie bez ziarna | `set.seed()` |
| powolna pętla | doklejanie `rbind` w pętli (koszt rośnie kwadratowo) | lista i jedno `do.call(rbind, lista)` |

## Pliki paczki

- `references/testy-i-modele.md` — czytaj przy doborze testu, sprawdzaniu założeń, diagnostyce regresji i pisaniu wniosków dla klienta.
- `scripts/wykres.R` — wzorcowy wykres PNG z zamknięciem urządzenia przy błędzie; kopiuj jako szablon.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rscript` · danaco-id-0106 · plik `SKILL.md`
