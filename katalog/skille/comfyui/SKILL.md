---
name: comfyui
description: "ComfyUI 0.37.0 jako serwer przepływów obrazu na CPU: graf węzłów w JSON wysyłasz przez REST /prompt, wynik i postęp odbierasz z /history i websocketu, bez okna. Paczka uczy pracy od koncepcji: generowanie Z-Image Turbo, edycja poleceniem Qwen-Image-Edit, inpainting z maską, powiększanie siecią, seria wariantów z ziarnami, ocena okiem i python-ocena, parametryzacja grafu, kolejka zadań, diagnoza z dziennika. Mówi, kiedy ComfyUI, a kiedy sd-cpp lub flux-kontext. Używaj do obrazów z maską, łańcuchem kroków lub serią zleceń bez wysyłania danych na zewnątrz; pojedynczy prosty prompt to sd-cpp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: nakładka comfyui z COMFYUI_KATALOG, klient scripts/comfy.py; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0954
  program: comfyui
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "0.37.0"
---

# comfyui

ComfyUI generuje obrazy lokalnie modelami dyfuzyjnymi: graf węzłów w JSON wysyłasz do serwera przez REST API, a serwer na CPU rysuje obraz w kilka minut. Ta paczka
uczy pracy, nie tylko obsługi: najpierw koncepcja i szkice, dopiero potem prompt, finał i kontrola, bo na CPU zła pierwsza decyzja kosztuje godzinę.
Dla obrazu, który ma coś znaczyć (baner, tło sekcji, okładka, moodboard), zacznij od `references/koncepcja-obrazu.md`, nie od promptu.

