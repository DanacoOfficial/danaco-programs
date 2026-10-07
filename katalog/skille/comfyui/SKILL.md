---
name: comfyui
description: "Pakiet kompetencji generowania grafiki modelami dyfuzyjnymi lokalnie: ComfyUI 0.37.0 na CPU sterowany REST API (graf węzłów jako JSON) – Z-Image Turbo w GGUF (najszybszy na CPU), SDXL RealVisXL, Qwen-Image i Qwen-Image-Edit, img2img, ControlNet, IP-Adapter; gotowy klient: start serwera z limitem wątków i katalogami zadania, wysłanie grafu z podmianą parametrów (prompt, ziarno, rozmiar, denoise) bez edycji JSON, serie ziaren, obraz wejściowy, czekanie i diagnostyka błędów; sprawdzone grafy txt2img i img2img, pomiary czasów, decyzje (denoise, rozdzielczość, ziarno), łańcuch z rembg i magick. Sięgaj po ten skill przy „wygeneruj obraz/koncept/tło/moodboard AI”, „wariant produktu”, „img2img”, „przepływ ComfyUI”, „graf węzłów”, „model GGUF”, gdy zadanie wymaga więcej niż jednego prostego promptu (łańcuch modeli, warunkowanie obrazem, wiele wariantów) – pojedynczy prosty prompt: sd-cpp."
---

# ComfyUI – pakiet generowania grafiki modelami dyfuzyjnymi (CPU)

## Kiedy i po co

Koncepty, moodboardy, tła, ilustracje, warianty kompozycji – generowane lokalnie, bez wysyłania
danych klienta na zewnątrz. ComfyUI daje jawny potok (graf węzłów) sterowany przez REST API:
powtarzalny, parametryzowalny, z wieloma modelami w jednym przebiegu.

Nie używaj do: pojedynczego prostego promptu (→ `sd-cpp`, prościej), samego usuwania tła (→ `rembg`,
16 s), zdjęć katalogowych wiernych produktowi (→ `blender` z modelem 3D albo fotografia), logo
(→ `inkscape` – logo z dyfuzji to nie wektor i nie znak do rejestracji), wariantów samej barwy
materiału (→ maska + `magick` – img2img zmienia projekt).

## Model mentalny specjalisty

1. **Czas to waluta** – na CPU jeden obraz 512 px to 2,5–4,5 min (Z-Image Turbo, 8 wątków); SDXL
   ~14 min+. Iteruj szkicami 384 px (~2,5 min), finał dopiero po wyborze.
2. **Graf = przepis** – zapisuj graf, prompt, ziarno i rozmiar razem z obrazem; to samo ziarno w INNYM
   rozmiarze daje inny obraz (sprawdzone).
3. **img2img: `denoise` to suwak „ile wolno zmienić”** – 0,3–0,45 doszlifowanie, 0,6 zachowuje projekt
   (prawie nie zmienia barwy), 0,85 zmienia projekt (dodało tapicerowane siedzisko). Zmiana tylko
   materiału/barwy → maska, nie wysoki `denoise`.
4. **Sprawdzaj wcześnie** – `node_errors` po `POST /prompt` (sekundy) zanim czekasz minuty; status
   przez `status_str`.
5. **Licencja modelu przed użyciem komercyjnym** – każdy model ma własną (`references/licencje-modeli.md`).
6. **AI to koncept, nie dowód** – obraz pokazuje kierunek; wymiary, konstrukcja i materiał produktu
   wymagają projektu/renderu.

## Uruchamianie

Polecenie `comfyui` (nakładka `/danaco/programy/bin/comfyui`, od 02.10.2026): `--cpu`, nasłuch
127.0.0.1, katalogi `output/ temp/ input/ user/` i baza `user/comfyui.db` (`--database-url`) w
`COMFYUI_KATALOG` (ścieżka bezwzględna; domyślnie `./comfyui`). Skąd czyta, dokąd pisze: kod, węzły
i modele — z `obraz/comfyui/program` (tylko odczyt); wszystko, co serwer zapisuje — w katalogu
zadania. Bez nakładki serwer pada przy starcie (`PermissionError … program/temp`) albo działa bez bazy
(`Failed to initialize database`); w piaskownicy Nexusa — `Errno 30`.

