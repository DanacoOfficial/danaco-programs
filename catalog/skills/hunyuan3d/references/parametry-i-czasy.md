---
skill: hunyuan3d
danaco-id: danaco-id-1272
program: hunyuan3d
plik: references/parametry-i-czasy.md
temat: "Parametry hunyuan3d, zmierzone czasy i pamięć na CPU, rozmiar siatki, dobór oktree, kroków i uproszczenia"
---
# Parametry i czasy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy planujesz budżet czasu albo dobierasz `--oktree`, `--kroki` i `--sciany`, a także gdy porównujesz `hunyuan3d` z innymi programami „zdjęcie na 3D”.

## Parametry polecenia

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `-o PLIK` | wymagane | wyjście; format z rozszerzenia (`.glb`, `.obj`, `.stl`, `.ply`) |
| `--kroki N` | 5 | kroki dyfuzji; model Turbo jest destylowany do 5 kroków |
| `--oktree N` | 256 | rozdzielczość siatki (liczba komórek na bok); większa daje drobniejszy detal i dłuższe dekodowanie |
| `--sciany N` | 0 (bez upraszczania) | uproszczenie do N ścian (PyMeshLab); zachowuje szczelność |
| `--ziarno N` | 1 | ziarno losowe |
| `--watki N` | 16 albo `HUNYUAN3D_WATKI` | wątki obliczeń |
| `--bez-czyszczenia` | wyłączone | pomija usuwanie pływających fragmentów i zdegenerowanych ścian |

Domyślnie program po generowaniu usuwa pływające fragmenty (kilka małych składowych w okolicy obiektu) i zdegenerowane ściany; to zmienia kilka procent siatki, ale usuwa
drobne odłamki widoczne w surowym wyniku.

## Zmierzone (10.10.2026, 4 wątki, `nice`, serwer obciążony kilkunastu innymi zadaniami)

| Obiekt | Ustawienia | Wczytanie | Generowanie | Pamięć | Siatka |
|---|---|---|---|---|---|
| krzesło (`krzeslo.png`) | oktree 256, 5 kroków | 26 s | 238 s | 12,1 GB | 139 846 wierzchołków, szczelna |
| robot | oktree 256, 5 kroków | 25 s | 196 s | 11,8 GB | 236 895 wierzchołków, szczelna |
| flamingi | oktree 256, 5 kroków | 38 s | 201 s | 11,8 GB | 70 962 wierzchołków, otwarta |
| krzesło (próba) | oktree 128, 3 kroki | 24 s | 142 s | 11,8 GB | 33 192 wierzchołków |

Krok dyfuzji trwa 22–29 s na 4 wątkach w bfloat16 (w float32 ok. 60 s: bfloat16 przyspiesza ok. 1,8 razy, bo procesor ma instrukcje AVX-512 BF16). Reszta czasu to
dekodowanie siatki, które rośnie z `--oktree`. Przy 16 wątkach na wolnym serwerze czasy będą krótsze; to nie było mierzone.

## Dobór ustawień

| Zadanie | Ustawienia |
|---|---|
| szkic do oceny pomysłu | `--oktree 128 --kroki 3` (ok. 2,5 min) |
| model na stronę | `--oktree 256 --sciany 30000` |
| druk | `--oktree 256` (szczelność), bez `--sciany` albo 200 tys. ścian |
| detal pod rzeźbienie | `--oktree 384` (niemierzone: dekodowanie rośnie mniej więcej sześciennie z `--oktree`) |

## Rozmiary plików

GLB z 140 tys. wierzchołków ma ok. 5 MB, z 237 tys. ok. 8,5 MB; po uproszczeniu do 15 tys. ścian ok. 270 KB (`assets/przyklady/*-15k.glb`). Uproszczenie 280 tys. do 40 tys. ścian
trwa ok. 6 s i zachowało szczelność siatki krzesła.

## Porównanie z innymi programami na tym samym zdjęciu (krzesło, 4 wątki, ten sam serwer)

| Program | Czas | Wynik |
|---|---|---|
| `hunyuan3d` | 238 s + 26 s wczytania | siatka szczelna, wierne nogi, oparcie z guzikami, bez koloru |
| `sf3d` | 91 s + 72 s wczytania (robot: 317 s przy większym obciążeniu) | 10 tys. wierzchołków z UV, kolor i PBR |
| TripoSR (`python-3d`, siatka 256) | 34 s model + 47 s siatka | zlana bryła, kolor wierzchołków |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hunyuan3d` · danaco-id-1272 · plik `references/parametry-i-czasy.md`
