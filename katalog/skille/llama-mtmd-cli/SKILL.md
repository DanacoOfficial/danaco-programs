---
name: llama-mtmd-cli
description: "Odpowiada na pytania o obraz lokalnym modelem wizyjnym GGUF na CPU (llama.cpp 0.5.0-dev, llama-mtmd-cli): model językowy z projektorem --mmproj, obraz --image, prompt -p, limit -n; na dysku Qwen2.5-VL 7B (opis i pytania o zdjęcie), Qwen3-VL 8B (dokładny odczyt dokumentu), DeepSeek-OCR (szybki odczyt tekstu) i PaddleOCR-VL (tabele). Używaj zawsze, gdy trzeba opisać zdjęcie, odpowiedzieć na pytanie o zawartość grafiki, odczytać tekst lub tabelę z obrazu modelem VLM bez wysyłania pliku poza serwer, albo sprawdzić model wizyjny przed wdrożeniem. Gotowy odczyt dokumentu z ustawieniami to ocr-vlm, klasyczny OCR ocrmypdf i tesseract, podpisy i wykrywanie obiektów florence2."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie llama-mtmd-cli; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0039
  program: llama-mtmd-cli
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "0.5.0-dev (build 1, commit 308883b)"
---

# llama-mtmd-cli

`llama-mtmd-cli` łączy model językowy GGUF z projektorem wizyjnym (`--mmproj`), koduje obraz
i generuje odpowiedź na prompt. Działa w całości na CPU serwera; obraz nie opuszcza maszyny.

## Modele wizyjne na dysku

| Model (`-m`) i projektor (`--mmproj`) | Do czego | Uwagi |
|---|---|---|
| `modele/obraz/enkodery/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf` + `mmproj-F16.gguf` | opis zdjęcia, pytania o treść | odpowiada najpewniej po angielsku; po polsku poproś wprost |
| `modele/dokumenty/ocr-dokladny-gguf/Qwen3VL-8B-Instruct-Q4_K_M.gguf` + `mmproj-Qwen3VL-8B-Instruct-F16.gguf` | dokładny odczyt dokumentów, polskie znaki | wolniejszy |
| `modele/dokumenty/ocr-szybki-gguf/ocr-szybki-Q8_0.gguf` + `mmproj-ocr-szybki-Q8_0.gguf` | szybki odczyt tekstu (DeepSeek-OCR) | wymaga `--jinja`; prompt `Free OCR.` |
| `modele/dokumenty/ocr-tabele-gguf/PaddleOCR-VL-1.6-GGUF.gguf` + `…-mmproj.gguf` | tabele | |

Ścieżki względem `/danaco-nexus/danaco-programs/`. Model i projektor muszą pochodzić z tej samej rodziny.

## Kiedy llama-mtmd-cli, a kiedy inny program

