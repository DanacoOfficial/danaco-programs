# auto-editor — pełna tabela flag i wzorce automatyzacji

Materiał uzupełniający do `SKILL.md`. Wersja: 31.6.0.

## Tabela flag edycyjnych

| Flaga | Domyślna | Znaczenie |
|---|---|---|
| `-e`, `--edit` | `audio` | metoda detekcji aktywności: `audio[:threshold=N%]`, `motion[:threshold=N%]`, `none`, kombinacje logiczne (`audio_or_motion`, sprawdź `--edit --help` dla pełnej gramatyki) |
| `-m`, `--margin` | `0.2s` | bufor wokół segmentów aktywnych; jedna wartość = symetryczny, `PRZED,PO` = asymetryczny |
| `-s`, `--smooth` | `0.2s,0.1s` | minimalna długość cięcia,minimalna długość klipu — `--smooth 0` wyłącza wygładzanie |
| `--transition` | brak | `dissolve:CZAS[:MIN-CUT]` — przenikanie na cięciach zamiast twardych cięć |
| `-w:0`, `--when-silent` | `cut` | akcja dla segmentu cichego: `cut`, `speed:N`, `nil` |
| `-w:1`, `--when-normal` | `nil` | akcja dla segmentu głośnego (rzadko zmieniane) |
| `--cut-out` | — | `START,STOP[,START,STOP...]` — wymuszone wycięcie niezależnie od `--edit` |
| `--add-in`, `--keep` | — | `START,STOP` — wymuszone zachowanie niezależnie od `--edit` |
| `--set-speed` | — | `PRĘDKOŚĆ,START,STOP` — nadpisanie prędkości dla zakresu |
| `--set-action` | — | `AKCJA,START,END` — pełna kontrola akcji dla zakresu |

## Tabela opcji osi czasu

| Flaga | Znaczenie |
|---|---|
| `-ex`, `--export` | `kdenlive`, `resolve`, `premiere`, `v3`, `json` (sprawdź `--export --help` dla pełnej listy w tej wersji) — **każdy tryb narzuca własne rozszerzenie, patrz pułapka w SKILL.md** |
| `-tb`, `--time-base`, `-r`, `--frame-rate` | liczba klatek/s osi czasu wynikowej |
| `-ar`, `--sample-rate` | częstotliwość próbkowania audio osi czasu |
| `-res`, `--resolution` | `SZEROKOŚĆ,WYSOKOŚĆ` osi czasu |
| `-b`, `-bg`, `--background` | kolor tła (gdy klipy nie wypełniają całej klatki) |

## Tabela opcji kontenera i wyjścia

| Flaga | Znaczenie |
|---|---|
| `-o`, `--output` | ścieżka/nazwa pliku wyjściowego (render) lub rdzeń nazwy (eksport osi czasu — patrz pułapka) |
| `-vn`/`-an`/`-sn`/`-dn` | wyklucz strumień wideo/audio/napisów/danych z wyniku |
| `--faststart` / `--no-faststart` | `movflags +faststart` (domyślnie włączone) — dobre pod web, metadane MP4 na początku pliku |
| `--no-open` | nie próbuj otwierać wyniku w domyślnym odtwarzaczu po zakończeniu — **zawsze dodawaj na serwerze bezokiennym** |
| `--progress` | typ paska postępu (przydatne do wyciszenia w skryptach: `--progress none`) |
| `-q`, `--quiet` | mniej komunikatów |
| `--debug` | pełne dane diagnostyczne — do zgłaszania błędów/dokładnej diagnozy |

## Podkomendy — pełna lista

| Podkomenda | Składnia | Do czego |
|---|---|---|
| `cache` | `auto-editor cache` | zarządzanie wewnętrznym cache analizy |
| `desc` | `auto-editor desc plik` | opis/metadane pliku |
| `info` | `auto-editor info plik` | informacje techniczne o pliku (kodeki, długość, itd.) |
| `levels` | `auto-editor levels --edit METODA plik` | surowe poziomy aktywności klatka po klatce |
| `subdump` | `auto-editor subdump plik` | zrzut wewnętrznych danych montażowych |
| `whisper` | `auto-editor whisper plik` | transkrypcja przez Whisper (jeśli dostępna w tej instalacji — sprawdź osobno, nie testowano w tym przebiegu) |
| `completion` | `auto-editor completion` | skrypt uzupełniania powłoki |
| `preview-worker` | wewnętrzne | proces roboczy podglądu, nie do bezpośredniego użycia |

## Wzorzec: bramka jakości przed pełnym renderem

```bash
#!/usr/bin/env bash
set -euo pipefail
AE=/danaco-nexus/danaco-programs/bin/auto-editor
IN="$1"

STATS=$("$AE" "$IN" --stats 2>&1)
echo "$STATS"

# Wyciągnij procent redukcji długości i ostrzeż, jeśli podejrzanie wysoki/niski
PROCENT=$(echo "$STATS" | grep -oP 'output:.*?\K[0-9.]+(?=%)' | head -1)
if (( $(echo "$PROCENT < 20" | bc -l) )); then
  echo "UWAGA: redukcja poniżej 20% — materiał może nie mieć wyraźnych przerw, sprawdź próg." >&2
fi
if (( $(echo "$PROCENT > 90" | bc -l) )); then
  echo "UWAGA: redukcja powyżej 90% — sprawdź, czy próg nie jest zbyt agresywny (może wycinać mowę)." >&2
fi
```

## Wzorzec: znajdowanie pliku po eksporcie osi czasu (obejście pułapki rozszerzenia)

```bash
#!/usr/bin/env bash
set -euo pipefail
AE=/danaco-nexus/danaco-programs/bin/auto-editor
IN="$1"; RDZEN="$2"; TRYB="$3"   # np. TRYB=kdenlive

declare -A ROZSZERZENIE=( [kdenlive]=kdenlive [resolve]=fcpxml [premiere]=xml [v3]=v3 )

"$AE" "$IN" --export "$TRYB" -o "$RDZEN" --no-open
WYNIK="${RDZEN%.*}.${ROZSZERZENIE[$TRYB]}"

if [ -f "$WYNIK" ]; then
  echo "Zapisano: $WYNIK"
else
  echo "BŁĄD: oczekiwano $WYNIK, nie znaleziono" >&2
  exit 1
fi
```

## Porównanie z alternatywami

| Zadanie | Najlepsze narzędzie | Dlaczego nie auto-editor |
|---|---|---|
| Precyzyjne cięcie ręczne z dokładnością klatkową | `kdenlive`/`shotcut` | auto-editor tnie automatycznie po głośności/ruchu, nie ręcznie |
| Cięcie po timecode bez rekodowania | `mkvmerge --split` / `ffmpeg9 -ss -t -c copy` | auto-editor zawsze dekoduje/analizuje cały materiał |
| Stabilizacja obrazu | `gyroflow` | inny wymiar problemu (ruch kamery, nie czas) |
| Transkrypcja i cięcie po treści | `whisperx` + logika własna | auto-editor nie rozumie treści mowy, tylko głośność/ruch |
| Finalny render z efektami/przejściami | `melt`/`kdenlive` | auto-editor daje zgrubny montaż, nie finalny produkt |
