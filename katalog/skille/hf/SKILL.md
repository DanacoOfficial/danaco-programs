---
name: hf
description: "Klient Hugging Face Hub (hf 1.31, huggingface_hub): przegląd wspólnej pamięci podręcznej modeli serwera, ścieżka do pliku z cache bez sieci, kontrola integralności pobranych plików, ocena modelu przed użyciem (parametry, typ wag, pamięć, kwantyzacja GGUF) oraz rozpoznanie i pobranie modelu lub zbioru z Hub. Używaj zawsze, gdy trzeba sprawdzić, czy model jest już na serwerze i ile zajmuje, czy zmieści się w pamięci, czy pobranie nie jest uszkodzone, ile waży kwantyzacja przed pobraniem albo gdy zadanie wymaga pobrania pliku z Hugging Face. Samo uruchamianie modeli należy do poleceń dziedzinowych (bielik, florence2, llama-cli, transformers)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0037
  program: hf
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "1.31.0"
---

# hf

Na tym serwerze `hf` jest przede wszystkim narzędziem rozpoznania i kontroli: modele instaluje
operator w `/danaco-nexus/danaco-programs/modele/<dziedzina>/`, a programy katalogu czytają je ze
stałych ścieżek. Zanim cokolwiek pobierzesz, sprawdź oba miejsca, w których modele już leżą.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `hf` → `/danaco-nexus/danaco-programs/bin/hf` (środowisko Pythona `wiedza`) |
| wersja | `hf version` → 1.31.0 (format wiersza zależy od terminala: `version=1.31.0` albo `version: 1.31.0`) |
| tryb offline | `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1` ustawione dla wszystkich kont |
| wspólny cache | `HF_HOME=/danaco-nexus/danaco-cache/models/huggingface`, repozytoria w `hub/` (11 repozytoriów, 5,6 GB) |
| modele operatora | `/danaco-nexus/danaco-programs/modele/<dziedzina>/` — `hf cache list` ich nie widzi |
| `huggingface-cli` | wycofane, kończy się błędem; używaj tylko `hf` |

Tryb offline jest celowy: programy nie dociągają niczego po cichu. Każde zapytanie do Hub
(`hf models info`, `models list`, `download` pliku spoza cache, `--dry-run`) wymaga jawnego
`HF_HUB_OFFLINE=0` w poleceniu.

Kiedy co innego: uruchomienie modelu — polecenia dziedzinowe (`bielik`, `pllum`, `florence2`,
`llama-cli`, `sd-cpp`); praca z modelem w kodzie Pythona — `transformers`; logowanie, `hf upload`,
`hf jobs`, `hf endpoints` — tylko na wyraźne polecenie właściciela (token, płatna infrastruktura).

## Przepisy

### Wersja i tryb offline

```bash przepis
hf version
hf models info bert-base-uncased 2>&1 | grep -o 'offline mode is enabled' || true
# oczekiwane: 1.31.0
# oczekiwane: offline mode is enabled
```

Komunikat `offline mode is enabled` nie jest awarią — dopisz `HF_HUB_OFFLINE=0`, jeśli naprawdę
potrzebujesz sieci.

### Czy model jest już na serwerze

```bash przepis
hf cache list -q 2>/dev/null | grep -c '^model/'
hf cache list --json 2>/dev/null | jq -r '.[] | select(.repo_id=="stanfordnlp/stanza-pl") | "jest: " + .repo_id'
# opcja-spoza-pomocy: --json — hf cache list --help (Formatting options)
find /danaco-nexus/danaco-programs/modele -maxdepth 2 -iname '*bielik*' | head -1 | grep -q . && echo "modele operatora: bielik"
# oczekiwane: jest: stanfordnlp/stanza-pl
# oczekiwane: modele operatora: bielik
```

Filtry `hf cache list`: `--filter 'size>1GB'`, `type=model`, `accessed>7d`, sortowanie
`--sort size:desc`, `--limit N`. Filtra po nazwie nie ma — filtruj JSON przez `jq`.
Ostrzeżenie `Found N cache inconsistencies` to katalogi `refs/` bez `snapshots/` po nieudanych
próbach pobrania w trybie offline; `--show-warnings` mówi, który program próbował coś dociągnąć.

### Ścieżka do pliku z cache bez sieci

```bash przepis
P=$(hf download google-bert/bert-base-uncased config.json --quiet 2>/dev/null)
cp "$P" ./config.json && jq -r '"model_type: " + .model_type' config.json
# oczekiwane: model_type: bert
```

Bez `--quiet` wynik ma kolorowy znacznik `Downloaded` i prefiks `path:`, co psuje `$(…)`. Opcja
`--local-dir NOWY_KATALOG` w trybie offline nie kopiuje z cache (`Local entry not found`) — kopiuj
ścieżkę jak wyżej. W kodzie: `snapshot_download(repo, local_files_only=True)` albo ścieżka
bezwzględna w `from_pretrained`, co całkiem omija Hub.

### Ocena modelu na dysku bez wczytywania wag

```bash przepis
python3 - <<'EOF'
import json, struct
h = {"w": {"dtype": "F32", "shape": [2000, 1000], "data_offsets": [0, 8000000]}}
b = json.dumps(h).encode(); b += b' ' * ((8 - len(b) % 8) % 8)
open("model.safetensors", "wb").write(struct.pack('<Q', len(b)) + b + b'\0' * 8000000)
open("config.json", "w").write('{"model_type":"bert","torch_dtype":"float32"}')
EOF
python3 "$SKILL_DIR/scripts/zbadaj-model.py" .
# oczekiwane: typy {'F32': 2000000}
```

