---
skill: zynaddsubfx
danaco-id: danaco-id-0536
program: zynaddsubfx
plik: references/osc-i-parametry.md
temat: "Sterowanie OSC, parametry i edycja brzmień ZynAddSubFX"
---

# Sterowanie OSC, parametry i edycja brzmień ZynAddSubFX

## Kiedy czytać ten plik

Czytaj go, gdy `scripts/renderuj.py` nie wystarcza: trzeba ustawić głośność, włączyć część, zapisać
zestaw wielu instrumentów `.xmz`, znaleźć parametr OSC, przerobić brzmienie `.xiz` albo grać przez JACK.
Zasada wspólna: najpierw `scripts/osc.py` (`from osc import Zyn`), potem polecenia `z("/ścieżka", argumenty)`.
Liczby zmiennoprzecinkowe pisz z kropką (`-20.0`), bo liczba całkowita trafia do parametru typu `f` jako `i`
i jest ignorowana.

## Spis treści

- Opcje wiersza poleceń
- Części i zestawy `.xmz`
- Głośność
- Dokumentacja OSC i szukanie parametru
- Własna wersja brzmienia przez edycję `.xiz`
- Praca przez JACK

## Opcje wiersza poleceń

| Opcja | Znaczenie |
|---|---|
| `-U` | bez okna; zawsze podawaj na serwerze |
| `-O null` / `-O jack` | wyjście: `null` do renderu przez `/HDDRecorder`, `jack` do pracy na żywo |
| `-I null` / `-I jack` | wejście MIDI; `null` przy sterowaniu samym OSC |
| `-P PORT` | port OSC (UDP); każdy egzemplarz na innym porcie |
| `-r 48000` | częstotliwość próbkowania, ustala też plik WAV (domyślnie 44100) |
| `-b 256`, `-o 1024` | bufor (ziarnistość zdarzeń), rozmiar oscylatora ADsynth |
| `-l plik.xmz`, `-L plik.xiz` | wczytaj zestaw 16 części / jeden instrument do części 0 |
| `-d plik.xml` | zrzut dokumentacji OSC (około 120 kB); program działa dalej, użyj `timeout` |
| `-D plik.json` | schemat OSC w JSON |
| `-e skrypt` | polecenia po starcie |

`zynaddsubfx --version` wypisuje tylko nagłówek programu; wersję pokazuje `dpkg -s zynaddsubfx`.

## Części i zestawy `.xmz`

`/load_xiz` do części innej niż 0 nie włącza jej: nuta na kanale 1 daje ciszę, dopóki nie wyślesz
`/part1/Penabled` z wartością `True`. Włączona część słucha kanału wskazanego przez `/part1/Prcvchn`.
Dopiero włączone części trafiają do zapisu `.xmz`; wyłączone zapisują się z `enabled="no"`.

```python
z("/load_xiz", 1, "/usr/share/zynaddsubfx/banks/Pads/0001-Sine Pad.xiz")
z("/part1/Penabled", True)
z("/part1/Prcvchn", 1)
z("/save_xmz", "/ścieżka/bezwzględna/zestaw.xmz")
```

Plik `.xmz` to XML spakowany gzipem (`zcat zestaw.xmz | less`). Kolejne uruchomienia:
`zynaddsubfx -U -O null -I null -l zestaw.xmz`.

## Głośność

Wartości są bezwzględne, w dB: `z("/Volume", -20.0)` (główna), `z("/part0/Volume", -20.0)` (część 0);
stary parametr `z("/Pvolume", 40)` (0–127) też działa. Domyślne poziomy są niskie, więc zamiast podbijać
głośność w syntezatorze (ryzyko przesterowania sumy) normalizuj gotowy plik (`obrobka-wyniku.md`).

## Dokumentacja OSC i szukanie parametru

```bash
timeout 15 zynaddsubfx -U -O null -I null -P 47311 -d oscdoc.xml
grep -o 'pattern="[^"]*"' oscdoc.xml | sed 's/pattern=//' | grep -i filter | sort -u | head
```

Wzorce mają zakresy, np. `/part[0,15]/kit[0,15]/adpars/VoicePar[0,7]/…`; obok jest `typetag` (`i`, `f`,
`T`/`F`, `s`) i zakres wartości. Zrzut nie zawiera poleceń warstwy pośredniej: `/load_xiz`, `/save_xmz`,
`/noteOn`, `/noteOff`, `/HDDRecorder/*`, `/Volume`, `/part0/Volume` działają mimo braku w XML.

## Własna wersja brzmienia przez edycję `.xiz`

Plik `.xiz` to gzip z XML. Parametry brzmienia wygodniej zmienić w pliku niż przez OSC:

```bash
zcat "/usr/share/zynaddsubfx/banks/Pads/0001-Sine Pad.xiz" \
  | sed '0,/<par name="volume" value="104"\/>/s//<par name="volume" value="60"\/>/' | gzip > cichy.xiz
```

Pierwszy `volume` w pliku to głośność instrumentu (0–127); podobnie `panning` (64 = środek), nazwa
(`<string name="name">`) i parametry filtrów. Własne brzmienia trzymaj w katalogu projektu, nie w
`/usr/share/zynaddsubfx`, bo aktualizacja pakietu nadpisze katalog systemowy.

## Praca przez JACK

```bash
export JACK_NO_AUDIO_RESERVATION=1
jackd -d dummy -r 48000 -p 1024 &
zynaddsubfx -U -O jack -I jack -a -P 47302 -L '/usr/share/zynaddsubfx/banks/Pads/0001-Sine Pad.xiz'
```

Na serwerze nie ma `jack_connect`, `jack_lsp` ani `jack_capture`, więc nagrywanie z JACK jest niewygodne;
do plików wybieraj `-O null` i `/HDDRecorder`. JACK przydaje się, gdy syntezator ma grać z `carla` lub
`lmms` w jednym grafie. Ostrzeżenia `Can not lock memory` i `AcquireSelfRealTime error` są nieszkodliwe.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zynaddsubfx` · danaco-id-0536 · plik `references/osc-i-parametry.md`
