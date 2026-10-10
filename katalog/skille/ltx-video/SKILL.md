---
name: ltx-video
description: "Generuje krótkie wideo z opisu po angielsku modelem LTX-Video 2B distilled na CPU, przez ComfyUI: klip 2 s w 512 × 320 powstaje w 2,5 minuty na spokojnym serwerze (do 25 minut przy obciążeniu 100–300), a 3,9 s w 768 × 512 w ok. 14 minut, w MP4 bez dźwięku. Używaj do tła sekcji strony, pętli pod nagłówkiem, wstawki do prezentacji i szkiców ujęć, także gdy użytkownik mówi tylko „zrób krótki film z lisem w śniegu”. Paczka prowadzi od idei ujęcia, przez opis ruchu kamery, do kontroli klipu. Ruch ze zdjęcia z mówiącą osobą to fastwan, animację tekstu hyperframes."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: polecenie ltx-video, CPU, ok. 18,5 GB RAM; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1271
  program: ltx-video
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "LTX-Video 2B 0.9.8 distilled, ComfyUI 0.37"
---

# ltx-video

Model wideo, który na tym serwerze liczy sekundy ruchu w minutach, nie godzinach: 8 kroków destylowanego modelu 2B, enkoder tekstu T5-XXL, dekoder obrazu 32× w przestrzeni utajonej.
Paczka uczy pracy od idei, nie od promptu: klip trwa 2–4 sekundy, jego koszt to 2–14 minut, a bez zdarzenia i ruchu kamery powstaje poruszone zdjęcie.

## Na tym serwerze

| Element | Wartość (zmierzone 10.10.2026) |
|---|---|
| polecenie | `ltx-video` → `/danaco-nexus/danaco-programs/bin/ltx-video` (ComfyUI 0.37 uruchamiany i zatrzymywany przez polecenie) |
| model | `modele/wideo/ltx-video/ltxv-2b-0.9.8-distilled.safetensors`, enkoder `t5-v1_1-xxl-encoder-Q8_0.gguf` |
| wynik | MP4 H.264 bez dźwięku, 25 kl./s |
| czas | 512 × 320, 49 klatek (2 s): 142 s przy obciążeniu serwera ok. 15–60, 1455 s poleceniem `ltx-video` przy obciążeniu 100–300; 768 × 512, 97 klatek (3,9 s): 831 s |
| pamięć | ok. 18,5 GB; jeden klip naraz, 16 wątków domyślnie (`LTX_WATKI`) |
| granice | boki wielokrotność 32, klatki 8n+1 |

## Kiedy ltx-video, a kiedy inny program

| Zadanie | Program |
|---|---|
| klip z opisu, poziomo, 2–4 s | `ltx-video` |
| ujęcie pionowe albo ruch ze zdjęcia | `fastwan` |
| ruch kamery 2.5D ze zdjęcia i mapy głębi | `depthflow` |
| animowany tekst i grafika | `hyperframes` |
| mówiąca głowa | `python-awatar-ditto`, `python-awatar-musetalk` |
| scena z kodu | `scena-wideo`, `blender` |
| montaż, skalowanie, kodowanie | `ffmpeg` |

## Droga pracy

1. **Rdzeń ujęcia i kierunki** o różnych ideach, test koncepcji, banały do ominięcia (`references/koncepcja-ujecia.md`, karta `assets/karta-ujecia.yaml`).
2. **Opis**: pierwsze zdanie to zdarzenie, potem kamera, światło, szczegół (`references/prompty-wideo.md`).
3. **Szkic**: 512 × 320 i 25 klatek, kilka ziaren, plansza klatek `scripts/plansza-klatek.sh`.
4. **Wybór** kierunku i ziarna, zapis karty ujęcia.
5. **Finał**: 49 klatek w 512 × 320 albo 97 klatek w 768 × 512 (`references/parametry-i-czasy.md`).
6. **Kontrola**: `scripts/kontrola-klipu.sh` (ruch, migotanie, czarny obraz) i oglądanie planszy klatek; obraz oceniasz okiem, bo werdykt maszynowy nie widzi sensu sceny.
7. **Obróbka**: skala, pętla, tekst nad klipem w `ffmpeg`.

## Wywołanie

```bash
ltx-video -p "A red fox walks slowly through a snowy birch forest at dawn, soft golden light, snow falling, camera tracks sideways, realistic film footage" -o lis.mp4 --seed 1
ltx-video -p "..." -o szkic.mp4 --klatki 25                      # szkic
ltx-video -p "..." -o finał.mp4 -W 768 -H 512 --klatki 97        # klip 3,9 s, ok. 14 min
ltx-video -p "The fox turns toward the camera" -i start.png -o ruch.mp4   # obraz na wideo
```

