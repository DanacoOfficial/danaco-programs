---
skill: blender
danaco-id: danaco-id-0006
program: blender
plik: references/lighting-and-camera.md
temat: "Światło trójpunktowe, twarde i okno, HDRI, kamera, ogniskowa i głębia ostrości z liczbami"
---

# Światło i kamera

**Kiedy czytać ten plik.** Gdy dobierasz światło do idei ujęcia, ustawiasz kamerę albo render wychodzi
płasko, z czarnymi odbiciami, z cieniem w złym miejscu lub z nieostrym produktem. Parametry odpowiadają
opcjom `scripts/ujecie.py`.

## Trzy rodziny światła

| Rodzina (`--swiatlo`) | Budowa w scenie | Charakter | Użyj, gdy |
|---|---|---|---|
| `trzypunktowe` | klucz Area 1,2R x 1,6R z lewej-góry-przodu, wypełnienie Area ok. 25% klucza z prawej, kontra Area wąska z tyłu (R to największy wymiar produktu) | miękkie cienie, czytelna etykieta, krawędź oddzielona od tła | katalog, sklep, porównania wariantów |
| `twarde` | Sun o tarczy 1,2° plus wypełnienie 6% klucza i słaba kontra | ostry cień kierunkowy, wysoki kontrast, kolor tła „gra” | plakat, kampania, produkt o prostej bryle |
| `okno` | Sun o tarczy 2,5° przez 7 pionowych szprosów (niewidocznych dla kamery i odbić) plus duże wypełnienie 22% | pasy światła i cienia na blacie, naturalny nastrój | lifestyle, żywność, kosmetyki |

Miękkość cienia zależy od **rozmiaru źródła względem produktu**, nie od mocy. Źródło tak duże jak
produkt (trzypunktowe) daje półcień szerokości rzędu centymetra; źródło o tarczy 1° daje krawędź
cienia ostrą jak brzytwa. Moc ustawia ekspozycję, więc zmieniasz ją dopiero po rozmiarze.

Stosunek klucza do wypełnienia: 2:1 płasko (e-commerce), 4:1 katalog, 8:1 dramatycznie, ponad 12:1
poster z czarnym cieniem (`twarde`: 16:1). Cień, który ma być czarny, wymaga zgaszonego wypełnienia
i słabego HDRI (`--hdri-energia 0.15`), inaczej HDRI wypełnia cienie i poster robi się miękki.

## HDRI: odbicia, nie światło

HDRI daje metalowi i szkłu coś do odbicia. Bez niego aluminium jest czarne. Siła 0,3–0,4 przy
świetle kluczowym, 0,1–0,15 przy `twarde`. Wybór:

| Cel | HDRI z `polyhaven-hdri-pelne` |
|---|---|
| neutralne studio, miękkie odbicia | `studio_small_08`, `white_studio_02`, `brown_photostudio_02` |
| chłodny, techniczny połysk | `blue_photo_studio`, `art_studio` |
| ciepłe wnętrze, drewno | `brown_photostudio_04`, `brown_photostudio_06` |

Pasek odbity w puszce czy butelce jest „podpisem” fotografa: dobry pasek to jeden jasny prostokąt
wzdłuż brzegu bryły, nie szum z całego nieba. Jeśli odbicie jest brzydkie, obróć produkt (`--kat`)
albo dodaj blendę Area widoczną tylko w odbiciach (`references/mockups.md`, sekcja 3).

## Kamera: ogniskowa i kadr

| Ogniskowa | Efekt | Do czego |
|---|---|---|
| 35–50 mm | perspektywa wyraźna, produkt „rośnie” ku kamerze | wnętrza, ujęcia środowiskowe, świadomie |
| 70–100 mm | proporcje naturalne, tło lekko sprasowane | podstawa packshotu |
| 135–200 mm | silne sprasowanie, bardzo płytka głębia | detal, makro, hero z oddaleniem |

Reguła kadru: produkt zajmuje 55–75% wysokości kadru portretowego (`--margines` 1,35–1,8), a
**miejsce na tekst** wyznaczasz `--przesuniecie` i `--margines`, zanim zlecisz grafikę. Elewacja
kamery: 5–12° „portret produktu”, 25–35° „na stole”, 60–90° flat lay. Linie pionowe butelki zbiegają się
przy elewacji powyżej 15° i krótkiej ogniskowej; przy 85 mm i więcej zbiegi są niewidoczne.

## Głębia ostrości: liczysz, nie zgadujesz

Całkowita głębia ostrości `GO ≈ 2 · N · c · u² / f²` (N przysłona, c = 0,03 mm krążek rozmycia dla
sensora 36 mm, u odległość od produktu, f ogniskowa), wszystko w tych samych jednostkach.

| Ogniskowa | Odległość | f/4 | f/8 | f/16 |
|---|---|---|---|---|
| 85 mm | 0,6 m | 12 mm | 24 mm | 48 mm |
| 85 mm | 1,0 m | 33 mm | 67 mm | 133 mm |
| 50 mm | 0,5 m | 24 mm | 48 mm | 96 mm |

Wniosek, który zaskakuje agentów: puszka (Ø 66 mm, wysokość 122 mm) fotografowana z 85 mm z odległości
0,6 m przy f/8 jest ostra na pasie 24 mm; góra i dół są już miękkie. Do packshotu całej bryły potrzebne
jest f/16 albo większa odległość i dłuższa ogniskowa. Płytka głębia jest świadomym środkiem tylko w
detalu i ujęciach lifestyle, gdy ostrość leży na znaku. Zawsze ustawiaj ostrość na znaku lub etykiecie
(`focus_distance`), nie na środku bryły. Cycles liczy rozmycie fizycznie i drogo: przy małej przysłonie
rośnie szum, więc przy f/4 i niżej daj więcej próbek (`references/sample-budget.md`).

## Spis kontrolny światła i kamery

1. Cień pada tam, gdzie chcesz go mieć w kadrze (pod produktem i w stronę tła), a nie na etykietę.
2. Etykieta czytelna: kontrast tekstu z tłem etykiety nie spadł po AgX (oglądasz render w 100%).
3. Odbicia: jeden czytelny pasek, bez czarnych pól i bez przepaleń.
4. Ostrość na znaku; reszta świadomie.
5. Przepalone poniżej 0,5% pikseli (`scripts/pomiar-ujecia.py`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `references/lighting-and-camera.md`
