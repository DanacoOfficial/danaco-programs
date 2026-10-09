---
name: torch-onnx-uruchamianie
description: "Uruchamianie i strojenie inferencji modeli na CPU serwera Danaco: onnxruntime_test (benchmark modelu ONNX, profil węzłów, wymiary symboliczne), torchrun (wiele procesów PyTorch/ONNX na jednej maszynie, gloo) i torchfrtrace (analiza zawieszeń rozproszonych zadań), środowisko wiedza (torch 2.14 CPU, onnxruntime 1.30). Skill uczy doboru wątków i procesów na pomiarach: powyżej 8 wątków brak zysku (isnet 328 ms przy 8 i 16 wątkach), podział na procesy torchrun nie przyspieszył wsadu (32 obrazy: 1×8 wątków 10–11 s, 4×2 13 s), profil po typie operacji (Conv 46%). Skrypty references/watki.py i wsad.py. Sięgaj przy „ile wątków dać modelowi”, „przyspiesz wsadowe przetwarzanie modelem”, „zmierz opóźnienie modelu ONNX”, „gdzie model traci czas”, „torchrun”, „zawieszony trening rozproszony”."
---

# torch-onnx-uruchamianie — wątki, procesy i pomiar inferencji na CPU

Serwer danaco-nexus: AMD Ryzen 9 9950X (16 rdzeni, 32 wątki, AVX-512), 125 GB RAM, bez GPU,
współdzielony przez wiele zadań. Narzędzia leżą w środowisku `wiedza`:

| Polecenie | Ścieżka | Do czego |
|---|---|---|
| `onnxruntime_test` | `/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/onnxruntime_test` | średnie opóźnienie modelu ONNX, profil |
| `torchrun` | `…/wiedza/bin/torchrun` | N procesów z `RANK`/`WORLD_SIZE`, `torch.distributed` (backend `gloo`) |
| `torchfrtrace` | `…/wiedza/bin/torchfrtrace` | analiza zrzutów „flight recordera” po zawieszeniu zadania rozproszonego |
| Python | `…/wiedza/bin/python` (torch 2.14.0+cpu, onnxruntime 1.30.0, dostawcy: CPU, Azure) | własne pomiary |
| Skrypty | `references/watki.py`, `references/wsad.py` (ten skill) | skalowanie wątków, wsad na procesy |

Modele ONNX do prób (bez pobierania): `/danaco-nexus/danaco-programs/modele/rembg/models/*/*.onnx` (u2netp 4,4 MB,
isnet-general-use 171 MB), `/danaco-nexus/danaco-programs/modele/docling/**/*.onnx` (klasyfikator figur, RapidOCR).

Wszystkie liczby sprawdzono 02.10.2026 (obciążenie serwera 5–15).

## 1. Ile wątków — reguła z pomiaru

```bash
W=/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python
nice -n 10 $W /danaco-nexus/danaco-programs/katalog/skille/torch-onnx-uruchamianie/references/watki.py MODEL.onnx 15
```

| Wątki intra-op | isnet-general-use (171 MB) | u2netp (4,4 MB) |
|---|---|---|
| 1 | 1233 ms | 204 ms |
| 2 | 738 ms | 116 ms |
| 4 | 473 ms | 76 ms |
| **8** | **329 ms** | **58 ms** |
| 16 | 327 ms | 59 ms |

Wnioski:
- **8 wątków to górna granica sensu** — 16 nie przyspiesza (przepustowość pamięci, wspólny serwer),
  a zabiera rdzenie innym. Ustawiaj jawnie: ONNX Runtime `SessionOptions.intra_op_num_threads = 8`,
  `inter_op_num_threads = 1`; PyTorch `torch.set_num_threads(8)` i `OMP_NUM_THREADS=8`.
- Domyślnie ONNX Runtime bierze wszystkie rdzenie — na zajętym serwerze to wolniej i nieuczciwie
  wobec innych zadań. Biblioteki wysokiego poziomu (rembg, docling, faster-whisper) zwykle
  przyjmują liczbę wątków w parametrze albo słuchają `OMP_NUM_THREADS`.
