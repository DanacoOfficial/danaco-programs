---
name: transparent-background
description: "transparent-background 1.3.4 (model InSPyReNet, CPU) wycina tło ze zdjęć, katalogów i filmów z miękką maską alfa (włosy, futro, szkło, półprzezroczyste krawędzie): wynik RGBA, maska, tło białe, zielone, rozmyte lub dowolny kolor, a API Pythona ładuje model raz na wiele zdjęć. Używaj zawsze, gdy pada wytnij tło ze zdjęcia osoby lub produktu, packshot na białym tle, usuń tło z katalogu, zielone tło w filmie albo maska obiektu. Paczka uczy wyboru trybu fast lub base, oceny maski liczbami i kontroli na kontrastowym tle. Proste serie robi rembg, a domalowanie tła iopaint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0996
  program: transparent-background
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "1.3.4"
---

# transparent-background

Program opakowuje sieć InSPyReNet, która wskazuje na zdjęciu obiekt pierwszego planu i zwraca miękką maskę: 255 poziomów
przezroczystości zamiast ostrej wycinanki. Dlatego dobrze oddaje włosy, futro i szkło. Jakość wyniku zależy od trzech rzeczy:
trybu (`fast` czy `base`), kontroli maski liczbami oraz oglądania wycinka na kontrastowym tle. Białe tło ukrywa błędy,
na których klientowi najbardziej zależy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `transparent-background` 1.3.4 → nakładka w `/danaco-nexus/danaco-programs/bin`, CPU, bez sieci |
| wagi | `/danaco-nexus/danaco-programs/modele/obraz/inspyrenet/ckpt_base.pth` (wejście 1024 px) i `ckpt_fast.pth` (384 px) |
| konfiguracja | nakładka kieruje `.transparent-background` do pamięci konta, nie do `~`; API Pythona wymaga zmiennej `TRANSPARENT_BACKGROUND_FILE_PATH` (skrypt paczki ustawia ją sam) |
| czas | dwa zdjęcia 640 × 800 i 800 × 504, wspólny model: `fast` 39 s, `base` 21 s (serwer obciążony, wynik skacze), model ładuje się raz na wywołanie |
| API Pythona | `…/obraz/transparent-background/srodowisko/bin/python`, klasa `Remover` |
| zasoby | jeden proces naraz; `OMP_NUM_THREADS=8`, `nice -n 10` |

## Wybór trybu

| Sytuacja | Tryb |
|---|---|
| przegląd, miniatury, szkice | `-m fast` |
| wersja końcowa, portret z włosami, packshot | `-m base` (mniej półprzezroczystej „mgły”) |
| kadry bardzo wydłużone (panorama, baner) | `-m base -r dynamic` (zachowuje proporcje) |
| wideo | `-m fast -t green` (rgba nie działa dla wideo) |

Zmierzone na dwóch zdjęciach (odsetek pikseli półprzezroczystych, dalej opisane jako „mgła”): kobieta `fast` 3,0%, `base` 1,7%; pies na legowisku
`fast` 15,7%, `base` 4,7%; zgodność masek (IoU) `fast` i `base`: kobieta 0,977, pies 0,770 (modele różnie ujęły tułów psa).

## Ocena wyniku (bez wzorca)

1. **Półprzezroczyste piksele** (alfa między 0,02 a 0,98): 1–3% przy osobie to krawędzie i włosy; powyżej 5–10% to mgła z resztek tła.
2. **Zgodność dwóch trybów lub modeli (IoU po progu 50%)**: od 0,95 obiekt jednoznaczny; poniżej 0,8 modele spierają się, więc obejrzyj i wybierz.
3. **Kontrast**: złóż wynik na purpurze lub zieleni (`scripts/ocen-maske.sh` robi to samo), obejrzyj wycinek włosów i styku z podłożem.

## Droga pracy

1. Zmniejsz zdjęcia do 1600–2500 px dłuższego boku (większe i tak są skalowane wewnętrznie do 1024 lub 384 px).
2. `transparent-background -s katalog -d wynik -m fast` — jedno wywołanie na katalog.
3. `scripts/ocen-maske.sh wynik/zdjecie_rgba.png` — liczby i podgląd na kontrastowym tle.
4. Zdjęcia o słabych liczbach przetwórz w `base`, a spornych porównaj dwoma trybami (drugi argument skryptu).
5. Złóż wynik na docelowym tle (`vips composite2` lub `magick -composite`), dodaj cień i skompresuj do publikacji (`rimage webp`, `avif`).

## Przepisy

### Pomoc programu

```bash przepis
transparent-background --help 2>&1 | grep -oE '(--source|--dest|--type|--mode|--reverse)' | sort -u | tr '\n' ' '
# oczekiwane: --dest
# oczekiwane: --mode
# oczekiwane: --type
```

### Wycięcie tła z katalogu zdjęć

