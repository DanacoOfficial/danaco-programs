---
name: rscript
description: "Analiza statystyczna w R z wiersza poleceń (`Rscript`, R 4.5.2, sama instalacja bazowa: 14 pakietów): dobór testu do pytania i typu danych, sprawdzanie założeń, wielkość efektu i przedziały ufności zamiast samego p, moc testu i liczebność próby, korekta wielokrotnych porównań, regresja liniowa i logistyczna z diagnostyką (reszty, VIF, odległość Cooka), wykresy PNG/PDF bez okna, polskie CSV (`read.csv2`), pakiety CRAN do biblioteki konta. Sięgaj, gdy pada: test istotności, czy różnica jest istotna, regresja, korelacja, ANOVA, chi-kwadrat, analiza statystyczna, model ekonometryczny, wykres statystyczny, skrypt R, Rscript."
license: "R — GPL-2.0-or-later; skrypty .R użytkownika nie są dziełem pochodnym interpretera. Pakiety CRAN mają własne licencje (sprawdź packageDescription(\"pakiet\")$License)."
---

# Rscript — analiza statystyczna w R bez okna

## 1. Do czego służy i kiedy sięgać

`Rscript plik.R arg…` (albo `Rscript -e 'kod'`) wykonuje kod R bez konsoli interaktywnej. R jest
najwygodniejszy tam, gdzie zadanie jest **statystyczne**: testy, modele z formułą `y ~ x1 + x2`,
przedziały ufności, analiza mocy, diagnostyka modelu — wszystko w pakiecie `stats` bez instalacji.

**Kiedy R, a kiedy coś innego:**

| Zadanie | Wybór | Dlaczego |
|---|---|---|
| test istotności, ANOVA, regresja z interpretacją, moc testu | **R** | wszystko w `stats`, wynik od razu z p, CI, df |
| czyszczenie i złączenia dużych CSV/Parquet | `duckdb`, `mlr`, `qsv`, `python-dane` | szybciej i prościej niż bazowe R bez `data.table` |
| uczenie maszynowe, sieci, embeddingi | `python-dane`/`python-analiza` | scikit-learn i reszta są zainstalowane, w R nie |
| szybki profil nieznanego zbioru (EDA) | `python-analiza` (data_profiling) | gotowy raport HTML |
| wykres do materiału marketingowego | dane z R → narzędzie graficzne / `ggplot2` doinstalowany | bazowa grafika R jest poprawna, ale surowa |

## 2. Uruchamianie na serwerze

| Element | Stan (sprawdzone 01.10.2026) |
|---|---|
| Polecenie | `Rscript` → nakładka `/danaco-nexus/danaco-programs/bin/Rscript` → `/usr/bin/Rscript`; **małe `rscript` nie istnieje** |
| Wersja | `Rscript (R) version 4.5.2 (2025-10-31)` |
| Pakiety | 14 bazowych: base, compiler, datasets, graphics, grDevices, grid, methods, parallel, splines, stats, stats4, tcltk, tools, utils — **bez** ggplot2, tidyverse, data.table, rmarkdown, jsonlite |
| Biblioteka konta | nakładka ustawia `R_LIBS_USER=/danaco-nexus/danaco-cache/konta/<konto>/R/library` i tworzy katalog; jest pierwsza w `.libPaths()`, więc `install.packages("x")` instaluje tam bez `lib=` |
| CRAN | `https://cloud.r-project.org` (sieć bezpośrednia; `R6` 2.6.1 zainstalowany w 1,4 s) |
| Grafika | `capabilities()`: png, cairo, jpeg = TRUE — wykresy działają bez X11 |

Komunikaty R są po polsku (`Błąd w poleceniu…`, `Komunikat ostrzegawczy`) — przy parsowaniu logu
szukaj obu wersji albo uruchom z `LANGUAGE=en Rscript …`.

## 3. Co odróżnia dobrą analizę od przeciętnej

Przeciętna analiza: „p = 0,03, więc jest różnica”. Dobra analiza odpowiada na pytanie klienta
liczbą z niepewnością i mówi, na ile można jej ufać:

1. **Pytanie → hipoteza → test dobrany przed patrzeniem na wynik.** Nie przełączaj testów, aż
   któryś da p < 0,05 (to p-hacking).
2. **Wielkość efektu z przedziałem ufności** (różnica średnich z 95% CI, d Cohena, iloraz szans,
   współczynnik regresji z `confint`). Samo p nie mówi, czy efekt jest duży.
3. **Założenia sprawdzone i opisane**: rozkład reszt, równość wariancji, liczebności oczekiwane,
   niezależność obserwacji (tego test nie wykryje — wynika z planu zbierania danych).
