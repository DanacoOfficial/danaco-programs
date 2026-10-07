---
skill: python-mitsuba
danaco-id: danaco-id-0029
program: python-mitsuba
plik: references/szum-i-wydajnosc.md
temat: "Szum, liczba próbek i wątków, szacowanie czasu, awaria przy bardzo wysokim spp i obejście"
---

# Szum i wydajność

**Kiedy czytać ten plik.** Sięgnij po niego, gdy planujesz liczbę próbek na piksel (spp), szacujesz czas renderu, obrazek szkła jest ziarnisty albo `mi.render` kończy się błędem przy wysokim spp. Pomiary pochodzą z danaco-nexus (01–02.10.2026), wariant `llvm_ad_rgb`.

## Szum: szkło na podłodze wymaga dużo próbek

Ta sama scena, odniesienie 2048 spp, miara podobieństwa SSIMULACRA2 (im wyżej, tym bliżej odniesienia):

| spp | Czas (8 wątków) | SSIMULACRA2 |
|---|---|---|
| 16 | 0,1 s | −4,9 |
| 64 | 0,2 s | 34,4 |
| 256 | 0,6 s | 62,7 |
| 1024 | 2,4 s | 78,1 |

Najgłośniejszym elementem są kaustyki, czyli światło skupione przez szkło na podłodze. Wytyczne:

- szkło: co najmniej 1024 spp; do druku co najmniej 2048 z podziałem na przebiegi (patrz niżej);
- metal i plastik bez kaustyk: 256–512 spp.

**Odszumiacz OptiX nie działa** (`OptixDenoiser is only available in CUDA mode!`), a innego odszumiacza na serwerze nie ma. Jedyne drogi to więcej próbek albo render w dwukrotnie większej rozdzielczości i pomniejszenie. Kaustyki na podłodze można osłabić, dając podłodze materiał bez połysku i oddalając źródło światła.

## Wątki: render jest związany obliczeniowo

Ta sama scena (512 spp, 960×640), zmienna tylko liczba wątków:

| Wątki | Czas |
|---|---|
| 1 | 41,222 s |
| 16 | 3,579 s |
| 32 (domyślnie na serwerze) | 2,689 s |

Przyspieszenie między 1 a 32 wątkami to około 15 razy. Dlatego nie zmniejszaj `drjit.set_thread_count()` bez powodu; zmniejszasz je tylko po to, by oddać rdzenie równoległemu zadaniu kosztem czasu renderu. Na współdzielonym serwerze ustaw 8 wątków (`dr.set_thread_count(8)`, w `produkt.py` opcja `--watki`) i uruchamiaj pod `nice -n 19`.

```bash
python-mitsuba -c "import drjit as dr; print(dr.thread_count())"
```

## Szacowanie czasu

Czas jest w przybliżeniu liniowy w spp i w liczbie pikseli. Postępowanie:

1. Wyrenderuj mały test: 16–64 spp, ewentualnie połowa rozdzielczości.
2. Zmierz czas z wymuszeniem ewaluacji w mierzonym bloku (inaczej wynik jest bezwartościowy, patrz `references/pulapki-api.md`).
3. Przeskaluj: czas finału ≈ czas testu × (spp finału / spp testu) × (piksele finału / piksele testu).
4. Uruchom finał pod `nice -n 19 ionice -c3 timeout …` z limitem większym od szacunku.

Przykład: scena tej samej klasy (512 spp, 960×640, 32 wątki) zmierzona poprawnie, ze stoperem zatrzymanym po `np.array(img).mean()`, dała 2,616 s.

```bash przepis
# limit: 600
python-mitsuba "$SKILL_DIR/scripts/produkt.py" metal:Cu:0.2 miedz.png --spp 32 --szer 320 --wys 240 --watki 4
test -s miedz.png && echo plik-utworzony
# oczekiwane: miedz.png: 320x240, 32 spp
# oczekiwane: plik-utworzony
```

Przepis pokazuje ustawienie liczby wątków opcją `--watki` przy małym teście. Jego czas zależy od obciążenia serwera i nie jest wzorcem do skalowania.

## Awaria przy bardzo wysokim spp i obejście

Próba renderu `spp=8192` w rozdzielczości 1920×1280 kończy się `RuntimeError: drjit.custom(...): error while performing a custom differentiable operation`, a przed nim pojawia się ostrzeżenie `[Sampler] sample_count should be a multiple of samples_per_wavefront!`. Potwierdzono to dwukrotnie w dwóch niezależnych uruchomieniach. Mitsuba przy bardzo dużej liczbie próbek dzieli zadanie na mniejsze przebiegi (ostrzeżenie `splitting into N passes`), ale przy pewnych kombinacjach spp i rozdzielczości ten mechanizm sam się wywraca.

Obejście, które zadziałało: podziel render ręcznie na kilka mniejszych, o „bezpiecznym” spp, i uśrednij tablice numpy.

```bash przepis-bez-uruchomienia
# powód: ciężki render wielominutowy, zależny od funkcji budującej scenę (tu make_scene) z projektu użytkownika
python-mitsuba - <<'EOF'
import mitsuba as mi
import numpy as np

mi.set_variant("llvm_ad_rgb")
suma = None
for _ in range(4):
    obraz = np.array(mi.render(make_scene(spp=2048, w=960, h=640)))
    suma = obraz if suma is None else suma + obraz
suma /= 4
EOF
```

Wynik: cztery przebiegi po 2048 spp w rozdzielczości 960×640 zamiast jednego przebiegu 8192 spp w 1920×1280 zakończyły się poprawnie w 47,9 s. Gdy potrzebujesz naprawdę wysokiego spp przy dużej rozdzielczości, dziel ręcznie i uśredniaj; nie licz na automatyczny podział przy skrajnych wartościach. Każdy przebieg ma ten sam rozmiar, więc zwykła średnia arytmetyczna jest poprawna.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-mitsuba` · danaco-id-0029 · plik `references/szum-i-wydajnosc.md`
