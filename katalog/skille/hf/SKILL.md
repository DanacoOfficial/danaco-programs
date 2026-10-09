---
name: hf
description: "Oficjalny klient wiersza poleceń Hugging Face Hub (biblioteka huggingface_hub, polecenie `hf`, wcześniejsza nazwa `huggingface-cli`) — przegląd i zarządzanie WSPÓLNĄ, już pobraną pamięcią podręczną modeli i zbiorów danych serwera (`hf cache list`, kontrola integralności bez sieci), ocena modelu przed użyciem lub pobraniem (licencja, liczba parametrów, pamięć, kwantyzacja – `hf models info`, `hf download --dry-run`, skrypt badający safetensors/GGUF na dysku), oraz pobieranie pojedynczych plików (`hf download`). Sięgaj po ten skill, gdy trzeba sprawdzić, JAKIE modele już leżą na serwerze i ile zajmują, czy model zmieści się w pamięci, jaka jest jego licencja, czy pobranie nie jest uszkodzone, albo gdy zadanie wymaga pobrania małego, konkretnego pliku z Hub — NIE gdy zadanie to praca z już zainstalowanym modelem domenowym (od tego są dedykowane polecenia: `florence2`, `rapidocr`, `bielik`, `whisperx` itd.)."
---

# hf — klient Hugging Face Hub i ocena modeli przed użyciem

## 1. Do czego służy i kiedy sięgać

`hf` (pakiet `huggingface_hub`) obsługuje repozytoria Hugging Face: metadane, pliki, pobieranie,
pamięć podręczną. Na serwerze Nexusa jest narzędziem **rozpoznania i kontroli**, nie instalatorem:
modele instaluje operator w `/danaco-nexus/danaco-programs/modele/<dziedzina>/` (382 GB, stan 02.10.2026), a
programy katalogu mają do nich ustalone ścieżki.

Typowe pytania, na które ten skill odpowiada:
- Czy model X jest już na serwerze (w `/danaco-nexus/danaco-programs/modele` albo we wspólnym cache)?
- Ile ma parametrów, w jakim typie są wagi i ile pamięci zajmie po wczytaniu?
- Jaka jest licencja i czy repozytorium jest „gated” (wymaga akceptacji warunków)?
- Ile waży konkretna kwantyzacja GGUF, zanim ktokolwiek ją pobierze?
- Czy pobrane pliki nie są uszkodzone lub niedokończone?

**Kiedy NIE używać:** do uruchamiania modeli (dedykowane polecenia: `florence2`, `bielik`,
`whisperx`, `llama-cpp`…), do logowania i wysyłania (`hf auth login`, `hf upload` – wymagają tokenu,
to decyzja właściciela), do `hf jobs`/`hf endpoints` (płatna infrastruktura HF, poza serwerem).

## 2. Uruchamianie na serwerze Nexusa

```
hf version        # version=1.31.0   (/danaco-nexus/danaco-programs/bin/hf → środowisko python „wiedza”)
hf env            # cache, zmienne, wersje; „Has saved token ?: False”
```
`huggingface-cli` **nie działa** (komunikat „deprecated and no longer works”, kod 1) – tylko `hf`.

**Tryb offline jest globalny.** `HF_HUB_OFFLINE=1` i `TRANSFORMERS_OFFLINE=1` są ustawione dla
wszystkich kont. Skutek: wszystko, co pyta Hub (`hf models info`, `models list`, `models card`,
`download` pliku spoza cache, `--dry-run` nowego repo), kończy się `offline mode is enabled`.
Zapytanie o metadane (bez pobierania) na koncie z siecią robi się jawnie:
```bash
HF_HUB_OFFLINE=0 hf models info ORG/MODEL --format json
```
Sprawdzone 02.10.2026 na koncie admin: działa (`bert-base-uncased`: `"safetensors": {"total":
110106428}`, `"gated": false`). Pobieranie wag to decyzja operatora – patrz 4.6.

