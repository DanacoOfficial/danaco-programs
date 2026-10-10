// skill: pdftk
// danaco-id: danaco-id-0431
// program: pdftk
// plik: assets/papier.typ
// Wzorzec papieru firmowego A4 (nagłówek z adresem, stopka z NIP) do pdftk background; dane firmy zmień.
#set page(paper: "a4", margin: 1cm)
#set text(lang: "pl", size: 9pt)
#grid(columns: (1fr, auto), [*Danaco* · ul. Źródlana 7, Warszawa], [biuro\@danaco.pl])
#line(length: 100%, stroke: 0.5pt)
#place(bottom + left)[NIP 000-000-00-00 · KRS 0000000000]
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `pdftk` · danaco-id-0431 · plik `assets/papier.typ`
