---
skill: blender-produkt
danaco-id: danaco-id-0008
program: blender-produkt
plik: references/kolor-i-probki.md
temat: "Wierność koloru marki (transformacje widoku, ΔE2000), ekspozycja, próbki Cycles i odszumianie"
---

# Kolor marki, ekspozycja i próbki

## Kiedy czytać ten plik

Czytaj go, gdy klient wymaga zgodności koloru produktu z katalogiem lub księgą marki, gdy render wychodzi
wyblakły albo przepalony, oraz gdy dobierasz liczbę próbek i odszumianie do podglądu lub wyniku. Pomiary
wykonano 02.10.2026 na Blenderze 5.2.1, renderze CPU.

## Spis treści

1. Transformacje widoku i wierność koloru
2. Wniosek praktyczny dla koloru marki
3. Przepalenia przy widoku Standard
4. Konwersja koloru sRGB do liniowego
5. Próbki i odszumianie
6. Jak oceniać szum

## 1. Transformacje widoku i wierność koloru

Metoda pomiaru: płaszczyzny emisyjne w pięciu kolorach, render, następnie ΔE2000 między kolorem wejściowym
a pikselem PNG. Im mniejsza wartość, tym wierniejszy kolor.

| Widok | #E30613 czerwień | #0057B8 niebieski | #FFD100 żółty | #00A651 zieleń | #808080 szary |
|---|---|---|---|---|---|
| Standard | 0,2 | 0,1 | 0,3 | 0,3 | 0,4 |
| Khronos PBR Neutral | 0,4 | 0,4 | 3,1 | 0,3 | 4,7 |
| AgX (domyślny w 5.x) | 4,2 | 4,8 | 13,8 | 4,1 | 0,4 |
| Filmic | 6,7 | 4,0 | 9,4 | 2,0 | 2,9 |

Odczyt tabeli:

- `Standard` odtwarza wszystkie pięć kolorów z błędem nie większym niż 0,4.
- `Khronos PBR Neutral` jest wierny dla czerwieni, błękitu i zieleni, ale przesuwa żółty (3,1) i szary
  (4,7).
- `AgX` jest domyślnym widokiem Blendera 5.x i odbarwia nasycone kolory: żółty #FFD100 wychodzi jako
  #CBAD59, czyli oliwkowy, a ΔE wynosi 13,8. Szary #808080 zostaje wierny (0,4).
- `Filmic` zniekształca każdy z kolorów, najmocniej czerwień (6,7).

## 2. Wniosek praktyczny dla koloru marki

- Kolor marki i zgodność z katalogiem: widok `Standard`. Opcja skryptu: `--widok Standard` (to wartość
  domyślna).
- Gdy potrzebny jest łagodny zjazd świateł, a w palecie nie ma żółci: `Khronos PBR Neutral`. Opcja:
  `--widok "Khronos PBR Neutral"` z cudzysłowem, bo nazwa zawiera spacje.
- `AgX`: ujęcia wizerunkowe i mocne światło, gdzie miękkie światła są ważniejsze niż wierność koloru.
  Klient od razu zobaczy przesunięcie koloru marki, więc nie używaj `AgX` do produktu o barwie
  znakowej.
- Próg akceptacji koloru marki: ΔE nie większe niż 2, mierzone pipetą na płaskiej, oświetlonej frontalnie
  ściance produktu i porównane z wartością z księgi marki.

## 3. Przepalenia przy widoku Standard

`Standard` nie ma miękkiego zjazdu świateł. Przy tym samym oświetleniu co w `AgX` 97% pikseli produktu miało
kanał równy 255, czyli czerwień była płaska i przepalona. Dlatego przy `Standard`:

- zmniejsz moc świateł albo ustaw ekspozycję ujemną; skrypt `scena-produkt.py` domyślnie ustawia `--ekspozycja -1`,
  a przy dalszym przepaleniu użyj −2 (zakres od −1 do −2 EV);
