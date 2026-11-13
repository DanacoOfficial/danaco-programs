---
skill: python-awatar-wav2lip
danaco-id: danaco-id-1162
program: python-awatar-wav2lip
plik: references/mouth-and-framing.md
temat: "Wav2Lip: opcje kadru i wygładzania, wybór wag, naprawa usterek, miejsce w potoku dubbingu"
---

# Opcje i usterki Wav2Lip

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wynik ma rozmyte lub drżące usta, gdy detektor nie znajduje twarzy albo gdy trzeba
dobrać wagi i opcje kadru.

## Opcje programu

| Opcja | Skutek |
|---|---|
| `--checkpoint_path` | `wav2lip_gan.pth` (ostrzejsze usta, więcej artefaktów) lub `wav2lip.pth` (stabilniejsze, miększe) |
| `--nosmooth` | wyłącza wygładzanie pozycji twarzy w oknie czasowym; usuń, gdy twarz drży |
| `--pads G D L P` | marginesy ramki twarzy (góra, dół, lewo, prawo); `0 10 0 0` zwykle obejmuje brodę |
| `--resize_factor N` | zmniejsza film N-krotnie; wyniki bywają lepsze w 480p–720p i liczą się szybciej |
| `--crop G D L P` | kadr wejścia (po `--resize_factor`); przy kilku twarzach w kadrze |
| `--box G D L P` | stała ramka twarzy; ostateczność, gdy detektor zawodzi, a twarz prawie się nie rusza |
| `--static True` | używa tylko pierwszej klatki; dla zdjęcia zbędne |
| `--fps N` | tylko dla zdjęcia (domyślnie 25) |
| `--rotate` | film z telefonu obrócony o 90 stopni |
| `--wav2lip_batch_size`, `--face_det_batch_size` | wielkość partii; mniejsze oszczędzają pamięć |

Skrypt `wav2lip.sh` nie przekazuje dodatkowych opcji; do nietypowych ustawień uruchom `inference.py` ręcznie w
katalogu z podkatalogiem `temp`:

```bash
mkdir -p praca/temp && cd praca
python-awatar-wav2lip /danaco-nexus/danaco-programs/video/awatary/wav2lip/program/inference.py \
  --checkpoint_path /danaco-nexus/danaco-programs/models/wideo/wav2lip/wav2lip.pth \
  --face "$FILM" --audio "$NAGRANIE" --outfile "$WYNIK" --pads 0 10 0 0 --resize_factor 2
```

## Usterki

| Objaw | Przyczyna | Zmiana |
|---|---|---|
| `Face not detected` | klatka bez twarzy, profil | przytnij film, `--pads`, `--box` |
| usta miękkie i bez zębów | rozdzielczość roboczą 96 px | `wav2lip_gan.pth`, ujęcie nie z bliska albo `python-awatar-musetalk` |
| prostokąt wokół ust widoczny | brak wygładzenia mieszania | `--pads` z większą brodą, inne światło |
| twarz drży | detekcja skacze | bez `--nosmooth` |
| błąd zapisu w `temp` | brak katalogu `temp` | skrypt paczki go tworzy |
| wynik bez dźwięku lub z uciętym dźwiękiem | zły format nagrania | WAV mono, długość równa filmowi |

## Miejsce w potoku

Wav2Lip służy do wersji roboczej i sprawdzenia zgrania; wersję końcową zlecaj `python-awatar-musetalk` (cały film)
lub `python-awatar-latentsync` (kluczowe ujęcia). Nagranie wejściowe: WAV mono 16–24 kHz; transkrypcję oryginału
robi `whisperx`, lektora `piper` lub neuronowe lektory.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-wav2lip` · danaco-id-1162 · plik `references/mouth-and-framing.md`
