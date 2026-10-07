---
skill: blender-produkt
danaco-id: danaco-id-0008
program: blender-produkt
plik: references/swiatlo-tlo-kadr.md
temat: "Światło studyjne, tło bez horyzontu, ogniskowa i wypełnienie kadru w packshocie"
---

# Światło, tło i kadr w packshocie

## Kiedy czytać ten plik

Czytaj go, gdy ustawiasz oświetlenie sceny produktowej, projektujesz tło, dobierasz ogniskową i odległość
kamery albo gdy gotowy render ma płaski, zbyt ciemny lub nienaturalny wygląd. Wartości liczbowe pochodzą
z `scripts/scena-produkt.py` i z pomiarów wykonanych 01–02.10.2026 na Blenderze 5.2.1.

## Światło: trzy źródła powierzchniowe

Skrypt `scena-produkt.py` stawia trzy światła typu `AREA`, każde skierowane na punkt `cel` położony na
połowie wysokości produktu (0,7 m) przez ograniczenie `TRACK_TO`.

| Światło | Pozycja (x, y, z) w metrach | Moc | Rozmiar | Rola |
|---|---|---|---|---|
| klucz | (−2,5; −2,5; 3) | 400 | 1,5 | główne światło: 45° z boku i z góry, buduje bryłę |
| wypełnienie | (3; −2; 1,5) | 100 | 2,5 | z drugiej strony; 1/4 mocy klucza, czyli proporcja 4:1 (około 2 EV) |
| kontra | (1,5; 3; 3) | 300 | 1,0 | zza produktu; odcina krawędź produktu od tła |

Dlaczego tak:

- **Klucz pod kątem 45° w bok i w górę** daje czytelny kierunek cienia i modelunek bryły. Światło prosto
  z przodu spłaszcza produkt.
- **Wypełnienie w proporcji 4:1** (około 2 EV słabsze od klucza) zostawia produktowi bryłę, a jednocześnie
  nie pozwala, by cienie były czarne. Gdyby wypełnienia nie było, cienie po stronie odwróconej od klucza
  utonęłyby w czerni.
- **Kontra** oddziela sylwetkę od tła. Bez niej jasny produkt na jasnym tle traci krawędź.
- **Wielkość źródła decyduje o miękkości cienia.** Światło powierzchniowe większe niż produkt (na przykład
  1,5–2,5 m przy produkcie 1,4 m) daje miękkie przejścia. Małe źródło daje ostre cienie i punktowe
  odblaski. Dlatego wypełnienie ma największy rozmiar (2,5), a kontra najmniejszy (1,0): kontra ma tylko
  zarysować krawędź.

### Rig z dodatku a własne światło

Dodatek `light_it_up` (operator `bpy.ops.light_it_up.split_light()`) tworzy dwa światła portretowe w
proporcji 1:∞, czyli bez wypełnienia. Daje to efekt dramatyczny, o wysokim kontraście. Do packshotu
sklepowego rzadko się nadaje; użyj go do ujęć wizerunkowych. Operator celuje w aktywny obiekt, więc przed
wywołaniem ustaw `bpy.context.view_layer.objects.active`. Pozostałe zestawy świateł (`Quick_Studio_Light`,
`rolllux`) opisuje `references/dodatki.md`.

### Produkty błyszczące

Szkło, lakier i metal pokazują w sobie źródła światła. Odblaski powinny być długimi, czystymi pasami, a nie
przypadkowymi plamami. W praktyce: światło prostokątne, wydłużone wzdłuż produktu. Przy metalu bez
otoczenia do odbicia wynik jest czarny; potrzebne jest HDRI świata albo duże jasne płaszczyzny. HDRI
studyjne leżą w `zasoby/media/blender/polyhaven-hdri-pelne` (pliki `*photostudio*`).

## Tło bez horyzontu

Wybór `--tlo luk` buduje tło z dwóch płaszczyzn, podłogi i ściany, połączonych modyfikatorem Bevel:

| Parametr Bevel | Wartość | Skutek |
|---|---|---|
| `width` | 2,0 m | szeroki łuk, brak widocznej linii załamania |
| `segments` | 24 | gładkie przejście bez fasetek |
| `limit_method` | `ANGLE` | zaokrągla tylko ostrą krawędź między podłogą a ścianą |

