---
skill: python-mitsuba
danaco-id: danaco-id-0029
program: python-mitsuba
plik: references/noise-and-performance.md
temat: "Szum, liczba próbek i wątków, szacowanie czasu, awaria przy bardzo wysokim spp i obejście"
---

# Szum i wydajność

**Kiedy czytać ten plik.** Sięgnij po niego, gdy planujesz liczbę próbek na piksel (spp), obrazek szkła jest ziarnisty albo `mi.render` kończy się błędem przy wysokim spp. Wątki i szacowanie czasu opisuje `SKILL.md`. Pomiary pochodzą z danaco-nexus (01–02.10.2026), wariant `llvm_ad_rgb`.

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
Skill `python-mitsuba` · danaco-id-0029 · plik `references/noise-and-performance.md`