Skrypt czyta nagłówki safetensors i GGUF oraz `config.json` (sama biblioteka
standardowa, ułamek sekundy także dla plików wielu GB). Na prawdziwym modelu podaj katalog albo
plik `.gguf`, np. `/danaco-nexus/danaco-programs/modele/tekst/bielik-11b-v3-instruct-gguf/`.

### Integralność repozytorium w cache bez sieci

```bash przepis
mkdir -p r/blobs r/snapshots/abc
printf 'wagi modelu' > w.bin; S=$(sha256sum w.bin | cut -c1-64); cp w.bin "r/blobs/$S"
ln -s "../../blobs/$S" r/snapshots/abc/model.bin
bash "$SKILL_DIR/scripts/sprawdz-blobs.sh" r
printf 'X' >> "r/blobs/$S"
bash "$SKILL_DIR/scripts/sprawdz-blobs.sh" r || echo "kod=$?"
# oczekiwane: poprawnych: 1, problemów: 0
# oczekiwane: USZKODZONY
# oczekiwane: kod=1
```

`hf cache verify` porównuje z manifestem zdalnym, więc offline nie działa. Nazwy blobów są skrótami
treści (64 znaki — sha256 wag, 40 znaków — git sha1 małych plików), dlatego sprawdzenie lokalne
wystarcza. Dla wspólnego cache: `sprawdz-blobs.sh /danaco-nexus/danaco-cache/models/huggingface/hub/models--ORG--NAZWA`.

### Rozmiar kwantyzacji przed pobraniem (sieć)

```bash przepis
HF_HUB_OFFLINE=0 timeout 120 hf download google-bert/bert-base-uncased --include "*.safetensors" --dry-run
# oczekiwane: Will download 1 files
# oczekiwane: model.safetensors
```

`--dry-run` z `--include` to najszybszy sposób na rozmiar wybranej kwantyzacji GGUF
(`--include "*Q4_K_M*"`). Każdy wzorzec podawaj osobnym `--include`; `--include "*.json" "*.bin"`
traktuje drugi wzorzec jako nazwę pliku.

### Pobranie do katalogu modeli

```bash przepis-bez-uruchomienia
# powód: pobiera wagi z sieci do katalogu programów (zapis wymaga uprawnień operatora i zgody przy dużych plikach)
HF_HUB_OFFLINE=0 hf download ORG/MODEL --include "*.json" --include "*.safetensors" --revision SHA \
  --local-dir /danaco-nexus/danaco-programs/modele/DZIEDZINA/NAZWA
```

Zasady: zawsze najpierw `--dry-run`; pobrania powyżej 1 GB zgłaszaj, powyżej 10 GB tylko po
zatwierdzeniu właściciela. Do powtarzalnych wyników przypnij commit (`--revision`, pole `sha` z
`hf models info --format json`). Po pobraniu: `zbadaj-model.py` (parametry, pamięć), wpis do
`README.md` katalogu modeli i próbne uruchomienie programu z `HF_HUB_OFFLINE=1` jako dowód, że
niczego nie dociąga.

## Pamięć

Pamięć po wczytaniu ≈ parametry × bajty na parametr + narzut: F32 — 4 B, F16/BF16 — 2 B,
Q8_0 — ok. 1,06 B, Q4_K_M — ok. 0,6 B (7 mld parametrów: 28 / 14 / 7,5 / 4,2 GB). Dla modeli
językowych dolicz pamięć kontekstu (kilka GB przy 32 tys. tokenów). Przed wczytaniem modelu
powyżej 4 GB sprawdź `free -h`. Model zapisany w F32 wczytuj w fp16/bf16 — połowa pamięci bez
zauważalnej straty. Kwantyzacja GGUF na CPU: Q4_K_M na start, Q5_K_M/Q6_K gdy liczy się jakość,
poniżej Q4 tylko z braku pamięci (wyraźny spadek jakości polszczyzny).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `offline mode is enabled` | globalne `HF_HUB_OFFLINE=1` | plik z cache: `--quiet`; Hub: `HF_HUB_OFFLINE=0` w poleceniu |
| `Local entry not found` przy `--local-dir` | offline i nowy katalog | skopiuj ścieżkę z `--quiet` |
| `Access denied … requires approval` | repozytorium gated | decyzja właściciela (akceptacja warunków, token) |
| program „wisi” przy pierwszym starcie | próbuje pobrać model | sprawdź cache i katalog modeli, podaj ścieżkę lokalną |
| OOM przy wczytaniu | wagi F32 albo za długi kontekst | fp16/bf16 albo kwantyzacja |
| `Unsupported filter key` | filtr po nazwie | `--json` i `jq` |

Nie używaj `hf cache prune` ani `hf cache rm` na wspólnym cache bez uzgodnienia — korzystają z
niego inne programy.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/zbadaj-model.py` | przed wczytaniem lub pobraniem modelu: architektura, parametry, typy wag, pamięć (katalog, `.safetensors`, `.gguf`) |
| `scripts/sprawdz-blobs.sh` | po pobraniu albo przy podejrzeniu uszkodzenia repozytorium w cache (kod 1 przy problemie) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hf` · danaco-id-0037 · plik `SKILL.md`
