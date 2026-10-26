---
skill: transparent-background
danaco-id: danaco-id-0996
program: transparent-background
plik: references/tryby-i-opcje.md
temat: "Opcje transparent-background, typy i formaty wyników, tryby fast i base, zużycie czasu i pamięci"
---
# Tryby i opcje

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dobierasz opcje wywołania albo planujesz czas i pamięć większej partii.

## Opcje

| Opcja | Działanie |
|---|---|
| `-s plik\|katalog` | obraz, wideo, katalog obrazów lub filmów |
| `-d katalog` | wyjście; bez niego pliki trafiają do bieżącego katalogu; nazwy `<nazwa>_<typ>.<rozszerzenie>` |
| `-t rgba\|map\|white\|green\|blur\|overlay\|'[R, G, B]'` | typ wyniku; `rgba` domyślny (PNG z alfą), `map` maska, `overlay` podgląd granicy, tło w dowolnym kolorze |
| `-m base\|fast` | checkpoint 1024 px lub 384 px |
| `-r static\|dynamic` | skalowanie wejścia: stały kwadrat lub z zachowaniem proporcji |
| `-th 0.5` | maska binarna zamiast miękkiej |
| `-R` | odwrotnie: usuń obiekt, zostaw tło (`<nazwa>_<typ>_reverse`) |
| `-f png\|jpg` | format wyniku; domyślnie jak wejście |
| `-j` | TorchScript — na tym serwerze nie działa (`Permission denied`) |
| `-D urządzenie` | urządzenie; tu zawsze CPU |

Zmierzone nazwy wyników: `kobieta_rgba.png`, `kobieta_map.png` (z `-f png`), `kobieta_white.jpg`, `kobieta_overlay.jpg`, `kobieta_white_reverse.jpg`.
`-t map` ma trzy kanały; jako alfa weź jeden: `vips extract_band maska.png alfa.png 0`.

## Tryby

| Tryb | Wejście sieci | Zastosowanie |
|---|---|---|
| `fast` | 384 px | podgląd, miniatury, wideo, masowe szkice |
| `base` | 1024 px | wersja końcowa, portrety, packshoty |
| `base -r dynamic` | proporcjonalnie | kadry wydłużone; przy zbliżonym wyniku do `static` (IoU 0,984) mniejsza pamięć (ok. 2,5 GB) |

Tryb `base-nightly` nie istnieje (brak pliku wag) i kończy się `FileNotFoundError`.

## Zużycie

| Wariant | Czas | Pamięć |
|---|---|---|
| `fast`, dwa zdjęcia z ładowaniem modelu | 12–39 s zależnie od obciążenia | ok. 1,5 GB |
| `base`, dwa zdjęcia z ładowaniem modelu | 20–40 s | ok. 3,8 GB |
| API `Remover(mode='fast')` | ładowanie ok. 2 s, potem do 1 s na obraz | — |
| wideo 160 × 200, 10 klatek, `fast` | 14 s | — |

Uruchamiaj `nice -n 10` i z `OMP_NUM_THREADS=8`; jeden proces naraz. Czas silnie zależy od obciążenia serwera, więc mierz własny przebieg na próbce.

## Dane i konfiguracja

Nakładka ustawia `TRANSPARENT_BACKGROUND_FILE_PATH` na pamięć konta, więc plik `.transparent-background/config.yaml` powstaje poza `~`.
Bez nakładki (bezpośrednie wywołanie binarki środowiska) program próbuje pisać do `~` i kończy się `Permission denied`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `transparent-background` · danaco-id-0996 · plik `references/tryby-i-opcje.md`