**Wspólny cache** (`HF_HOME=/danaco-nexus/danaco-cache/huggingface`, grupa `programy-zapis`):
```
HF_HUB_CACHE=/danaco-nexus/danaco-cache/huggingface/hub      HF_TOKEN_PATH=/danaco-nexus/danaco-cache/huggingface/token
```
02.10.2026: 10 repozytoriów, 5,6 GB, m.in. `laion/CLIP-ViT-H-14…` 3,9 G, `stanfordnlp/stanza-pl`
412 M, `hexgrad/Kokoro-82M` 327 M, `docling-project/docling-models` 358 M. **`hf cache list` nie widzi
modeli z `/danaco-nexus/danaco-programs/modele`** – te programy czytają je ze ścieżki wprost (np. `florence2` z
`/danaco-nexus/danaco-programs/modele/obraz/florence-2-large-hf`). Szukając modelu, sprawdzaj oba miejsca (4.1).

## 3. Wiedza potrzebna do dobrej oceny modelu

**Struktura cache** – `models--ORG--NAZWA/`:
- `blobs/` – właściwe pliki, nazwane skrótem treści: **64 znaki = sha256** (pliki LFS: wagi),
  **40 znaków = git sha1** (małe pliki tekstowe). Plik `*.incomplete` = przerwane pobieranie.
- `snapshots/<commit>/` – dowiązania symboliczne o normalnych nazwach (`config.json`,
  `model.safetensors`) wskazujące na bloby. To tę ścieżkę podaje się programom.
- `refs/main` – commit, na który wskazuje gałąź. Samo `refs/` bez `snapshots/` to ślad nieudanej
  próby pobrania w trybie offline – `hf cache list` zgłasza to jako „cache inconsistencies” (02.10.2026:
  33 takie wpisy, m.in. `speakleash--Bielik-Guard-0.5B-v1.1`, `PaddlePaddle--PP-OCRv5_server_det`).
  Nieszkodliwe, ale mówią, które programy próbowały coś dociągnąć i nie dostały.

**Pamięć potrzebna do wczytania modelu** ≈ liczba parametrów × bajty na parametr + narzut:

| Postać wag | Bajty/parametr | 7 mld parametrów | Uwagi |
|---|---|---|---|
| F32 | 4 | ~28 GB | często tak zapisane małe modele wizyjne/audio |
| F16 / BF16 | 2 | ~14 GB | standard dla LLM i dyfuzji |
| INT8 / Q8_0 | ~1,06 | ~7,5 GB | jakość praktycznie bez zmian |
| Q4_K_M (GGUF) | ~0,6 (≈ 4,8–5 bitów) | ~4,2 GB | rozsądny kompromis dla LLM na CPU |

Do LLM dolicz **pamięć kontekstu (KV cache)** – rośnie liniowo z długością kontekstu; dla modeli
7–12 mld przy 32 tys. tokenów to kilka GB. Przed wczytaniem modelu > 4 GB sprawdź `free -h`.

**Licencja:** czytaj z karty (`README.md`, pole `license:` w nagłówku YAML) albo z pliku `LICENSE`.
Tag `license:other` lub brak tagu = przeczytaj tekst. Częste pułapki: `cc-by-nc-*` (zakaz użycia
komercyjnego), licencje modeli Llama/Gemma (własne warunki, limity użytkowników), modele „gated”
(metadane dostępne, pobranie `Access denied. This repository requires approval.` – sprawdzone
02.10.2026 na `speakleash/Bielik-Guard-0.5B-v1.1`). Licencja modelu jest niezależna od licencji
`huggingface_hub` (Apache 2.0).

**Wersjonowanie:** repozytoria się zmieniają. Do powtarzalnych wyników zapisuj commit (`refs/main`,
pole `sha` w `models info`) i pobieraj z `--revision <sha>`.

## 4. Przepisy (sprawdzone 02.10.2026)

### 4.1 Czy model jest już na serwerze
```bash
hf cache list                                       # repozytoria w cache wspólnym, rozmiar, ostatni dostęp
hf cache list --format json | python3 -c "import json,sys;[print(r['repo_id'],r['size_on_disk']) for r in json.load(sys.stdin)]"
hf cache list --filter "size>1GB" --sort size:desc   # filtry: refs, modified, accessed, type, size (nie name)
find /danaco-nexus/danaco-programs/modele -maxdepth 3 -iname '*bielik*'    # modele instalowane przez operatora
```
`hf cache list --show-warnings` pokazuje niespójności (3).

