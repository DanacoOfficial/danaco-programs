---
name: hyperframes
description: "HyperFrames 0.8.72: wideo z kompozycji HTML, CSS i GSAP renderowane w Chrome bez okna do MP4, WebM i MOV z alfą, GIF, HLS i klatek PNG; zwiastun kinowy, plansza tytułowa, napisy słowo po słowie, grafika ruchoma, serie z danych (--variables, --batch). Paczka uczy pętli: koncepcja ruchu przed kodem, kilka wariantów 2–3 s, ocena klatek wzrokiem i pomiarem rytmu (python-ocena), wybór, render pełny; ma gotowy szablon zwiastuna 30 s, trzy kierunki odsłonięcia tytułu i receptury GSAP. Używaj zawsze, gdy zlecenie dotyczy animacji z HTML, zwiastuna, intro, planszy, napisów animowanych albo renderu kompozycji, także bez słowa HyperFrames."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie hyperframes (Node 26, Chrome headless-shell, FFmpeg 9); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1139
  program: hyperframes
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "0.8.72"
---

# hyperframes — wideo z kompozycji HTML

Kompozycja to plik HTML z czasem zapisanym w atrybutach `data-*` i jedną zatrzymaną osią czasu GSAP.
HyperFrames przewija ją klatka po klatce w Chrome bez okna i koduje wynik FFmpegiem. Dzięki temu film ma
teksty, układ i ruch z CSS, a serię wariantów (inne teksty, inne wymiary) daje jedno polecenie.

## 1. Kiedy hyperframes, a kiedy inny program

| Zadanie | Program |
|---|---|
| plansza, napisy animowane, grafika ruchoma, seria filmów z danych, przezroczysty ruch (WebM, MOV) | `hyperframes` |
| projekt już napisany w React | `remotion` |
| montaż gotowego materiału | `kdenlive`, `melt`, `ffmpeg` |
| tekst na istniejącym wideo bez uruchamiania Chrome | `ffmpeg` (`drawtext`) |
| animacja 3D | `blender` |
| animacja wektorowa do aplikacji (Lottie) | `lottie-convert`, `lottie-pakuj` |

## 2. Przebieg pracy (pętla: koncepcja, warianty, ocena, wybór, render)

Film, w którym liczy się pomysł (zwiastun, plansza marki, wideo produktowe), prowadzisz tą pętlą; plan i budżet
czasu w `references/przeplyw-zwiastunu.md`. Seria z danych i prosta plansza mogą pominąć kroki 3–5.

1. **Koncepcja** (`references/koncepcja-ruchu.md`): rdzeń przekazu, złoża znaczeń, trzy idee różniące się
   pomysłem, test bez dźwięku; potem rytm w sekundach (`references/jezyk-zwiastunu.md`).
2. **Projekt**: katalog z `index.html`, lokalnym `gsap.min.js`, czcionką i `ruch-tytulu.js`. Start z
   `assets/zwiastun-30s.html` (zwiastun) albo `assets/plansza-tytulowa.html` (plansza ze zmiennymi) lub
   `assets/sceny-glowny.html` z `assets/sceny-scena.html` (sceny w plikach). Kontrakt: `references/kontrakt-kompozycji.md`,
   ruch: `references/receptury-gsap.md`.
3. **Warianty 2–3 s** kluczowego momentu: `bash $SKILL_DIR/scripts/warianty.sh projekt wiersze.json warianty`
   (render `draft`, arkusz klatek, ocena rytmu). Wzór: `assets/warianty-tytulu.html`, trzy kierunki tytułu.
4. **Ocena**: obejrzyj każdy `arkusz-N.png` narzędziem Read, potem pomiar (`references/ocena-klatek.md`:
   `ocena-ruchu.py`, `python-ocena` na klatce kluczowej). Wybór kierunku uzasadnij przekazem.
5. **Kontrola przed renderem**: `bash $SKILL_DIR/scripts/kontrola-projektu.sh projekt` (zasoby z sieci, lint, check).
6. **Render pełny**: `bash $SKILL_DIR/scripts/render.sh projekt renders/film.mp4 -q delivery` (niski priorytet,
   2 procesy, kontrola `ffprobe`); formaty w `references/render-i-formaty.md`. Zwiastun 30 s w `draft` trwał
   ok. 2,5 min przy obciążeniu serwera powyżej 80.