Polecenie uruchamia własny serwer ComfyUI na wolnym porcie i zatrzymuje go po zadaniu (także po przerwaniu sygnałem TERM). Model ponad 4 GB i 16 wątków to ciężka próba: na współdzielonym serwerze
uruchamiaj ją pod blokadą pomiarów i nie dwie naraz.

## Przepisy

### Pomoc i odrzucenie złych wymiarów przed startem serwera

```bash przepis
ltx-video -h | head -1
ltx-video -p "test" -o x.mp4 -W 500 2>&1 | tail -1 || true
ltx-video -p "test" -o x.mp4 --klatki 50 2>&1 | tail -1 || true
# oczekiwane: usage: ltx-video.py
# oczekiwane: wielokrotnościami 32
# oczekiwane: 8n+1
```

### Kontrola klipu: ruch, bezruch, migotanie i uszkodzony plik

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=256x160:r=25:d=2 -c:v libx264 -pix_fmt yuv420p ruch.mp4
ffmpeg -nostdin -v error -y -f lavfi -i color=c=gray:s=256x160:r=25:d=2 -c:v libx264 -pix_fmt yuv420p statyczny.mp4
ffmpeg -nostdin -v error -y -f lavfi -i "testsrc2=s=256x160:r=25:d=2,eq=brightness='if(eq(mod(n,10),0),0.5,0)':eval=frame" -c:v libx264 -pix_fmt yuv420p migot.mp4
bash "$SKILL_DIR/scripts/kontrola-klipu.sh" ruch.mp4 statyczny.mp4 migot.mp4 brak.mp4 | awk -F'\t' '{ print $1, $8 }' || true
# oczekiwane: ruch.mp4 OK
# oczekiwane: statyczny.mp4 STATYCZNY
# oczekiwane: migot.mp4 MIGOTANIE
# oczekiwane: brak.mp4 USZKODZONY
```

### Plansza klatek klipu

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=256x160:r=25:d=2 -c:v libx264 -pix_fmt yuv420p klip.mp4
bash "$SKILL_DIR/scripts/plansza-klatek.sh" klip.mp4 plansza.jpg 6 3 128
ffprobe -v error -show_entries stream=width,height -of csv=p=0 plansza.jpg
# oczekiwane: plansza: plansza.jpg
# oczekiwane: 392,
```

### Generowanie klipu 2 s w 512 × 320

```bash przepis-bez-uruchomienia
# powód: model 6,3 GB i ok. 18,5 GB RAM, 142 s na 16 wątkach; wykonaj pod blokadą pomiarów, jeden klip naraz
ltx-video -p "A red fox walks slowly through a snowy birch forest at dawn, soft golden light, snow falling, camera tracks sideways, realistic film footage" -o lis.mp4 --seed 1
bash "$SKILL_DIR/scripts/kontrola-klipu.sh" lis.mp4
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| klip prawie nieruchomy | opis z samych przymiotników, bez zdarzenia | pierwsze zdanie o czynności, jedna instrukcja kamery |
| scena rozpada się pod koniec | za duży rozmiar lub za długi klip | 512 × 320, 49 klatek; kilka krótkich klipów |
| `graf odrzucony` | brak modelu lub węzła w ComfyUI | log: katalog roboczy z `--zachowaj`, `serwer.log` |
| system zwalnia | dwa klipy naraz albo 32 wątki | jeden klip, `--watki 16` |
| napis w scenie nieczytelny | generator wideo nie składa liter | napis w `ffmpeg` nad klipem |
| serwer ComfyUI został po przerwaniu | zabicie sygnałem KILL | `kill` po numerze procesu `main.py` z katalogu roboczego, nie `pkill -f` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/koncepcja-ujecia.md` | przed każdym klipem, który ma coś znaczyć: rdzeń, kierunki, test, banały, ograniczenia modelu |
| `references/prompty-wideo.md` | budowa opisu ujęcia, słownik ruchu kamery, błędy opisu |
| `references/parametry-i-czasy.md` | czasy, pamięć, rozmiary, długość klipu, tryb obraz na wideo, porównanie z fastwan |
| `scripts/kontrola-klipu.sh` | ruch, migotanie i czarny obraz klipu; po każdym wygenerowanym klipie |
| `scripts/plansza-klatek.sh` | plansza klatek do oglądania wyniku |
| `assets/karta-ujecia.yaml` | wzór karty ujęcia do wypełnienia po wyborze kierunku |
| `assets/przyklady/plansza-lis-512.jpg` | plansza klatek klipu 512 × 320, 49 klatek |
| `assets/przyklady/plansza-lis-768.jpg` | plansza klatek klipu 768 × 512, 97 klatek |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ltx-video` · danaco-id-1271 · plik `SKILL.md`
