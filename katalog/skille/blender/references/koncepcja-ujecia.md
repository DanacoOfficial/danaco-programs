---
skill: blender
danaco-id: danaco-id-0006
program: blender
plik: references/koncepcja-ujecia.md
temat: "Koncepcja ujęcia przed pierwszym renderem: rdzeń, złoża, idee, test, błąd typowy"
---

# Koncepcja ujęcia

**Kiedy czytać ten plik.** Zawsze przed pierwszym renderem produktu, opakowania, logo 3D albo sceny.
Render poprawny technicznie, ale bez idei wygląda jak zrzut z generatora: dobre światło, neutralne
tło, produkt na środku, brak przekazu. Cycles nie dopisze pomysłu, a każda minuta renderu kosztuje
więcej niż minuta namysłu. Metoda ogólna: skill `myslenie-koncepcyjne`; to jest jej przeniesienie
na kadr 3D.

## Co pokazały wzorce z galerii (przegląd 72 opakowań i 72 znaków, 10.10.2026)

Najlepsze zdjęcia opakowań łączy kilka rzeczy, które da się zamienić na parametry sceny:

1. **Jedna dominująca barwa tła z marki albo z produktu, reszta neutralna.** Pomarańcz, limonka,
   głęboki zielony, róż: tło nie jest „szarą cykloramą”, tylko drugą połową kompozycji. Produkt jest
   bardziej nasycony albo jaśniejszy niż tło. Parametr: `--tlo` w barwie z palety marki.
2. **Światło ma charakter.** Twardy, kierunkowy cień (mały klosz, jeden kierunek) daje poster;
   miękkie trzypunktowe światło daje katalog; pasy okna na drewnie dają „poranek w kuchni”. Wzorce
   rzadko mają „równe, bezpieczne” oświetlenie. Parametr: `--swiatlo twarde | okno | trzypunktowe`.
3. **Ustawienie mówi to, co marka.** Puszki pod skosem w rytmie (rodzina smaków), flat lay na
   przekątnej, butelki w stosie, element niesiony przez rękę: kompozycja jest pomysłem, nie
   „produkt centralnie”. Parametry: `--kat`, `--elewacja`, `--przesuniecie`, kilka egzemplarzy.
4. **Kolor etykiety kontra kolor tła jest świadomą parą:** uzupełniająca (czerwień na zieleni),
   analogiczna (pomarańcz na czerwieni) albo monochromatyczna z jednym akcentem.

Znaki (arkusze logotypów) uczą tego samego dla logo 3D: jedna figura, jeden kolor, stała grubość
linii, redukcja do sylwetki, która przeżyje 16 px. Bryła 3D nie ratuje znaku, który 2D nie działa.

## Procedura (10 minut, przed kodem)

1. **Rdzeń w jednym zdaniu.** Co ma poczuć widz? Przykład: „sok tłoczony na zimno: świeżość,
   chłód, jeden owoc, nic zbędnego”.
2. **Złoża znaczeń.** Wypisz skojarzenia z produktu (owoc, zima, szron, kropla, tłoczenie),
   z marki (barwa, forma, nazwa) i z miejsca użycia (półka, kuchnia, ręka). Wybierz złoża nieoczywiste
   ale z podłożem.
3. **Cztery idee, każda w jednym zdaniu i każda inna co do ŚWIATŁA albo TŁA albo KOMPOZYCJI**, nie
   cztery filtry tego samego kadru. Przykłady dla puszki soku:
   - „studio apteczne”: trzypunktowe, neutralne tło, front na wprost (katalog, baza porównań);
   - „plakat”: tło w barwie etykiety o kilka stopni ciemniejsze, twardy cień, niski kadr;
   - „poranek”: światło okna przez szprosy na drewnie, płytka głębia, cień wchodzi w kadr;
   - „szron”: tło chłodne, kontra mocna, powierzchnia z mokrym połyskiem.
4. **Test koncepcji** (każdą ideę, przed renderem): czy da się ją opowiedzieć bez słowa „ładnie”?
   Czy zmiana jednego elementu (tła, światła) zmienia przekaz? Czy podałaby się za wzorzec
   konkurencji tej samej półki? Jeśli tak, to banał. Czy kadr zostawia miejsce na tekst, jeśli
   zlecenie go wymaga (`--przesuniecie`, `--margines`)?
5. **Karta ujęcia** (`assets/karta-ujecia.yaml`): rdzeń, idea, tło (hex), światło, kadr, ogniskowa,
   przysłona, materiał, ryzyka. Z karty wynika wiersz `kierunki.tsv` (`assets/kierunki-wzor.tsv`).

## Banały branży do ominięcia

| Branża | Banał | Zamiast |
|---|---|---|
| napoje | puszka pod 45° na białym, z kroplami z filtra | tło barwy etykiety, twardy cień, jeden kierunek ruchu |
| kosmetyki | pastelowy róż, marmur, płatek | faktura odpowiadająca składnikowi, ciasny kadr, mat kontra połysk |
| technologia | czarny blat z niebieskim rim lightem | jasne, chłodne światło dzienne, materiał i skala w ręce |
| żywność | drewniana deska z rozsypaną mąką | blat z koloru produktu, pasy światła okna, jeden rekwizyt |
| logo 3D | chrom na ciemnym tle z lens flare | jedna barwa materiału, tło z palety, kontra rysująca krawędź |

## Błąd typowy

Agent zaczyna od `studio-produkt.py` i domyślnych parametrów, renderuje jeden kadr w pełnej
jakości i oddaje. Wynik jest poprawny i nikt go nie zapamięta. Poprawna kolejność: koncepcja
(cztery idee), cztery szkice w małej rozdzielczości, oglądanie, wybór, dopiero finał. Czas szkiców
to ułamek czasu finału (`references/budzet-probek.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `references/koncepcja-ujecia.md`
