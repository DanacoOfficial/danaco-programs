---
skill: rimage
danaco-id: danaco-id-0992
program: rimage
plik: references/wsad-i-opcje.md
temat: "Opcje rimage: katalog wynikowy, przyrostki, kopia oryginału, lista plików, skalowanie, kwantyzacja, metadane"
---
# Wsad i opcje

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz polecenie `rimage` dla większej partii albo potrzebujesz opcji spoza podstawowych przepisów.
Opcje pochodzą z `rimage mozjpeg --help` (0.14.0) i dotyczą każdego kodera.

## Opcje ogólne

| Opcja | Działanie |
|---|---|
| `-d, --directory KAT` | katalog wynikowy (bez struktury podkatalogów) |
| `-r, --recursive` | zachowuje strukturę podkatalogów razem z `-d` |
| `-s, --suffix [TEKST]` | dopisuje przyrostek do nazwy wyniku (`--suffix=-800` → `foto-800.webp`; wartość zaczynającą się od `-` podaj ze znakiem `=`); bez tekstu dopisuje `updated` |
| `-b, --backup` | zachowuje oryginał pod nazwą `nazwa@backup.rozszerzenie` |
| `-t, --threads N` | liczba obrazów przetwarzanych naraz (domyślnie 1) |
| `-x, --strip` | usuwa metadane (tam, gdzie to możliwe) |
| `-p, --preserve-timestamps` | zachowuje czas modyfikacji pliku wejściowego |
| `--metadata [PLIK]` | zrzut metadanych przetworzonych obrazów w JSON |
| `--no-progress`, `--quiet` | bez paska postępu, bez żadnych komunikatów |
| `file.list` | plik o tej nazwie jako argument: jedna ścieżka na wiersz (puste wiersze pomijane) |

Raport końcowy `Total: A > B −X%` drukuje się na stderr; kolory ANSI usuń `sed 's/\x1b\[[0-9;]*m//g'`, zanim zaczniesz je parsować.

## Preprocesory (przed kodowaniem)

| Opcja | Działanie |
|---|---|
| `--resize 800w` | szerokość 800 px z zachowaniem proporcji; `800h` wysokość, `800l` dłuższy bok, `800s` krótszy bok, `1200x630` dokładny rozmiar, `50%` lub `@0.5` mnożnik |
| `--no-upscale` (`--reduce-only`) | nie powiększaj mniejszych obrazów |
| `--no-downscale` (`--enlarge-only`) | nie pomniejszaj większych |
| `--filter` | filtr skalowania: domyślnie `lanczos3`; `catmull-rom` i `mitchell` miększe |
| `--quantization [Q]` | ogranicza paletę kolorów (domyślnie 75); łącz z niższym `-q`, np. `-q 50 --quantization 80` |
| `--dithering [Q]` | rozprasza błąd kwantyzacji, ogranicza pasma na gradientach |

`100l` ustawia dłuższy bok, więc partia mieszanych zdjęć pionowych i poziomych ma spójny rozmiar.

## Opcje kodera

| Koder | Najważniejsze opcje |
|---|---|
| `mozjpeg` | `-q` (60–80 zalecane, domyślnie 75), `--subsample 1` (4:4:4), `--baseline`, `--qtable`, `--chroma_quality`, `--smoothing` |
| `webp` | `-q`, `--lossless`, `--method`, `--exact` |
| `avif` | `-q` (domyślnie 50), `--speed 1..10` (domyślnie 6; 1 najmniejszy i najwolniejszy) |
| `oxipng` | poziom i opcje bezstratne (`rimage oxipng --help`) |
| `jpeg_xl` | domyślnie bezstratny; opcje jakości w `rimage jpeg_xl --help` |

## Ograniczenia

- AVIF i WebP tylko statyczne (animacje stają się jedną klatką).
- Wejście: JPEG, PNG, WebP, AVIF, TIFF, BMP, SVG i inne (pełna tabela: `rimage --help`); wyjście BMP, TIFF i PSD niedostępne.
- Pamięć rośnie z `-t` i rozmiarem obrazów; przy zdjęciach z aparatu zacznij od `-t 2`.
- Wyniki bez `-d` trafiają obok wejścia; przy tym samym rozszerzeniu nadpisują plik (patrz SKILL.md).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rimage` · danaco-id-0992 · plik `references/wsad-i-opcje.md`