4. **Moc / liczebność**: wynik nieistotny przy małej próbie to „brak dowodu”, nie „brak różnicy”.
5. **Wiele porównań → korekta** (Holm domyślnie, BH przy wielu testach eksploracyjnych).
6. **Odtwarzalność**: `set.seed()`, wersja R (`sessionInfo()`), skrypt w pliku, dane wejściowe
   nienadpisane, wynik do pliku.
7. **Raport w języku klienta**: „Grupa B ma średnio o 5,1 pkt wyższy wynik (95% CI: −0,9 do 11,1;
   p = 0,094) — różnica niepewna, próba za mała, by ją potwierdzić”.

## 4. Dobór testu — tabela decyzji

| Pytanie | Dane | Test podstawowy | Gdy założenia nie spełnione |
|---|---|---|---|
| czy dwie grupy się różnią | liczbowe, niezależne | `t.test(y ~ g)` (Welch domyślnie — nie zakłada równych wariancji) | `wilcox.test(y ~ g, exact=FALSE)` |
| przed/po na tych samych osobach | liczbowe, sparowane | `t.test(po, przed, paired=TRUE)` | `wilcox.test(…, paired=TRUE)` |
| 3+ grup | liczbowe | `aov(y ~ g)` + `TukeyHSD()` | `kruskal.test` + `pairwise.wilcox.test(p.adjust.method="holm")` |
| zależność dwóch cech kategorycznych | tabela liczebności | `chisq.test(tab)` | `fisher.test(tab)` gdy oczekiwane < 5 |
| siła związku dwóch zmiennych | liczbowe | `cor.test()` (Pearson) | `method="spearman"` (odstające, zależność monotoniczna) |
| wpływ wielu czynników na wynik liczbowy | mieszane | `lm(y ~ x1 + x2)` | transformacja `log(y)`, regresja odporna (pakiet MASS — doinstalować) |
| wynik tak/nie | binarny | `glm(y ~ x, family=binomial)` | — |
| ile obserwacji potrzeba | plan badania | `power.t.test`, `power.prop.test` | — |

Zasada: test nieparametryczny wybieraj z powodu danych (skośność, odstające, skala porządkowa),
nie dlatego, że dał „lepsze” p.

## 5. Przepisy (sprawdzone 01.10.2026 na tym serwerze)

### 5.1 Szkielet skryptu analitycznego

```r
#!/usr/bin/env Rscript
options(warn = 1)                     # ostrzeżenia od razu, w kolejności (domyślnie zbierane na koniec)
set.seed(20261001)
args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 2) { message("Użycie: analiza.R WEJŚCIE.csv WYNIK.csv"); quit(status = 2) }
d <- read.csv2(args[1], fileEncoding = "UTF-8", stringsAsFactors = FALSE)
stopifnot(nrow(d) > 0, c("grupa", "wynik") %in% names(d))
# … analiza …
write.csv(wynik, args[2], row.names = FALSE)
writeLines(capture.output(sessionInfo()), "sessionInfo.txt")
```

Kody wyjścia (sprawdzone): `stop()` → 1, `quit(status=3)` → 3, `warning()` → **0** (skrypt idzie
dalej). Jeśli ostrzeżenie ma zatrzymać potok (np. `NA` z konwersji liczb), ustaw
`options(warn = 2)` — wtedy `as.numeric("1,5")` kończy się kodem 1 („przetworzone z ostrzeżenia”).

### 5.2 Polskie CSV z Excela: średnik i przecinek dziesiętny

Plik `grupa;wynik` z wartościami `63,71`:

```r
read.csv("pl.csv")    # Błąd: powtórzone 'row.names' nie są dozwolone
d <- read.csv2("pl.csv")   # sep=";", dec="," → wynik: num
str(d)                     # zawsze sprawdź typy przed analizą
```

Sprawdzone: `read.csv` na takim pliku **nie** daje cichego błędu, tylko przerywa (nagłówek ma jedno
pole, wiersze dwa). Groźniejszy wariant: plik z przecinkiem jako separatorem pól i przecinkiem
dziesiętnym w cudzysłowach — kolumna wczyta się jako tekst. Bramka: `sapply(d, class)` i
`colSums(is.na(d))` po wczytaniu. Kodowanie z Excela bywa CP1250: `fileEncoding = "CP1250"`.

### 5.3 Dwie grupy: test, założenia, efekt, moc

Dane symulowane: prawdziwa różnica 7 pkt, SD 10, po 30 osób w grupie.

