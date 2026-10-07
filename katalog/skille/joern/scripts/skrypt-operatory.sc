// skill: joern
// danaco-id: danaco-id-0066
// program: joern
// plik: scripts/skrypt-operatory.sc
importCode("kod_c")
println("LITERALY:")
cpg.literal.code.l.foreach(println)
println("PARAMETRY_KOPIUJ:")
cpg.method.name("kopiuj").parameter.name.l.foreach(println)
println("WYWOLUJACY_KOPIUJ:")
cpg.method.name("kopiuj").caller.name.l.foreach(println)
println("IDENTYFIKATORY_W_MAIN:")
cpg.method.name("main").ast.isIdentifier.name.l.distinct.foreach(println)

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `joern` · danaco-id-0066 · plik `scripts/skrypt-operatory.sc`