7. **Kontrola wyniku** (`references/kontrola-wyniku.md`): parametry pliku, arkusz co 2 s, krzywa rytmu, dźwięk, alfa.
   Dźwięk (lektor, muzyka) planujesz przed kompozycją: `references/integracje.md`.

## 3. Najważniejsze zasady serwera

- Każda biblioteka JS i czcionka leży w projekcie. Skrypt z CDN działa na koncie z siecią, a pada tam, gdzie
  sieci nie ma (`sub_timeline_script_failure`); lint tego nie zgłasza, więc użyj skryptu kontroli.
  GSAP: `/danaco-nexus/danaco-programs/zasoby/web-biblioteki/inne/node_modules/.pnpm/gsap@3.15.0/node_modules/gsap/dist/gsap.min.js`.
- Wołaj `hyperframes render`, nigdy `npm run render` z wygenerowanego `package.json` (pobiera pakiet z sieci).
- Serwer jest współdzielony: `nice -n 10`, `-w 2` (krótkie sceny są tak samo szybkie jak `auto`), jeden render naraz.
- `publish`, `cloud`, `lambda`, `cloudrun`, `auth` i `--describe` wysyłają materiał na zewnątrz; tylko na polecenie właściciela.
- Brak `whisper-cpp`, `tts` (Kokoro) i muzyki lokalnej: lektor, napisy i muzyka z programów katalogu
  (`references/napisy-lektor-muzyka.md`).

## 4. Pułapki

- `<audio>` bez `id` daje film bez dźwięku, a render kończy się sukcesem (lint: `media_missing_id`).
- Klucz `window.__timelines["..."]` musi równać się `data-composition-id` korzenia; osie zawsze `paused: true`.
- CSS `transform` i tween GSAP na tej samej właściwości kłócą się (`gsap_css_transform_conflict`); stan początkowy
  ustaw w `fromTo`.
- W podkompozycji styl i skrypt muszą leżeć wewnątrz `<template>`, inaczej scena jest bez stylu.
- `--resolution` wymaga tych samych proporcji co płótno; pion 9:16 buduj jako płótno 1080x1920.
- Import SRT gubi czasy słów, a JSON z whisperx nie jest rozpoznawany wprost: użyj `scripts/napisy-z-whisperx.py`.
- Błąd lintu wyłącza audyty układu i kontrastu; `0 text checks` nie znaczy „czysto”.
- `--quiet` nie wycisza wierszy `[Render:trace]`; wynik oceniaj kodem wyjścia i `ffprobe`.
- `hyperframes init` zgłasza `EACCES` przy instalacji skilli agentowych: nieszkodliwe.
- WebM z alfą sprawdzaj dekoderem `libvpx-vp9`; domyślny dekoder FFmpeg gubi alfę.

