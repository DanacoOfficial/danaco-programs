---
skill: sam3
danaco-id: danaco-id-1167
program: sam3
plik: references/prompty-i-modele.md
temat: "sam3 na zdjęciu: punkty dodatnie i ujemne, ramka, kandydatki masek, wybór modelu EdgeTAM albo SAM 2.1, ocena iou, kody wyjścia"
---

# Prompty i modele

## Kiedy czytać ten plik

Czytaj, gdy maska obiektu na zdjęciu (albo na pierwszej klatce filmu) wychodzi niepełna, za duża lub pusta, gdy
wybierasz model albo gdy program kończy się kodem 1 lub 2. Pomiary: obraz `cat.jpg` (1200x1198), `-t 4`, 10.10.2026.

## 1. Zasady promptów

Współrzędne podajesz w pikselach oryginału (lewy górny róg to 0,0). Sprawdź wymiary przed pierwszym punktem:
program nie sprawdza zakresu (punkt `5000,5000` poza kadrem dał maskę `iou=0.693 area=39.1%` i kod 0).

| Prompt | Wynik na kocie (EdgeTAM) | Wniosek |
|---|---|---|
| `--point 600,600` | `iou=0.784 area=47.7%` | jedno kliknięcie często daje niepełną maskę |
| dwa punkty na głowie i tułowiu | `iou=0.973 area=56.3%` | rozrzuć punkty dodatnie po różnych częściach obiektu |
| punkt dodatni + `--neg 600,300` (czoło kota) | `iou=0.079 area=0.3%` | punkt ujemny na obiekcie niszczy maskę |
| punkt dodatni + `--neg 60,700` (grzbiet) | `iou=0.595 area=14.6%` | punkt ujemny na futrze obcina maskę |
| `--box 300,300,900,900` (przecina obiekt) | `iou=0.570 area=5.5%` | ramka przecinająca obiekt ogranicza maskę do fragmentu |
| `--box 50,50,1150,1150` (z zapasem) | `iou=0.743 area=46.5%` | ramka obejmuje cały obiekt |
| `--point 600,600 --multimask` | `iou` 0,913 / 0,503 / 0,030 | trzy kandydatki: cały obiekt, część, detal |

- `--neg` mówi „to nie jest obiekt”: stawiaj go wyłącznie na tle, które maska błędnie obejmuje (podłoga, sąsiedni przedmiot).
- Z `--multimask` bierz maskę o najwyższym `iou`, a nie pierwszy plik; stdout daje `ścieżka iou=… area=…` dla każdej maski.
- `iou` poniżej ok. 0,8 zwykle oznacza dziury lub fragment obiektu: dołóż punkty, zamień ramkę na szerszą albo przełącz model.
- Podgląd `--overlay podglad.png` pokazuje maskę na czerwono; oglądaj go, bo `iou` jest szacunkiem modelu, nie prawdą.

## 2. Modele

| Model | Plik | Obraz 1200x1198, 1 punkt | Film 320x240, 5 klatek | Kiedy |
|---|---|---|---|---|
| EdgeTAM f16 (29 MB) | `…/modele/wideo/sam3/edgetam_f16.ggml` | 1,3–3,7 s, ok. 440 MB, `iou=0.784` | ok. 4–5 s na klatkę przy obciążonym serwerze; klatka 0 z przeciekiem na tło (ramka 101x75 zamiast 70x70) | długie filmy, szybkie próby |
| SAM 2.1 Hiera Tiny f16 (79 MB) | `…/sam2.1_hiera_tiny_f16.ggml` | 2,8 s, ok. 800 MB, `iou=0.990` | wolniejszy (2,4–3,4 s na klatkę przy dobrym stanie serwera, 44 s na 5 klatek przy obciążeniu), klatka 0 dokładna (70x70) | gdy liczy się krawędź maski |

Czas modelu zależy od obciążenia serwera; rozdzielczość źródła prawie go nie zmienia (obraz skalowany do 1024 px).
Przy współdzielonym serwerze używaj `-t 4`–`-t 8` i `nice -n 10` (domyślnie program zajmuje wszystkie rdzenie).

Modelu SAM 3 z promptem tekstowym („każdy kot”) na serwerze nie ma: biblioteka go obsługuje, ale w katalogu modeli leżą
tylko EdgeTAM i SAM 2.1. Maska jednego obiektu wskazanego punktem lub ramką to jedyny tryb dostępny dziś.

## 3. Kilka obiektów

`sam3` śledzi jeden obiekt na przebieg. Kilka obiektów to kilka przebiegów z różnymi punktami i suma masek
(maksimum po pikselach; w Pythonie `np.maximum(maska_a, maska_b)`).

## 4. Wycięcie obiektu ze zdjęcia

```bash
python-dane $SKILL_DIR/scripts/wytnij-obiekt.py zdjecie.jpg mask.png obiekt.png --piorko 2 --zwez 1
```

Maska ma twarde krawędzie 0/255. `--piorko 2` rozmywa je na 2 piksele (miękkie przejście na nowym tle), `--zwez 1` zwęża
maskę o piksel, gdy wychodzi poza obiekt (obwódka tła). Maska i zdjęcie muszą mieć ten sam rozmiar. Do automatycznego
usunięcia tła bez wskazywania obiektu służą `rembg` i `transparent-background`; do włosów i futra z trimapy `pymatting`.

## 5. Kody wyjścia i komunikaty

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `give at least one --point or a --box`, kod 1 | brak promptu | dodaj `--point X,Y` albo `--box` |
| `bad point, use X,Y` | zły zapis współrzędnych | liczby przecinkiem, bez spacji |
| `cannot load model`, kod 1 | zła ścieżka modelu | pełna ścieżka z `/danaco-nexus/danaco-programs/modele/wideo/sam3/` |
| `no mask found`, kod 2 | model nie znalazł obiektu | inny punkt, ramka, drugi model |
| maska prawie pusta po `--neg` | punkt ujemny na obiekcie | `--neg` tylko na tle |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sam3` · danaco-id-1167 · plik `references/prompty-i-modele.md`
