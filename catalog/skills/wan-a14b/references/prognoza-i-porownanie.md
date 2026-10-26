---
skill: wan-a14b
danaco-id: danaco-id-1304
program: wan-a14b
plik: references/prognoza-i-porownanie.md
temat: "Prognoza czasu i pamięci wan-a14b (niezmierzona), zmierzeni sąsiedzi fastwan i ltx-video oraz lista pomiarów do wykonania przy pierwszym klipie"
---
# Prognoza i porównanie

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy planujesz czas i pamięć klipu `wan-a14b`, wybierasz między nim a `fastwan` i `ltx-video` albo uruchamiasz pierwszy klip i chcesz zapisać pomiary.

## Stan wiedzy

Generowania `wan-a14b` na tym serwerze nie uruchamiano: instalacja przebiegła bez próby (decyzja właściciela z 11.10.2026). Sprawdzono statycznie nakładkę, komplet plików modelu i odrzucenie błędnego wywołania.
Poniższe liczby są prognozą z audytu z 10.10.2026, wyliczoną z rozmiaru modeli i pomiarów sąsiadów, a nie wynikiem uruchomienia.

## Prognoza (niezmierzona)

| Wariant | Prognoza | Uwagi |
|---|---|---|
| 4 kroki na eksperta z LoRA lightx2v, 480 × 832, 33 klatki | 1–1,5 h | ustawienie polecenia; domyślny kadr polecenia 512 × 320 ma mniej pikseli, więc czas powinien być niższy |
| bez destylacji (20 kroków, CFG 3,5) | 4–7 h | granica 8 h; nie jest ustawieniem polecenia |
| pamięć | 30–40 GB | dwa modele GGUF po 9,6 GB, enkoder umt5-xxl 6,0 GB, VAE 0,25 GB i bufory |

## Zmierzeni sąsiedzi (z paczek `fastwan` i `ltx-video`, 10.10.2026, 16 wątków)

| Program | Klip | Czas | Pamięć |
|---|---|---|---|
| `fastwan` (Wan 2.2 TI2V 5B, 3 kroki) | 352 × 640, 17 klatek | 185 s | 23,5 GB |
| `ltx-video` (LTX-Video 2B, 8 kroków) | 512 × 320, 49 klatek | 142 s przy małym obciążeniu, 1455 s przy obciążeniu 100–300 | 18,7 GB |

## Co zmierzyć przy pierwszym klipie

1. Czas całości i pamięć szczytową: `/usr/bin/time -v wan-a14b … -v`; opcja `-v` wypisuje czas każdego kroku obu ekspertów, a dziennik pokazuje, ile trwa wczytanie, próbkowanie i dekodowanie VAE.
2. Kontrolę klipu: `scripts/kontrola-klipu.sh klip.webm` (liczba klatek, ruch, skoki jasności, werdykt).
3. Ocenę okiem: `scripts/plansza-klatek.sh klip.webm plansza.jpg 6 3 384` i obejrzenie planszy narzędziem Read; porównaj z klipem `fastwan` na tym samym opisie.
4. Wynik zapisz w tym pliku w tabeli „Zmierzeni”, a prognozę z tej paczki zastąp liczbami z pomiaru.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wan-a14b` · danaco-id-1304 · plik `references/prognoza-i-porownanie.md`