```r
shapiro.test(a)$p.value; shapiro.test(b)$p.value     # 0,35 i 0,064 → brak podstaw do odrzucenia normalności
t.test(b, a)                                          # Welch: t = 1,71, df = 56,2, p = 0,094; 95% CI: −0,89 do 11,08
sp <- sqrt(((length(a)-1)*var(a) + (length(b)-1)*var(b)) / (length(a)+length(b)-2))
(mean(b) - mean(a)) / sp                              # d Cohena = 0,44 (efekt mały–średni)
wilcox.test(b, a, exact = FALSE)$p.value              # 0,064
power.t.test(n = 30, delta = 0.44, sd = 1)$power      # 0,39 — test miał 39% szans wykryć taki efekt
power.t.test(delta = 0.5, sd = 1, power = 0.8)$n      # 63,8 → potrzeba 64 osób na grupę
```

Wniosek dla klienta: „różnica 5,1 pkt, niepewna (CI obejmuje 0); przy 30 osobach na grupę badanie
miało za małą moc — do potwierdzenia efektu tej wielkości potrzeba ok. 64 osób na grupę”. To jest
przykład, w którym samo „p > 0,05, brak różnicy” byłoby błędną odpowiedzią — dane były
wygenerowane z prawdziwą różnicą.

Interpretacja d Cohena (umowna): 0,2 mały, 0,5 średni, 0,8 duży. Testy normalności przy dużych
próbach (n > 200) odrzucają normalność przy nieistotnych odchyleniach — wtedy oceniaj wykres
kwantylowy (`qqnorm`), a t-test i tak jest odporny dzięki CTG.

### 5.4 Tabela liczebności: chi-kwadrat czy Fisher

```r
tab <- matrix(c(8,2,3,7), 2, dimnames = list(kanal = c("email","tel"), zakup = c("tak","nie")))
ch <- chisq.test(tab)   # Ostrzeżenie: Aproksymacja chi-kwadrat może być niepoprawna; p = 0,072
ch$expected             # 5,5 / 5,5 / 4,5 / 4,5 → dwie komórki < 5
fisher.test(tab)$p.value  # 0,070 — test dokładny, użyj go w raporcie
```

Reguła: gdy którakolwiek **oczekiwana** liczebność < 5 (sprawdź `$expected`, nie obserwowane), raportuj
`fisher.test`. Ostrzeżenie R jest tu sygnałem do zmiany testu, nie do zignorowania.

### 5.5 Trzy grupy i więcej: ANOVA, porównania post hoc

```r
m <- aov(y ~ g); summary(m)        # F = 15,57, p = 4,0e-06
TukeyHSD(m)$g                       # B-A: p = 0,51 | C-A: +2,90 (1,58–4,21), p = 6e-06 | C-B: +2,29, p = 0,0003
bartlett.test(y ~ g)$p.value        # 0,87 → wariancje porównywalne
kruskal.test(y ~ g)$p.value         # 1,9e-05 (wersja rangowa — zgodny wniosek)
pairwise.wilcox.test(y, g, p.adjust.method = "holm", exact = FALSE)
```

ANOVA mówi tylko „któraś grupa się różni”; który konkretnie — post hoc. Nie rób serii zwykłych
t-testów między parami bez korekty.

### 5.6 Korekta wielokrotnych porównań

```r
p <- c(0.01, 0.02, 0.03, 0.04, 0.05)
p.adjust(p, "bonferroni")  # 0,05 0,10 0,15 0,20 0,25
p.adjust(p, "holm")        # 0,05 0,08 0,09 0,09 0,09
p.adjust(p, "BH")          # 0,05 0,05 0,05 0,05 0,05
```

Holm kontroluje to samo co Bonferroni (ryzyko choć jednego fałszywego alarmu) i jest zawsze co
najmniej tak mocny — używaj go zamiast Bonferroniego. BH kontroluje odsetek fałszywych odkryć —
dobry przy dziesiątkach testów eksploracyjnych (np. wiele produktów, wiele wskaźników).

### 5.7 Regresja liniowa z diagnostyką

```r
m <- lm(mpg ~ wt + hp, data = mtcars)
summary(m)$adj.r.squared            # 0,815
confint(m)                          # wt: −5,17 do −2,58 (na 1000 lb); hp: −0,050 do −0,013
shapiro.test(residuals(m))$p.value  # 0,034 → reszty lekko nienormalne: obejrzyj plot(m), rozważ log(mpg)
vif <- function(m) { X <- model.matrix(m)[, -1]
  sapply(colnames(X), function(v) 1/(1 - summary(lm(X[, v] ~ X[, setdiff(colnames(X), v)]))$r.squared)) }
vif(m)                              # 1,77 i 1,77 — w normie
vif(lm(mpg ~ wt + disp + hp + cyl, mtcars))   # disp 10,37, cyl 6,74 → współliniowość
head(sort(cooks.distance(m), decreasing = TRUE), 3)  # Chrysler Imperial 0,42 > 4/n = 0,125
predict(m, data.frame(wt = 3, hp = 150), interval = "confidence")  # 20,8 (19,8–21,8) — średnia
predict(m, data.frame(wt = 3, hp = 150), interval = "prediction")  # 20,8 (15,4–26,2) — pojedyncze auto
```