```bash przepis
# limit: 300
export OMP_NUM_THREADS=8
mkdir wejscie
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/T8LSMfnGUKs.jpg -resize 640x800 wejscie/kobieta.jpg
nice -n 10 transparent-background -s wejscie -d wynik -m fast > log.txt 2>&1
ls wynik
identify -format '%[channels]\n' wynik/kobieta_rgba.png
# oczekiwane: kobieta_rgba.png
# oczekiwane: srgba
```

### Ocena maski liczbami i kontrola na kontrastowym tle

```bash przepis
# limit: 300
export OMP_NUM_THREADS=8
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/T8LSMfnGUKs.jpg -resize 640x800 kobieta.jpg
nice -n 10 transparent-background -s kobieta.jpg -d fast -m fast > log.txt 2>&1
bash "$SKILL_DIR/scripts/ocen-maske.sh" fast/kobieta_rgba.png --kontrola kontrola.jpg
test -s kontrola.jpg && echo "podgląd zapisany"
# oczekiwane: półprzezroczyste
# oczekiwane: werdykt
# oczekiwane: podgląd zapisany
```

### Maska i białe tło: nazwy plików wynikowych

```bash przepis
# limit: 300
export OMP_NUM_THREADS=8
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/T8LSMfnGUKs.jpg -resize 640x800 kobieta.jpg
nice -n 10 transparent-background -s kobieta.jpg -d maski -m fast -t map -f png > log.txt 2>&1
nice -n 10 transparent-background -s kobieta.jpg -d biale -m fast -t white > log.txt 2>&1
ls maski biale
# oczekiwane: kobieta_map.png
# oczekiwane: kobieta_white.jpg
```

Wynik `-t map` ma trzy kanały (szarość w RGB); jako alfa weź jeden kanał: `vips extract_band maski/kobieta_map.png alfa.png 0`.

### Packshot z API: model raz na wiele zdjęć

```bash przepis
# limit: 300
export OMP_NUM_THREADS=8
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/T8LSMfnGUKs.jpg -resize 640x800 kobieta.jpg
nice -n 10 /danaco-nexus/danaco-programs/obraz/transparent-background/srodowisko/bin/python "$SKILL_DIR/scripts/packshot.py" --tlo '#ffffff' --wyjscie packshoty kobieta.jpg > log.txt 2>&1
ls packshoty
magick packshoty/kobieta-tlo.jpg -format '%[pixel:p{3,3}]\n' info:
# oczekiwane: kobieta-alfa.png
# oczekiwane: kobieta-tlo.jpg
# oczekiwane: srgb(255,255,255)
```

### Błędy trybów, których nie używaj

```bash przepis
magick -size 200x200 plasma:fractal losowe.jpg
nice -n 10 transparent-background -s losowe.jpg -d t -m base-nightly > log.txt 2>&1 || echo "kod=$?"
grep -o 'ckpt_base_nightly.pth' log.txt | head -1
# oczekiwane: kod=1
# oczekiwane: ckpt_base_nightly.pth
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `-m base-nightly`: `FileNotFoundError` | pliku wag nie ma | tylko `base` i `fast` |
| `-j` (`--jit`): `Permission denied` | próba zapisu modelu TorchScript w katalogu wag tylko do odczytu | nie używaj |
| `-t rgba` dla wideo: `AttributeError` | typ niedostępny dla wideo | `-t green`, `white`, `blur` |
| wideo bez dźwięku | zapis przez OpenCV | `scripts/wideo-z-dzwiekiem.sh` |
| `map` lub `white` z JPEG-a wychodzą jako JPEG | format wyjścia jak wejścia | `-f png` |
| wyniki w bieżącym katalogu | brak `-d` | zawsze `-d katalog` |
| „mgła” wokół obiektu, jasna obwódka | resztki tła w masce, tryb `fast` | `-m base`, kontrola na purpurze, ewentualnie `pymatting` |
| model ładuje się przy każdym pliku | pętla powłoki | jedno wywołanie na katalog albo `Remover` w Pythonie |
| ucięty fragment obiektu lub dołączony sąsiedni | spór modelu o to, co jest obiektem | porównaj `fast` i `base`, IoU poniżej 0,8 = decyzja człowieka |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/ocena-maski.md` | metryki maski, porównanie z rembg, typowe błędy i ich naprawa |
| `references/tryby-i-opcje.md` | wszystkie opcje, formaty wyników, zużycie czasu i pamięci |
| `references/wideo-i-api.md` | wideo z zielonym tłem, przywrócenie dźwięku, klasa `Remover`, packshot z dowolnym kolorem |
| `scripts/ocen-maske.sh` | odsetek półprzezroczystych pikseli, IoU z drugą maską, podgląd na kontrastowym tle |
| `scripts/packshot.py` | partia zdjęć: alfa PNG i tło w dowolnym kolorze, model ładowany raz |
| `scripts/wideo-z-dzwiekiem.sh` | wideo bez tła i przywrócony dźwięk oryginału |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `transparent-background` · danaco-id-0996 · plik `SKILL.md`