### 4.2 Zbadaj model na dysku bez wczytywania wag
```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/hf/references/zbadaj-model.py \
  /danaco-nexus/danaco-programs/modele/ocena/siglip-so400m-patch14-384 /danaco-nexus/danaco-programs/modele/obraz/chroma1-hd-gguf/Chroma1-HD-Q4_K_M.gguf
```
Skrypt (sama biblioteka standardowa, ~0,02 s) czyta nagłówki safetensors i GGUF, `config.json` i
licencję z karty. Wynik próby:
```
== …/siglip-so400m-patch14-384
  model_type=siglip architectures=['SiglipModel'] torch_dtype=float32
  licencja: apache-2.0
  pliki safetensors: 1, parametrów 0.878 mld, typy {'F32': 877960498}
  wagi w obecnej postaci: 3.51 GB; fp16/bf16: 1.76 GB; int8: 0.88 GB; 4 bit: 0.49 GB
== …/Chroma1-HD-Q4_K_M.gguf
GGUF v3, tensorów 643, parametrów 8.90 mld, plik 5.57 GB
  general.architecture = flux
  bitów na parametr ≈ 5.00
```
Wnioski, które z tego wynikają: SigLIP zapisany w F32 zajmie 3,5 GB, a wczytany z `torch_dtype=float16`
połowę tego bez zauważalnej straty; Chroma Q4_K_M ≈ 5 bitów/parametr. Katalog bez `*.safetensors` (np. `whisper-large-v3-turbo`
w formacie CTranslate2) – licz z rozmiaru plików (`du -sh`).

### 4.3 Integralność pobranych plików – bez sieci
`hf cache verify` porównuje z manifestem zdalnym, więc w trybie offline nie działa. Ponieważ nazwy
blobów są skrótami treści, sprawdzenie lokalne wystarcza:
```bash
/danaco-nexus/danaco-programs/katalog/skille/hf/references/sprawdz-blobs.sh /danaco-nexus/danaco-cache/huggingface/hub/models--charactr--vocos-mel-24khz
# poprawnych: 4, problemów: 0
```
Skrypt liczy sha256 (wagi) lub git sha1 (małe pliki), zgłasza `*.incomplete` i zerwane dowiązania
w `snapshots/`. Sprawdzone: CLIP-ViT-H 3,9 GB – 2,0 s; kopia z jednym zmienionym bajtem →
`USZKODZONY 97ec97…`, kod 1. Pliki modeli spoza cache (`/danaco-nexus/danaco-programs/modele`) sprawdzisz tylko
wobec sum z Hub (`--expand siblings` w CLI ich nie podaje; trzeba Pythona):
```bash
HF_HUB_OFFLINE=0 /danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python -c "
from huggingface_hub import HfApi
for s in HfApi().model_info('ORG/MODEL', files_metadata=True).siblings:
    print(s.rfilename, s.size, s.lfs.sha256 if s.lfs else '-')"
sha256sum /danaco-nexus/danaco-programs/modele/<dziedzina>/<nazwa>/*.safetensors      # porównaj
```
Sprawdzone na `charactr/vocos-mel-24khz`: `pytorch_model.bin 54365991 97ec976a…` = nazwa bloba w cache.

### 4.4 Ścieżka do pliku z cache dla programu (offline)
```bash
hf download google-bert/bert-base-uncased config.json --quiet        # sama ścieżka (z --quiet!)
cp "$(hf download google-bert/bert-base-uncased config.json --quiet)" ./config.json
```
Bez `--quiet` wynik ma kolorowe „✓ Downloaded” i prefiks `path:`, co psuje `$(…)`.
`--local-dir NOWY_KATALOG` w trybie offline **nie** kopiuje z cache (`Local entry not found`) – kopiuj
jak wyżej. W Pythonie:
```python
from huggingface_hub import snapshot_download, try_to_load_from_cache
snapshot_download('charactr/vocos-mel-24khz', local_files_only=True)   # → …/snapshots/0feb3fdd…
try_to_load_from_cache('charactr/vocos-mel-24khz', 'config.yaml')        # ścieżka albo None
```
`transformers`: `AutoModel.from_pretrained('/pełna/ścieżka/katalogu', local_files_only=True)` – ścieżka
bezwzględna omija Hub całkowicie i nie zostawia śladów `refs/`.

