---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/edycja-qwen.md
temat: "Edycja obrazu poleceniem w ComfyUI: graf Qwen-Image-Edit 2511 z LoRA Lightning, pułapka pliku mmproj, budżet czasu i zasady polecenia"
---
# Edycja poleceniem: Qwen-Image-Edit w grafie

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zlecenie brzmi „zmień na tym obrazie…” i `flux-kontext` nie wystarcza (zmienił za dużo mimo „keep … unchanged”, albo potrzebny jest drugi silnik do porównania),
albo gdy edycja ma być krokiem łańcucha. Zasady pisania poleceń i ocena zachowania tożsamości są w paczce `flux-kontext` (`references/polecenia-edycji.md`, `references/kryteria-jakosci.md`): nie powtarzam ich.

## Graf `assets/graf-qwen-image-edit.json`

Łańcuch: model `qwen-image-edit-2511-Q4_K_M.gguf` (13 GB), LoRA Lightning 4 kroki, `ModelSamplingAuraFlow` z `shift` 3, `CFGNorm`, enkoder `Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf` typu `qwen_image`,
VAE `qwen_image_vae.safetensors`. Obraz wejściowy skalowany do budżetu megapikseli (`ImageScaleToTotalPixels`, domyślnie 0,15), polecenie w węźle `TextEncodeQwenImageEditPlus`,
ten sam obraz jako latent startowy, `KSampler` z 4 krokami, `cfg` 1, `euler`. Sprawdzone na tym serwerze 11.10.2026: `przeplyw.py sprawdz` zwraca 0 problemów (nazwy modeli, LoRA i enkodera są na listach serwera).
Wykonanie grafu na CPU nie zostało w tej paczce zmierzone ani obejrzane; pierwsze uruchomienie traktuj jako próbę i oceń wynik okiem (zob. „Budżet”).

| Węzeł | Pole | Znaczenie |
|---|---|---|
| `7` | `image` | obraz do edycji (nazwa pliku z `input/`; wgraj przez `obrazy` w planie kolejki) |
| `8` | `megapixels` | koszt: 0,15 to ok. 400 × 380; podwojenie pikseli podwaja koszt, a kolejny wymiar to czas rzędu godziny |
| `9` | `prompt` | polecenie po angielsku, jedna zmiana |
| `12` | `seed`, `steps` | ziarno; kroki 4 pasują do LoRA 4-krokowej, wersja 8-krokowa daje czystsze szczegóły kosztem dwukrotnego czasu |

## Pułapka: enkoder bez pliku mmproj widzi tekst, ale nie widzi obrazu

Węzeł wczytujący enkoder GGUF szuka pliku `mmproj` **w tym samym katalogu**, a nazwa pliku mmproj musi zawierać nazwę enkodera bez przyrostka kwantyzacji
(`qwen2.5-vl-7b-instruct`). Na serwerze plik nazywa się `mmproj-F16.gguf`, więc nazwa nie pasuje: w dzienniku pojawia się `Can't find mmproj file for text encoder … Qwen-Image-Edit will be broken`,
a loader zwraca pusty zestaw wag widzenia (kod `ComfyUI-GGUF/loader.py`, funkcja `gguf_mmproj_loader`; sam program ostrzega, że edycja będzie zepsuta). Walidacja grafu tego nie wykrywa,
więc błąd widać dopiero w `server.log` albo na wyniku niezgodnym z obrazem wejściowym.

Naprawa bez zmiany instalacji (katalog modeli jest tylko do odczytu): katalog zadania z dowiązaniami pod pasującymi nazwami i dodatkowa ścieżka modeli.

```bash
M=/danaco-nexus/danaco-programs/models/obraz/enkodery
mkdir -p "$COMFYUI_KATALOG/enkodery-qwen"
ln -sf "$M/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf" "$COMFYUI_KATALOG/enkodery-qwen/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf"
ln -sf "$M/mmproj-F16.gguf" "$COMFYUI_KATALOG/enkodery-qwen/Qwen2.5-VL-7B-Instruct-mmproj-F16.gguf"
sed "s#KATALOG_ZADANIA#$COMFYUI_KATALOG#" "$SKILL_DIR/assets/extra-model-paths-wzor.yaml" > "$COMFYUI_KATALOG/extra-model-paths.yaml"
python3 "$SKILL_DIR/scripts/comfy.py" start "$COMFYUI_KATALOG" --port "$PORT" --modele-dodatkowe "$COMFYUI_KATALOG/extra-model-paths.yaml"
```

Po starcie `GET /models/clip_gguf` ma na liście `Qwen2.5-VL-7B-Instruct-mmproj-F16.gguf`, a w `server.log` przy pierwszym zadaniu linię `Using mmproj … for text encoder`. Brak tej linii przy edycji oznacza, że obraz jest ignorowany.
Ten sam plik ścieżek odblokowuje listy `upscale_models` i `loras` (wcześniej puste, co wyglądało jak brak modeli).

## Budżet czasu i uruchomienie

Pomiar pokrewny: Qwen-Image 2512 z Lightning 4 kroki przez `sd-cpp` w 512 × 288 trwał 1316 s przy obciążeniu 100–240 i zajął 17 GB. Edycja liczy dodatkowo obraz referencyjny i enkoder widzący,
więc zaplanuj nie mniej niż pół godziny na zadanie przy 0,15 Mpx i wynik po godzinie jako normę przy obciążonym serwerze. Konsekwencje:

1. Uruchamiaj edycję w tle (`run_in_background`) i przez ciężką próbę (`ciezka-proba.sh`), nie w pętli oczekującej.
2. Najpierw spróbuj `flux-kontext` w 256 px: 2–4 minuty. Qwen wchodzi, gdy tamten nie utrzymał reszty kadru.
3. Jedno ziarno na próbę; zmieniasz polecenie, nie ustawienia.
4. Jeśli czas ma znaczenie, a zmiana dotyczy obszaru, maska i `references/inpainting-z-maska.md` są szybsze: Z-Image liczy minuty.

## Polecenie dla Qwen-Image-Edit

Po angielsku, jedno zdanie o różnicy, a na końcu to, co ma zostać: „Change the mug glaze from blue to deep red. Keep the windowsill, the shadow and the framing unchanged.”
Model lepiej niż Kontext czyta napisy w poleceniu, ale długich tekstów w obrazie nadal nie dokłada bezbłędnie: napis zrób w `magick`.
Po edycji porównaj z oryginałem w tej samej skali (`flux-kontext`, `scripts/porownanie.sh`) i policz zmianę obszarów, które miały zostać; jeśli zmieniło się więcej niż zlecono, przejdź do maski.

## Powiązane

`flux-kontext` (pierwszy wybór, polecenia i kryteria), `references/inpainting-z-maska.md` (gdy edycja ma być ograniczona do prostokąta), `references/bledy-i-dziennik.md` (błędy pamięci i brakujących plików).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/edycja-qwen.md`
