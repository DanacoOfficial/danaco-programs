#!/usr/bin/env Rscript
# skill: rscript
# danaco-id: danaco-id-0106
# program: Rscript
# plik: scripts/wykres.R
# Użycie: Rscript wykres.R [PLIK.png] — wykres rozrzutu mtcars z prostą regresji, 1600 x 1000 px, 200 dpi.
args <- commandArgs(trailingOnly = TRUE)
plik <- if (length(args) >= 1) args[1] else "wykres.png"

rysuj <- function(plik) {
  png(plik, width = 1600, height = 1000, res = 200, type = "cairo")
  on.exit(dev.off())
  par(mar = c(4, 4, 2, 1))
  plot(mpg ~ wt, data = mtcars, pch = 19, col = "#1f77b4",
       main = "Masa a zużycie paliwa", xlab = "Masa [1000 lb]", ylab = "Mile na galon")
  abline(lm(mpg ~ wt, data = mtcars), lwd = 2)
  legend("topright", legend = c("samochody", "prosta regresji"), pch = c(19, NA),
         lty = c(NA, 1), col = c("#1f77b4", "black"), bty = "n")
}

wynik <- tryCatch({
  rysuj(plik)
  TRUE
}, error = function(e) {
  message("Błąd rysowania: ", conditionMessage(e))
  FALSE
})
if (!wynik) quit(status = 1)
cat("zapisano", plik, "\n")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rscript` · danaco-id-0106 · plik `scripts/wykres.R`