### 4.5 Rozpoznanie modelu na Hub przed decyzją o pobraniu (konto z siecią)
```bash
export HF_HUB_OFFLINE=0
hf models list --search bielik --sort downloads --limit 5          # kandydaci
hf models info speakleash/Bielik-11B-v3.0-Instruct --format json   # licencja w tags, safetensors.total, gated, sha
hf download speakleash/Bielik-11B-v3.0-Instruct-GGUF --include "*Q4_K_M*" --dry-run
# [dry-run] Will download 1 files (out of 1) totalling 6.7G.
```
`--dry-run` z `--include` to najszybszy sposób na rozmiar konkretnej kwantyzacji (0,7 s). Filtry
`models list`: `--author`, `--pipeline-tag`, `--num-parameters`, `--gated/--no-gated`, `--filter TAG`.

**Wybór kwantyzacji GGUF dla CPU** (reguła praktyczna): Q4_K_M jako punkt wyjścia; Q5_K_M/Q6_K gdy
liczy się jakość i jest pamięć; Q8_0 do porównań jakości; poniżej Q4 (Q3_K, IQ2) tylko gdy model inaczej
się nie mieści – wyraźny spadek jakości, zwłaszcza w języku polskim. Szczegóły uruchamiania:
skill `llama-cpp`.

### 4.6 Pobranie (operator, za zgodą właściciela przy dużych plikach)
```bash
HF_HUB_OFFLINE=0 hf download ORG/MODEL --include "*.json" --include "*.safetensors" --revision <sha> \
  --local-dir /danaco-nexus/danaco-programs/modele/<dziedzina>/<nazwa>
```
Każdy wzorzec osobnym `--include` – `--include "*.json" "*.bin"` traktuje drugi wzorzec jako nazwę
pliku (`File not found in repository`, sprawdzone). Zasady serwera: pobrania > 1 GB zgłaszaj, > 10 GB tylko po zatwierdzeniu; zawsze najpierw
`--dry-run`. Po pobraniu: 4.2 (parametry, licencja) i wpis do `README.md` katalogu modeli.
Nie używaj `hf cache prune`/`hf cache rm` na cache wspólnym bez uzgodnienia – inne programy z niego
korzystają.

## 5. Typowe błędy i jak je rozpoznać

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `Cannot reach https://huggingface.co/…: offline mode is enabled` | globalne `HF_HUB_OFFLINE=1` | lokalnie: 4.4; metadane: `HF_HUB_OFFLINE=0` (4.5) |
| `Local entry not found` przy `--local-dir` | offline + nowy katalog | kopiuj ścieżkę z `--quiet` (4.4) |
| `Access denied. This repository requires approval.` | repo „gated” | decyzja właściciela (akceptacja warunków, token) |
| `Unsupported filter key` | `--filter "name=…"` | filtruj JSON potokiem (4.1) |
| program „wisi” przy pierwszym starcie | próbuje pobierać model | sprawdź 4.1; podaj ścieżkę lokalną |
| `Found N cache inconsistencies` | `refs/` bez `snapshots/` po nieudanych próbach | `--show-warnings`; zwykle nieszkodliwe |
| OOM przy wczytaniu | wagi F32 lub za duży kontekst | 4.2 → wczytaj w fp16/bf16 lub kwantyzacji |
| `Warning: You are sending unauthenticated requests` | brak tokenu | nieszkodliwe przy zapytaniach o metadane |

## 6. Łączenie z innymi programami i kontrola wyniku

- **Przed uruchomieniem programu AI** (`florence2`, `python-nlp-pl`, `ocena-estetyki`…): 4.1 i 4.2 –
  czy model jest na dysku, ile zajmie (`free -h`), czy licencja pozwala na użycie w zleceniu.
- **`llama-cpp`**: wybór pliku GGUF – 4.2 pokaże architekturę, kontekst i bity/parametr.
- **`jq`/`python3 -c`** do przetwarzania `--format json`.
- **Kontrola końcowa po pobraniu przez operatora:** `sprawdz-blobs.sh` (cache) lub sumy sha256 z
  `HfApi().model_info(…, files_metadata=True)` (katalog modeli, 4.3), `zbadaj-model.py`, próbne uruchomienie programu
  z `HF_HUB_OFFLINE=1` (dowód, że niczego nie dociąga).

## 7. Licencja

`huggingface_hub` – Apache 2.0. Licencja każdego modelu/zbioru danych jest osobna – sprawdzaj ją przed
użyciem w projekcie komercyjnym (3, 4.2), nie zakładaj niczego na podstawie publicznej dostępności.
