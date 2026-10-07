// skill: joern
// danaco-id: danaco-id-0066
// program: joern
// plik: scripts/skrypt-dataflow.sc
importCode("kod_c")
val zrodlo = cpg.method.name("main").parameter.name("argv")
val cel = cpg.call.name("strcpy").argument(2)
val sciezki = cel.reachableByFlows(zrodlo).l
println("LICZBA_SCIEZEK: " + sciezki.size)
sciezki.foreach(p => println(p.elements.map(_.code).mkString(" -> ")))

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `joern` · danaco-id-0066 · plik `scripts/skrypt-dataflow.sc`
