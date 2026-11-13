---
skill: accelerate
danaco-id: danaco-id-0030
program: accelerate
plik: references/memory-and-weights.md
temat: "Szacunek pamięci modelu (estimate-memory) i scalanie wag FSDP (merge-weights)"
---

# Pamięć modelu i scalanie wag

## Kiedy czytać ten plik

Czytaj, gdy trzeba oszacować, ile pamięci zajmie model z Hugging Face przy wczytaniu i treningu,
zanim go pobierzesz, albo gdy dostajesz od klienta podzielony punkt kontrolny FSDP do złożenia.

## accelerate estimate-memory

Liczy pamięć z samej konfiguracji modelu (bez pobierania wag): największa warstwa, rozmiar całości
i trening z Adamem dla float32, float16, int8 i int4.

```bash
HF_HUB_OFFLINE=0 accelerate estimate-memory google-bert/bert-base-uncased --library_name transformers
```

Wynik z 10.10.2026: float32 417,65 MB całość, 1,63 GB do treningu z Adamem; float16 208,82 MB.

- Polecenie wymaga sieci: przy globalnym `HF_HUB_OFFLINE=1` kończy się mylącym komunikatem
  „Repo … is gated. You must be authenticated” — dopisz `HF_HUB_OFFLINE=0`.
- Repozytoria z dostępem warunkowym naprawdę wymagają tokenu; decyzja o nim należy do właściciela.
- Dla modeli leżących już na dysku (`/danaco-nexus/danaco-programs/models`) szybciej policzysz
  parametry z nagłówków plików (`hf` i jego skrypt `zbadaj-model.py`).
- Zasada kciuka: pamięć wczytania ≈ parametry × bajty typu; trening z Adamem ≈ 4× tyle
  (wagi, gradienty, dwa momenty optymalizatora) plus aktywacje.

## accelerate merge-weights

Skleja wagi zapisane przez FSDP jako `SHARDED_STATE_DICT` w jeden plik:

```bash
accelerate merge-weights punkt-kontrolny/pytorch_model_fsdp_0 scalone/
```

- Domyślnie zapisuje `model.safetensors`; `--unsafe_serialization` zapisuje `.bin` (pickle — nie
  otwieraj tak plików z niepewnego źródła).
- `--remove_checkpoint_dir` usuwa katalog wejściowy po scaleniu — trwale, z pominięciem kosza.
- Proces wczytuje cały stan modelu do RAM; serwer ma 125 GB.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `accelerate` · danaco-id-0030 · plik `references/memory-and-weights.md`
