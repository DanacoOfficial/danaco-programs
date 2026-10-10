---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/powiekszanie-i-img2img.md
temat: "Ścieżka od szkicu do finału w ComfyUI: powiększenie szkicu, dopracowanie img2img z denoise, zmierzony przykład, granice metody"
---
# Powiększanie i img2img

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybrałeś szkic z planszy i chcesz większy, bardziej szczegółowy obraz, albo gdy poprawiasz istniejące zdjęcie lub rysunek. Na CPU
ten etap kosztuje najwięcej czasu, więc kolejność i parametry mają znaczenie.

## Dlaczego nie „ten sam prompt w większym rozmiarze”

To samo ziarno przy innym rozmiarze daje inną scenę (zmierzono 02.10.2026: RMSE 12,3% między obrazami tego samego ziarna w dwóch rozmiarach). Szkic 576 × 320 wybrany z planszy nie
odtworzy się więc w 864 × 480, nawet z identycznym promptem i ziarnem. Kompozycję przenosi tylko obraz, nie ziarno.

## Ścieżka

1. Wybierz szkic (`output/NAZWA_sZIARNO_00001_.png` z `scripts/szkice.py`).
2. Powiększ go zwykłym skalowaniem: `magick szkic.png -filter Lanczos -resize 150% powiekszone.png`.
3. Skopiuj powiększenie do katalogu wejściowego serwera (`input/` w katalogu serwera; `comfy.py --wejscie` robi to sam, gdy podasz `--katalog-serwera`).
4. Uruchom graf `assets/graf-z-image-img2img.json` z `denoise` 0,3–0,45 i tym samym promptem co szkic.
5. Porównaj z powiększeniem (`dssim`, oko w 100%, `scripts/kontrola-obrazu.sh`).

```bash
python3 scripts/comfy.py uruchom assets/graf-z-image-img2img.json --port PORT --katalog-serwera KATALOG \
  --wejscie powiekszone.png --ustaw "5.text=PROMPT SZKICU" --ustaw 8.denoise=0.35 \
  --ustaw 10.filename_prefix=final --ziarna 1 --receptura receptury.jsonl
```

## Tabela denoise

`denoise` mówi, ile obrazu wejściowego model „wymazuje” przed rysowaniem na nowo.

| denoise | Efekt | Zastosowanie |
|---|---|---|
| 0,2–0,3 | prawie tylko wygładzenie artefaktów skalowania | drobna poprawa ostrości |
| 0,3–0,45 | kompozycja i kolory zachowane, szczegóły i faktury dorysowane | powiększenie szkicu do finału (zalecane) |
| 0,5–0,65 | zmiana szczegółów i poprawki kształtów; projekt zachowany, barwy prawie bez zmian (zmierzono 02.10.2026 przy 0,6) | poprawa deformacji drobnych elementów |
| 0,8–1,0 | model rysuje od nowa; zmiany projektu (przy 0,85 pojawiło się tapicerowane siedzisko w krześle z brzozy) | nie używaj do powiększania; to nowa generacja |

Wartości 0,6 i 0,85 pochodzą z pomiaru z 02.10.2026 na innym obrazie; 0,35 zmierzono 10.10.2026 (niżej). Wartości pośrednie to interpolacja, więc przy
ważnym obrazie sprawdź dwie sąsiednie.

## Zmierzony przykład (10.10.2026)

Szkic 576 × 320 (krzesło z brzozy, scena z kadrem) powiększony do 864 × 480, następnie `img2img` z `denoise` 0,35, ziarno 1, 8 kroków:

| Obraz | Jasność | Kontrast | Ostrość | Uwaga |
|---|---|---|---|---|
| powiększenie Lanczos | 0,570 | 0,197 | 14,2 | gładkie, rozmyte |
| `img2img` 0,35 | 0,558 | 0,194 | 17,4 | dorysowana struktura tynku i słojów drewna, brak obciętych świateł |

`dssim` powiększenie kontra wynik: 0,021. Czas: 513 s przy serwerze obciążonym drugim zadaniem (ok. 8–9 minut); samo zadanie na wolnym serwerze zajmuje
mniej (`references/modele-i-czasy.md`). Porównanie w 100%: `assets/przyklady/powiekszenie-img2img.jpg` (lewy: powiększenie, prawy: wynik).

Co się zmieniło na zdjęciu: tynk dostał nieregularną fakturę, światło na ścianie jest bardziej naturalne, a oparcie krzesła ma wyraźniejsze usłojenie.
Co się nie zmieniło: położenie i kształt krzesła, kierunek cienia, paleta. To jest właściwy rezultat tego etapu.

## Granice metody

- Kompozycji nie naprawia: ucięte krzesło zostanie ucięte. Poprawka kadru następuje na etapie szkicu (`references/prompty.md`).
- Nie zmienia barwy przedmiotu bez zmiany jego projektu; do koloru używaj maski i korekty w `magick`.
- Nie tworzy wiernych tekstów ani logo.
- Nie jest szybszy od generowania: `KSampler` z `denoise` poniżej 1 wykonuje 8 kroków na krótszym harmonogramie, a koszt rośnie z liczbą pikseli.
- Przy 1 Mpx i więcej czas liczy się w kwadransach; powyżej tego rozmiaru finał zleć jako zadanie w tle z `--limit` i sprawdzaj `status_str`.

## Poprawianie zdjęcia klienta

Ta sama ścieżka: kadruj i skaluj w `magick` (`vips autorot` przed wczytaniem), wczytaj jako wejście i dobierz `denoise`. Przy zdjęciach osób nie zmieniaj
twarzy: używaj `denoise` ≤ 0,3 albo osobnego programu do twarzy z dziedziny `obraz`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/powiekszanie-i-img2img.md`