## 5. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/kontrakt-kompozycji.md` | przed napisaniem HTML: korzeń, atrybuty, oś czasu, zmienne, podkompozycje, błędy lintu |
| `references/render-i-formaty.md` | wybór formatu, jakości, wymiarów, wariantów `--batch`, czasy renderu, diagnoza |
| `references/tryb-offline-i-serwer.md` | instalacja, ścieżki, praca bez sieci, brakujące moduły, usługi zewnętrzne |
| `references/napisy-lektor-muzyka.md` | napisy słowo po słowie, lektor, podkład, głośność |
| `references/koncepcja-ruchu.md` | etap koncepcji: pytania, kierunki, test klatkami, banały |
| `references/kontrola-wyniku.md` | kontrola przed oddaniem: check, klatki, ffprobe, arkusz ruchu, alfa |
| `references/przeplyw-zwiastunu.md` | plan i budżet czasu pętli od zlecenia do renderu, decyzje na etapach |
| `references/jezyk-zwiastunu.md` | anatomia zwiastuna 30 s, rytm, hierarchia, kamera, światło i ziarno z liczbami |
| `references/receptury-gsap.md` | gotowe ruchy (wejścia tekstu, kamera, błysk, ziarno, liczba, maska) i zasady bezpieczne dla renderu |
| `references/ocena-klatek.md` | oglądanie arkusza, progi `ocena-ruchu.py`, `python-ocena` na klatce, wybór wariantu |
| `references/bledy-typowe-agenta.md` | dwanaście błędów agenta z objawem i naprawą |
| `references/integracje.md` | lektor, muzyka, ruch zdjęć, b-roll, `ffmpeg`: gdzie wynik wchodzi do kompozycji |
| `scripts/render.sh` | render z ustawieniami serwera i kontrolą pliku wynikowego |
| `scripts/kontrola-projektu.sh` | zasoby z sieci, lint i check przed renderem |
| `scripts/warianty.sh` | render kilku krótkich wariantów (`--batch`), arkusze klatek i ocena rytmu |
| `scripts/ocena-ruchu.py` | pomiar rytmu, martwych odcinków, pustych klatek i kontrastu filmu (`python-ocena`) |
| `scripts/napisy-z-whisperx.py` | JSON z whisperx na listę słów dla `hyperframes transcribe`, poprawa nazw własnych |
| `assets/plansza-tytulowa.html` | gotowa plansza 4 s ze zmiennymi `title` i `sub` |
| `assets/sceny-glowny.html` | `index.html` z dwiema scenami z jednego pliku |
| `assets/sceny-scena.html` | scena do `compositions/scena.html` (styl i skrypt w `<template>`) |
| `assets/zwiastun-30s.html` | zwiastun kinowy 30 s: otwarcie, zdania, uderzenia, pauza, tytuł, plansza końcowa; zmienne tekstów |
| `assets/ruch-tytulu.js` | trzy kierunki odsłonięcia tytułu (a przesuw światła, b kolaps, c uderzenie) |
| `assets/warianty-tytulu.html` | próbka 3 s do porównania kierunków tytułu przez `--batch` |
| `assets/projekt-z-bledami.html` | celowo błędna kompozycja do sprawdzenia, że kontrola ją odrzuca |

## 6. Przepisy

### Przepis 1: projekt ze wzorcowej planszy przechodzi kontrolę i renderuje się

```bash przepis
# limit: 600
mkdir projekt
cp $SKILL_DIR/assets/plansza-tytulowa.html projekt/index.html
cp /danaco-nexus/danaco-programs/zasoby/web-biblioteki/inne/node_modules/.pnpm/gsap@3.15.0/node_modules/gsap/dist/gsap.min.js projekt/
bash $SKILL_DIR/scripts/kontrola-projektu.sh projekt
bash $SKILL_DIR/scripts/render.sh projekt wyniki/plansza.mp4 -q draft
# oczekiwane: kontrola projektu: zgodny
# oczekiwane: codec_name=h264|width=1920|height=1080|pix_fmt=yuv420p|nb_frames=120
```

### Przepis 2: serie z danych

```bash przepis
# limit: 900
mkdir projekt
cp $SKILL_DIR/assets/plansza-tytulowa.html projekt/index.html
cp /danaco-nexus/danaco-programs/zasoby/web-biblioteki/inne/node_modules/.pnpm/gsap@3.15.0/node_modules/gsap/dist/gsap.min.js projekt/
echo '[{"title":"Raport pierwszy"},{"title":"Raport drugi"}]' > wiersze.json
OMP_NUM_THREADS=4 nice -n 10 hyperframes render projekt --batch wiersze.json -o 'wyniki/film-{index}.mp4' -q draft -w 2 --quiet > dziennik.txt 2>&1
ls wyniki
# oczekiwane: film-0.mp4
# oczekiwane: film-1.mp4
```

### Przepis 3: kontrola odrzuca projekt z trzema błędami

