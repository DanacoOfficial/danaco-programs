---
skill: carla
danaco-id: danaco-id-0489
program: carla
plik: references/wtyczki-lv2-i-offline.md
temat: "Wtyczki LV2 na serwerze: mapa rodzin, parametry z lv2info, obróbka plików lv2apply, presety, łańcuch dla lektora, pomiar przed i po"
---

# Wtyczki LV2 i obróbka plików offline

Kiedy czytać ten plik: gdy dobierasz wtyczkę do zadania, potrzebujesz symboli parametrów, chcesz
przepuścić plik przez łańcuch wtyczek bez JACK albo zastosować preset wtyczki. Pomiary z 01.10.2026.

## Mapa wtyczek (lv2ls)

| Rodzina | Liczba | Co warto znać |
|---|---:|---|
| LSP (`http://lsp-plug.in/plugins/lv2/…`) | 194 | `compressor`, `limiter`, `gate`, `expander`, wielopasmowe `mb_*`, `para_equalizer`, `graph_equalizer`, `autogain`, `loud_comp`, `clipper`, `impulse_reverb`, `room_builder`, `spectrum_analyzer`; warianty `_mono`, `_stereo`, `_lr`, `_ms`, `sc_*` z wejściem bocznym |
| x42 / gareus.org | 113 | mierniki EBU R128 i True Peak, `fil4` (korektor), `dpl` (limiter), `zeroconvolv` (splot), `fat1`, `tuna` |
| Calf | 49 | `Compressor`, `Limiter`, `Gate`, `Deesser`, `Equalizer5/8/12/30Band`, `Exciter`, `BassEnhancer`, `Reverb`, `VintageDelay`, `TapeSimulator` |
| Dragonfly | 3 | pogłosy `room`, `plate`, `early` |

```bash
lv2ls | grep -iE 'compress|limit|eq|deess|reverb|gate'
lv2info http://calf.sourceforge.net/plugins/Deesser | grep -E 'Symbol|Minimum|Maximum|Default'
```

`lv2info` podaje dla portu symbol (do `lv2apply -c` i projektu Carli), zakres, wartość domyślną i
listę presetów z plikiem `.ttl`.

## Plik przez łańcuch: lv2apply

```bash
lv2apply -i we.wav -o wy1.wav -c threshold 0.05 -c ratio 6 http://calf.sourceforge.net/plugins/Compressor
lv2apply -i wy1.wav -o wy2.wav http://calf.sourceforge.net/plugins/Exciter
```

3 s stereo przez kompresor — 0,06 s. Każde ogniwo to osobne wywołanie z plikiem pośrednim. Wejście
WAV, FLAC, AIFF (MP3 najpierw `ffmpeg -i x.mp3 x.wav`); wtyczki `_mono` nie przyjmą stereo. `Calf
Exciter` wypisał przy wyjściu `corrupted size vs. prev_size`, choć plik powstał — sprawdzaj kod i plik.

## Preset bez Carli

`lv2apply` nie ma opcji presetu; wartości presetu zamienisz na `-c` zapytaniem SPARQL:

```bash
cp /usr/lib/x86_64-linux-gnu/lv2/calf.lv2/presets-Reverb.ttl .
ARGS=$(sparqlquery -f csv -q 'PREFIX lv2: <http://lv2plug.in/ns/lv2core#>
  PREFIX lv2p: <http://lv2plug.in/ns/ext/presets#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
  SELECT ?s ?v WHERE { ?p rdfs:label "Room" ; lv2:port ?x . ?x lv2:symbol ?s ; lv2p:value ?v }' \
  presets-Reverb.ttl 2>/dev/null | tail -n +2 | tr -d '\r' | awk -F, 'NF==2{printf "-c %s %s ", $1, $2}')
lv2apply -i we.wav -o room.wav $ARGS http://calf.sourceforge.net/plugins/Reverb
```

Filtr `NF==2` usuwa pusty ostatni wiersz CSV, który dawał `Missing argument for -c`. W Carli preset
wczytasz `set_program`, w `jalv` podając URI presetu.

## Łańcuch dla lektora (mowa)

`Gate` (szum w pauzach) → `Equalizer5Band` (górnoprzepustowy ok. 80 Hz, delikatne podbicie 3 kHz) →
`Deesser` (6–8 kHz) → `Compressor` (ratio 3–4) → `ffmpeg loudnorm` (−16 LUFS) → limiter −1 dBTP.
Po każdym kroku `sox wy.wav -n stat` i odsłuch fragmentu.

## Pomiar przed i po

```bash
for f in we.wav wy1.wav; do printf '%s: ' $f
  ffmpeg -hide_banner -i $f -af loudnorm=print_format=json -f null - 2>&1 | grep '"input_i"'; done
```

Kompresor z niskim progiem bez wzmocnienia wyjścia ściszył sygnał o ok. 20 LU (−1,85 → −22,14 LUFS).
Po dynamice wyrównaj głośność (`makeup` albo `loudnorm` na końcu), inaczej porównanie na ucho
faworyzuje głośniejszą wersję.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `carla` · danaco-id-0489 · plik `references/wtyczki-lv2-i-offline.md`
