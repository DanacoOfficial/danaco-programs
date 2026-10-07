importCode("kod_c")
val zrodlo = cpg.method.name("main").parameter.name("argv")
val cel = cpg.call.name("strcpy").argument(2)
val sciezki = cel.reachableByFlows(zrodlo).l
println("LICZBA_SCIEZEK: " + sciezki.size)
sciezki.foreach(p => println(p.elements.map(_.code).mkString(" -> ")))