```bash przepis
mkdir zly
cp /danaco-nexus/danaco-programs/zasoby/web-biblioteki/inne/node_modules/.pnpm/gsap@3.15.0/node_modules/gsap/dist/gsap.min.js zly/
ffmpeg -nostdin -v error -y -f lavfi -i sine=d=3 zly/s.wav
cp $SKILL_DIR/assets/projekt-z-bledami.html zly/index.html
hyperframes lint zly > lint.txt 2>&1 || echo "kod=$?"
grep -c -E 'media_missing_id|gsap_animates_clip_element|gsap_css_transform_conflict' lint.txt
# oczekiwane: kod=1
# oczekiwane: 3
```

### Przepis 4: słowa z whisperx do importu

```bash przepis
cat > wx.json <<'EOF'
{"segments":[{"words":[{"word":"Dzień","start":0.0,"end":0.5},{"word":"da","start":0.6,"end":0.8},{"word":"na","start":0.8,"end":0.9},{"word":"co","start":0.9,"end":1.2},{"word":"2026"}]}]}
EOF
python3 $SKILL_DIR/scripts/napisy-z-whisperx.py wx.json slowa.json --popraw "da na co=Danaco"
hyperframes transcribe slowa.json > import.txt 2>&1
grep -o 'Imported [0-9]* words' import.txt
# oczekiwane: zapisano 2 słów, pominięto bez czasów: 1
# oczekiwane: Imported 2 words
```

### Przepis 5: WebM z przezroczystością

```bash przepis
# limit: 900
mkdir projekt
sed 's/background: #0b0d12;/background: transparent;/' $SKILL_DIR/assets/plansza-tytulowa.html > projekt/index.html
cp /danaco-nexus/danaco-programs/zasoby/web-biblioteki/inne/node_modules/.pnpm/gsap@3.15.0/node_modules/gsap/dist/gsap.min.js projekt/
bash $SKILL_DIR/scripts/render.sh projekt wyniki/alfa.webm --format webm -q draft > /dev/null
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name:stream_tags=alpha_mode -of compact wyniki/alfa.webm
# oczekiwane: codec_name=vp9|tag:ALPHA_MODE=1
```

### Przepis 6: zwiastun 30 s przechodzi kontrolę projektu

```bash przepis
# limit: 900
mkdir zwiastun
cp $SKILL_DIR/assets/zwiastun-30s.html zwiastun/index.html
cp $SKILL_DIR/assets/ruch-tytulu.js zwiastun/
cp /danaco-nexus/danaco-programs/zasoby/web-biblioteki/inne/node_modules/.pnpm/gsap@3.15.0/node_modules/gsap/dist/gsap.min.js zwiastun/
cp '/danaco-nexus/danaco-programs/zasoby/kroje/Archivo[wdth,wght].ttf' zwiastun/Archivo.ttf
bash $SKILL_DIR/scripts/kontrola-projektu.sh zwiastun | tail -1
# oczekiwane: kontrola projektu: zgodny
```

### Przepis 7: trzy kierunki tytułu, arkusze i ocena rytmu

```bash przepis
# limit: 1500
mkdir warianty
cp $SKILL_DIR/assets/warianty-tytulu.html warianty/index.html
cp $SKILL_DIR/assets/ruch-tytulu.js warianty/
cp /danaco-nexus/danaco-programs/zasoby/web-biblioteki/inne/node_modules/.pnpm/gsap@3.15.0/node_modules/gsap/dist/gsap.min.js warianty/
cp '/danaco-nexus/danaco-programs/zasoby/kroje/Archivo[wdth,wght].ttf' warianty/Archivo.ttf
echo '[{"wariant":"a"},{"wariant":"b"},{"wariant":"c"}]' > wiersze.json
bash $SKILL_DIR/scripts/warianty.sh warianty wiersze.json wyniki | cut -f1,8
ls wyniki | grep -c arkusz
# oczekiwane: w-0.mp4	ok
# oczekiwane: w-2.mp4	ok
# oczekiwane: 3
```

### Przepis 8: ocena rytmu odrzuca film bez ruchu

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i color=c=0x202020:s=640x360:d=10:r=15 -pix_fmt yuv420p stala.mp4
python-ocena $SKILL_DIR/scripts/ocena-ruchu.py stala.mp4 | cut -f1,8 || true
# oczekiwane: stala.mp4	popraw:rytm,martwy-odcinek,kontrast
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `SKILL.md`
