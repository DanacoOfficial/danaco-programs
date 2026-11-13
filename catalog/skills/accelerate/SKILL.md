---
name: accelerate
description: "Hugging Face Accelerate 1.15 w środowisku python-obrazy (torch 2.14 CPU): uruchamia skrypty treningu i inferencji PyTorch bez zmian kodu na jednym procesie albo wielu procesach CPU, zapisuje i wznawia stan treningu, szacuje pamięć modelu z Hugging Face (estimate-memory), scala wagi FSDP (merge-weights) i wypisuje środowisko do zgłoszenia błędu (env). Sięgaj po ten skill przy zleceniach: uruchom skrypt treningu albo dostrajania na CPU, przenieś skrypt z GPU na serwer, trening w kilku procesach, ile pamięci zajmie model, wersje torch i accelerate do zgłoszenia, połącz podzielony punkt kontrolny, a także gdy accelerate launch startuje tylko jeden proces. Zwykła inferencja jednego modelu to python-obrazy albo transformers."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, bez GPU); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0030
  program: accelerate
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "1.15.0"
---

# accelerate — skrypty PyTorch bez zmian kodu na tym serwerze

Accelerate opakowuje model, optymalizator i dane (`acc.prepare`), żeby ten sam skrypt działał na
CPU, GPU i wielu maszynach. Serwer nie ma GPU, więc w praktyce: jeden proces na CPU albo kilka
procesów CPU przez `torchrun`, zapis stanu do wznowienia i narzędzia pomocnicze.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/accelerate` (interpreter środowiska `obraz/python-obrazy/srodowisko`, Python 3.13.15) |
| wersje | Accelerate 1.15.0, PyTorch 2.14.0+cpu, akcelerator: brak |
| podpolecenia | `config`, `env`, `launch`, `estimate-memory`, `merge-weights`, `test`, `to-fsdp2`, `tpu-config` |
| domyślna konfiguracja | `$HF_HOME/accelerate/default_config.yaml` = wspólna pamięć podręczna — nie zapisuj tam |
| tryb sieci | `HF_HUB_OFFLINE=1`; `estimate-memory` wymaga `HF_HUB_OFFLINE=0` |

## Kiedy accelerate, a kiedy inny program

| Zadanie | Program |
|---|---|
| trening lub dostrajanie skryptem PyTorch, wiele procesów CPU, zapis stanu | `accelerate` (+ `torchrun`) |
| inferencja jednego modelu obrazu w Pythonie | `python-obrazy` |
| modele tekstu i NLP w Pythonie | `transformers`, `python-wiedza` |
| generowanie obrazu gotowym poleceniem | `sd-cpp`, `comfyui` |
| rozmiar i parametry modelu leżącego na dysku | `hf` (skrypt `zbadaj-model.py`) |

## Przepisy

### Środowisko do zgłoszenia błędu

```bash przepis
accelerate env > env.txt 2>&1
grep -E 'Accelerate. version|PyTorch version' env.txt
# oczekiwane: `Accelerate` version: 1.15.0
# oczekiwane: PyTorch version: 2.14.0+cpu
```

### Trening na CPU z zapisem stanu

```bash przepis
# limit: 300
OMP_NUM_THREADS=4 accelerate launch --config_file "$SKILL_DIR/assets/konfiguracja-cpu.yaml" "$SKILL_DIR/scripts/trening-cpu.py" > trening.log 2>&1
grep -E 'procesy|stan zapisany' trening.log
ls stan
# oczekiwane: procesy 1, typ DistributedType.NO
# oczekiwane: stan zapisany
# oczekiwane: model.safetensors
```

Skrypt paczki to wzorzec: `Accelerator()`, `acc.prepare`, `acc.backward`, `acc.gather`,
`acc.print`, `acc.save_state`. Wznowienie: `acc.load_state("stan")` przed pętlą.

### Dwa procesy na CPU

```bash przepis
# limit: 300
ACCELERATE_USE_CPU=true OMP_NUM_THREADS=2 torchrun --nproc_per_node 2 "$SKILL_DIR/scripts/trening-cpu.py" > dwa.log 2>&1
grep procesy dwa.log
# oczekiwane: procesy 2, typ DistributedType.MULTI_CPU
```

`accelerate launch --num_processes 2` na tym serwerze startuje jeden proces (wiele procesów CPU
uruchamia tylko przez `mpirun`, którego nie ma) — szczegóły w `references/startup-and-distribution.md`.

### Własna konfiguracja zamiast wspólnej

```bash przepis
accelerate config default --config_file moja.yaml > /dev/null
grep -o '"distributed_type": "NO"' moja.yaml
# oczekiwane: "distributed_type": "NO"
```

### Szacunek pamięci modelu z Hugging Face

```bash przepis
# limit: 200
HF_HUB_OFFLINE=0 timeout 150 accelerate estimate-memory google-bert/bert-base-uncased --library_name transformers > pamiec.txt 2>&1
grep -o 'float32.*417.65 MB' pamiec.txt
# oczekiwane: 417.65 MB
```

Bez `HF_HUB_OFFLINE=0` polecenie kończy się mylącym „Repo … is gated” (`references/memory-and-weights.md`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `--num_processes 2` daje jeden proces | brak GPU i `mpirun` | `ACCELERATE_USE_CPU=true torchrun --nproc_per_node N` |
| `torchrun` startuje N procesów, każdy z `num_processes 1` | brak `ACCELERATE_USE_CPU` albo `Accelerator(cpu=True)` w skrypcie | zmienna środowiska, `Accelerator()` bez `cpu=True` |
| ostrzeżenia o brakujących wartościach `launch` | brak konfiguracji | `--config_file assets/konfiguracja-cpu.yaml` |
| konfiguracja zmienia zachowanie innym kontom | zapis do `$HF_HOME/accelerate` | zawsze `--config_file` z własną ścieżką |
| `estimate-memory`: „Repo … is gated” | tryb offline | `HF_HUB_OFFLINE=0` |
| proces zajmuje wszystkie rdzenie | domyślne wątki torch | `OMP_NUM_THREADS`, `nice -n 10` |
| `accelerate config` czeka na odpowiedzi | tryb interaktywny | `config default --config_file …` |

## Aliasy

`accelerate-config`, `accelerate-estimate-memory`, `accelerate-launch`, `accelerate-merge-weights`
to osobne punkty wejścia tych samych podpoleceń (np. `accelerate-launch --cpu skrypt.py`).

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/startup-and-distribution.md` | uruchamianie, wiele procesów CPU, wątki, mieszana precyzja, zapis stanu, przenoszenie skryptu z GPU |
| `references/memory-and-weights.md` | szacunek pamięci modelu przed pobraniem, scalanie wag FSDP |
| `scripts/trening-cpu.py` | wzorzec skryptu Accelerate do skopiowania i próba, czy środowisko działa |
| `assets/konfiguracja-cpu.yaml` | gotowa konfiguracja jednego procesu na CPU do `--config_file` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `accelerate` · danaco-id-0030 · plik `SKILL.md`
