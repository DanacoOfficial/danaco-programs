---
skill: rscript
danaco-id: danaco-id-0106
program: Rscript
plik: references/testy-i-modele.md
temat: "Dobór testu, założenia, wielkość efektu, moc, ANOVA z post hoc, diagnostyka regresji, korelacja, raport dla klienta"
---

# Testy i modele w R

## Kiedy czytać ten plik

Gdy trzeba wybrać test do pytania klienta, sprawdzić założenia, zdiagnozować model regresji albo
napisać wniosek z niepewnością. Liczby w przykładach zmierzono na R 4.5.2 tego serwera (01.10 i 10.10.2026).

## Dobór testu

| Pytanie | Dane | Test podstawowy | Gdy założenia nie są spełnione |
|---|---|---|---|
| czy dwie grupy się różnią | liczbowe, niezależne | `t.test(y ~ g)` (Welch, bez założenia równych wariancji) | `wilcox.test(y ~ g, exact = FALSE)` |
| przed i po na tych samych osobach | liczbowe, sparowane | `t.test(po, przed, paired = TRUE)` | `wilcox.test(..., paired = TRUE)` |
| trzy grupy i więcej | liczbowe | `aov(y ~ g)` + `TukeyHSD()` | `kruskal.test` + `pairwise.wilcox.test(p.adjust.method = "holm")` |
| zależność dwóch cech kategorycznych | tabela liczebności | `chisq.test(tab)` | `fisher.test(tab)`, gdy oczekiwane < 5 |
| siła związku dwóch zmiennych | liczbowe | `cor.test()` (Pearson) | `method = "spearman"` |
| wpływ wielu czynników na wynik liczbowy | mieszane | `lm(y ~ x1 + x2)` | `log(y)`, regresja odporna (pakiet MASS do instalacji) |
| wynik tak/nie | binarny | `glm(y ~ x, family = binomial)` | mniej predyktorów przy separacji klas |
| ile obserwacji potrzeba | plan badania | `power.t.test`, `power.prop.test` | — |

Test nieparametryczny wybieraj z powodu danych (skośność, wartości odstające, skala porządkowa), nie dlatego,
że dał mniejsze p.

## Dwie grupy: test, efekt, moc

Dane symulowane z prawdziwą różnicą 7 pkt, SD 10, po 30 osób w grupie:

```r
t.test(b, a)                                     # Welch: p = 0,094; 95% CI: −0,89 do 11,08
sp <- sqrt(((length(a)-1)*var(a) + (length(b)-1)*var(b)) / (length(a)+length(b)-2))
(mean(b) - mean(a)) / sp                         # d Cohena = 0,44
power.t.test(n = 30, delta = 0.44, sd = 1)$power # 0,39 — test miał 39% szans wykryć taki efekt
```

Wniosek: „różnica 5,1 pkt, niepewna (przedział obejmuje 0); przy 30 osobach na grupę badanie miało za małą
moc — do potwierdzenia efektu tej wielkości potrzeba około 64 osób na grupę”. Samo „p > 0,05, brak różnicy”
byłoby błędem. d Cohena: 0,2 mały, 0,5 średni, 0,8 duży. Testy normalności przy n > 200 odrzucają ją przy
nieistotnych odchyleniach — oceniaj `qqnorm`, t-test jest odporny dzięki twierdzeniu granicznemu.

## ANOVA i porównania po fakcie

```r
m <- aov(y ~ g); summary(m)          # „któraś grupa się różni”
TukeyHSD(m)$g                        # które pary, z przedziałami
bartlett.test(y ~ g)                 # równość wariancji
kruskal.test(y ~ g)                  # wersja rangowa
```

Serii zwykłych t-testów między parami bez korekty nie rób.

## Korekta wielokrotnych porównań

`p.adjust(c(0.01, 0.02, 0.03, 0.04, 0.05), m)`: Bonferroni 0,05–0,25; Holm 0,05 0,08 0,09 0,09 0,09;
BH 0,05 dla wszystkich. Holm kontroluje to samo co Bonferroni i jest co najmniej tak mocny; BH kontroluje
odsetek fałszywych odkryć przy wielu testach eksploracyjnych.

## Regresja liniowa: diagnostyka

```r
m <- lm(mpg ~ wt + hp, data = mtcars)
confint(m)                                     # wt: −5,17 do −2,58 na 1000 lb
shapiro.test(residuals(m))$p.value             # 0,034 — obejrzyj plot(m), rozważ log(mpg)
vif <- function(m) { X <- model.matrix(m)[, -1]
  sapply(colnames(X), function(v) 1/(1 - summary(lm(X[, v] ~ X[, setdiff(colnames(X), v)]))$r.squared)) }
vif(m)                                         # 1,77 i 1,77 — w normie
vif(lm(mpg ~ wt + disp + hp + cyl, mtcars))    # disp 10,4, cyl 6,7 — współliniowość
head(sort(cooks.distance(m), decreasing = TRUE), 1)   # Chrysler Imperial 0,42 > 4/n
predict(m, data.frame(wt = 3, hp = 150), interval = "confidence")  # 20,8 (19,8–21,8): średnia
predict(m, data.frame(wt = 3, hp = 150), interval = "prediction")  # 20,8 (15,4–26,2): pojedyncze auto
```

Decyzje: VIF > 5 (ostrożnie > 10) — usuń albo połącz skorelowane zmienne; Cook > 4/n — sprawdź, czy to błąd
danych, pokaż wynik z obserwacją i bez niej. R² nie mówi, czy model jest poprawny — mówią reszty.

## Regresja logistyczna: pułapka skali

`glm(am ~ wt + hp, family = binomial)` dał iloraz szans dla `wt` równy 0,000 z przedziałem do 3,4e14 —
skala zmiennej (1 jednostka = 1000 lb) i prawie pełna separacja klas. Objaw: absurdalne OR albo przedział.
Naprawa: przeskaluj zmienną, obejrzyj `table(y, cut(x, 4))`, zmniejsz liczbę predyktorów.

## Korelacja

`x <- c(1:10, 100); y <- c(1:10, -50)`: Pearson −0,96 (jeden punkt odwrócił znak), Spearman 0,50. Przed
raportem narysuj wykres rozrzutu; korelacja nie jest przyczynowością.

## Raport dla klienta

- Efekt z 95% CI, p i n w każdej grupie; grupa z n = 2 ma średnią prawie bez wartości.
- Założenia i ich sprawdzenie, użyta korekta porównań.
- Przy wyniku nieistotnym — moc albo potrzebna liczebność.
- Liczby po polsku: `format(1234567.891, big.mark = " ", decimal.mark = ",", nsmall = 2)` → `1 234 567,89`.
- Agregaty z liczebnościami: `aggregate(mpg ~ cyl + am, data = mtcars, FUN = function(z) c(n = length(z), sr = mean(z)))`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rscript` · danaco-id-0106 · plik `references/testy-i-modele.md`
