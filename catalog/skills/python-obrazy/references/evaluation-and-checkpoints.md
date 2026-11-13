---
skill: python-obrazy
danaco-id: danaco-id-0045
program: python-obrazy
plik: references/evaluation-and-checkpoints.md
temat: "Ocena zgodności obrazu z opisem (SigLIP) i rozpoznanie plików safetensors bez wczytywania wag"
---

# Ocena wariantów i rozpoznanie checkpointów

## Kiedy czytać ten plik

Czytaj, gdy trzeba wybrać z kilku wygenerowanych wariantów ten, który pasuje do opisu, odsiać
nietrafione obrazy w skrypcie albo rozpoznać nieznany plik `.safetensors` (co zawiera, ile pamięci
zajmie) przed decyzją, czy go wczytywać.

## SigLIP: zgodność obrazu z opisem

`scripts/clipscore.py "opis1|opis2|…" obraz…` używa modelu
`/danaco-nexus/danaco-programs/models/ocena/siglip-so400m-patch14-384` (około 7 s na obraz z
wczytaniem modelu) i wypisuje kosinus oraz prawdopodobieństwo sigmoid dla każdego opisu.

Czytaj wyniki względnie. Kosinusy SigLIP są niskie (0,10–0,20 dla trafnego opisu), więc porównuj
z opisami alternatywnymi. Pomiar 10.10.2026: szkic Turbo czerwonego kubka na drewnie — „red mug on
a wooden table” p 0,983, „black mug on marble” p 0,000; po przeróbce img2img z siłą 0,5 (marmur,
kubek nadal czerwony) — p 0,651 wobec 0,188. Metryka nie wykrywa pewnie zdublowanych obiektów ani
błędów anatomii — decyzja zawsze po obejrzeniu obrazu.

`ocena/clip-vit-l-14` to plik w formacie OpenAI CLIP, nie wczyta się przez `transformers`. Ocenę
estetyki dają `ocena/aesthetic-predictor-v2-5`, `hpsv2`, `imagereward` (program `python-ocena`).

## Co jest w pliku `.safetensors`

`scripts/safetensors-info.py plik.safetensors` czyta tylko nagłówek: liczbę tensorów, parametrów,
typy i najczęstsze prefiksy kluczy, oraz szacuje pamięć w float32 i float16. RealVisXL: 2526 tensorów
F16, 3,47 mld parametrów (≈ 13,9 GB w float32, zgodnie z 21 GB szczytu potoku).

Rozpoznanie po prefiksach:

| Prefiks | Co to jest |
|---|---|
| `model.diffusion_model.*` | UNet SDXL w jednym pliku oryginalnym |
| `conditioner.embedders.*` | enkodery tekstu SDXL w jednym pliku |
| `first_stage_model.*` | VAE w jednym pliku |
| `down_blocks.*`, `up_blocks.*` | UNet w formacie diffusers |
| `double_blocks.*`, `single_blocks.*` | FLUX |
| `encoder.*`, `decoder.*` | samo VAE |

Serwer ma 125 GB RAM — wąskim gardłem jest czas CPU, nie pamięć.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-obrazy` · danaco-id-0045 · plik `references/evaluation-and-checkpoints.md`
