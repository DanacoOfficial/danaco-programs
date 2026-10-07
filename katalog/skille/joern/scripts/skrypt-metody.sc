// skill: joern
// danaco-id: danaco-id-0066
// program: joern
// plik: scripts/skrypt-metody.sc
importCode("kod_c")
println("METODY:")
cpg.method.name.l.foreach(println)
println("WYWOLANIA_STRCPY:")
cpg.call.name("strcpy").l.foreach(c => println(c.code))

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `joern` · danaco-id-0066 · plik `scripts/skrypt-metody.sc`