| Zadanie | Program |
|---|---|
| pytanie o obraz, opis zdjęcia, odczyt tekstu własnym promptem | `llama-mtmd-cli` |
| odczyt dokumentu z gotowymi ustawieniami (wybór modelu, prompt, PDF) | `ocr-vlm` |
| klasyczny OCR skanu, warstwa tekstowa PDF | `ocrmypdf`, `tesseract` |
| podpis, wykrywanie obiektów, ramki | `florence2` |
| sam tekst bez obrazu | `llama-cli`, `llama-server` |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-m`, `--mmproj` | model językowy i projektor wizyjny |
| `--image PLIK` | obraz (można podać kilka razy) |
| `-p TEKST`, `-sys TEKST` | prompt i prompt systemowy |
| `-n N`, `-c N`, `-t N` | limit tokenów, kontekst, wątki |
| `--jinja` | szablon rozmowy z modelu — wymagany dla modeli z własnym szablonem |
| `--temp 0` | odpowiedź powtarzalna (odczyt tekstu) |

Bez `-p` program przechodzi w tryb rozmowy i czeka na wejście — w skryptach zawsze podawaj `-p`
i zewnętrzny `timeout`.

## Zasady i pułapki

1. **`this custom template is not supported, try using --jinja`** i zrzut pamięci (kod 134) — model
   ma własny szablon rozmowy; dodaj `--jinja` (przepis 3).
2. **Duży obraz to minuty na CPU.** Zmniejsz go wcześniej do 768–1280 px dłuższego boku
   (`vips thumbnail`, `magick -resize`); więcej pikseli to więcej tokenów obrazu.
3. **Odpowiedź po polsku** wymuszaj promptem (`Odpowiedz po polsku.`) albo `-sys`; Qwen2.5-VL chętnie
   przechodzi na angielski.
4. **Odczyt tekstu sprawdzaj z oryginałem** — modele VLM potrafią „poprawić” albo dopisać słowa.
5. Jeden ciężki model naraz, `nice -n 10`, 4–8 wątków; Qwen2.5-VL 7B z małym obrazem odpowiada
   w ok. 17 s, DeepSeek-OCR w ok. 15 s (pomiar 10.10.2026 przy obciążonym serwerze).

## Przepisy

### Przepis 1: pytanie o zawartość obrazu (Qwen2.5-VL)

```bash przepis
magick -size 256x256 xc:red -fill blue -draw 'circle 128,128 128,40' kolo.png
E=/danaco-nexus/danaco-programs/modele/obraz/enkodery
timeout 280 nice -n 10 llama-mtmd-cli -m "$E/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf" --mmproj "$E/mmproj-F16.gguf" \
  --image kolo.png -p 'What color is the circle? Answer with one word.' -n 6 -c 2048 -t 4 --temp 0 > odp.txt 2> log.txt
grep -io 'blue' odp.txt | head -1
# limit: 300
# oczekiwane: Blue
```

### Przepis 2: odczyt tekstu z obrazu (DeepSeek-OCR, --jinja)

```bash przepis
magick -size 480x160 xc:white -font DejaVu-Sans -pointsize 56 -fill black -annotate +20+100 'FAKTURA 2026' tekst.png
O=/danaco-nexus/danaco-programs/modele/dokumenty/ocr-szybki-gguf
timeout 280 nice -n 10 llama-mtmd-cli -m "$O/ocr-szybki-Q8_0.gguf" --mmproj "$O/mmproj-ocr-szybki-Q8_0.gguf" --jinja \
  --image tekst.png -p 'Free OCR.' -n 24 -c 4096 -t 4 --temp 0 > odp.txt 2> log.txt
grep -o 'FAKTURA 2026' odp.txt
# limit: 300
# oczekiwane: FAKTURA 2026
```

### Przepis 3: brak --jinja przy modelu z własnym szablonem

```bash przepis
magick -size 64x64 xc:white maly.png
O=/danaco-nexus/danaco-programs/modele/dokumenty/ocr-szybki-gguf
timeout 120 llama-mtmd-cli -m "$O/ocr-szybki-Q8_0.gguf" --mmproj "$O/mmproj-ocr-szybki-Q8_0.gguf" \
  --image maly.png -p 'Free OCR.' -n 4 -t 4 > odp.txt 2> log.txt || echo "kod=$?"
grep -o 'try using --jinja' log.txt | head -1
# limit: 150
# oczekiwane: kod=134
# oczekiwane: try using --jinja
```

### Przepis 4: dokładny odczyt dokumentu po polsku

```bash przepis-bez-uruchomienia
# powód: model 8B na pełnej stronie dokumentu liczy kilka minut; w pracy uruchamiaj na jednym, zmniejszonym skanie
llama-mtmd-cli -m /danaco-nexus/danaco-programs/modele/dokumenty/ocr-dokladny-gguf/Qwen3VL-8B-Instruct-Q4_K_M.gguf --mmproj /danaco-nexus/danaco-programs/modele/dokumenty/ocr-dokladny-gguf/mmproj-Qwen3VL-8B-Instruct-F16.gguf --jinja --image skan.png -p 'Przepisz cały tekst dokumentu po polsku, zachowując układ akapitów.' -n 1500 -c 8192 -t 8 --temp 0
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-mtmd-cli` · danaco-id-0039 · plik `SKILL.md`