**Najpierw ustal, czy to w ogóle zadanie na graf.** Opis na obraz to `sd-cpp`, zmiana zdjęcia poleceniem to `flux-kontext`; ComfyUI wchodzi, gdy jest maska, łańcuch kroków, seria zleceń
albo trzeba sterować kompozycją. Granica i pomiary: `references/wybor-comfyui-sdcpp-kontext.md`. Przed pracą wizualną obejrzyj galerię wzorców (`wzorce-przegladaj arkusz -k obraz --arkuszy 3`)
i zapisz trzy cechy wspólne najlepszych wzorców oraz trzy banały do ominięcia (`references/wzorce-galerii.md`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `comfyui` 0.37.0, nakładka `/danaco-nexus/danaco-programs/bin/comfyui` (CPU, nasłuch tylko na `127.0.0.1`) |
| katalog zadania | zmienna `COMFYUI_KATALOG` (ścieżka bezwzględna): `output/`, `input/`, `temp/`, `user/`; instalacja jest tylko do odczytu |
| klient | `scripts/comfy.py` (start, stop, uruchom, modele, wezel) |
| model domyślny | Z-Image Turbo `z_image_turbo-Q8_0.gguf`: 8 kroków, `cfg` 1, sampler `res_multistep` |
| czas | szkic 576 × 320 w 140–230 s przy 8 wątkach; pierwsze zadanie po starcie dłużej o wczytanie modeli |
| pamięć | ok. 11 GB na serwer z Z-Image; jeden serwer naraz, 8 wątków, `nice -n 19` |
| wynik zadania | pliki `output/PREFIKS_sZIARNO_00001_.png` i opcjonalnie `receptury.jsonl` |

Pozostałe modele (Qwen-Image, edycja, wideo, SDXL, ControlNet, IP-Adapter) są zainstalowane, ale wolniejsze; zob. `references/modele-i-czasy.md`.

## Droga pracy

1. **Brief i koncepcja**: rdzeń projektu, cztery kierunki o różnych ideach, test koncepcji, banały do ominięcia (`references/koncepcja-obrazu.md`, karta `assets/karta-koncepcji.yaml`).
2. **Prompt**: jedna myśl, podmiot, światło, kadr i wolna przestrzeń, bez słów o jakości (`references/prompty.md`).
3. **Szkice**: `scripts/szkice.py` robi każdy kierunek w kilku ziarnach w 576 × 320, planszę i `receptury.jsonl`; wiele różnych zadań naraz to plan JSONL i `scripts/przeplyw.py kolejka` (`references/parametryzacja-i-kolejka.md`).
4. **Wybór** jednego szkicu: oko, potem `python-ocena`, uzasadnienie w karcie koncepcji (`references/seria-i-ocena.md`).
5. **Dopracowanie**: jedna wada na próbę na tym samym ziarnie. Zmiana obszaru: inpainting z maską (`references/inpainting-z-maska.md`); zmiana poleceniem: Qwen-Image-Edit (`references/edycja-qwen.md`);
   faktura po powiększeniu: `img2img` z `denoise` 0,3–0,45 (`references/powiekszanie-i-img2img.md`).
6. **Powiększenie** siecią bez zmiany treści (`references/powiekszanie-modelem.md`), potem **kontrola**: `scripts/kontrola-obrazu.sh` i oglądanie w 100% i na miniaturze (`references/kryteria-jakosci.md`).
7. **Obróbka i publikacja**: wycięcie tła, tekst w `magick`, WebP i AVIF (`references/integracje.md`).
8. **Zapis i sprzątanie**: receptury, karta, `comfy.py stop`, usunięcie plików próbnych.

Cały przebieg z budżetem czasu: `references/przeplyw-pracy.md`.

## Uruchomienie serwera i zadania

```bash
export COMFYUI_KATALOG="$TMPDIR/obraz-zadanie"        # katalog zadania, ścieżka bezwzględna
mkdir -p "$COMFYUI_KATALOG"
python3 "$SKILL_DIR/scripts/comfy.py" start "$COMFYUI_KATALOG" --port 20418 --watki 8
python3 "$SKILL_DIR/scripts/comfy.py" uruchom "$SKILL_DIR/assets/graf-z-image-turbo-gguf.json" --port 20418 \
  --ustaw "5.text=OPIS SCENY" --ustaw 7.width=576 --ustaw 7.height=320 --ziarna 1,2 --receptura "$COMFYUI_KATALOG/receptury.jsonl"
python3 "$SKILL_DIR/scripts/comfy.py" stop "$COMFYUI_KATALOG"
```

Węzły grafów z `assets/`: `5` tekst, `7` rozmiar, `8` próbnik (kroki, `denoise`), `10` zapis pliku. Parametry zmieniasz opcją `--ustaw ID.pole=wartość`.
Seria kierunków: `python3 scripts/szkice.py KIERUNKI.tsv --katalog-serwera "$COMFYUI_KATALOG" --port 20418`; wzór pliku to `assets/kierunki-wzor.tsv`,
a `--sucho` wypisuje plan i szacunek czasu bez uruchamiania serwera.

## Zasady, które oszczędzają godziny

| Zasada | Powód |
|---|---|
| koncepcja przed promptem | model nie ma pomysłu, zwraca najbardziej prawdopodobny obraz dla słów |
| w prompcie opis sceny, kadru i światła, nie słowa o jakości | zmierzono: `masterpiece, 8k` nie poprawiło ostrości i zmieniło kompozycję |
| jawny kadr i wolna przestrzeń | bez nich podmiot bywa ucięty, a miejsca na tekst nie ma |
| szkic 576 × 320 przed finałem, jedna zmiana na próbę | próba kosztuje 3 minuty, finał 8–10 |
| powiększenie przez `img2img`, nie przez większy rozmiar tego samego ziarna | to samo ziarno w innym rozmiarze daje inną scenę |
| napisy poza generatorem | małe napisy wychodzą z błędami |
| jeden serwer, 8 wątków, port powyżej 20000 | modele zajmują pamięć w całości, procesor jest wspólny |
| status z `status_str`, błąd z `node_errors` | `completed` po błędzie nigdy nie jest prawdą |
| oglądanie wyniku | `status: success` nie mówi o jakości |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/koncepcja-obrazu.md` | przed każdym obrazem, który ma coś znaczyć: rdzeń, kierunki, test, banały branżowe |
| `references/prompty.md` | budowa promptu, kadr, język, napisy w obrazie, kroki |
| `references/przeplyw-pracy.md` | kolejność etapów, decyzje, budżet czasu, lista kontrolna |
| `references/kryteria-jakosci.md` | ocena wyniku: pomiary, lista oglądania, progi, dssim |
| `references/powiekszanie-i-img2img.md` | ścieżka szkic, powiększenie, `img2img`, tabela `denoise` |
| `references/przyklady.md` | rozpracowane przykłady z obrazami: koncepcja kontra banał, słowa o jakości, napisy |
| `references/bledy-typowe-agenta.md` | dwanaście błędów agenta, każdy z poprawką |
| `references/uruchamianie-i-api.md` | serwer, endpointy REST, graf jako JSON, opcje klienta |
| `references/modele-i-czasy.md` | modele na serwerze, zmierzone czasy, dobór modelu, pamięć |
| `references/diagnoza.md` | objawy startu i wykonania zadania oraz ich przyczyny |
| `references/integracje.md` | łańcuch z `rembg`, `magick`, `dssim`, `rimage`, MCP; pakiet dla klienta |
| `references/wybor-comfyui-sdcpp-kontext.md` | przed zadaniem: czy to graf, czy `sd-cpp`, czy `flux-kontext`; pomiary czasu i koszt grafu |
| `references/rest-i-websocket.md` | własny klient: `/prompt`, `/history`, `/queue`, websocket i jego zdarzenia, przerwanie, wgranie obrazu |
| `references/parametryzacja-i-kolejka.md` | ten sam graf z różnymi polami, plan zadań JSONL, kolejka z postępem, kontrola grafu przed wysłaniem |
| `references/edycja-qwen.md` | edycja poleceniem Qwen-Image-Edit, pułapka mmproj, budżet czasu |
| `references/inpainting-z-maska.md` | zmiana wskazanego obszaru: maska, graf z wklejeniem w oryginał, kontrola brzegu |
| `references/powiekszanie-modelem.md` | powiększanie siecią (HAT, SwinIR) w grafie lub poleceniem, ścieżka modeli, porównanie z Lanczosem |
| `references/seria-i-ocena.md` | z kolejki wróciła seria: oko, `python-ocena`, wybór, warunki stopu |
| `references/wzorce-galerii.md` | przed koncepcją: trzy cechy najlepszych wzorców i trzy banały, zamienione na decyzje w promptcie |
| `references/bledy-i-dziennik.md` | `node_errors`, zadanie `error`, cichy błąd enkodera, pamięć; diagnoza z `server.log` |
| `references/przyklad-przeplyw-od-zlecenia.md` | cała droga od briefu do finału z oznaczeniem, co wykonano, a co zwalidowano |
| `scripts/comfy.py` | klient: serwer (także z dodatkowymi ścieżkami modeli), podmiana pól grafu, serie ziaren, receptury |
| `scripts/przeplyw.py` | lista parametrów grafu, kontrola grafu z serwerem, kolejka zadań z postępem przez websocket, diagnoza dziennika |
| `assets/graf-z-image-inpaint.json` | inpainting Z-Image z maską i wklejeniem w oryginał (węzły 5, 11, 12, 13, 8) |
| `assets/graf-qwen-image-edit.json` | edycja poleceniem Qwen-Image-Edit 2511 z LoRA Lightning (węzły 7, 8, 9, 12) |
| `assets/graf-powiekszanie-model.json` | powiększanie siecią (węzły 2 model, 4 skala końcowa) |
| `assets/plan-kolejki-wzor.jsonl` | wzór planu zadań dla `przeplyw.py kolejka` |
| `assets/extra-model-paths-wzor.yaml` | dodatkowe ścieżki modeli: powiększanie, LoRA, enkoder Qwen z mmproj |
| `assets/przyklady/powiekszenie-modelem-kontra-lanczos.jpg` | plansza: HAT kontra Lanczos na zdjęciu po JPEG (do oglądania) |
| `scripts/szkice.py` | seria kierunków × ziarna, plansza, receptury |
| `scripts/kontrola-obrazu.sh` | pomiary obrazu i werdykt OK, UWAGA, USZKODZONY |
| `assets/karta-koncepcji.yaml` | wzór karty koncepcji do wypełnienia |
| `assets/kierunki-wzor.tsv` | cztery kierunki o różnych ideach (cisza, skala, dom, zaskoczenie) |
| `assets/graf-z-image-turbo-gguf.json` | tekst na obraz, Z-Image Turbo: domyślny graf szkiców i obrazów (węzły 5, 7, 8, 10) |
| `assets/graf-z-image-img2img.json` | powiększenie i dopracowanie obrazu wejściowego z `denoise` (węzeł 8) |
| `assets/graf-sdxl-podstawowy.json` | SDXL RealVisXL, gdy potrzebny fotorealizm i czas nie gra roli |
| `assets/przyklady/banal-idea-kadr.jpg` | plansza: ten sam brief bez koncepcji, z ideą i z kadrem |
| `assets/przyklady/slowa-o-jakosci.jpg` | plansza: opis sceny kontra słowa „masterpiece, 8k” |
| `assets/przyklady/tekst-w-obrazie.jpg` | plansza: napisy BRZOZA i ŻÓŁTY ŚWIT, gdy decydujesz o tekście w obrazie |
| `assets/przyklady/powiekszenie-img2img.jpg` | wycinki w 100%: powiększenie kontra wynik `img2img` |
| `assets/przyklady/jezyk-promptu.jpg` | plansza: prompt angielski kontra polski |
| `assets/przyklady/kroki-4-8-12.jpg` | plansza: ten sam prompt w 4, 8 i 12 krokach |
| `assets/przyklady/plansza-szkicow.jpg` | wzór planszy z `scripts/szkice.py`, gdy pokazujesz kierunki klientowi |

## Przepisy

### Podmiana pól grafu bez serwera

```bash przepis
python3 "$SKILL_DIR/scripts/comfy.py" uruchom "$SKILL_DIR/assets/graf-z-image-turbo-gguf.json" \
  --ustaw "5.text=krzesło w pustym pokoju" --ustaw 7.width=576 --ustaw 7.height=320 --sucho \
  | python3 -c "import json,sys; g=json.load(sys.stdin); print(g['5']['inputs']['text'], g['7']['inputs']['width'], g['7']['inputs']['height'])"
# oczekiwane: krzesło w pustym pokoju 576 320
```

### Plan szkiców i szacunek czasu

```bash przepis
python3 "$SKILL_DIR/scripts/szkice.py" "$SKILL_DIR/assets/kierunki-wzor.tsv" --katalog-serwera . --sucho | head -2
# oczekiwane: plan: 4 kierunków x 2 ziaren = 8 szkiców
# oczekiwane: cisza:
```

### Parametry grafu i plan kolejki bez serwera

```bash przepis
python3 "$SKILL_DIR/scripts/przeplyw.py" parametry "$SKILL_DIR/assets/graf-z-image-inpaint.json" | awk -F'\t' '$1 == "11.image" || $1 == "13.expand" { print $1, $2 }'
sed "s#\"assets/#\"$SKILL_DIR/assets/#" "$SKILL_DIR/assets/plan-kolejki-wzor.jsonl" > plan.jsonl
python3 "$SKILL_DIR/scripts/przeplyw.py" kolejka plan.jsonl --sucho | tail -1
# oczekiwane: 11.image LoadImage
# oczekiwane: 13.expand GrowMask
# oczekiwane: plan: 3 zadań
```

### Kontrola grafu: odwołanie do nieistniejącego węzła

```bash przepis
printf '{"1": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0]}}}' > zly.json
python3 "$SKILL_DIR/scripts/przeplyw.py" sprawdz zly.json --offline || echo "kod=$?"
python3 "$SKILL_DIR/scripts/przeplyw.py" sprawdz "$SKILL_DIR/assets/graf-qwen-image-edit.json" --offline | tail -1
# oczekiwane: odwołanie do nieistniejącego węzła 9
# oczekiwane: kod=1
# oczekiwane: problemów: 0
```

### Diagnoza dziennika serwera

```bash przepis
printf 'INFO start\nError: Can'"'"'t find mmproj file for '"'"'Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf'"'"' (matching:'"'"'qwen2.5-vl'"'"')!\n' > server.log
python3 "$SKILL_DIR/scripts/przeplyw.py" dziennik server.log || echo "kod=$?"
# oczekiwane: pasującej nazwie obok
# oczekiwane: kod=1
```

### Kontrola obrazu: dobry kadr i uszkodzony

```bash przepis
magick -size 400x300 plasma:fractal -blur 0x2 dobry.png
magick -size 400x300 xc:black czarny.png
bash "$SKILL_DIR/scripts/kontrola-obrazu.sh" dobry.png czarny.png > raport.txt || echo "kod=$?"
awk 'NR > 1 { print $1, $9 }' raport.txt
# oczekiwane: dobry.png OK
# oczekiwane: czarny.png USZKODZONY
# oczekiwane: kod=1
```

### Serwer, błąd konfiguracji i obraz 256 × 256

```bash przepis
# limit: 900
export COMFYUI_KATALOG="$PWD/zadanie"
mkdir -p "$COMFYUI_KATALOG"
trap 'python3 "$SKILL_DIR/scripts/comfy.py" stop "$COMFYUI_KATALOG" > /dev/null 2>&1 || true' EXIT
python3 "$SKILL_DIR/scripts/comfy.py" start "$COMFYUI_KATALOG" --port 20418 --watki 8 | tail -1
python3 "$SKILL_DIR/scripts/comfy.py" uruchom "$SKILL_DIR/assets/graf-z-image-turbo-gguf.json" --port 20418 \
  --ustaw 1.unet_name=nie-ma-takiego-modelu.gguf --limit 60 2>&1 | cut -c1-40 || true
python3 "$SKILL_DIR/scripts/comfy.py" uruchom "$SKILL_DIR/assets/graf-z-image-turbo-gguf.json" --port 20418 \
  --ustaw "5.text=a single pale birch chair in an empty room, soft window light" --ustaw 7.width=256 --ustaw 7.height=256 \
  --ustaw 10.filename_prefix=probny --ziarna 1 --limit 800 | tail -1
bash "$SKILL_DIR/scripts/kontrola-obrazu.sh" "$COMFYUI_KATALOG"/output/probny_s1_00001_.png --wymiary 256x256 | awk 'NR > 1 { print $2, ($9 == "USZKODZONY" ? "uszkodzony" : "nieuszkodzony") }'
# oczekiwane: gotowy po
# oczekiwane: BŁĄD node_errors
# oczekiwane: status success
# oczekiwane: 256x256 nieuszkodzony
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `PermissionError … program/temp` lub brak bazy przy starcie | uruchomienie bez nakładki lub bez `COMFYUI_KATALOG` | `comfyui` z `/danaco-nexus/danaco-programs/bin`, `COMFYUI_KATALOG` jako ścieżka bezwzględna |
| pętla czekająca na `completed` nigdy się nie kończy | po błędzie wykonania `completed` zostaje `false` | czytaj `status.status_str` (`success` lub `error`) |
| `node_errors` po `POST /prompt` | zła nazwa modelu lub brak wymaganego wejścia | `comfy.py modele TYP` i `comfy.py wezel KLASA` |
| `Failed to initialize database` | brak zapisu `user/` w katalogu zadania | katalog zadania zapisywalny, `COMFYUI_KATALOG` ustawione |
| serwer „znika” po `pkill -f` | wzorzec trafia w powłokę | zatrzymuj `comfy.py stop` lub `kill` po numerze z `server.pid` |
| system zwalnia, pamięć się kończy | drugi serwer lub 32 wątki | jeden serwer, `--watki 8`, kolejka zadań |
| inna scena w większym rozmiarze | to samo ziarno w innym rozmiarze | powiększ szkic i użyj `img2img` |
| listy `upscale_models` i `loras` puste, choć modele są w `modele/` | instalacja nie zna `modele/obraz/powiekszanie` | `comfy.py start --modele-dodatkowe` z `assets/extra-model-paths-wzor.yaml` |
| edycja Qwen `success`, ale obraz wejściowy nie ma wpływu | brak pliku mmproj o nazwie pasującej do enkodera | dowiązania w katalogu zadania (`references/edycja-qwen.md`), w dzienniku ma być `Using mmproj` |
| napis w obrazie ma błędne litery | generator myli małe teksty | napis dokładaj w `magick` lub HTML |
| podmiot ucięty, brak miejsca na tekst | prompt bez kadru | zdania o położeniu i wolnej przestrzeni (`references/prompty.md`) |

## Powiązane programy

`sd-cpp` (pojedynczy prompt bez grafu), `rembg` i `transparent-background` (wycięcie tła), `magick` (kadr, napisy), `dssim` (porównanie wersji), `rimage` (WebP i AVIF),
`inkscape` (logo i znaki, których generator nie zastąpi), `blender` (wierne wizualizacje produktu).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `SKILL.md`
