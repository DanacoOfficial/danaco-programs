---
skill: audiowaveform
danaco-id: danaco-id-0487
program: audiowaveform
plik: references/format-and-batch.md
temat: "Pola formatu JSON i .dat, konwersja między formatami danych, przetwarzanie katalogu, paleta kolorów marki"
---

# audiowaveform — format danych i przetwarzanie wsadowe

## Kiedy czytać ten plik

Gdy frontend potrzebuje dokładnego opisu pól danych fali, gdy trzeba zamienić `.dat` na `.json` (albo
odwrotnie) bez ponownego dekodowania dźwięku, przetworzyć cały katalog nagrań albo dobrać kolory marki.

## Pełny opis pól formatu JSON/`.dat`

Plik `.json` wygenerowany przez `audiowaveform` ma zawsze te same pola:

```json
{
  "version": 2,
  "channels": 1,
  "sample_rate": 44100,
  "samples_per_pixel": 2205,
  "bits": 16,
  "length": 101,
  "data": [-23245, 23218, -23204, 23191, ...]
}
```

- `version` — wersja formatu danych (2 w wersjach audiowaveform z tej rodziny; biblioteki
  frontendowe sprawdzają to pole i odrzucają nieznane wersje).
- `channels` — liczba kanałów **w danych wyjściowych** (1, chyba że użyto `--split-channels`, wtedy
  dane każdego kanału są zapisane osobno w kolejnych parach wartości).
- `sample_rate` — częstotliwość próbkowania **oryginalnego** pliku wejściowego (nie jest
  przeliczana), w hercach.
- `samples_per_pixel` — ile próbek audio przypada na jeden „kubełek” danych — to jest właściwa,
  efektywna wartość powiększenia (`--zoom` albo przeliczona automatycznie z `--pixels-per-second`
  albo z zakresu `--start`/`--end`, patrz SKILL.md przepis 10).
- `bits` — rozdzielczość wartości w `data` (8 albo 16, z `-b`).
- `length` — liczba kubełków (punktów na osi czasu).
- `data` — tablica **naprzemiennie minimum i maksimum** amplitudy dla każdego kubełka, więc ma
  dokładnie `2 × length` elementów (dla `--split-channels` — `2 × length` na KAŻDY kanał, kanały po
  sobie). Wartości są liczbami całkowitymi w zakresie zależnym od `bits` (16-bitowe: -32768..32767;
  8-bitowe: -128..127).

Format binarny `.dat` koduje te same informacje (nagłówek z wersją/liczbą kanałów/częstotliwością/
`samples_per_pixel`/bitami/długością, potem surowe wartości `data` jako bajty/int16) bez narzutu
tekstowego JSON — stąd różnica rozmiaru pokazana w przepisie 5 głównego pliku skilla. Obie biblioteki
docelowe (`peaks.js`, `wavesurfer.js`) czytają `.dat` bezpośrednio jako `ArrayBuffer` — nie trzeba go
konwertować do JSON po stronie serwera ani klienta.

## Konwersja między formatami danych

`audiowaveform` umie też czytać wcześniej wygenerowany `.dat`/`.json` jako WEJŚCIE (nie tylko audio),
co pozwala przekonwertować już policzone dane bez ponownego dekodowania oryginalnego audio:

```bash
audiowaveform -i dane.dat -o dane-jako-json.json
audiowaveform -i dane.json -o obraz-z-danych.png -w 1200 -h 300
```

Przydatne, gdy dane `.dat`/`.json` już istnieją (np. z wcześniejszego zadania) i potrzebny jest tylko
inny format albo tylko obraz PNG bez ponownego przetwarzania oryginalnego, potencjalnie dużego pliku
audio — konwersja z istniejących danych jest szybsza niż ponowne dekodowanie MP3/FLAC.

## Przetwarzanie wsadowe katalogu nagrań

`audiowaveform` nie ma trybu wsadowego — dla wielu plików potrzebna jest pętla powłoki. Wzorzec
gotowy do użycia przez agenta na katalogu nagrań klienta:

```bash
mkdir -p fale
for plik in nagrania/*.mp3; do
  nazwa=$(basename "${plik%.*}")
  audiowaveform -i "$plik" -o "fale/${nazwa}.json" --pixels-per-second 20 -b 8
  audiowaveform -i "$plik" -o "fale/${nazwa}.png" -w 1200 -h 200 \
    --waveform-color 1a2b6dff --background-color ffffff00 --no-axis-labels
done
echo "Przetworzono $(ls nagrania/*.mp3 | wc -l) plików do $(ls fale | wc -l) wyników"
```

Tło `ffffff00` (biały z zerową nieprzezroczystością, czyli w pełni przezroczyste) daje PNG z samą
falą bez tła — do nakładania na dowolne tło strony bez widocznej ramki prostokąta.

## Paleta kolorów marki Nexus do szybkiego użycia

Te same wartości co w przykładach `magick` — do zachowania spójności wizualnej między narzędziami:

| Nazwa | Hex | Zastosowanie typowe |
|---|---|---|
| Granat marki | `1a2b6d` | `--waveform-color`, tekst na jasnym tle |
| Pomarańcz akcentu | `e0662a` | `--border-color`, wyróżnienie zaznaczonego fragmentu |
| Biel | `ffffff` | `--background-color` na jasnym motywie |
| Czerń prawie pełna | `0b0b12` | `--background-color` na ciemnym motywie (dark-first) |
| Fiolet akcentu (Iris) | `7c7cf0` | `--waveform-color` na ciemnym tle |

Dopisz `ff` na końcu dla pełnej nieprzezroczystości albo niższą wartość (np. `80` = ok. 50%) dla
półprzezroczystości przy nakładaniu na inne elementy strony.

## Ograniczenia formatu wejściowego w praktyce

Testy na ns341156 potwierdziły bezproblemowe wejście MP3 (VBR i CBR), WAV (PCM 16-bit), FLAC i Ogg
Vorbis i Opus (sprawdzone 10.10.2026: plik `.opus` 3 s dał 30 kubełków przy 10 px/s).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiowaveform` · danaco-id-0487 · plik `references/format-and-batch.md`