Decyzje: VIF > 5 (ostrożnie > 10) → usuń jedną ze skorelowanych zmiennych albo połącz je;
obserwacja z Cooka > 4/n → sprawdź, czy to błąd danych, i pokaż wynik z nią i bez niej; pytanie
„ile spali TO auto” → przedział **predykcji**, „ile średnio palą takie auta” → przedział **ufności**.
R² nie mówi, czy model jest poprawny — reszty mówią.

### 5.8 Regresja logistyczna: iloraz szans

```r
g <- glm(am ~ mpg, data = mtcars, family = binomial)
exp(cbind(OR = coef(g), confint.default(g)))[2, ]   # OR 1,359 (1,085–1,703), p = 0,0075
```

Czytaj: każda dodatkowa mila/galon zwiększa szanse (nie prawdopodobieństwo) skrzyni manualnej
o ok. 36%. Pułapka sprawdzona: `glm(am ~ wt + hp)` dał OR dla `wt` = 0,000 z przedziałem do
3,4e14 dla wyrazu wolnego — skala zmiennej (1 jednostka = 1000 lb) i prawie pełna separacja klas.
Objaw: absurdalne OR lub CI. Naprawa: przeskaluj zmienną (np. na 100 kg), sprawdź tabelę
`table(y, cut(x, 4))`, przy separacji — mniej predyktorów albo regresja z karą (pakiet do instalacji).

### 5.9 Korelacja: Pearson a Spearman

```r
x <- c(1:10, 100); y <- c(1:10, -50)
cor(x, y)                        # −0,96 — jeden punkt odwrócił znak
cor(x, y, method = "spearman")   # 0,50
cor.test(mtcars$wt, mtcars$mpg)$estimate   # −0,868 (z p i CI w pełnym wyniku)
```

Zawsze narysuj wykres rozrzutu przed raportowaniem korelacji; korelacja to nie przyczynowość.

### 5.10 Wykres do pliku, odporny na błąd

```r
rysuj <- function(plik) {
  png(plik, width = 1600, height = 1000, res = 200, type = "cairo")
  on.exit(dev.off())                                  # zamknie urządzenie także przy błędzie
  par(mar = c(4, 4, 2, 1))
  plot(mpg ~ wt, data = mtcars, pch = 19, col = "#1f77b4",
       main = "Masa a zużycie paliwa", xlab = "Masa [1000 lb]", ylab = "mile/galon")
  abline(lm(mpg ~ wt, mtcars), lwd = 2)
}
```

Sprawdzone: przy `stop()` wewnątrz funkcji plik i tak powstał (69 640 B, `PNG 1600 x 1000`),
a `dev.list()` było puste — brak wiszącego urządzenia. Bez `on.exit` plik zostaje pusty.
`res = 200` przy 1600×1000 px daje czytelne napisy na slajdzie; domyślne `png(600, 400)` ma
72 dpi i rozmyte etykiety po powiększeniu. Do druku: `pdf("w.pdf", width = 8, height = 5)`
(wektorowo). Polskie znaki w tytułach działają z `type = "cairo"`.

### 5.11 Agregacja i liczby po polsku w raporcie

```r
aggregate(mpg ~ cyl + am, data = mtcars, FUN = function(z) c(n = length(z), sr = mean(z)))
format(1234567.891, big.mark = " ", decimal.mark = ",", nsmall = 2)   # "1 234 567,89"
formatC(0.04567, format = "f", digits = 3, decimal.mark = ",")         # "0,046"
```

Zawsze raportuj **n** w każdej grupie obok średniej — w tym przykładzie grupa `cyl=8, am=1` ma
tylko 2 auta, więc jej średnia jest prawie bezwartościowa. Do pliku CSV dla polskiego Excela:
`write.csv2(d, "wynik.csv", row.names = FALSE)`.

### 5.12 Pakiety spoza bazy

```bash
Rscript -e 'install.packages("R6", quiet = TRUE); library(R6); packageVersion("R6")'   # 2.6.1, 1,4 s
Rscript -e 'if (!requireNamespace("ggplot2", quietly = TRUE)) quit(status = 4)'           # bramka w skrypcie
```

