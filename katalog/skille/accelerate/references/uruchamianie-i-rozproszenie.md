---
skill: accelerate
danaco-id: danaco-id-0030
program: accelerate
plik: references/uruchamianie-i-rozproszenie.md
temat: "accelerate launch na serwerze bez GPU: jeden proces, wiele procesów CPU, konfiguracja, zapis stanu"
---

# Uruchamianie skryptów: jeden proces i wiele procesów na CPU

## Kiedy czytać ten plik

Czytaj, gdy uruchamiasz skrypt treningu albo inferencji przez Accelerate, gdy skrypt ma pracować
w kilku procesach na CPU, gdy `accelerate launch` mimo `--num_processes 2` startuje jeden proces,
albo gdy przenosisz skrypt napisany pod GPU na ten serwer.

## Jak Accelerate wybiera tryb na tym serwerze

| Wywołanie | Wynik (sprawdzone 10.10.2026) |
|---|---|
| `accelerate launch --cpu skrypt.py` | jeden proces, `DistributedType.NO` |
| `accelerate launch --num_processes 2 skrypt.py` | nadal jeden proces: bez GPU działa prosty uruchamiacz |
| `accelerate launch --config_file …` z `distributed_type: MULTI_CPU` | jeden proces; wiele procesów CPU Accelerate uruchamia tylko przez `mpirun` (`--mpirun_hostfile`), którego na serwerze nie ma |
| `ACCELERATE_USE_CPU=true torchrun --nproc_per_node 2 skrypt.py` | dwa procesy, `DistributedType.MULTI_CPU` (gloo) |
| `torchrun --nproc_per_node 2 skrypt.py` bez zmiennej | dwa procesy, ale każdy z `num_processes 1` — Accelerator nie łączy ich w grupę |

Wniosek: do wielu procesów na CPU używaj `torchrun` z `ACCELERATE_USE_CPU=true`; skrypt tworzy
`Accelerator()` bez argumentu `cpu=True` (ten argument wymusza tryb jednoprocesowy).

## Kiedy wiele procesów się opłaca

Podział na procesy przyspiesza trening dopiero wtedy, gdy jedna partia danych liczy się dłużej niż
wymiana gradientów między procesami. Przy małych modelach i krótkich partiach zysk bywa zerowy, bo
każdy krok czeka na synchronizację. Zmierz czas jednej epoki w jednym procesie i w dwóch, zanim
uruchomisz długi trening; na współdzielonym serwerze dwa procesy po cztery wątki to rozsądna granica.

## Wątki

Każdy proces bierze domyślnie wszystkie rdzenie dla obliczeń torch. Przy N procesach ustaw
`OMP_NUM_THREADS` tak, by N × wątki nie przekraczało 8 na współdzielonym serwerze, i uruchamiaj pod
`nice -n 10`. `accelerate launch --num_cpu_threads_per_process N` działa tylko w trybie z `mpirun`.

## Konfiguracja

- `accelerate config default --config_file plik.yaml` zapisuje konfigurację do wskazanego pliku.
  Bez `--config_file` plik trafia do `$HF_HOME/accelerate/default_config.yaml`, czyli do wspólnej
  pamięci podręcznej `/danaco-nexus/danaco-cache/models/huggingface` i zmienia zachowanie `accelerate` innym
  kontom — zawsze podawaj własną ścieżkę.
- `accelerate config` bez argumentów zadaje pytania interaktywne — w zadaniu agenta nie używaj.
- Wzorzec dla CPU: `assets/konfiguracja-cpu.yaml` (`distributed_type: 'NO'`, `use_cpu: true`,
  `mixed_precision: 'no'`).
- Ostrzeżenia „The following values were not passed to `accelerate launch`…” znikają, gdy podasz
  `--config_file` albo komplet `--num_processes`, `--num_machines`, `--mixed_precision`,
  `--dynamo_backend`.

## Mieszana precyzja na CPU

`--mixed_precision bf16` i `fp16` z `--cpu` uruchamiają się (sprawdzone 10.10.2026 na skrypcie
paczki, kod 0), ale przyspieszenie na CPU zależy od procesora i rozmiaru modelu, a bf16 zmienia
wynik (strata 0,0001 zamiast 0,0000 na tym samym zadaniu). Zaczynaj od `no` i mierz czas oraz jakość.

## Zapis i wznawianie

`acc.save_state("katalog")` zapisuje model (`model.safetensors`), optymalizator (`optimizer.bin`)
i stany losowania (`random_states_0.pkl`); `acc.load_state("katalog")` wznawia trening. Zapis rób
na końcu epoki i trzymaj w katalogu projektu, nie w `$TMPDIR` (czyszczony po 2 dniach).

## Przenoszenie skryptu z GPU

1. Usuń `.cuda()` i `.to("cuda")`; obiekty przekazuj przez `acc.prepare(...)`.
2. `loss.backward()` zamień na `acc.backward(loss)`.
3. Wypisuj przez `acc.print(...)` (tylko proces główny), metryki zbieraj `acc.gather(...)`.
4. Zmniejsz rozmiar partii i model: CPU jest o rzędy wielkości wolniejszy od GPU.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `accelerate` · danaco-id-0030 · plik `references/uruchamianie-i-rozproszenie.md`
