---
skill: omnisvg
danaco-id: danaco-id-1303
program: omnisvg
plik: references/pomiary-i-granice.md
temat: "Pomiary omnisvg: opisy i obrazy na CPU (czas, pamięć, jakość kandydatów), porównanie z starvector i vtracer, ustawienia generowania i granice"
---
# Pomiary i granice

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dobierasz między `omnisvg`, `starvector` i `vtracer`, planujesz czas i pamięć generowania albo oceniasz, czy kolejny kandydat ma sens.

## Warunki pomiaru

11.10.2026, serwer współdzielony (load 17–29 z pracą innych sesji), 8 wątków, bfloat16, procesor z AVX-512 BF16. Model: OmniSVG1.1_4B z bazą Qwen2.5-VL-3B-Instruct. Wczytanie ok. 35 s przy każdym wywołaniu, pamięć szczytowa 16,2 GB. Kandydaci: 3 zachowane (model losuje 7). Ocena obrazów: render `rsvg-convert` w 256 px na białym tle, SSIM względem wzorca (`scripts/porownaj-z-wzorcem.py`).

## Opis na SVG

| Opis | Czas losowania 3 kandydatów | Ocena okiem |
|---|---|---|
| a simple flat icon of a house with a red roof | 117 s | kandydat 1: dom z czerwonym dachem i kominem; kandydat 3: dom z drzwiami; kandydat 2: granatowy blok (zepsuty) |
| a minimal logo of a blue gear | 93 s | kandydat 1: zębatka z ośmioma zębami i okręgiem w środku; kandydat 2: zębatka odkształcona; kandydat 3: koncentryczne koła |
| a circle with a white check mark inside | 21 s | trzy poprawne znaczniki w kole w różnych odcieniach szarości |

Ten sam opis domu z `--kandydaci 1` dał szary kształt V bez dachu i z nieprawidłową współrzędną początkową (`M40824 40824`): pojedynczy kandydat jest loterią, więc zawsze zbieraj trzech.

## Obraz na SVG

| Obraz | omnisvg: czas, SSIM kandydatów | elementy i rozmiar | starvector | vtracer `--kolory 4` |
|---|---|---|---|---|
| łuk z kropką (czarny) | 42 s; 0,999, 0,999, 0,999 | 2 elementy, 531 B | 0,991 (73 s) | 0,937 (2225 B) |
| znacznik wyboru w kole | 71 s; 0,977, 0,921, 0,974 | 1 ścieżka, 425–552 B | 0,945 (129 s) | 0,983 (2268 B) |
| łuk z blokiem u dołu (zielony) | 452 s; 0,599, 0,649, 0,690 | 2–4 elementy, 1003–12 550 B | 1,000 (76 s) | 0,985 (1985 B) |
| lista (kółko i trzy belki) | 221 s; 0,947, 0,701, 0,866 | 5–17 elementów, 1746–5782 B | zepsute (571 s) | 0,965 (4028 B) |
| pełny niebieski kwadrat | 81 s; trzy puste kandydaty (`empty_image`), kod 1 | — | 1,000 (26 s) | 1,000 (340 B) |

Wniosek: dla obrazu z jednym kształtem omnisvg daje SVG równie wierne jak vtracer albo wierniejsze, w 2–5 razy mniejszym pliku; dla łuku z blokiem (dwa kształty, wycięcie) model pomylił proporcje i kolor we wszystkich trzech kandydatach, a starvector i vtracer poradziły sobie lepiej; przy liście z kółkiem i trzema belkami, której starvector nie ukończył, najlepszy kandydat omnisvg (0,947) zbliżył się do vtracer (0,965) w 2,3 razy mniejszym pliku, lecz dwóch pozostałych nie dało się użyć. Obraz o jednolitym kolorze bez konturu daje puste kandydaty.

Kandydaci dla obrazu mają niską temperaturę (0,3), więc bywają niemal identyczni; dla obrazu o jednym kształcie wystarczy `--kandydaci 2`.

## Ustawienia generowania

- Opis: temperatura 0,5, top-p 0,88, top-k 50, kara za powtórzenia 1,05 (model ikon); ilustracje 0,6, 0,90, 60, 1,03. Obraz: 0,3, 0,90, 50, 1,05. To wartości z `config.yaml` programu.
- Model losuje o 4 sekwencje więcej, niż prosisz (`--kandydaci`), i odrzuca puste obrazy; czas rośnie więc z liczbą kandydatów wolniej niż liniowo.
- Przy opisie typu ilustracja (słowa scene, house, person) model pisze dłuższe SVG i liczy dłużej; słowa icon i logo zostają przy modelu ikon.
- `inference.py` wywołuje `resize_token_embeddings` z domyślnym uśrednianiem; w środowisku programu ta linia ma `mean_resizing=False`, co skraca wczytanie z ok. 6 minut do 35 s i nie zmienia wag (wczytywane zaraz po tym z punktu kontrolnego).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `omnisvg` · danaco-id-1303 · plik `references/pomiary-i-granice.md`
