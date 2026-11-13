---
skill: starvector
danaco-id: danaco-id-1302
program: starvector
plik: references/measurements-and-limits.md
temat: "Pomiary starvector na pięciu obrazach (czas, długość SVG, SSIM), porównanie z vtracer i potrace, tryb domyślny i losowanie, granice modelu"
---
# Pomiary i granice

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dobierasz między `starvector`, `vtracer` i `potrace` dla ikony, gdy planujesz czas wektoryzacji modelem albo gdy wynik jest uszkodzony i szukasz ustawienia, które go poprawi.

## Warunki pomiaru

11.10.2026, serwer współdzielony (load 17–40 z pracą innych sesji), 8 wątków, float32, pamięć szczytowa 7,2 GB, wczytanie modelu 5–25 s. Obrazy 256 × 256 px ze znakami narysowanymi programowo. Ocena: render SVG programem `rsvg-convert` w 256 px na białym tle, SSIM i odsetek pikseli różniących się o więcej niż 40 w skali 255 względem wzorca (`scripts/porownaj-z-wzorcem.py`).

## Wyniki

| Obraz | Wariant | Czas | Znaki SVG | Elementy | SSIM | Uwagi |
|---|---|---|---|---|---|---|
| pełny niebieski kwadrat | losowanie, ziarno 1 | 26,5 s | 157 | 1 | 1,000 | `rect` w kolorze `#1f599e` |
| pełny niebieski kwadrat | vtracer `--kolory 4` | poniżej 1 s | 340 | 1 | 1,000 | kolor dokładny |
| łuk z kropką | losowanie, ziarno 1 | 72,8 s | 416 | 2 | 0,991 | `circle` i jedna ścieżka z łukami |
| łuk z kropką | vtracer `--kolory 4` | poniżej 1 s | 2225 | 3 | 0,937 | ścieżki z wieloma węzłami |
| łuk z kropką | potrace | poniżej 1 s | 1019 | 1 | 0,988 | tylko jeden kolor |
| łuk z blokiem | tryb domyślny | 75,8 s | 537 | 3 | 1,000 | maska i dwie ścieżki, kolor `#1F4F3C` |
| łuk z blokiem | vtracer `--kolory 4` | poniżej 1 s | 1985 | 3 | 0,985 | |
| znacznik wyboru w kole | tryb domyślny | 129,3 s | 591 | 1 | 0,945 | jedna ścieżka z wycięciem; płótno 128, znak mniejszy o kilka procent |
| znacznik wyboru w kole | vtracer `--kolory 4` | poniżej 1 s | 2268 | 3 | 0,983 | |
| lista (kółko i trzy belki) | losowanie | 522 s | 1673 | 0 | błąd renderu | SVG z osadzonym obrazem base64 i urwanym znacznikiem |
| lista (kółko i trzy belki) | tryb domyślny | 571 s | 1717 | 0 | błąd renderu | te same elementy rozmieszczone poprawnie, lecz jako `<use>` na obrazach base64 |
| lista (kółko i trzy belki) | vtracer `--kolory 4` | poniżej 1 s | 4028 | 7 | 0,965 | |

## Wniosek

Dla obrazu z jednym lub dwoma kształtami model pisze SVG krótszy od obrysu vtracer (157–591 bajtów wobec 340–2268), z prymitywami i łukami; w czterech pomiarach wierność jest równa albo wyższa (SSIM 1,000 i 0,991 wobec 0,985 i 0,937), w jednym niższa (0,945 wobec 0,983). Dla obrazu z kilkoma kształtami w różnych kolorach model w obu trybach zamienia kształty na osadzone obrazy; w takim zadaniu użyj `vtracer`.

## Ustawienia generowania

- Tryb domyślny polecenia: wybór najbardziej prawdopodobnego tokenu (`use_nucleus_sampling=False`, wiązka 1). Wynik jest powtarzalny.
- `--losowanie`: ustawienia biblioteki (temperatura 1, wiązka 2); wynik zależy od `--ziarno`.
- `--tokeny` ogranicza długość SVG; przy braku zamykającego `</svg>` polecenie kończy się kodem 1 i nie zapisuje pliku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `starvector` · danaco-id-1302 · plik `references/measurements-and-limits.md`
