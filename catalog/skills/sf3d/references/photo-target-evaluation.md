---
skill: sf3d
danaco-id: danaco-id-1277
program: sf3d
plik: references/photo-target-evaluation.md
temat: "Cel modelu 3D z kolorem, przygotowanie zdjęcia dla sf3d, kryteria oceny, porównanie z hunyuan3d i TripoSR, zmierzone czasy i rozmiary"
---
# Cel, zdjęcie i ocena

## Kiedy czytać ten plik

Sięgnij po ten plik przed pierwszym modelem z `sf3d` i wtedy, gdy wynik budzi wątpliwości: tekstura wygląda dziwnie, tył modelu nie pasuje do przodu albo trzeba wybrać między `sf3d`,
`hunyuan3d` i TripoSR. Ogólną metodę szukania idei opisuje skill `myslenie-koncepcyjne`.

## Najpierw cel, potem zdjęcie

| Cel | Czego oczekiwać od `sf3d` | Decyzja |
|---|---|---|
| podgląd produktu na stronie lub w konfiguratorze | lekki model z kolorem, 10 tys. wierzchołków | `sf3d`, potem kompresja |
| obiekt do sceny w Blenderze | kształt z kolorem, materiał do poprawy | `sf3d`, materiały w Blenderze |
| wierna geometria, druk 3D | za mało detalu | `hunyuan3d` |
| maskotka marki z własnym charakterem | kolor i kształt wynikają ze zdjęcia, nie z idei | najpierw obraz wejściowy (idea w obrazie), dopiero potem `sf3d` |

Kierunki różniące się ideą należą do obrazu wejściowego, nie do ustawień: model odtwarza to, co widzi. Dla maskotki przygotuj cztery obrazy o różnych myślach (ciepło, rzemiosło, zabawa,
energia), oceń je jako obrazy, i dopiero wybrany zamień na model. Banały do ominięcia: postać w pozie A albo T, robot z okrągłymi oczami i antenkami, lewitujący obiekt bez podstawy.

## Zdjęcie

| Element | Zasada | Powód |
|---|---|---|
| widok | z przodu, lekko z góry, cały obiekt w kadrze | model zgaduje pozostałe strony |
| światło | miękkie, równe | odblask i cień zostają w teksturze koloru |
| tło | jednolite, wycięte `rembg` (`-m isnet-general-use`) | alfa określa sylwetkę |
| błyszczące i przezroczyste | unikaj | materiał PBR szacowany z jednego obrazu bywa błędny (robot wyszedł metalowy) |
| kilka obiektów | unikaj | rozproszone składowe |

Program sam wyśrodkowuje obiekt i skaluje go do 85% kadru (`--proporcja-obiektu`).

## Kryteria oceny

1. `python-3d scripts/kontrola-modelu.py model.glb`: werdykt OK (jest tekstura, jedna duża składowa); `szczelna: tak` dla modeli do operacji logicznych.
2. Obejrzyj model z czterech stron (`f3d --output=... --camera-azimuth-angle=KĄT`): przód zgodny ze zdjęciem, tył spójny z przodem, bez pływających plam koloru.
3. Odblaski w teksturze: jeśli odblask zdjęcia „przykleił się” do powierzchni, powtórz ze zdjęciem w miękkim świetle.
4. Cienkie elementy: jeśli nogi, anteny i skrzydła są zniekształcone, to granica siatki 10 tys. wierzchołków; użyj `hunyuan3d` dla geometrii.

## Porównanie na jednym zdjęciu (krzesło, 4 wątki, ten sam serwer; `assets/przyklady/porownanie-krzeslo.jpg`)

| Program | Czas | Wynik |
|---|---|---|
| `sf3d` | 91 s generowanie + 72 s wczytanie | 10 tys. wierzchołków, UV, tekstura 1024 × 1024, szczelna, nogi i oparcie czytelne, kolor ze zdjęcia |
| `hunyuan3d` | 238 s + 26 s | 140 tys. wierzchołków, szczelna, najlepszy detal (guziki, nogi), bez koloru |
| TripoSR (`python-3d`) | ok. 80 s | zlana bryła, wypełnione przestrzenie, kolor wierzchołków |

`sf3d` jest lepszy od TripoSR w geometrii i w kolorze na tym zdjęciu, a od `hunyuan3d` gorszy w geometrii i lepszy w kolorze i rozmiarze.

## Zmierzone (10.10.2026, 4 wątki, serwer obciążony 200–300)

| Obiekt | Wczytanie | Generowanie | Pamięć | Plik GLB |
|---|---|---|---|---|
| krzesło | 72 s | 91 s | 11,1 GB | 0,8 MB |
| robot | 27 s | 317 s | 10,0 GB | 1,3 MB |
| flamingi | 36 s | 700 s | 9,6 GB | 0,65 MB |

Rozrzut czasu pochodzi z obciążenia serwera (równolegle liczyły się inne modele), nie z obiektu. Opcje `--remesh triangle` i `--remesh quad` (przebudowa siatki) są w programie, ale nie były mierzone.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sf3d` · danaco-id-1277 · plik `references/photo-target-evaluation.md`
