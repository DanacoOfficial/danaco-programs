---
skill: transparent-background
danaco-id: danaco-id-0996
program: transparent-background
plik: references/ocena-maski.md
temat: "Ocena maski liczbami i okiem, porównanie z rembg, typowe błędy wycinania tła i ich naprawa"
---
# Ocena maski

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wynik wycięcia budzi wątpliwości, gdy wybierasz między trybami lub programami albo gdy musisz uzasadnić wybór
przed klientem.

## Miękka i twarda maska

Domyślnie alfa ma 255 poziomów: włosy przechodzą płynnie w tło. `-th 0.5` daje maskę binarną (dwie wartości alfa), czyli ostre, „wycinankowe” krawędzie.
Stosuj ją tylko do produktów o twardych konturach i do masek technicznych.

## Dwa wskaźniki bez wzorca

| Wskaźnik | Jak liczyć | Interpretacja |
|---|---|---|
| półprzezroczyste piksele | odsetek pikseli o alfa między 0,02 a 0,98 | 1–3% przy osobie: krawędzie i włosy; powyżej 5–10%: mgła z resztek tła |
| zgodność dwóch masek (IoU) | część wspólna przez sumę po progu 50% | od 0,95 jednoznaczny obiekt; poniżej 0,8 modele spierają się o to, co jest obiektem |

`scripts/ocen-maske.sh` liczy oba i zapisuje podgląd.

## Zmierzone na tym serwerze (10.10.2026, zdjęcia 640 × 800 i 800 × 504)

| Zdjęcie | `fast` półprzezroczyste | `base` półprzezroczyste | IoU `fast` i `base` |
|---|---|---|---|
| kobieta | 3,0% | 1,7% | 0,977 |
| pies na legowisku | 15,7% | 4,7% | 0,770 |

Wniosek: `base` daje wyraźnie czystsze krawędzie, a przy psie oba tryby inaczej ujęły tułów za legowiskiem (IoU 0,77), więc wynik wymaga decyzji
człowieka, co jest obiektem: cały pies czy sama głowa.

## Porównanie z rembg (pomiar z 02.10.2026)

| Model | kobieta: półprzezr. | pies: półprzezr. | czas jednego zdjęcia z ładowaniem | RAM |
|---|---|---|---|---|
| InSPyReNet `fast` | 3,1% | 13,7% | ok. 6 s | 1,5 GB |
| InSPyReNet `base` | 1,9% | 5,8% | ok. 10 s | 3,8 GB |
| rembg `isnet-general-use` | 1,4% | 10,1% | 3,5–6,3 s | 1,3 GB |
| rembg `birefnet-general` | 1,0% | 0,4% | 13–23 s | 9,6 GB |

Wybór: rembg `isnet-general-use` do prostych produktów na jednolitym tle w setkach plików; `birefnet-general` do pojedynczych
ważnych zdjęć o najostrzejszej masce; `transparent-background` `base`, gdy rembg daje mgłę albo urywa obiekt (druga opinia). Domalowanie tła po usunięciu obiektu
robi `iopaint`, a ręczne dopracowanie krawędzi z trimapą `pymatting`.

## Kontrola wzrokowa

Złóż wynik na kontrastowym kolorze (purpura, jaskrawa zieleń), nie na bieli, bo biel ukrywa jasną obwódkę i resztki tła. Oglądaj powiększony wycinek
włosów i dolnej krawędzi obiektu (styk z podłożem to najczęstsze miejsce błędu):

```bash
magick wynik_rgba.png -background '#ff00ff' -flatten kontrola.jpg
magick wynik_rgba.png -background '#00c000' -flatten -crop 300x300+150+200 +repage wlosy.png
```

## Typowe błędy i naprawa

| Błąd | Objaw | Naprawa |
|---|---|---|
| mgła | półprzezroczyste fragmenty tła (np. legowisko psa) | `-m base`, porównanie z `birefnet-general` |
| obcięty lub dołączony obiekt | brak głowy, dołączony sąsiad | porównaj tryby (IoU), wskaż obiekt modelem z punktami (SAM) |
| jasna obwódka (halo) | widoczna tylko na ciemnym tle | maska w `pymatting` albo lekkie zwężenie alfa (`-morphology Erode`) |
| dziury w obiekcie | kolor zbliżony do tła | `base`, ręczna poprawka maski |
| drobne włosy giną | duże zdjęcie skalowane do 1024 px | zmniejsz zdjęcie do 1600–2500 px, kadruj do obiektu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `transparent-background` · danaco-id-0996 · plik `references/ocena-maski.md`
