// skill: typst · danaco-id: danaco-id-0464 · program: typst · plik: assets/raport.typ
// Szablon raportu: polskie dzielenie wyrazów, nagłówek, stopka „Strona n z N”, spis treści,
// tytuł i klient z --input (tytul=…, klient=…), metadane tytułu PDF.
#let tytul = sys.inputs.at("tytul", default: "Raport")
#let klient = sys.inputs.at("klient", default: "")
#set document(title: tytul)
#set page(paper: "a4", margin: (x: 2cm, y: 2.5cm),
  header: context if counter(page).get().first() > 1 [#tytul #h(1fr) #klient],
  footer: context align(center)[Strona #counter(page).display() z #counter(page).final().first()])
#set text(lang: "pl", size: 11pt)
#set par(justify: true)
#set heading(numbering: "1.")
#show heading.where(level: 1): it => block(above: 1.4em, below: 0.8em, text(fill: rgb("#1a5fb4"), it))

#align(center, text(20pt, weight: "bold", tytul))
#if klient != "" { align(center, [dla: #klient]) }
#outline(title: "Spis treści")

= Wprowadzenie
Raport przygotowano automatycznie. Zażółć gęślą jaźń.

= Dane
#table(columns: 2, [*Pozycja*], [*Wartość*], [Przychód], [1 249,50 zł], [Koszty], [980,00 zł])
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `typst` · danaco-id-0464 · plik `assets/raport.typ`
