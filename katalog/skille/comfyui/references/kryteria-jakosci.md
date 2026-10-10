---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/kryteria-jakosci.md
temat: "Kryteria oceny obrazu z ComfyUI: pomiary skryptem, lista kontrolna oglądania, progi dla szkicu i finału, dssim między wersjami"
---
# Kryteria jakości

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz ocenić wynik generowania: wybrać szkic z planszy, zdecydować, czy obraz jest gotowy, albo uzasadnić klientowi odrzucenie
wariantu. `status: success` mówi tylko, że graf się wykonał; o jakości obrazu nie mówi nic.

## Dwa poziomy oceny

1. **Pomiar** (`scripts/kontrola-obrazu.sh`): wykrywa obrazy uszkodzone i podaje liczby do porównań wariantów tej samej sceny.
2. **Oko**: ocena idei, kadru i szczegółów. Pomiar tego nie zastąpi, bo nie wie, czy krzesło jest całe ani czy napis jest poprawny.

## Pomiar skryptem

`bash scripts/kontrola-obrazu.sh obraz.png [obraz2.png ...] [--wymiary 576x320]` drukuje wiersz na plik:

| Kolumna | Znaczenie | Wartość podejrzana |
|---|---|---|
| jasn. | średnia jasność 0–1 | poniżej 0,03 lub powyżej 0,97: kadr czarny lub biały |
| kontr. | odchylenie standardowe jasności | poniżej 0,02: obraz prawie jednolity (zwykle błąd wykonania) |
| swiat% i cienie% | piksele obcięte do bieli lub czerni | powyżej 2%: werdykt UWAGA |
| nasyc. | średnie nasycenie | porównuj tylko między wariantami tej samej sceny |
| ostrosc | wariancja laplasjanu (skala względna) | porównuj tylko przy tym samym rozmiarze i scenie |

Werdykty: `OK`, `UWAGA` (obcięte światła lub cienie), `USZKODZONY` (kod wyjścia 1: kadr jednolity albo zły rozmiar przy `--wymiary`).

Wartości zmierzone 10.10.2026 na szkicach 576 × 320 tego samego briefu (baner pracowni „Brzoza”):

| Obraz | Jasność | Kontrast | Ostrość | Uwaga |
|---|---|---|---|---|
| bez koncepcji (stół w warsztacie) | 0,468 | 0,237 | 138,1 | dużo drobnych detali, więc ostrość z laplasjanu wysoka; nie świadczy o jakości pomysłu |
| z ideą (krzesło, pusta ściana) | 0,591 | 0,188 | 34,9 | ostrość niska z natury: duże gładkie powierzchnie |
| z ideą i słowami „masterpiece, 8k” | — | — | 28,4 | ostrość niższa niż bez dopisku |

Wniosek: ostrość z laplasjanu wiele mówi o różnicy między dwiema wersjami tej samej sceny i prawie nic o różnicy między różnymi scenami. Obraz z dużą
gładką ścianą będzie miał niski wskaźnik i będzie dobry.

## Lista kontrolna oglądania

Oglądaj w 100% (jedna warstwa pikseli na ekranie), potem na miniaturze 20% (tak zobaczy go odbiorca na liście lub w kafelku).

| Pytanie | Zły znak | Co zrobić |
|---|---|---|
| Czy widać ideę z karty koncepcji bez objaśnienia? | obraz wygląda jak banał branży | wróć do koncepcji, nie poprawiaj promptu słowami |
| Czy podmiot jest cały w kadrze? | ucięte krzesło, ręka, twarz | dopisz położenie i „fully visible” (`references/prompty.md`) |
| Czy jest wolne miejsce na tekst lub przycisk? | podmiot na całej szerokości | opisz wolną przestrzeń i jej stronę |
| Czy anatomia i przedmioty są poprawne? | dodatkowe palce, zrośnięte nogi mebla, deformacje | inne ziarno; poprawka `img2img` nie naprawi kompozycji |
| Czy napisy są poprawne? | zmienione litery, wymyślone słowa | usuń napis z obrazu i dołóż go w `magick` lub HTML |
| Czy światło ma jedno źródło i spójny cień? | cienie w dwie strony | opisz jedno źródło i jego kierunek |
| Czy kolory pasują do palety marki? | przypadkowe plamy koloru | nazwij paletę w prompcie albo skoryguj barwę w `magick` |
| Czy obraz działa na miniaturze? | zlewa się w szarą plamę | silniejszy kontrast podmiotu z tłem |
| Czy nie przypomina cudzego znanego dzieła, logo lub osoby? | rozpoznawalne cudze elementy | inne ziarno i prompt; nie publikuj |

## Progi dla szkicu i finału

| Etap | Wystarczy |
|---|---|
| szkic 576 × 320 | idea widoczna, kadr z miejscem na tekst, brak oczywistych deformacji; szczegóły nie mają znaczenia |
| finał | wszystkie pytania z listy na „tak”, werdykt `OK`, obejrzany w 100% i na miniaturze |
| powiększenie `img2img` | `dssim` względem prostego powiększenia (`magick -resize`) rzędu 0,02 przy `denoise` 0,35 (jedyny pomiar): dopracowane szczegóły przy tej samej kompozycji (`references/powiekszanie-i-img2img.md`) |

## Porównanie wersji `dssim`

`dssim oryginal.png wariant.png` (obrazy o tych samych wymiarach) daje liczbę rosnącą wraz z różnicą. Dla zdjęć w treści strony praktyczna granica „to
ten sam obraz” to 0,0025 (zob. skill `dssim`). Dla generowania przydaje się w dwóch miejscach:

- po kompresji do WebP lub AVIF: wynik powinien być poniżej 0,0025;
- po `img2img`: liczba mówi, jak mocno model zmienił powiększenie. Zmierzono jeden przypadek: powiększenie 864 × 480, `denoise` 0,35, dssim względem
  powiększenia 0,021 (kompozycja zachowana, struktura tynku i drewna dorysowana). Progi dla innych `denoise` ustal na własnym obrazie.

## Decyzja

- Wszystko na „tak” i werdykt `OK`: oddaj z `receptury.jsonl` i kartą koncepcji.
- Jedna wada kompozycji: kolejna próba z jedną zmianą na tym samym ziarnie (`references/przeplyw-pracy.md`).
- Dwie próby bez poprawy: wróć do koncepcji, nie do słów.
- Obraz ma służyć jako dowód, wierny produkt lub znak: nie nadaje się, bo generator nie gwarantuje zgodności z rzeczywistością (`references/bledy-typowe-agenta.md`, pkt 10).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/kryteria-jakosci.md`
