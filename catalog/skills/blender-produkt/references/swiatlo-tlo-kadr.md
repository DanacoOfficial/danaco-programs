---
skill: blender-produkt
danaco-id: danaco-id-0008
program: blender-produkt
plik: references/swiatlo-tlo-kadr.md
temat: "Światło studyjne, tło bez horyzontu i kadr packshotu: proporcje świateł, wielkość źródła, ogniskowa, wypełnienie kadru"
---

# Światło, tło i kadr packshotu

## Kiedy czytać ten plik

Czytaj, gdy budujesz własną scenę produktową zamiast użyć `scripts/scena_produkt.py`, gdy wynik skryptu
wygląda płasko albo ma ostre cienie, gdy na tle widać linię załamania lub ciemny pas, albo gdy trzeba
dobrać ogniskową i odległość kamery tak, żeby produkt wypełniał kadr zgodnie z wymaganiem sklepu.
Wartości liczbowe pochodzą ze skryptu `scripts/scena_produkt.py` i z prób wykonanych na serwerze
1 i 2 października 2026.

## Spis treści

1. Układ trzech świateł
2. Wielkość źródła a miękkość cienia
3. Produkty błyszczące
4. Tło bez horyzontu
5. Ogniskowa i odległość kamery
6. Wypełnienie kadru
7. Wartości użyte w scenie wzorcowej

## 1. Układ trzech świateł

Dobry packshot ma bryłę, ale cienie nie są czarne. Dają to trzy światła powierzchniowe:

- **klucz** — główne światło, ustawione około 45° w bok i w górę względem osi kamery;
- **wypełnienie** — z drugiej strony niż klucz, z mocą równą jednej czwartej mocy klucza. Proporcja
  4:1 to około 2 EV różnicy między stroną oświetloną a cieniem;
- **kontra** — za produktem, odcina jego krawędź od tła i oddziela sylwetkę od podłoża.

Rig z dodatku `light_it_up` (operator `bpy.ops.light_it_up.split_light()`) jest światłem portretowym
o proporcji 1:∞, czyli bez wypełnienia. Daje efekt dramatyczny, rzadko odpowiedni do zdjęcia sklepowego.
Używaj go do ujęć wizerunkowych, a do katalogu trzech świateł 4:1.

## 2. Wielkość źródła a miękkość cienia

Wielkość źródła decyduje o miękkości cienia. Światło powierzchniowe większe niż produkt (na przykład
1,5–2,5 m przy produkcie o wysokości 1,4 m) daje miękkie przejścia tonalne. Małe źródło daje ostre
cienie i punktowe odblaski. Jeżeli cień kontaktowy pod produktem wygląda jak ostra kreska, zwiększ
parametr `size` światła `AREA`, a nie jego moc.

## 3. Produkty błyszczące

Szkło, lakier i metal pokazują w sobie źródła światła. Odblaski mają być długimi, czystymi pasami, więc
światło prostokątne wydłuż wzdłuż produktu, zamiast zostawiać przypadkowe plamy. Czarny metal oznacza brak otoczenia do odbicia: dodaj duże jasne
płaszczyzny albo HDRI świata (studyjne: pliki `*photostudio*` w zbiorze Poly Haven na serwerze).

## 4. Tło bez horyzontu

Tło ma być podłogą przechodzącą łukiem w ścianę. Dwie niepołączone płaszczyzny dają widoczną linię
załamania, a podłoga kończąca się w kadrze daje ciemny pas — oba błędy wystąpiły na próbie 1 października.
Skrypt `scena_produkt.py` (opcja `--tlo luk`) buduje dwa czworokąty, podłogę i ścianę, i nakłada
modyfikator `BEVEL`:

| Parametr modyfikatora | Wartość |
|---|---|
| szerokość (`width`) | 2,0 m |
| liczba segmentów (`segments`) | 24 |
| metoda ograniczenia (`limit_method`) | `ANGLE` |
| cieniowanie ścian | gładkie (`use_smooth`) |
| kolor tła | szary 0,8 w przestrzeni liniowej |

Dla tła przezroczystego (`--tlo przezroczyste`) skrypt dodaje płaszczyznę 12 × 12 m z właściwością
`is_shadow_catcher` i włącza `film_transparent`. Cień zapisuje się wtedy jako półprzezroczysta czerń
w kanale alfa, a produkt stoi na dowolnym tle dodanym później.

## 5. Ogniskowa i odległość kamery

Ogniskowa 70–105 mm (ekwiwalent pełnej klatki) daje produkt bez zniekształceń perspektywy. Szerokie
obiektywy, poniżej 50 mm, powiększają bliższą część opakowania i zniekształcają jego proporcje.
Skrypt domyślnie używa 85 mm (opcja `--ogniskowa`) i odległości 6,0 m (opcja `--odleglosc`).

## 6. Wypełnienie kadru

Sklepy internetowe oczekują produktu na około 85% wysokości kadru, wyśrodkowanego, w kadrze kwadratowym
o boku co najmniej 1600–2000 px. Wypełnienie jest w przybliżeniu odwrotnie proporcjonalne do odległości
kamery. Pomiar na scenie wzorcowej przy ogniskowej 85 mm: 57% przy 6,0 m i 96% przy 3,6 m. Nową
odległość oblicz ze wzoru:

```
nowa odległość ≈ stara odległość × obecne wypełnienie / docelowe wypełnienie
```

Przykład: wypełnienie 57% przy 6,0 m i cel 85% daje 6,0 × 57 / 85 ≈ 4,0 m. Tę wartość podaje przepis
z opcją `--odleglosc 4.0` w pliku `SKILL.md`. Wypełnienie mierz na renderze z tłem przezroczystym (polecenie
w `references/kontrola-jakosci.md`).

## 7. Wartości użyte w scenie wzorcowej

| Element | Położenie (x, y, z) w m | Moc [W] | Rozmiar [m] |
|---|---|---|---|
| klucz | (−2,5; −2,5; 3) | 400 | 1,5 |
| wypełnienie | (3; −2; 1,5) | 100 | 2,5 |
| kontra | (1,5; 3; 3) | 300 | 1,0 |

Wszystkie trzy światła mają ograniczenie `TRACK_TO` wycelowane w pusty obiekt `cel` na wysokości 0,7 m.
Kamera stoi w punkcie (0, −odległość, 1,3) i także śledzi `cel`. Produkt z pliku klienta jest skalowany
do wysokości 1,4 m i stawiany na podłodze, więc wartości z tabeli pasują bez zmian do dowolnego modelu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-produkt` · danaco-id-0008 · plik `references/swiatlo-tlo-kadr.md`