Siatka obejmuje punkty od −6 do 6 m w osi x, od −6 do 3 m w osi y i do 6 m wysokości. Wszystkie ściany mają
cieniowanie gładkie, a materiał to szary o wartości 0,8 (`Base Color` 0,8 0,8 0,8).

Dlaczego łuk: płaska podłoga stykająca się ze ścianą daje widoczną linię załamania. Płaszczyzna podłogi
kończąca się w kadrze daje ciemny pas na dole. Oba błędy widać było na próbie z 01.10.2026. Przy obu
naprawa to łuk i podłoga większa niż kadr.

### Tło przezroczyste

Wybór `--tlo przezroczyste` zamiast tła dodaje płaszczyznę 12 m z włączonym `is_shadow_catcher` i ustawia
`film_transparent`. Cień kontaktowy zapisuje się jako półprzezroczysta czerń w kanale alfa. W próbie średnia
alfa wyniosła 0,17 przy produkcie zajmującym około 45% kadru. Po spłaszczeniu na białym tle tło ma dokładnie
#FFFFFF, co jest wymogiem wielu sklepów i czego nie da się łatwo uzyskać szarym tłem z łukiem. Wypełnienie
kadru z takiego pliku mierzysz kanałem alfa (polecenie w `references/kontrola-jakosci.md`).

Cień pod produktem jest ważny, bo bez niego produkt wygląda, jakby lewitował. Cień kontaktowy daje światło
klucza z góry i podłoga albo łapacz cieni.

## Kamera: ogniskowa i odległość

- **Ogniskowa 70–105 mm** (ekwiwalent pełnej klatki). Produkt jest wtedy bez zniekształceń perspektywy.
  Szerokie obiektywy poniżej 50 mm powiększają bliższą część opakowania, więc opakowanie wygląda na
  wydęte. Skrypt domyślnie używa 85 mm (opcja `--ogniskowa`).
- **Kadr kwadratowy**, bok co najmniej 1600–2000 px dla wyniku sklepowego (opcja `--rozdz`; skrypt ustawia
  jednakową szerokość i wysokość).
- **Wypełnienie kadru**: sklepy internetowe oczekują produktu na około 85% wysokości kadru, wyśrodkowanego.
  Skrypt umieszcza kamerę na wysokości 1,3 m w odległości `--odleglosc` (domyślnie 6,0 m) od produktu.

### Dobór odległości

Wypełnienie kadru jest w przybliżeniu odwrotnie proporcjonalne do odległości kamery. Pomiar dla ogniskowej
85 mm i produktu 1,4 m: 57% wysokości kadru przy 6,0 m, 96% przy 3,6 m. Wzór na korektę:

nowa odległość ≈ stara odległość × obecne wypełnienie / docelowe wypełnienie

Przykład z pomiaru: przy 6,0 m wypełnienie 57%, cel 85%, więc 6,0 × 57 / 85 ≈ 4,0 m. Stąd w przepisie
sklepowym `--odleglosc 4.0`. Po zmianie odległości zawsze zmierz wypełnienie jeszcze raz, bo wzór jest
przybliżeniem.

## Skala i posadzenie modelu klienta

Dla `--model` skrypt importuje plik (`.glb` i `.gltf` przez import glTF, `.obj` i `.stl` przez import
Blendera), zbiera siatki z zaznaczenia, tworzy pusty obiekt `produkt` jako rodzica i oblicza wysokość z
wierzchołków w przestrzeni świata. Skaluje model tak, aby miał 1,4 m, a dolny punkt trafia na podłogę
(`location.z = -zmin * skala`). Dlatego oświetlenie i odległość kamery nie zależą od jednostek modelu
klienta. Model bez siatek (same krzywe lub puste obiekty) nie zostanie wczytany do sceny, bo skrypt bierze
tylko obiekty typu `MESH`.

Do renderu podawaj model nieskompresowany. Wersja po `gltf-transform optimize` ma zmniejszoną siatkę i
tekstury, co służy przesyłowi w WWW, a w renderze tylko obniża jakość.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-produkt` · danaco-id-0008 · plik `references/swiatlo-tlo-kadr.md`
