---
skill: copy-podpowiedzi
danaco-id: danaco-id-1069
program: copy-podpowiedzi
plik: references/intencje-i-zastosowanie.md
temat: "Jak czytać grupy intencji z podpowiedzi i zamieniać je w nagłówki, sekcje i frazy tekstu"
---

# Intencje i zastosowanie wyników

Kiedy czytać ten plik: masz wynik `copy-podpowiedzi` i musisz zdecydować, co z którą grupą fraz zrobić w tekście.

## Jak czytać grupy

| Grupa | Co oznacza | Co z tego zrobić |
|---|---|---|
| ogólna | cechy i segmenty, których szukają ludzie („dla jednej osoby”, „do biura”, „bez spieniacza”) | nazwy kategorii, filtry, sekcje korzyści, nagłówki H2 |
| wyboru i porównań | moment wyboru („jaki wybrać”, „vs”, „czy warto”) | poradnik zakupowy, tabela porównań, argumenty „dlaczego my” |
| informacyjna z „dlaczego…nie…” | bóle klientów („nie spienia mleka”, „cieknie”, „głośno pracuje”) | nagłówki w schemacie problem, napięcie, rozwiązanie; sekcja „koniec z…”; FAQ i treści posprzedażowe |
| informacyjna z „jak” i „ile” | proces i koszt | instrukcje, kalkulatory, poradniki |
| transakcyjna | cena, miejsce, warunki zakupu („raty”, „tani w eksploatacji”) | argumenty ekonomiczne; przy słowach „tani”, „najlepszy” sprawdź pokrycie programem `copy-claimy` |
| lokalna | miasto, „w pobliżu” | strona lokalna z miastem w H1, adresem i godzinami |
| nawigacyjna | marki sklepów, logowanie | zwykle pomiń; wskazuje, gdzie klient porównuje ofertę |

## Rozpracowany przykład

Dla frazy „ekspres do kawy” (Google, 12 zapytań, plik `assets/wynik-przyklad.json`) wynik to 89 fraz, z czego w pliku przykładowym zostało 83: 71 informacyjnych, 11 ogólnych, 4 transakcyjne i 1 nawigacyjna. Przewaga informacyjnych wynika z 10 zapytań pytających, nie z natury rynku: aby ocenić rynek, uruchom też `--modyfikatory`.

Wnioski: marki („delonghi”, „krups”, „philips”, „saeco”) pojawiają się w pytaniach „czy … jest dobry”, więc klienci porównują marki i potrzebują strony porównawczej. Pytania praktyczne („czy można odkamienić octem”, „czy musi być podłączony do wody”) to treści posprzedażowe i FAQ, które zmniejszają obawy przed zakupem. Pytania o formę zakupu („można wziąć na firmę”) otwierają osobny segment klientów firmowych.

## Od fraz do struktury strony

1. Fraza główna: jedna, o intencji zgodnej z typem strony.
2. H2: kryteria wyboru z grupy wyboru i porównań oraz ogólnej, bóle z grupy informacyjnej.
3. FAQ: pytania z grupy informacyjnej (`references/pytania-do-faq.md`).
4. Słownictwo w tekście: sformułowania klientów, nie nazwy wewnętrzne firmy. Naturalne wplecenie fraz wspierają `kolokacje` i `synonimy`.
5. Grupowanie dużych zbiorów fraz w tematy: `osadzenia-pl` na kolumnie `fraza` z CSV.

## Czego wynik nie mówi

Brak liczby wyszukiwań i trudności, więc nie oceniaj ważności frazy jej miejscem na liście. Ważność oszacuj gwiazdką (kilka źródeł), pytaniem klienta albo danymi własnej witryny. Podpowiedzi zależą od rynku, godziny i historii: ten sam przebieg po miesiącu może się różnić, dlatego zapisuj CSV z datą.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-podpowiedzi` · danaco-id-1069 · plik `references/intencje-i-zastosowanie.md`
