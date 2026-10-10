---
skill: refinemesh
danaco-id: danaco-id-0004
program: RefineMesh
plik: references/dobor-parametrow.md
temat: "Dobór parametrów RefineMesh do celu modelu: decymacja, skale, waga regularyzacji, pamięć i czas, zmierzone na zestawie próbnym"
---

# Dobór parametrów RefineMesh

## Kiedy czytać ten plik

Sięgnij po ten plik, zanim uruchomisz `RefineMesh` na własnym projekcie: tu jest tabela pomiarów
i przepisy na trzy typowe cele (podgląd, zbliżenie, druk) oraz sposób skalowania czasu na większy
zestaw zdjęć.

## Co robi każdy parametr

| Parametr | Efekt | Uwaga praktyczna |
|---|---|---|
| `--decimate` | liczba ścian przed dopasowaniem: `0` automatycznie (ok. 1/6), `1` bez decymacji, ułamek | zła decymacja przed dopasowaniem gubi detal, którego dopasowanie nie odtworzy |
| `--scales`, `--scale-step` | liczba skal od zmniejszonych zdjęć do pełnych | druga skala dodaje czas, nie zawsze jakość; na zdjęciach 480×360 trzy skale dały więcej szumu niż jedna |
| `--regularity-weight` | waga wygładzania wobec zgodności ze zdjęciami (domyślnie 0,2) | najsilniejsza dźwignia na gładkich powierzchniach bez faktury: 1–3 usuwa szum |
| `--rigidity-elasticity-ratio` | 0,9 domyślnie: sztywność przeważa nad sprężystością | zostaw, chyba że wynik „pęcznieje” |
| `--max-views` | liczba sąsiednich zdjęć do pary | więcej widoków to wolniej i stabilniej |
| `--resolution-level`, `--min-resolution` | zmniejszenie zdjęć | do pierwszej próby na dużych zdjęciach: poziom 1 |
| `--close-holes` | domykanie małych dziur przed pracą | 0 wyłącza; dla siatek szczelnych bez znaczenia |
| `--planar-vertex-ratio` | usuwanie wierzchołków z płaskich fragmentów | tylko do odchudzenia płaskich brył |
| `--max-threads` | limit wątków | zawsze podaj; domyślnie bierze wszystkie |

## Pomiary na zestawie próbnym

Zestaw `fotogrametria-proba/openmvs`: 36 zdjęć 480×360, siatka wejściowa 30 518 wierzchołków i 61 032 ściany
(statua z betonu, powierzchnie gładkie, mała faktura). Skrypt `porownaj-siatki.py` zmierzył odległość
do siatki wejściowej w procentach przekątnej; „kąt” to średni kąt między sąsiednimi ścianami (im większy,
tym bardziej szorstka powierzchnia, wejście: 2,76°). Czas przy czterech wątkach na obciążonym serwerze.

| Wariant | Ściany | Czas | Kąt | p99 odległości od wejścia | Wygląd |
|---|---|---|---|---|---|
| `--decimate 0` (domyślny) | 9 836 | 20 s | 7,9° | 2,25% | gładki, ale ubogi, płaskie zgrubienia |
| `--decimate 1 --scales 1` | 61 334 | 39 s | 5,4° | 1,58% | wyraźny szum „skórki pomarańczy” na brzuchu |
| `--decimate 1 --scales 3` | 61 696 | 28 s | 5,8° | 2,53% | szum jak wyżej |
| `--decimate 1 --scales 1 --regularity-weight 1` | 61 334 | 36 s | 3,3° | 1,51% | szum słabszy |
| `--decimate 1 --scales 1 --regularity-weight 3` | 61 334 | 43 s | 2,7° | 1,17% | czysta powierzchnia, detal zachowany |
| `--decimate 0.3 --scales 2 --regularity-weight 0.5` | 16 342 | 14 s | 5,7° | 1,98% | bryła czytelna, wygładzone krawędzie |

Wniosek: na zdjęciach o małej fakturze wartości domyślne nie poprawiają siatki, tylko ją zaszumiają;
podnieś `--regularity-weight` do 1–3 i oceń wynik obrazem (`references/ocena-wyniku.md`).

## Przepisy na cel

| Cel | Wywołanie |
|---|---|
| podgląd lub strona | pomiń RefineMesh; `ReconstructMesh --target-face-num 20000`, potem `TextureMesh` |
| zbliżenia, tekstura w wysokiej rozdzielczości | `--decimate 1 --scales 1 --regularity-weight 2`, potem odchudzenie PyMeshLab do 30% ścian (odległość 0,03% przekątnej) |
| druk 3D | `--decimate 1 --scales 1 --regularity-weight 3`, potem kontrola szczelności; szum na powierzchni drukuje się jako chropowatość |
| zdjęcia z dużą fakturą (kamień, tkanina) | domyślna waga 0,2 wystarcza; zwiększ `--scales` do 3 |
| bardzo duży projekt | `--resolution-level 1 --max-views 6`, jedna skala, a na końcu powtórka na pełnej rozdzielczości, jeśli zmiana jest widoczna |

## Czas i pamięć

Zestaw próbny: szczyt pamięci około 260 MB dla 61 tys. ścian i 36 zdjęć 0,16 Mpx. Czas rośnie z liczbą ścian,
liczbą zdjęć i rozdzielczością razem: zestaw 48 zdjęć 1200×900 trwał 236 s przy decymacji automatycznej,
czyli zdjęcia o 6 razy większej liczbie pikseli dały czas dłuższy o rząd wielkości. Szacuj z pierwszej próby na `--resolution-level 1`
i zostaw zapas 1,5×. Ustaw `LIMIT_S` w skrypcie `dopasuj-siatke.sh`: program potrafi się zawiesić po błędzie
ładowania zdjęcia, zamiast zakończyć się kodem błędu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `refinemesh` · danaco-id-0004 · plik `references/dobor-parametrow.md`
