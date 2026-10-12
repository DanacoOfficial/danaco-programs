---
name: easyocr
description: "Rozpoznaje tekst na obrazach (EasyOCR: detektor CRAFT i sieć rozpoznająca) lokalnie na CPU, z ramką i pewnością każdej linii, w alfabecie łacińskim z polskim (modele latin_g2 i english_g2). Używaj, gdy trzeba odczytać napisy ze zdjęcia, zrzutu ekranu, tabliczki, etykiety albo krótkiego skanu i potrzebny jest drugi silnik OCR do porównania z rapidocr, paddleocr lub tesseract, także gdy użytkownik nie wymienia EasyOCR. Wielostronicowe skany z PDF to ocrmypdf, dokumenty z układem i tabelami docling, pismo odręczne ocr-vlm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/easyocr), CPU, bez sieci i bez okna; pozostałe serwery: serwer MCP danaco-programs, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1178
  program: easyocr
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.7.2"
---

# easyocr — OCR obrazów z ramką i pewnością

EasyOCR składa się z dwóch sieci: **detektora** CRAFT, który znajduje linie tekstu na obrazie, i **sieci
rozpoznającej**, która czyta każdą linię. Wynik to lista trójek: ramka (cztery wierzchołki w pikselach), tekst i
pewność od 0 do 1. Praca na CPU trwa kilka sekund na obraz (start ok. 2,5 s dla zdjęcia 640 × 110 px).

| Element | Wartość (sprawdzone 12.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/easyocr` (nakładka na polecenie środowiska `dokumenty/python-dokumenty/srodowisko`) |
| modele | `modele/dokumenty/easyocr/model/`: `craft_mlt_25k.pth`, `latin_g2.pth`, `english_g2.pth` (114 MB) |
| zmienna | nakładka ustawia `EASYOCR_MODULE_PATH` na `modele/dokumenty/easyocr`; domyślny `~/.EasyOCR` jest zamknięty do zapisu |
| języki | `latin_g2` obejmuje pl, en, de, fr, es, it, cs, sk, hu i inne alfabety łacińskie; `en` samo użyje `english_g2` |
| pozostałe alfabety | cyrylica, arabski, chiński, japoński i inne wymagają dodatkowych wag, których tu nie ma |

## Język: zawsze `pl en`

Do tekstu polskiego podawaj `-l pl en`. Wtedy działa `latin_g2` i rozpoznaje `ą ć ę ł ń ó ś ź ż`. Samo `-l en`
używa modelu angielskiego i zamienia polskie litery na najbliższe łacińskie: „Żółć” czyta jako „Zotc”.

## Kiedy easyocr, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| szybki odczyt napisów ze zdjęcia, ramka i pewność | `rapidocr` albo `paddleocr` (pierwszy wybór), `easyocr` jako drugi głos |
| napisy w scenie: tabliczki, opakowania, zdjęcia z obrotem | `easyocr` z `--paragraph` lub porównanie z `paddleocr` |
| wielostronicowy skan do przeszukiwalnego PDF | `ocrmypdf` |
| dokument z układem, tabelami, formułami | `docling`, `paddleocr` (PPStructure) |
| pismo odręczne, formularze | `ocr-vlm` |
| tekst z PDF z warstwą tekstu | `pdftotext` (bez OCR) |

Przy ważnym odczycie uruchom dwa silniki i porównaj: zgodne linie są pewne, niezgodne sprawdź na obrazie.

## Najczęstsze wywołania

```bash
easyocr -l pl en -f zdjecie.png --detail 0
easyocr -l pl en -f zdjecie.png --paragraph True --detail 0
easyocr -l pl en -f zdjecie.png --output_format json
```

- `--detail 0` wypisuje sam tekst (jedna linia na wiersz), bez ramek i pewności.
- `--paragraph True` łączy bliskie linie w akapity; zmniejsza liczbę fragmentów w tekście wielowierszowym.
- `--output_format json` wypisuje po jednym obiekcie JSON na linię: `boxes`, `text`, `confident`.
- `--allowlist ZNAKI` ogranicza odczyt do podanych znaków (np. same cyfry); pomaga przy numerach, ale przy
  złym obrazie zamienia litery na cyfry.
- `--gpu False` jest zbędne na tym serwerze (brak CUDA), ale usuwa niepewność; program i tak pisze
  „defaulting to CPU”.

Parametry skutecznego odczytu (kontrast, rozmiar, obrót, progi) i skrypt w Pythonie: `references/jakosc-i-parametry.md`.

## Przepisy

### Wzorzec testowy: obraz z polskim napisem

```bash przepis
PY=/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python
$PY -c "
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 44)
obraz = Image.new('RGB', (640, 110), 'white')
ImageDraw.Draw(obraz).text((16, 24), 'Faktura VAT 12/2026 Żółć', font=font, fill='black')
obraz.save('napis.png')"
easyocr -l pl en -f napis.png --detail 0 2>/dev/null
# oczekiwane: Faktura VAT 12/2026 Żółć
```

### Sam angielski model gubi polskie litery

```bash przepis
PY=/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python
$PY -c "
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 44)
obraz = Image.new('RGB', (640, 110), 'white')
ImageDraw.Draw(obraz).text((16, 24), 'Faktura VAT 12/2026 Żółć', font=font, fill='black')
obraz.save('napis.png')"
WYNIK=$(easyocr -l en -f napis.png --detail 0 2>/dev/null)
case "$WYNIK" in *Żółć*) echo polskie-litery-zachowane;; *) echo polskie-litery-utracone;; esac
# oczekiwane: polskie-litery-utracone
```

### Wynik z ramką i pewnością w JSON

```bash przepis
PY=/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python
$PY -c "
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 44)
obraz = Image.new('RGB', (640, 110), 'white')
ImageDraw.Draw(obraz).text((16, 24), 'Faktura VAT 12/2026 Żółć', font=font, fill='black')
obraz.save('napis.png')"
easyocr -l pl en -f napis.png --output_format json 2>/dev/null | $PY -c "
import json, sys
for wiersz in sys.stdin:
    if wiersz.startswith('{'):
        d = json.loads(wiersz)
        print(d['text'], 'pewnosc>0.3', d['confident'] > 0.3, 'ramka', len(d['boxes']))"