`scripts/comfy.py` (klient): `start KATALOG --port 19070 --watki 8` (serwer w tle przez nakładkę
`comfyui` z katalogami zadania i limitem wątków torch; sprawdzone 02.10.2026 jako `agent`: gotowy po
8–16 s, baza założona), `uruchom GRAF.json
--ustaw ID.pole=wartość --ziarna … --wejscie plik`, `modele [TYP]`, `wezel KLASA`, `stop KATALOG`.
Porty tylko 127.0.0.1 z puli zadania; jeden serwer naraz (modele zajmują RAM w całości: Z-Image
~11 GB, SDXL 9,8 GB, Qwen-Image 20 mld parametrów — kilkadziesiąt GB). Szczegóły API i ręczne uruchamianie:
`references/uruchamianie-api-przepisy.md`.

## Przepisy

### A. Koncepty: szkice → finał (Z-Image Turbo)
```bash
C=/danaco/programy/katalog/skille/comfyui/scripts/comfy.py; R=/danaco/programy/katalog/skille/comfyui/references
python3 $C start . --port 19070 --watki 8
python3 $C uruchom $R/graf-z-image-turbo-gguf.json --ustaw "5.text=OPIS" --ustaw 7.width=384 --ustaw 7.height=384 --ustaw 10.filename_prefix=szkic --ziarna 1,2,3
magick montage output/szkic_s*_00001_.png -geometry 256x256+4+4 -background '#222' plansza.jpg
python3 $C uruchom $R/graf-z-image-turbo-gguf.json --ustaw "5.text=OPIS" --ustaw 10.filename_prefix=final --ziarna 42
python3 $C stop .
```
Prompt: przedmiot + materiał + tło + światło + kadr („product photo, light grey seamless studio
background, soft window light”); bez negatywnego promptu (Z-Image z cfg 1 – `ConditioningZeroOut`).
`examples/01-produkt-od-promptu-do-wariantow.md`.

### B. Wariant z obrazu (img2img)
```bash
python3 $C uruchom $R/graf-z-image-img2img.json --wejscie obraz.png --katalog-serwera . --ustaw "5.text=OPIS ZMIANY" --ustaw 8.denoise=0.45
```
Decyzja `denoise`: 0,3–0,45 poprawki/doszlifowanie i powiększenie wybranego szkicu (po
`magick -resize`), 0,6 zmiany stylu przy zachowaniu projektu, ≥ 0,8 nowa interpretacja.

### C. SDXL (fotorealizm) i inne modele
Graf `references/graf-sdxl-podstawowy.json` (RealVisXL 5); lista modeli:
`python3 $C modele unet_gguf|clip_gguf|vae|checkpoints`; wejścia węzła: `python3 $C wezel KSampler`.
Tabela czasów i dobór: `references/wydajnosc-pulapki.md`.

**Wycofane 02.10.2026** (audyt programów; ComfyUI już ich nie widzi): FLUX.1 schnell (w próbie
`sd-cpp` wolniejszy od Z-Image o 27%, +57% RAM, bez zysku jakości), Qwen-Image-Layered (2–5 h na obraz → maski: `sam3`, `rembg`), modele LivePortrait/SadTalker
(animacja twarzy → `python-awatar-fasterlp`).

**W użyciu — edycja obrazu poleceniem (opis po angielsku):** FLUX.1 Kontext dev (decyzja właściciela 02.10.2026) — GGUF `flux1-kontext-dev-Q4_K_M` w katalogu `unet` (`UnetLoaderGGUF`) albo polecenie `flux-kontext` (sd-cpp, przepis 14); licencja FLUX.1 [dev] Non-Commercial (niekomercyjna). Drugi silnik edycji poleceniem — Qwen-Image-Edit 2511 (Apache-2.0).

