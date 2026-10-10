---
name: okolors
description: "Wyznacza paletę dominujących kolorów zdjęcia albo grafiki (okolors 0.9.0) metodą k-średnich w przestrzeni OKLab, w kilkadziesiąt milisekund: HEX albo RGB, sortowanie według liczby pikseli, odcienia, nasycenia lub jasności, waga jasności dla większej różnorodności odcieni, dodatkowe poziomy jasności każdego koloru; skrypt paczki odrzuca kolory zbyt podobne (ΔE2000) i dobiera kolor tekstu. Używaj zawsze, gdy trzeba wyciągnąć paletę marki ze zdjęć klienta, kolory motywu strony z moodboardu, akcent z produktu na zdjęciu albo kolory logo z bitmapy, także gdy użytkownik nie wymienia programu. Przeliczanie, gradienty i odcienie gotowych kolorów robi pastel, ΔE2000 i CAM16 python-kolor, gradację zdjęć paletą lutgen."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0586
  program: okolors
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.9.0"
---

# okolors — paleta ze zdjęcia

`okolors` próbkuje piksele obrazu, grupuje je k-średnimi w OKLab i wypisuje środki skupisk. To średnie
kolory obszarów, nie „ładna paleta”: na zdjęciu z dużym tłem większość wyników to odcienie tła, a mały
akcent znika. Ziarno losowania jest stałe (`--seed 0`), ale przy kilku wątkach kolory
mało licznych pikseli potrafią różnić się o jednostkę między uruchomieniami.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `okolors` → `/danaco-nexus/danaco-programs/bin/okolors` |
| wersja | 0.9.0 |
| czas | około 25 ms dla zdjęcia; `-t 4` ogranicza wątki na wspólnym serwerze |
| zdjęcia do prób | `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/` |

Kiedy co innego: odcienie, gradienty i formaty gotowych kolorów — `pastel`; ΔE2000, CAM16 —
`python-kolor`; kontrast APCA — `apca-kontrast`; gradacja zdjęć paletą — `lutgen`; paleta
z koloru marki bez zdjęcia — `colormind`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-k N` | maksymalna liczba kolorów (domyślnie 8); grafika płaska da ich mniej |
| `-o hex\|rgb\|swatch` | format (domyślnie `hex`, bez `#`) |
| `-s n\|h\|s\|l`, `-r` | kolejność: liczba pikseli (domyślnie), odcień, nasycenie, jasność Okhsl; odwrócenie |
| `-w 0.325` | waga jasności; mniej = więcej różnych odcieni, ale biel i czerń zlewają się w szarość |
| `-l 20,90`, `--no-avg-lightness` | dodatkowe wiersze z każdym kolorem w zadanej jasności Okhsl (0–100) |
| `-f 0.5`, `-n 262144` | odsetek i limit próbkowanych pikseli |
| `-t N`, `--seed N` | wątki; ziarno losowania |

## Przepisy

### 1. Płaska grafika: kolory logo i ich warianty jasności

```bash przepis
magick -size 300x200 xc:'#7C5CFF' -fill '#FFB199' -draw 'rectangle 200,0 300,200' -fill '#F5F0FC' -draw 'rectangle 0,150 200,200' plaski.png
okolors plaski.png -k 5 -t 4
okolors plaski.png -k 3 -o rgb -t 4
okolors plaski.png -k 3 -l 20,90 --no-avg-lightness -t 4
# oczekiwane: 7C5CFF FFB199 F5F0FC
# oczekiwane: (124,92,255) (255,177,153) (245,240,252)
# oczekiwane: 30007F 551500 3A1D56
```

Przy `-k 5` wyszły tylko trzy kolory — `-k` to górna granica. Wiersze z `-l` dają gotowe ciemne
i jasne warianty do tła i tekstu.

### 2. Przezroczystość liczona jako czerń

```bash przepis
magick -size 100x100 xc:none -fill '#7C5CFF' -draw 'circle 50,50 50,20' alfa.png
okolors alfa.png -k 3 -t 4
magick alfa.png -background white -flatten plaskie.png
okolors plaskie.png -k 3 -t 4
# oczekiwane: 000000 7C5CFF
# oczekiwane: FFFFFF 7C5CFF
```

Spłaszcz PNG na tło przed analizą. Trzeci kolor (około `CDC2FF`) to wygładzona krawędź koła — przy logo odrzucaj kolory
krawędzi.

### 3. Zdjęcie: więcej kolorów, potem odrzucenie podobnych

Bierz więcej kolorów niż potrzeba (`-k 8`), a skrypt paczki odrzuci te, które różnią się od
ważniejszych o mniej niż ΔE2000 = 10 (granica odrębnych kategorii), i poda kolor tekstu według WCAG.

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg
okolors "$Z" -k 6 -t 4
python-kolor "$SKILL_DIR/scripts/paleta-bez-duplikatow.py" $(okolors "$Z" -k 8 -t 4) > raport.txt
grep -o 'odrzucony #3BA2CC: ΔE2000 3.1 od #2399C6' raport.txt
grep -c '^#' raport.txt
# oczekiwane: 2399C6 3BA2CC 4B7F8D 22271C 6A6E58 B7B09F
# oczekiwane: odrzucony #3BA2CC: ΔE2000 3.1 od #2399C6
# oczekiwane: 7
```

Dwa niebieskie to ten sam kolor nieba (ΔE2000 3,1 — praktycznie nieodróżnialne).

### 4. Więcej odcieni kosztem jasności

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg
okolors "$Z" -k 6 -w 0.1 -t 4
okolors "$Z" -k 6 -s h -t 4 -o rgb | tr ' ' '\n' | sed -n 1p
# oczekiwane: 2499C7 3BA1CC 333726 A89E8A 458297 597877
# oczekiwane: (75,127,141)
```

## Od palety ze zdjęcia do kolorów marki

- Akcent ginie w tle — wytnij fragment z akcentem (`magick zdjecie.jpg -crop 400x300+X+Y akcent.png`)
  i licz paletę osobno.
- Kolory ze zdjęć są zwykle mało nasycone i średnio jasne; kolor marki podnieś w nasyceniu
  (`pastel saturate 0.2`) i dobierz jasność pod kontrast tekstu.
- Paleta do wykresu lub statusów: 4–6 kolorów, każda para ΔE2000 ≥ 10, sprawdzona dla daltonistów
  (`pastel colorblind deuter`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dodatkowe `000000` | przezroczyste piksele liczone jako czarne | `magick … -background white -flatten` |
| kilka prawie identycznych kolorów | duże jednolite tło | `-k 8–10` i skrypt paczki, albo kadr z akcentem |
| biel i czerń zmieniły się w szarość | niska waga `-w` | wróć do 0,325 |
| kody ANSI w pliku | `-o swatch` albo `-c` | `-o hex` |
| `-s l` sortuje inaczej niż HSL | jasność Okhsl | to celowe; do HSL przelicz `pastel` |

## Pliki paczki

- `scripts/paleta-bez-duplikatow.py` — odrzuca kolory zbyt podobne (ΔE2000, próg `--prog`) i podaje
  kontrast WCAG z bielą i czernią; uruchamiaj `python-kolor` na wyniku `okolors`, zanim oddasz paletę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `okolors` · danaco-id-0586 · plik `SKILL.md`