- Efektywność na wątek spada (isnet: 0,8 → 0,4 wywołania/s na wątek przy 8) — jeśli nie liczy się
  czas jednego obrazu, tylko łączna praca serwera, 4 wątki to dobry kompromis.

## 2. Wsad: jeden proces czy kilka (torchrun)

```bash
B=/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin
R=/danaco-nexus/danaco-programs/katalog/skille/torch-onnx-uruchamianie/references
$B/python $R/wsad.py MODEL.onnx 32 8                                        # 1 proces × 8 wątków
$B/torchrun --standalone --nproc-per-node 4 $R/wsad.py MODEL.onnx 32 2      # 4 procesy × 2 wątki
```

`wsad.py` dzieli listę zadań według `RANK`/`WORLD_SIZE` (zmienne ustawia `torchrun`). Wyniki:

| Model, wsad | 1×8 | 2×4 | 4×2 | 8×1 |
|---|---|---|---|---|
| isnet, 32 obrazy (cały proces) | 10,2–11,5 s | 12,1 s | 13,1 s (procesy po 9,7–10,5 s + start 1,2 s) | 14,4 s |
| u2netp, 200 obrazów | 13,2 s | — | 13,9–14,4 s | 13,1–13,7 s |

Wniosek: **na tym serwerze podział na procesy nie przyspiesza inferencji** przy tej samej sumie
wątków — wąskim gardłem jest pamięć i wspólny procesor, a `torchrun` dokłada ok. 1,2 s startu.
Procesy mają sens, gdy:
- przetwarzanie ma dużo pracy poza modelem w Pythonie (dekodowanie plików, zapis), jednowątkowej —
  wtedy procesy równoleglą tę część;
- model jest bardzo mały i narzut wywołania dominuje;
- potrzebna jest izolacja (awaria jednego elementu wsadu nie zatrzymuje reszty: `--max-restarts`).
Zawsze zmierz obie konfiguracje na próbce 20–50 elementów, zanim puścisz tysiące.

`torchrun` ustawia każdemu procesowi `OMP_NUM_THREADS=1`, jeśli zmienna nie była ustawiona
(komunikat „Setting OMP_NUM_THREADS … to be 1”). Liczbę wątków na proces podawaj jawnie, jak w
`wsad.py` (argument), żeby suma = 8.

Wzorzec `torch.distributed` (agregacja wyników między procesami):

```python
import torch, torch.distributed as dist
dist.init_process_group(backend="gloo")            # nccl wymaga GPU
t = torch.tensor([float(dist.get_rank() + 1)])
dist.all_reduce(t, op=dist.ReduceOp.SUM)           # 3 procesy: każdy widzi 6.0
dist.destroy_process_group()
```

Przydatne opcje: `--standalone` (jedna maszyna, bez konfiguracji sieci), `--nproc-per-node N`,
`-m pakiet.modul`, `--max-restarts K`, `--log-dir KATALOG -t 3` (logi procesów w osobnych plikach).

## 3. onnxruntime_test — szybki pomiar i profil

```bash
B=/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin
$B/onnxruntime_test model.onnx 20                                # avg latency
$B/onnxruntime_test --symbolic_dims "DynamicDimension.0=1,DynamicDimension.1=640,DynamicDimension.2=640" \
   /danaco-nexus/danaco-programs/modele/docling/RapidOcr/PP-OCRv6_det_small.onnx 5     # 130,8 ms; przy 736×736: 100,6 ms
$B/onnxruntime_test --profile model.onnx 5                        # + plik <model>_<data>.json (Chrome Trace)
```

- Wymiary dynamiczne domyślnie = 1. Dla modeli obrazu (detekcja OCR) to daje niespójne kształty
  i błąd `Shape mismatch attempting to re-use buffer`; podaj realne wymiary (`--symbolic_dims`,
  nazwy z `sess.get_inputs()`, dla PP-OCR wielokrotności 32).
- `onnxruntime_test` nie pozwala ustawić wątków (używa domyślnych, czyli wszystkich): u2netp
  zmierzył 162 ms, a `watki.py` przy 8 wątkach 58 ms. Do porównań i decyzji używaj `watki.py`;
  `onnxruntime_test` tylko do szybkiego „czy model w ogóle działa i jak długo mniej więcej”.