Na liście `clip_gguf` widać jeszcze
`Qwen3-4B-Instruct-2507` — Z-Image używa bazowego `Qwen3-4B-Q8_0`.

### D. Wycięcie tła, obróbka
`rembg i -m isnet-general-use wej.png wyj.png` (ok. 3 s; `-m birefnet-general` do trudnych krawędzi,
ok. 20 s; węzły RMBG w ComfyUI nie mają modeli), dalej
`magick` (kadr, tło marki, formaty WWW – skill `magick`, `obrazy-www.sh`).

## Kryteria jakości efektu

| Kryterium | Próg / metoda |
|---|---|
| zgodność z briefem | przedmiot, materiał, tło, światło jak w opisie – ocena na planszy szkiców |
| artefakty | brak zniekształceń (dłonie, tekst, symetria, konstrukcja mebla), oglądane w 100% |
| powtarzalność | graf + prompt + ziarno + rozmiar zapisane przy wyniku |
| wariant | img2img nie zmienia rzeczy, które miały zostać (porównanie obok siebie) |
| plik | `magick identify`: wymiary jak `EmptyLatentImage`, sRGB |
| licencja | model dopuszcza użycie komercyjne (karta modelu) |

## Lista kontrolna

- [ ] Serwer przez `comfy.py start` (katalogi zadania, 8 wątków, 127.0.0.1), jeden naraz.
- [ ] Szkice 384 px i kilka ziaren przed finałem; plansza do wyboru.
- [ ] `node_errors` puste; status `success`; obraz obejrzany.
- [ ] Graf, prompt, ziarno i rozmiar zapisane przy wynikach.
- [ ] Licencja modelu sprawdzona; klient wie, że to koncept AI.
- [ ] Serwer zatrzymany (`comfy.py stop`), pliki próbne usunięte (`rm`).

## Łańcuchy z innymi programami katalogu

`sd-cpp` (pojedyncze proste generowanie), `rembg` (tło), `magick` (kompozycja, social, WWW),
`blender`/`logo3d` (wierne rendery produktu i znaku), `python-ocena` (ilościowa ocena jakości wielu
wariantów), `comfyui-mcp` (ten sam serwer z sesji agenta: `COMFYUI_URL=http://127.0.0.1:PORT`),
`ffmpeg`/`hyperframes` (wideo z kadrów).

## Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| start/stop serwera, wysyłanie grafów z parametrami, serie ziaren, img2img | `scripts/comfy.py` |
| grafy gotowe do użycia | `references/graf-z-image-turbo-gguf.json`, `graf-z-image-img2img.json`, `graf-sdxl-podstawowy.json` |
| proste skrypty powłoki (start, czekanie) | `references/start.sh`, `references/czekaj.sh` |
| uruchamianie ręczne, REST API, przepisy 1–7 | `references/uruchamianie-api-przepisy.md` |
| czasy, decyzje denoise, pułapki, brak modeli RMBG | `references/wydajnosc-pulapki.md` |
| licencje modeli | `references/licencje-modeli.md` |
| przykład od promptu do wariantów | `examples/01-produkt-od-promptu-do-wariantow.md` + 3 miniatury |

Skrypt i przykład uruchomione na tym serwerze 02.10.2026 (6 generacji, jedna naraz, 8 wątków); po
wycofaniu FLUX graf Z-Image sprawdzony ponownie 02.10.2026: 256×256, ziarno 1 — `success` w 123 s
z wczytaniem modeli, poprawny kubek.

## Licencja

ComfyUI – GPL-3.0. Modele – licencje własne (Z-Image Turbo, Qwen-Image, Qwen-Image-Edit – Apache 2.0 wg kart
modeli; FLUX.1 Kontext dev – niekomercyjna (w użyciu wg decyzji właściciela 02.10.2026), FLUX.1 [dev]/[schnell] wycofane; SDXL/RealVisXL – CreativeML Open RAIL++-M, sprawdź kartę).