# oczekiwane: Faktura VAT 12/2026 Żółć pewnosc>0.3 True ramka 4
```

### Interfejs Pythona z modelami z katalogu modeli

```bash przepis
PY=/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python
$PY -c "
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 44)
obraz = Image.new('RGB', (640, 110), 'white')
ImageDraw.Draw(obraz).text((16, 24), 'Zamówienie nr 4821', font=font, fill='black')
obraz.save('zam.png')"
EASYOCR_MODULE_PATH=/danaco-nexus/danaco-programs/modele/dokumenty/easyocr $PY -c "
import easyocr
czytnik = easyocr.Reader(['pl', 'en'], gpu=False, download_enabled=False, verbose=False)
for ramka, tekst, pewnosc in czytnik.readtext('zam.png'):
    print(tekst)" 2>/dev/null
# oczekiwane: Zamówienie nr 4821
```

`download_enabled=False` zapewnia, że program nie próbuje pobierać wag do katalogu tylko do odczytu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Zotc” zamiast „Żółć” | `-l en` używa modelu angielskiego | `-l pl en` |
| błąd zapisu w `~/.EasyOCR` | polecenie środowiska wywołane wprost, bez nakładki | wołaj `easyocr` z `bin/` albo ustaw `EASYOCR_MODULE_PATH` |
| próba pobierania modelu i błąd zapisu | język spoza alfabetu łacińskiego (np. `ru`, `ja`) | wagi dodaje administrator do `modele/dokumenty/easyocr/model/` |
| tekst w kawałkach, przerwane linie | domyślne progi łączenia | `--paragraph True`, `--width_ths` i `--x_ths` powyżej domyślnych |
| puste wyniki dla małych napisów | napis poniżej ok. 10 px wysokości | powiększ obraz 2–3 razy przed odczytem |
| ostrzeżenia `pin_memory`, `quantize` | brak GPU i wersja PyTorch | do zignorowania, wynik jest poprawny |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/jakosc-i-parametry.md](references/jakosc-i-parametry.md) | gdy odczyt jest słaby i trzeba dobrać przygotowanie obrazu oraz progi, albo gdy piszesz skrypt z wieloma obrazami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `easyocr` · danaco-id-1178 · plik `SKILL.md`
