---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/visual-regression.md
temat: "Regresja wizualna zrzutów strony: udział zmienionych pikseli, ramka zmiany, SSIM i SSIMULACRA 2, progi zmierzone na ośmiu kontrolowanych zmianach CSS, mapa różnic"
---
# Regresja wizualna

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy po zmianie CSS, szablonu albo motywu trzeba stwierdzić, że wygląd strony zmienił się tylko tam, gdzie miał, albo gdy w pętli wariantów
chcesz zobaczyć, co dokładnie różni dwie wersje. Metryki jakości kompresji (`ssimulacra2`, `butteraugli`) są do plików obrazowych; zrzuty stron wymagają innych progów.

## Dlaczego własne progi

`ssimulacra2` ocenia zniekształcenie obrazu, a nie zmianę układu. Zmierzono ją na ośmiu zmianach CSS tej samej strony (cennik z paczki `tailwindcss`, 1280 × 800 px):
zmiana koloru jednego linku w nagłówku dała 68,3, a przesunięcie treści o 24 px minus 162. Oba wyniki są „złe” w skali kompresji (poniżej 70), więc liczba nie rozróżnia
zmiany drobnej od zepsutego układu. Do stron służy udział zmienionych pikseli i ramka zmiany, a `ssimulacra2` i SSIM zostają jako dodatkowe liczby.

## Pomiar na kontrolowanych zmianach

Wzorzec `v0`, zmiany wprowadzone wstrzykniętym arkuszem stylów; piksel uznany za zmieniony, gdy któryś kanał różni się o więcej niż 24 na 255.

| Zmiana | zmienione | ramka zmiany (x,y,szer,wys) | ssim | ssimulacra2 | werdykt |
|---|---:|---|---:|---:|---|
| ponowne wyrenderowanie bez zmian | 0,0000 | brak | 1,000 | 100,0 | identyczne |
| kolor jednego linku w nagłówku | 0,0011 | 595,36,559,16 | 1,000 | 68,3 | drobna |
| odcień przycisków (`hue-rotate` 12°) | 0,0142 | 221,38,933,702 | 1,000 | 76,1 | wyraźna |
| odstęp liter w nagłówku (0,04 em) | 0,0210 | 153,189,483,132 | 0,963 | −54,5 | wyraźna |
| pismo akapitów o 1 px większe | 0,0634 | 104,151,1072,649 | 0,857 | −64,2 | układ |
| odstępy sekcji o 8 px | 0,1021 | 104,138,1072,662 | 0,781 | −113,6 | układ |
| treść przesunięta o 24 px | 0,1283 | 104,20,1072,780 | 0,751 | −162,2 | układ |
| ukryta sekcja | 0,1416 | 104,444,1072,356 | 0,829 | −72,9 | układ |

Progi `regresja-wizualna.py`: **identyczne** przy zerze zmienionych pikseli, **drobna** poniżej 0,2% powierzchni, **wyraźna** od 0,2% do 5%, **układ** od 5%. Kod wyjścia 0 dla
identycznych i drobnych, 1 dla wyraźnych i układu. Granice wynikają z przerw w pomiarze: drobna 0,11%, wyraźne 1,4–2,1%, układ 6,3–14,2%; przedział 2,1–6,3% nie był próbkowany.
Dlatego zmianę między 2 a 6% obejrzyj na mapie różnic.

## Użycie

```bash
python-ocena $SKILL_DIR/scripts/regresja-wizualna.py wzorzec.png nowy.png --mapa roznice.png
```

Wynik: jeden wiersz TSV (`zmienione`, `ramka_zmiany`, `ssim`, `ssimulacra2`, `werdykt`) i plik `roznice.png`, w którym zmienione piksele są zabarwione na karmin.
Obejrzyj mapę: ramka zmiany mówi, gdzie szukać, a oko, czy zmiana jest zamierzona.

## Warunki rzetelnego porównania

1. **Ta sama szerokość i wysokość okna, ten sam zrzut** (`zrzut-ramki.mjs` z tymi samymi `--szer` i `--wys`). Skrypt zwraca kod 2 i komunikat o wymiarach, gdy się różnią.
2. **Czekaj na krój pisma i obrazy**: `zrzut-ramki.mjs` czeka na `networkidle` i `document.fonts.ready`; zrzut sprzed załadowania kroju daje fałszywą zmianę całego tekstu.
3. **Wyłącz ruch i dane zmienne** (animacje, daty, liczniki, losowe obrazy): zamaskuj je w stronie wzorcowej albo ustal stałą wartość, inaczej każdy przebieg jest „zmianą”.
4. **Zrzut wzorcowy jest dobrym wzorcem**: najpierw ocena (`ocena-ekranu.py`) i oko, potem zapis jako wzorzec. Regresja pilnuje stanu, nie jakości.
5. **Zmiana zamierzona zmienia wzorzec**: po zaakceptowaniu zmiany zapisz nowy zrzut jako wzorzec w tym samym poleceniu, w którym go akceptujesz.

## Kiedy wystarczy `magick compare`

Do stwierdzenia identyczności pikseli wystarczy `magick compare -metric AE` (0 oznacza identyczne). `regresja-wizualna.py` dokłada tolerancję na wygładzanie krawędzi
(próg 24 na kanał), ramkę zmiany i werdykt, więc nadaje się do kontroli w pętli, gdzie każde ponowne wyrenderowanie różni się o pojedyncze piksele.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/visual-regression.md`
