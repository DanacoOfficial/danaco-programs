---
skill: python-awatar-musetalk
danaco-id: danaco-id-1160
program: python-awatar-musetalk
plik: references/tasks-and-options.md
temat: "MuseTalk: plik YAML zadania, opcje inference, wersja v1 i bbox_shift, ponowne użycie landmarków, nazwy wyników"
---

# Zadania YAML i opcje MuseTalk

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `musetalk.sh` i `wsad.sh` nie wystarczają: potrzebne są opcje mieszania twarzy, wersja v1,
ponowne użycie współrzędnych twarzy albo diagnoza błędu zadania.

## Plik zadania

```yaml
task_0:
 video_path: "/ścieżka/bezwzględna/prezenter.mp4"
 audio_path: "/ścieżka/bezwzględna/lektor.wav"
 result_name: "prezenter-pl.mp4"
task_1:
 video_path: "/ścieżka/bezwzględna/zdjecie.png"
 audio_path: "/ścieżka/bezwzględna/lektor.wav"
 result_name: "zdjecie-pl.mp4"
```

- Ścieżki bezwzględne bez spacji (względne liczyłyby się od katalogu programu).
- `result_name` w każdym zadaniu albo w żadnym; wartość z jednego zadania przechodzi na następne i nadpisuje wynik.
- Bez `result_name` nazwa to `<film>_<nagranie>.mp4`.

## Uruchomienie bezpośrednie

```bash
cd /danaco-nexus/danaco-programs/video/awatary/musetalk/program
nice -n 10 timeout 3600 python-awatar-musetalk -m scripts.inference \
  --inference_config "$PRACA/zadanie.yaml" --result_dir "$PRACA/wyniki" \
  --unet_config models/musetalkV15/musetalk.json --version v15
```

`--unet_config` trzeba podać zawsze (domyślna ścieżka nie istnieje), `--result_dir` ustawiaj na podkatalog własnego
katalogu roboczego, bo plik `<film>.pkl` trafia katalog wyżej.

## Opcje

| Opcja | Domyślnie | Uwagi |
|---|---|---|
| `--version v15\|v1` | v15 | v1 wymaga `--unet_model_path models/musetalk/pytorch_model.bin` i `--unet_config models/musetalk/musetalk.json` |
| `--bbox_shift N` | 0 | działa tylko w v1; w v15 ignorowany |
| `--batch_size N` | 8 | klatek na partię UNet |
| `--fps N` | 25 | tylko dla zdjęcia i katalogu klatek |
| `--extra_margin N` | 10 | margines kadru twarzy (v15) |
| `--parsing_mode jaw\|neck\|raw` | jaw | obszar mieszania nowej twarzy z oryginałem |
| `--left_cheek_width`, `--right_cheek_width` | 90 | szerokość mieszania policzków |
| `--audio_padding_length_left/right` | 2 | kontekst dźwięku wokół klatki |
| `--saved_coord`, `--use_saved_coord` | wył. | zapis i ponowne użycie współrzędnych twarzy |

## Ponowne użycie współrzędnych twarzy

Pierwszy przebieg z `--saved_coord` zapisuje `<film>.pkl` katalog wyżej niż `--result_dir`. Kolejne wersje nagrania dla tego
samego filmu z `--use_saved_coord` pomijają etap landmarków (ok. 25% czasu). Plik jest przypisany do nazwy filmu:
inny film o tej samej nazwie użyje złych współrzędnych. Gdy planujesz kolejne wersje, podawaj oba przełączniki.

## Wersja v1 i bbox_shift

W v15 kod ustawia `bbox_shift = 0`, choć log wypisuje „Manually adjust range”. W v1 dodatnie wartości zwykle
otwierają usta bardziej, ujemne mniej; zakres odczytaj z logu przebiegu z 0 i wybierz wartość z tego zakresu.
W v15 jakość mieszania poprawiasz `--parsing_mode`, `--extra_margin` i szerokością policzków.

## Diagnoza

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Error occurred during processing: division by zero`, kod 0 | zła ścieżka wejścia | ścieżki bezwzględne, kontrola pliku wyniku |
| `[Errno 13] Permission denied: 'wyniki'` | `--result_dir` w katalogu programu | katalog roboczy w `$TMPDIR` |
| drugi wynik nadpisał pierwszy | `result_name` w jednym zadaniu | nazwa w każdym zadaniu |
| `No module named 'scripts'` | uruchomienie spoza katalogu programu | `cd` do katalogu programu |
| ostrzeżenia o `sd-vae` i `safetensors`, TensorFlow bez CUDA | brak GPU, format wag | nieszkodliwe, przebieg się kończy |
| usta rozmyte lub „pływają” | profil, zasłonięte usta, mała twarz | ujęcie en face, zbliżenie, `python-awatar-latentsync` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-musetalk` · danaco-id-1160 · plik `references/tasks-and-options.md`
