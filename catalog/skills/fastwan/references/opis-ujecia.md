---
skill: fastwan
danaco-id: danaco-id-1129
program: fastwan
plik: references/opis-ujecia.md
temat: "Opis ujęcia po angielsku, ruch kamery, zdjęcie startowe, ziarno, sklejanie ujęć i płynność"
---

# Opis ujęcia i zdjęcie startowe

## Kiedy czytać ten plik

Czytaj przed pierwszym ujęciem z nowym tematem, gdy wynik wygląda jak nieruchome zdjęcie, gdy twarz odpływa od
zdjęcia startowego albo gdy z kilku ujęć ma powstać jedna sekwencja.

## Budowa opisu

Opis to jedno–trzy zdania po angielsku w kolejności: **podmiot i kadr → ruch → światło i nastrój**.

| Część | Przykład | Czego unikać |
|---|---|---|
| podmiot i kadr | `close-up of a ceramic cup on a wooden table` | listy przymiotników bez podmiotu |
| ruch | `steam rises slowly`, `the camera pushes in slightly`, `she turns her head to the left` | `subtle motion` bez nazwy ruchu |
| światło | `soft window light from the left, warm tones` | sprzecznych źródeł światła |

Zasady sprawdzone w próbach:

- Nazwij ruch czasownikiem i kierunkiem (`turns her head to the left`, `pans right`). Samo `calm, subtle motion`
  daje klatki prawie identyczne ze zdjęciem.
- Jedno ujęcie — jeden ruch. Opis „kamera okrąża postać, która macha, a w tle zapala się światło” kończy
  się rozmyciem.
- Nie żądaj tekstu, logo ani szczegółu dłoni; napisy dodaj później `ffmpeg` (`drawtext` z krojem z `assets/kroje`).
- Przy zdjęciu startowym opisz **zmianę**, nie to, co już widać; opis tego, co na zdjęciu, nie wnosi ruchu.

## Zdjęcie startowe (`-i`)

- Proporcje zdjęcia i `-W`/`-H` powinny się zgadzać; obraz jest dopasowywany do rozmiaru wyniku, więc zdjęcie
  poziome w kadrze pionowym zostanie zniekształcone lub przycięte. Przytnij je wcześniej `ffmpeg -vf crop`.
- Zdjęcie malarskie i ilustracja zachowują paletę i tożsamość najlepiej (384×384, 5 klatek: ta sama dziewczyna,
  ta sama paleta, głowa lekko obrócona).
- W dłuższym ujęciu twarz stopniowo odpływa od zdjęcia; 17 klatek to bezpieczna granica dla portretu.

## Ziarno i powtarzalność

Ten sam opis, rozmiar, liczba klatek i `--seed` dają ten sam film. Do porównania opisów zmieniaj tylko opis; do
porównania wariantów tego samego opisu — tylko ziarno (`--seed 1`, `2`, `3`). Ziarno ujemne losuje.

## Sekwencja z kilku ujęć

1. Wygeneruj ujęcie A. Ostatnią klatkę wyjmij: `ffmpeg -nostdin -v error -sseof -0.1 -i a.webm -frames:v 1 -update 1 koniec-a.png`.
2. Użyj `koniec-a.png` jako zdjęcia startowego ujęcia B z nowym opisem ruchu. Kadr i tożsamość się trzymają,
   a odpływ twarzy zaczyna się od nowa.
3. Sklej ujęcia `ffmpeg` (`concat` z ponownym kodowaniem, bo VP8 z różnych przebiegów nie nadaje się do `-c copy`).

## Płynność i format dostawy

Wynik ma 16 kl./s i kodek VP8. Do strony i mediów społecznościowych:

```bash
ffmpeg -nostdin -v error -y -i ujecie.webm -vf "minterpolate=fps=32:mi_mode=mci,scale=iw:ih" -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart ujecie.mp4
```

`minterpolate` poprawia płynność kosztem lekkiego rozmycia przy szybkim ruchu; interpolacja siecią RIFE (`python-wideo`)
jest ostrzejsza, ale wolniejsza. Dźwięku nie ma — podkład dołóż `ffmpeg -shortest`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastwan` · danaco-id-1129 · plik `references/opis-ujecia.md`
