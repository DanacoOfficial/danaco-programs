---
skill: ltx-video
danaco-id: danaco-id-1271
program: ltx-video
plik: references/prompty-wideo.md
temat: "Budowa opisu ujęcia po angielsku dla LTX-Video: kolejność zdań, słownik ruchu kamery, opis czynności, ujemny opis, długość i przykłady"
---
# Opis ujęcia (prompt)

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy z idei klipu trzeba zrobić tekst dla `-p` albo gdy klip wyszedł statyczny, rozmyty lub zrobił coś innego niż trzeba. Koder tekstu to T5-XXL:
rozumie zwykłe zdania po angielsku, nie rozumie polskiego i nie wykonuje słów o jakości.

## Szkielet opisu

Jeden akapit, czas teraźniejszy, 3–5 zdań, w kolejności, w jakiej widz to zobaczy. Pierwsze zdanie to zdarzenie, nie styl.

| Zdanie | Treść | Przykład |
|---|---|---|
| 1 | kto lub co robi, w jakim miejscu | `A red fox walks slowly through a snowy birch forest at dawn.` |
| 2 | ruch kamery i kadr | `The camera tracks sideways at the height of the fox, keeping the whole animal in frame.` |
| 3 | światło, pora dnia, paleta | `Low golden sun behind the trees, long blue shadows on the snow.` |
| 4 | szczegóły drugiego planu i atmosfera | `Fine snow falls through the light.` |
| 5 (opcjonalnie) | wolna przestrzeń lub zakończenie | `The upper third of the frame stays open sky.` |

Do 200 słów; dłuższy opis nie poprawia wyniku. Opis w trybie obraz na wideo opisuje tylko to, co ma się zmienić od pierwszej klatki, nie powtarza obrazu.

## Słownik ruchu kamery (zapisy zalecane dla LTX-Video, ruch z przepisu sprawdzono tylko dla sunięcia w bok i zbliżenia)

| Chcesz | Napisz |
|---|---|
| sunięcie w bok równolegle do podmiotu | `the camera tracks sideways` |
| powolne zbliżenie | `the camera slowly pushes in toward` |
| oddalenie | `the camera slowly pulls back to reveal` |
| kamera nieruchoma | `static camera, locked-off shot` |
| lekkie unoszenie | `the camera rises slowly` |
| obrót wokół | `the camera orbits slowly around` |
| ruch z ręki | `handheld camera with gentle sway` |

Jedna instrukcja ruchu kamery na klip. Dwa ruchy naraz („zbliżenie i obrót”) kończą się zniekształceniem sceny.

## Opis czynności

- Czynność jedna, w czasie teraźniejszym ciągłym: `walks`, `turns its head`, `pours`, `opens the window`.
- Tempo słowem: `slowly`, `gently`, `at a steady pace`. Szybki ruch („runs”, „jumps”) daje rozmycie i szarpanie, a model nie ma tu rezerwy.
- Podmiot raz, z cechami, które mają zostać stałe (kolor, rozmiar, materiał): `a small brown wooden chair`. Cechy wymieniaj w tym samym zdaniu co podmiot.

## Ujemny opis (`-n`)

Dla modelu destylowanego (CFG 1) ujemny opis ma niewielki wpływ, ale nakładka go przekazuje; domyślny: `worst quality, blurry, distorted, jittery, watermark, text`.
Nie dopisuj tu elementów sceny („no people”), bo przy CFG 1 działa to słabo; zmień opis dodatni.

## Co zmierzono

Szablon wyżej, 512 × 320, 49 klatek, ziarno 1 (10.10.2026): lis idzie przez śnieg, kamera sunie wzdłuż brzóz, światło zgodne z opisem, ruch ciągły
(`assets/przyklady/plansza-lis-512.jpg`). Opis złożony z samych przymiotników stylu nie był porównywany na tym samym ziarnie; zasada „zdarzenie przed stylem” pochodzi z dokumentacji modelu.

## Błędy opisu

| Błąd | Skutek | Poprawka |
|---|---|---|
| lista przymiotników zamiast zdarzenia | statyczne ujęcie, drobny dryf | pierwsze zdanie o czynności |
| opis po polsku | losowa treść | po angielsku, nazwy własne bez odmiany |
| „4k, masterpiece, ultra detailed” | brak poprawy, czasem zmiana kompozycji | opisz światło i kadr |
| dwie postacie i dialog | zlane postacie | jedna postać, dialog dołóż w montażu |
| napis w scenie („a sign saying …”) | nieczytelne litery | napis w montażu |
| opis powtarza zdjęcie startowe | ruch słaby, bo model „zostaje” przy obrazie | opisz tylko ruch i zmianę |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ltx-video` · danaco-id-1271 · plik `references/prompty-wideo.md`
