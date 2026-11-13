---
skill: flux-kontext
danaco-id: danaco-id-0035
program: flux-kontext
plik: references/program-selection.md
temat: "Kiedy flux-kontext, kiedy sd-cpp, kiedy comfyui i programy pomocnicze: drzewo decyzji z uzasadnieniem"
---

# Wybór programu: edycja, generowanie czy graf

## Kiedy czytać ten plik

Czytaj przed pierwszym poleceniem, gdy zlecenie mówi „zmień na zdjęciu…”, „zrób inne tło”, „wygeneruj obraz” albo „użyj maski”. Zły wybór kosztuje kilkanaście minut CPU
i daje wynik, którego nie da się naprawić poleceniem.

## Podstawowe rozróżnienie

`flux-kontext` **przerabia istniejące zdjęcie**: wejście `-r` jest nośnikiem tożsamości (twarz, produkt, kadr), a polecenie opisuje różnicę. Model nie rysuje sceny od zera,
więc to, co ma zostać, zostaje z dużą pewnością. Cena: przelicza cały obraz, nie ma maski i nie gwarantuje pikselowej identyczności reszty kadru.

## Drzewo decyzji

| Pytanie | Odpowiedź | Program |
|---|---|---|
| Czy jest zdjęcie lub obraz, który ma pozostać rozpoznawalny? | tak, zmiana opisem (kolor, ubiór, tło, pora dnia, styl, napis, dodany przedmiot) | `flux-kontext` |
| | nie, obraz ma powstać od zera | `sd-cpp` (paczka: koncepcja, kierunki, plansza, ocena) |
| Czy zmiana ma dotyczyć dokładnie wskazanego obszaru, a reszta ma zostać co do piksela? | tak, jest maska lub da się ją zrobić | `iopaint` (usunięcie obiektu), `comfyui` (inpainting z maską), `rembg` + `magick` (nowe tło pod wyciętym obiektem) |
| Czy trzeba prowadzić kompozycję szkicem, głębią, pozą, referencją stylu? | tak | `comfyui` (ControlNet, IP-Adapter) |
| Czy edycja ma zawierać długi, dokładny tekst na obrazie? | tak | `sd-cpp` z przepisem Qwen-Image-Edit 2511 (`references/edycja-i-wideo.md` w paczce sd-cpp) albo napis `magick` na gotowym obrazie |
| Czy to samo ma przejść przez wiele zdjęć i kilka modeli w łańcuchu? | tak | `comfyui` lub `comfyui-mcp` |
| Czy wystarczy kadr, jasność, krzywa, retusz, napis typograficzny? | tak | `magick`, `gimp` (sekundy zamiast minut) |

## Dlaczego nie wszystko w jednym programie

- **flux-kontext vs sd-cpp.** To ten sam silnik (`sd-cli`), ale inne zadanie. `sd-cpp` ma modele do tworzenia (Z-Image-Turbo, FLUX.2 klein, Qwen-Image) i
  paczkę o koncepcji kierunków dla obrazu od zera. `flux-kontext` ma gotową nakładkę z kompletem plików i parametrami, które działają bez dostrajania. Edycja Qwen-Image-Edit
  (cięższa, lepsza przy długim tekście) jest przepisem w `sd-cpp`; nie dubluj go tutaj.
- **flux-kontext vs comfyui.** ComfyUI daje maski, ControlNet i łańcuchy, ale wymaga zbudowania grafu i serwera. Jeśli polecenie słowne wystarcza, graf jest kosztem bez zysku.
  Wchodzisz w `comfyui`, gdy `flux-kontext` dwukrotnie zmienił za dużo mimo „keep … unchanged” albo gdy zmiana ma dotyczyć wskazanego prostokąta.
- **flux-kontext vs maska.** Pytanie kontrolne: „czy klient zauważy, że tło za głową ma inne ziarno?”. Jeśli tak, potrzebna jest maska, nie opis.

## Zmiany, w których edycja opisem jest zły wyborem

| Zlecenie | Dlaczego nie | Zamiast |
|---|---|---|
| usuń przypadkowego przechodnia z tła | model przelicza całość i często dorysowuje kogoś innego | `iopaint` z maską |
| podmień napis na szyldzie na długie zdanie | litery wychodzą zmienione | napis `magick` lub `inkscape` na wyciętym szyldzie |
| zdjęcie 4000 px do druku | model pracuje w 512 px | edycja w 512, potem `realesrgan` albo `comfyui` (`--hires`), lub maska i `magick` |
| dokładny kolor marki na produkcie | model przybliża, nie mierzy | zmiana barwy `magick` w masce, kontrola ΔE (`python-ocena`) |
| dwie osoby, zmiana tylko jednej | model często ruszy obie | maska, `comfyui` |

## Zasada kosztu

Edycja `flux-kontext` w 256 px i 4 krokach to 2–4 minuty na zajętym serwerze, w 512 px i 8 krokach około 4 minuty przy wolnym. Jeżeli to samo robi `magick` w sekundę, użyj `magick`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `references/program-selection.md`