Instalacja trafia do `R_LIBS_USER` konta (§2) — nie dodawaj `lib=`, nie próbuj `sudo`. Pakiety
z kodem C/C++ (np. `data.table`) kompilują się przy instalacji: licz minuty, nie sekundy, i
uruchom z `nice -n 19`. Do zadania jednorazowego, gdy wystarczy baza R, nie instaluj nic.

### 5.13 Wydajność: co naprawdę spowalnia

| Operacja (sprawdzone) | Czas |
|---|---|
| suma kwadratów 1e6 liczb pętlą `for` | 0,028 s |
| to samo wektorowo `sum(v^2)` | 0,010 s |
| doklejanie 2000 wierszy `rbind` w pętli | 0,29 s (rośnie kwadratowo) |

Proste pętle w R 4.x (kompilacja bajtowa) nie są dramatem; zabójcze jest **powiększanie obiektu
w pętli** (`rbind`, `c()`, `paste` w pętli). Zbieraj wyniki do listy i złącz raz:
`do.call(rbind, lista)`. Dla milionów wierszy przygotuj dane w `duckdb` i do R wczytaj agregaty.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `powtórzone 'row.names' nie są dozwolone` przy `read.csv` | plik ze średnikiem i przecinkiem dziesiętnym | `read.csv2` (§5.2) |
| kolumna liczbowa jest `chr`, średnia `NA` | przecinek dziesiętny, spacja tysięcy, „b.d.” | `read.csv2`, `na.strings=c("","b.d.")`, `gsub(" ", "", x)` |
| `nie ma pakietu o nazwie 'ggplot2'` | baza ma 14 pakietów | `install.packages` (§5.12) albo grafika bazowa |
| pusty plik PNG | brak `dev.off()` po błędzie | `on.exit(dev.off())` (§5.10) |
| `Aproksymacja chi-kwadrat może być niepoprawna` | oczekiwane liczebności < 5 | `fisher.test` (§5.4) |
| OR = 0 albo CI do 1e14 | skala zmiennej, separacja klas | przeskaluj, mniej predyktorów (§5.8) |
| współczynniki zmieniają znak po dodaniu zmiennej | współliniowość | VIF (§5.7) |
| skrypt „przeszedł”, a wynik zawiera `NA` | ostrzeżenie nie przerywa (kod 0) | `options(warn=2)` albo `stopifnot(is.finite(...))` |
| różne wyniki przy każdym uruchomieniu | losowanie bez ziarna | `set.seed()` na początku |
| `lm` po cichu usunął wiersze | `NA` w predyktorach (domyślne `na.omit`) | porównaj `nobs(m)` z `nrow(d)` i opisz w raporcie |

## 7. Weryfikacja wyniku przed oddaniem

- [ ] `str(d)`, `colSums(is.na(d))`, `nobs(model)` zgodne z oczekiwaną liczbą obserwacji.
- [ ] Raport podaje efekt + 95% CI + p + n na grupę; nie tylko „istotne/nieistotne”.
- [ ] Założenia sprawdzone (reszty, wariancje, oczekiwane liczebności) i wymienione w raporcie.
- [ ] Przy wielu testach — korekta (Holm/BH) i informacja, której użyto.
- [ ] Wynik nieistotny — podana moc albo minimalna liczebność (§5.3).
- [ ] Wykres: `file w.png` pokazuje oczekiwany rozmiar, osie podpisane z jednostkami.
- [ ] `set.seed`, `sessionInfo.txt`, skrypt i dane wejściowe zachowane obok wyniku.

## 8. Łączenie z innymi programami

- `duckdb` / `mlr` / `qsv` — przygotowanie i agregacja dużych danych; do R trafia już mały zbiór.
- `python-analiza` — szybki profil EDA przed wyborem testu; R — wnioskowanie.
- `pandoc` — raport: R zapisuje Markdown (`cat(…, file="raport.md")` z tabelami i ścieżką do PNG),
  `pandoc raport.md -o raport.docx` (bez `rmarkdown`).
- `hledger` — eksport CSV z księgi (`hledger register -O csv`) jako wejście do analizy trendu.
- `hyperfine` — porównanie czasu dwóch wersji skryptu R (`hyperfine 'Rscript a.R' 'Rscript b.R'`).

## 9. Materiały

`references/wektoryzacja-i-formaty.md` — `sapply`/`lapply`/`apply`, `aggregate`, zapis obiektów
R w formacie RDS (`saveRDS(model, "m.rds")`), wykres pudełkowy. Próby: `proby/`.
