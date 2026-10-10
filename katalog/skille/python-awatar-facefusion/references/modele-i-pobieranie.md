---
skill: python-awatar-facefusion
danaco-id: danaco-id-1156
program: python-awatar-facefusion
plik: references/modele-i-pobieranie.md
temat: "Modele FaceFusion na serwerze: lista lokalnych plików, wybór modeli procesorów, mechanizm pobierania, dodanie brakującego modelu offline"
---

# Modele FaceFusion: co jest na dysku i jak dołożyć brakujący

## Kiedy czytać ten plik

Sięgnij tu, gdy zadanie wymaga modelu innego niż domyślny (np. `codeformer`, `inswapper_128`,
`birefnet_portrait`, `real_esrgan_x4`), gdy przebieg kończy się `validating hash for … failed`, albo gdy
trzeba ocenić, które procesory działają bez dociągania plików. Na co dzień wystarcza tabela modeli
lokalnych z `SKILL.md`.

## 1. Modele lokalne (stan 10.10.2026)

Katalog `/danaco-nexus/danaco-programs/modele/wideo/facefusion` (`root:root`, tylko do odczytu; w programie
widoczny jako `program/.assets/models`). Każdy model to para `<nazwa>.onnx` i `<nazwa>.hash` (CRC32).

| Plik | Rola | Kto z niego korzysta |
|---|---|---|
| `yoloface_8n` | wykrywanie twarzy | wszystkie procesory twarzy |
| `2dfan4`, `fan_68_5` | punkty charakterystyczne | wszystkie procesory twarzy |
| `arcface_w600k_r50` | rozpoznawanie twarzy (wybór osoby, `reference`) | wybór twarzy, `face_swapper` |
| `fairface` | klasyfikacja wieku i płci (filtry `--face-selector-age-*`, `--face-selector-gender`) | wybór twarzy |
| `bisenet_resnet_34`, `xseg_1` | parsowanie i okluzja twarzy (maski) | `--face-mask-types region`/`occlusion` |
| `kim_vocal_2` | wydzielenie głosu z nagrania | `lip_syncer` |
| `nsfw_1`, `nsfw_2`, `nsfw_3` | filtr treści | każdy przebieg |
| `hyperswap_1a_256` | zamiana twarzy | `face_swapper` |
| `gfpgan_1.4` | poprawa twarzy (domyślny model procesora) | `face_enhancer` |
| `wav2lip_gan_96` | synchronizacja ust (domyślny model procesora) | `lip_syncer` |
| `modnet` | usuwanie tła (domyślny model procesora) | `background_remover` |

Trzy ostatnie dociągnięto 10.10.2026 z wydań `facefusion/facefusion-assets` (GitHub): `gfpgan_1.4`
i `wav2lip_gan_96` z wydania `models-3.0.0`, `modnet` z `models-3.5.0`; sumy kontrolne sprawdzone funkcją
`validate_hash` programu.

Nie ma na dysku: pozostałych modeli `face_swapper` (w tym domyślnego w FaceFusion `inswapper_128` — na
serwerze podawaj zawsze `--face-swapper-model hyperswap_1a_256`), `codeformer`, `gpen_bfr_*`,
`restoreformer_plus_plus`, `wav2lip_96`, `edtalk_256`, modeli `age_modifier`, `deep_swapper`,
`expression_restorer`, `face_editor` (LivePortrait), `frame_colorizer`, `frame_enhancer` i innych modeli
`background_remover`.

## 2. Jak program pobiera modele

- Przy starcie każdy procesor buduje adresy modeli funkcją `resolve_download_url` i sprawdza dostępność
  serwerów (`curl` z limitem 5 s): najpierw `https://github.com/facefusion/facefusion-assets/releases/download/<wydanie>/<plik>`,
  potem `https://huggingface.co/facefusion/<wydanie>/resolve/main/<plik>` i `hf-mirror.com`
  (`--download-providers github huggingface`). Te zapytania dają kilka sekund narzutu przy każdym
  starcie, także gdy wszystkie modele są lokalne.
- Gdy `.hash` albo `.onnx` jest na dysku i suma się zgadza, program niczego nie pobiera.
- Gdy pliku brak, program uruchamia `curl` z zapisem do katalogu modeli. Konta pracujące na serwerze nie
  mają tam prawa zapisu, więc `curl` kończy się błędem. W oryginalnym FaceFusion 3.9.0 pętla postępu
  czekała wtedy bez końca na rozmiar pliku (proces wisiał na `downloading: 0%`). Na serwerze
  `facefusion/download.py` ma poprawkę z 10.10.2026: pętla kończy się, gdy `curl` zwróci błąd, a program
  wypisuje `validating hash for <model> failed` i kończy się kodem 1 po kilku sekundach (zmierzone:
  3,2 s dla `codeformer`). Zmiana jest widoczna w `git diff` katalogu programu.
- `force-download` (`--download-scope lite|full`) pobiera hurtem wszystkie modele zakresu — na serwerze
  nie używaj: zapisuje do katalogu tylko do odczytu, a `full` to dziesiątki GB.

## 3. Dołożenie brakującego modelu offline

Wykonuje właściciel serwera albo konto z sudo. Nazwę wydania odczytaj z kodu procesora:

```bash
F=/danaco-nexus/danaco-programs/wideo/awatary/facefusion/program
grep -n "resolve_download_url('models" $F/facefusion/processors/modules/face_enhancer/core.py | grep codeformer
```

Potem pobierz parę plików do pustego katalogu w `$TMPDIR`, sprawdź sumę i zainstaluj:

```bash
D=$(mktemp -d); cd "$D"
for e in hash onnx; do curl -sSLf -o codeformer.$e \
  https://github.com/facefusion/facefusion-assets/releases/download/models-3.0.0/codeformer.$e; done
cd $F && python-awatar-facefusion -I -c "import sys; sys.path.insert(0,'.'); from facefusion.hash_helper import validate_hash; print(validate_hash('$D/codeformer.onnx'))"
sudo install -o root -g root -m 644 "$D"/codeformer.onnx "$D"/codeformer.hash /danaco-nexus/danaco-programs/modele/wideo/facefusion/
```

`True` z `validate_hash` oznacza, że suma CRC32 pliku zgadza się z `.hash`. Po instalacji dopisz model
do tabeli w sekcji 1 i do pułapek w opisie programu w rejestrze.

## 4. Wybór modelu procesora

| Procesor | Model na serwerze | Uwagi z prób |
|---|---|---|
| `face_swapper` | `hyperswap_1a_256` | `--face-swapper-pixel-boost 256x256` (domyślnie) do `1024x1024` podnosi ostrość kosztem czasu |
| `face_enhancer` | `gfpgan_1.4` | `--face-enhancer-blend 0–100` (domyślnie 80) miesza wynik z oryginałem; `--face-enhancer-weight` trafia tylko do modeli z wejściem `weight` (`codeformer`), `gfpgan_1.4` go pomija |
| `lip_syncer` | `wav2lip_gan_96` | twarz w ustach liczona w 96×96 px — przy zbliżeniach usta są miękkie; `--lip-syncer-weight` (domyślnie 0,5) |
| `background_remover` | `modnet` | model portretowy; `--background-remover-fill-color R G B A` (domyślnie `0 0 0 0` — przezroczyste) |
| `face_debugger` | nie potrzebuje własnego modelu | `--face-debugger-items bounding-box face-landmark-5 face-landmark-68 face-mask …` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-facefusion` · danaco-id-1156 · plik `references/modele-i-pobieranie.md`
