#!/bin/sh
# skill: kotlinc
# danaco-id: danaco-id-0768
# program: kotlinc
# plik: scripts/raport-kt.sh
# Zakłada w bieżącym katalogu program Kotlin app/Main.kt (suma kolumny pliku CSV, wejście sprawdzane
# przez require), test app/Testy.kt na kotlin.test oraz dane.csv z pustym wierszem w środku.
set -eu
mkdir -p app
cat > app/Main.kt <<'KT'
package app

import java.io.File

data class Pozycja(val nazwa: String, val kwota: Long)

fun wczytaj(plik: String): List<Pozycja> =
    File(plik).readLines().drop(1).filter { it.isNotBlank() }.map {
        val (n, k) = it.split(";")
        Pozycja(n.trim(), k.trim().toLong())
    }

fun main(args: Array<String>) {
    require(args.isNotEmpty()) { "użycie: raport PLIK.csv" }
    val p = wczytaj(args[0])
    println("pozycji: ${p.size}, suma: ${p.sumOf { it.kwota }}")
}
KT
cat > app/Testy.kt <<'KT'
package app

import kotlin.test.assertEquals

fun main() {
    val p = wczytaj("dane.csv")
    assertEquals(2, p.size)
    assertEquals(42L, p.sumOf { it.kwota })
    println("testy OK")
}
KT
printf 'nazwa;kwota\nA;10\n\nB;32\n' > dane.csv
echo "utworzono app/Main.kt, app/Testy.kt, dane.csv"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kotlinc` · danaco-id-0768 · plik `scripts/raport-kt.sh`