- Dane wejściowe są losowe — czas modeli zależnych od treści (np. NMS w detekcji) może się różnić
  od rzeczywistego.
- `--debug` czeka na naciśnięcie klawisza; w automatyzacji bez terminala od razu przechodzi dalej —
  nie używaj.

### Gdzie model traci czas — profil zsumowany po typie operacji

```bash
python3 -c "
import json, collections, sys
d = json.load(open(sys.argv[1])); c = collections.Counter()
for e in d:
    if e.get('cat') == 'Node' and e['name'].endswith('_kernel_time'): c[e['args'].get('op_name','?')] += e['dur']
s = sum(c.values()); print([(k, round(100*v/s, 1)) for k, v in c.most_common(6)])" u2netp.onnx_*.json
# [('Conv', 45.5), ('Concat', 15.8), ('Add', 10.6), ('ReorderInput', 8.8), ('Resize', 6.6)]
```

Jak czytać: dominacja `Conv`/`MatMul` = model liczy, przyspieszy go tylko mniejsza rozdzielczość
wejścia, mniejszy model albo kwantyzacja; duży udział `Reorder*`/`Concat`/`Transpose` = narzut
układu pamięci — pomaga `SessionOptions.graph_optimization_level = ORT_ENABLE_ALL` (domyślne)
i zapis zoptymalizowanego modelu (`optimized_model_filepath`). Plik profilu powstaje w bieżącym
katalogu — uruchamiaj w `$TMPDIR` i usuń po analizie (2–3 MB na przebieg).

## 4. torchfrtrace — zawieszony trening rozproszony

Rzadki przypadek: zadanie `torchrun` wisi bez wyjątku (jeden proces czeka na `all_reduce`, którego
inny nie wywołał). Mechanizm: ustaw `TORCH_FR_BUFFER_SIZE=2000` (stara nazwa
`TORCH_NCCL_TRACE_BUFFER_SIZE` działa z ostrzeżeniem o przestarzałości) i katalog zrzutów
`TORCH_FR_DUMP_TEMP_FILE=$TMPDIR/fr/slad_`; po zrzucie: `torchfrtrace $TMPDIR/fr -p slad_`
(`--allow-incomplete-ranks`, `--selected-ranks`, `-j` surowe wpisy). Na pustym katalogu narzędzie
zgłasza `Unable to automatically determine the common prefix` — podaj `-p`. Brak `tabulate` daje
tylko ostrzeżenie. Na tym serwerze sprawdzono obecność API (`torch._C._distributed_c10d._dump_fr_trace`),
nie pełny zrzut z prawdziwego zawieszenia `gloo`.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| model wolniejszy na zajętym serwerze niż w testach | domyślnie wszystkie rdzenie, rywalizacja | 8 wątków jawnie, `nice` |
| torchrun nie przyspiesza wsadu | ta sama suma wątków, ograniczenie pamięci | 1 proces × 8 wątków (sekcja 2) |
| każdy proces torchrun liczy bardzo wolno | `OMP_NUM_THREADS=1` ustawione przez torchrun | wątki na proces jawnie |
| `Shape mismatch attempting to re-use buffer` | wymiary dynamiczne = 1 | `--symbolic_dims` z realnymi wymiarami |
| `backend nccl not available` | brak GPU | `gloo` |
| plik JSON profilu w katalogu projektu | profil zapisuje się w bieżącym katalogu | uruchamiaj w `$TMPDIR` |
| różne czasy między przebiegami ±20% | współdzielony serwer | mediana z ≥15 powtórzeń, rozgrzewka, sprawdź `/proc/loadavg` |

## 6. Łączenie z innymi programami

`rembg`, `docling`, `piper` (ONNX), `python-mowa` (faster-whisper/CTranslate2: `cpu_threads`),
`python-wiedza` (embeddingi), `llama-cpp` (`-t 8`), `hyperfine` (benchmark całych poleceń z
powtórzeniami) — ta sama reguła 8 wątków i pomiar przed wsadem.

## 7. Licencje

PyTorch — BSD-3-Clause; ONNX Runtime — MIT. Modele testowe: u2netp/isnet (rembg) — Apache-2.0,
RapidOCR/PP-OCR — Apache-2.0.