- zmierz przepalenia po renderze (polecenie w `references/kontrola-jakosci.md`);
- dopuszczalny odsetek przepalonych pikseli to najwyżej 2% powierzchni produktu poza odblaskami.

Ekspozycja zmienia jasność całego obrazu, więc po jej obniżeniu sprawdź także, czy tło nadal ma założoną
wartość (biały narożnik dla sklepu).

## 4. Konwersja koloru sRGB do liniowego

Wartości w polach materiału Blendera są liniowe. Kolor marki w zapisie sRGB trzeba przeliczyć każdy kanał
osobno, po zamianie na ułamek od 0 do 1:

- dla c mniejszego lub równego 0,04045: liniowo = c / 12,92;
- w przeciwnym razie: liniowo = ((c + 0,055) / 1,055) do potęgi 2,4.

Skrypt `scena-produkt.py` używa już przeliczonej wartości dla butelki-wzorca: #E30613 to w przestrzeni
liniowej (0,768; 0,0; 0,0065). Wartości marki bierz z `tokeny-projektowe` albo z pliku brand.yml.

## 5. Próbki i odszumianie

Pomiar: 512×512, 8 wątków, odniesienie 2048 próbek bez odszumiania.

| Próbki | Odszumianie | Czas | PSNR [dB] | SSIMULACRA2 |
|---|---|---|---|---|
| 16 | nie | 0,8 s | 34,1 | 57,2 |
| 16 | tak | 1,1 s | 50,6 | 85,8 (plamy na gładkich powierzchniach) |
| 64 | nie | 3,0 s | 41,2 | 78,0 |
| 64 | tak | 3,3 s | 52,5 | 89,8 |
| 256 | tak | 12,0 s | 53,8 | 91,3 |
| 1024 | tak | 52,8 s | 54,5 | 91,6 |
| 2048 | nie | 101 s | odniesienie | odniesienie |

Zalecenia:

- **Podgląd:** 16–32 próbki z odszumianiem (opcje `--probki 32 --odszum 1`).
- **Wynik:** 128–256 próbek z odszumianiem. Powyżej 256 próbek zysk jest znikomy: 1024 próbki kosztują
  ponad czterokrotnie więcej czasu niż 256, a SSIMULACRA2 rośnie z 91,3 do 91,6.
- Czas rośnie liniowo z liczbą próbek i z liczbą pikseli. Kadr 2048×2048 renderuje się 16 razy dłużej niż
  512×512, więc czas wyniku sklepowego szacuj z tych dwóch proporcji i podglądu, a nie z samej tabeli.
- Dla ostatecznego renderu przy dużym kadrze dobierz limit czasu polecenia `timeout` (w przepisie sklepowym
  900 s) tak, aby przekraczał oszacowany czas z zapasem.
- Odszumianie wyłączasz opcją `--odszum 0`, ale przy 64 próbkach różnica jakości jest wyraźna (SSIMULACRA2
  78,0 bez odszumiania wobec 89,8 z odszumianiem), więc wyłączaj je tylko świadomie.

## 6. Jak oceniać szum

PSNR myli. Odszumione 16 próbek ma wysoki PSNR (50,6 dB), a w obrazie widać „akwarelowe” plamy na gładkim
plastiku. Z tego powodu:

- oceniaj SSIMULACRA2 (polecenie `ssimulacra2` albo skill `jakosc-obrazu-metryki`), a próg dla wyniku to
  co najmniej 88;
- oglądaj powiększenie gładkich płaszczyzn, bo tam plamy są najlepiej widoczne;
- porównuj wycinek z renderem odniesienia o czterokrotnie większej liczbie próbek (polecenie w
  `references/kontrola-jakosci.md`).

Gdy plamy są widoczne, zwiększ liczbę próbek co najmniej do 128.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-produkt` · danaco-id-0008 · plik `references/kolor-i-probki.md`
