---
skill: blender
danaco-id: danaco-id-0006
program: blender
plik: references/sample-budget.md
temat: "Budżet próbek Cycles na CPU z odszumianiem OIDN: czas i błąd na poziom, wybór liczby próbek"
---

# Budżet próbek: czas kontra jakość

**Kiedy czytać ten plik.** Przed każdą serią szkiców i przed finałem: ile próbek wystarczy, ile kosztuje
render i kiedy dalsze próbki nie poprawiają obrazu. Liczby pochodzą z pomiaru z 10.10.2026: scena puszki
(`scripts/ujecie.py`, trzypunktowe, HDRI, głębia ostrości f/8), 480 x 600 px, 8 wątków, serwer współdzielony.
Narzędzia pomiaru: `scripts/poziomy-probek.py` (jedna scena, kilka poziomów) i `scripts/porownaj-probki.py`.

## Pomiar

Wzorzec to 128 próbek z odszumianiem. Błąd to RMSE w skali 0-255 względem wzorca, a ostatnia kolumna to
odsetek pikseli różniących się o więcej niż 8 poziomów (to widać okiem w gładkich polach).

| Próbki | Odszumianie (OIDN) | Czas | RMSE | Piksele > 8 | Bez odszumiania: czas | RMSE | Piksele > 8 |
|---|---|---|---|---|---|---|---|
| 8 | tak | 2,3 s | 1,59 | 0,9% | 1,2 s | 15,9 | 63,9% |
| 16 | tak | 3,0 s | 1,30 | 0,5% | 2,1 s | 11,4 | 51,1% |
| 32 | tak | 4,8 s | 1,16 | 0,4% | 3,7 s | 8,0 | 34,3% |
| 64 | tak | 8,2 s | 0,97 | 0,2% | | | |
| 128 | tak (wzorzec) | 13,9 s | 0 | 0% | | | |

Wnioski:

1. **Odszumianie warte jest więcej niż ośmiokrotne zwiększenie próbek.** Obraz bez odszumiania przy 32
   próbkach (RMSE 8,0) jest gorszy niż odszumiony przy 8 próbkach (RMSE 1,6) i kosztuje więcej czasu.
   Zawsze włączaj OIDN (`scene.cycles.use_denoising = True`, `denoiser = "OPENIMAGEDENOISE"`).
2. **Czas rośnie liniowo z próbkami**, ale błąd maleje wolniej niż pierwiastek: z 32 do 128 próbek czas
   rośnie trzykrotnie, a RMSE spada z 1,16 do 0. Dla szkiców 16-32 próbki w pełni wystarczają do oceny idei,
   światła i kompozycji; różnica widoczna dopiero w drobnych odbiciach i szkle.
3. **Czas stały** (wczytanie sceny, budowa BVH, odszumianie) wynosi około 2 s i dominuje przy małych
   obrazach; szkic 480 x 600 przy 32 próbkach trwa 3-5 s, więc seria czterech wariantów to pół minuty.

## Reguła doboru

| Etap | Rozdzielczość | Próbki | Odszumianie | Po co |
|---|---|---|---|---|
| szkic idei | 480 x 600 | 16-32 | tak | porównanie wariantów (`scripts/warianty-ujec.sh`) |
| próba wybranego | 960 x 1200 | 64 | tak | kadr, ostrość, odbicia w 100% |
| finał packshotu | 1600 x 2000 i więcej | 128-256 | tak | oddanie; powyżej 256 zysk jest poniżej progu widzialności |
| szkło, woda, drobne zagłębienia | jak finał | 256-512 + `transmission_bounces` 10-12 | tak | szum w prześwitach nie znika od odszumiania |
| animacja (obrót) | 960 x 960 | 24-48 | tak | odszumianie wygładza szum między klatkami; migotanie oceń na sekwencji, nie na jednej klatce |

Czas finału szacujesz przed zajęciem serwera: czas szkicu razy iloraz liczby pikseli razy iloraz próbek
(czas stały około 2 s odejmij), potem dolicz 25% (`scripts/budzet-renderu.sh` robi to z krótkiego przebiegu).
Przykład: szkic 4,8 s (480 x 600, 32), finał 1600 x 2000 (11 razy więcej pikseli) przy 128 próbkach
(4 razy więcej): (4,8 - 2) x 11 x 4 + 2 = 125 s, z zapasem 25% około 2,5 minuty.

## Pułapki

- **Adaptacyjne próbkowanie** (`use_adaptive_sampling`) skraca render pustych obszarów (tło), ale wprowadza
  w pomiarze losowość czasu; do mierzenia poziomów wyłączaj (`poziomy-probek.py` robi to sam).
- **Odszumianie zmywa drobny tekst i fakturę.** Etykietę i znak ogląd w 100%; jeśli drobne napisy są
  rozmyte, podnieś próbki do 128 zamiast wyłączać OIDN.
- **Czas małych renderów zaniża finał** (stały narzut): licz według wzoru wyżej, nie mnożąc całego czasu.
- **Ciężki render naraz.** Na serwerze współdzielonym tylko przez `b8.sh` (wątki, `nice`, `timeout`).
- **Ten sam poziom szumu w serii.** Porównując warianty, trzymaj jedną liczbę próbek, inaczej różnicę
  szumu weźmiesz za różnicę światła.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `references/sample-budget.md`
