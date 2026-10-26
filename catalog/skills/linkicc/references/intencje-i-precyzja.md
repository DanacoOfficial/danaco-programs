---
skill: linkicc
danaco-id: danaco-id-0579
program: linkicc
plik: references/intencje-i-precyzja.md
temat: "Intencje, limit tuszu i precyzja profilu device link"
---

# Intencje, limit tuszu i precyzja profilu device link

## Kiedy czytać ten plik

Czytaj go, gdy budujesz link dla drukarni i musisz dobrać intencję renderowania, limit sumy farb (TAC), precyzję tablicy (rozmiar pliku a dokładność) albo łańcuch więcej niż dwóch profili.
Link zastępuje każdorazowe liczenie pary profili: raz zbudowany daje tę samą konwersję w `transicc -l`.

## Spis treści

- Opcje linkicc
- Intencje
- Limit tuszu
- Precyzja i rozmiar
- Łańcuch profili
- Użycie linku

## Opcje linkicc

Opcje są sklejone z wartością bez spacji (`-ol.icc`, `-t1`, `-k300`), profile podaje się jako argumenty pozycyjne w kolejności łańcucha.

| Opcja | Znaczenie |
|---|---|
| `-o<plik>` | wynikowy device link (domyślnie `devicelink.icc` w bieżącym katalogu) |
| `-t<n>` | intencja renderowania |
| `-b` | kompensacja czarnego punktu |
| `-k<0..400>` | limit sumy tuszu w procentach, tylko CMYK |
| `-c<0,1,2>` | precyzja: 0 mała, 1 normalna (domyślna), 2 wysoka |
| `-n<punkty>` | liczba punktów siatki zamiast `-c` |
| `-8` | link 8-bitowy |
| `-d<opis>`, `-y<prawa>` | opis i notatka profilu (w cudzysłowie) |

Program zawsze kończy się kodem 0, także przy braku pliku profilu (`[linkicc]: File 'nie.icc' not found` i brak wyniku); po wywołaniu sprawdź, że wynikowy plik istnieje i nie jest pusty
(`test -s`). Wersję 2.16 daje nakładka `/danaco-nexus/danaco-programs/bin/linkicc`; systemowy `/usr/bin/linkicc` (2.17) nie tworzy żadnej transformacji.

## Intencje

`0` percepcyjna, `1` kolorymetryczna względna (dla kolorów marki zwykle właściwa z `-b`), `2` nasycenie, `3` absolutna. Warianty `10`–`15` zachowują czerń (`preserving black ink` lub `black plane`) i dotyczą
linków CMYK do CMYK. Przy RGB do CMYK dla kolorów marki użyj `-t1 -b`.

## Limit tuszu

`-k300` ogranicza sumę farb: czerń RGB 0 0 0 przez link `-t1 -b` na ISO Coated v2 daje bez limitu sumę farb 323%, z `-k300` 77,4/70,3/59,6/92,6 (suma 300%).
Limit ustaw wg drukarni: kreda 300–330%, papier niepowlekany 300%, gazeta 240%.

## Precyzja i rozmiar

Link `sRGB` do `ISOcoated_v2_bas.ICC`: `-c0` 40 KB, `-c1` 288 KB, `-c2` 942 KB, `-8` 145 KB. Różnica konwersji `-c1` względem konwersji wprost to ułamki punktu procentowego
(do 0,09 na kolorach testowych), więc domyślna precyzja wystarcza do kolorów marki; `-c2` tylko do gradientów w obrazach.

## Łańcuch profili

Profile muszą tworzyć ciąg zgodnych przestrzeni (RGB, potem CMYK; Lab i XYZ są wymienne). Kolejność ma znaczenie: pierwszy to profil wejściowy, ostatni wyjściowy. Przykład z trzema profilami:
`linkicc -t1 -b -oabs.icc sRGB.icc ISOcoated_v2_bas.ICC PSO_Uncoated_ISO12647_bas.ICC` zamienia RGB na CMYK kredy i dalej na papier niepowlekany (symulacja proofu).

## Użycie linku

`echo "128 64 32" | transicc -n -lLINK.icc 2>/dev/null` przelicza kolor przez link; wynik jest procentami CMYK. Obrazy konwertują `tificc` i `jpgicc` (osobne programy), PDF `gs`.
Zaawansowane linki z mapowaniem gamutu buduje `collink`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `linkicc` · danaco-id-0579 · plik `references/intencje-i-precyzja.md`