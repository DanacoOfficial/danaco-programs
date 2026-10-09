---
skill: acestep-mp3-codec
danaco-id: danaco-id-0479
program: acestep-mp3-codec
plik: references/ograniczenia-i-alternatywy.md
temat: "Ograniczenia acestep-mp3-codec, kiedy użyć lame, ffmpeg albo sox, pochodzenie polecenia i licencja"
---

# Ograniczenia i alternatywy dla acestep-mp3-codec

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy potrzebujesz znaczników ID3, trybu VBR, wielu formatów naraz albo filtrów, gdy wybierasz
między `acestep-mp3-codec`, `lame`, `ffmpeg` i `sox`, albo gdy pytasz o pochodzenie polecenia i licencję.

## Spis treści

1. Co polecenie robi i czego nie robi
2. Dobór narzędzia
3. Pochodzenie
4. Licencja
5. Typowe błędy

## 1. Co polecenie robi i czego nie robi

Polecenie koduje WAV do MP3 z jedną stałą przepływnością (`-b`, domyślnie 128 kb/s) i dekoduje MP3 do WAV
16, 24 lub 32-bit (`--format`). Nie zapisuje znaczników ID3, nie obsługuje trybu VBR, nie stosuje filtrów i nie
zmienia częstotliwości próbkowania. Kierunek wybiera po rozszerzeniu pliku wyjściowego.

## 2. Dobór narzędzia

| Potrzeba | Narzędzie |
|---|---|
| szybka zamiana WAV na MP3 lub MP3 na WAV, bez ffmpeg | `acestep-mp3-codec` |
| MP3 ze znacznikami ID3 i trybem VBR | `lame` |
| wiele formatów naraz, filtry | `ffmpeg` albo `sox` |
| przesamplowanie, na przykład do 48 kHz | `sox` |
| kompresja nagrań do sieci | `opusenc` albo `oggenc` |
| archiwum bez straty jakości | `flac` |

## 3. Pochodzenie

Polecenie należy do zestawu ACE-Step C++ (`acestep.cpp`, wersja b7ba6d9 z 2026-09-24). Ten sam koder MP3 zapisuje
wyniki `acestep-ace-synth`. Polecenia zestawu leżą w `/danaco-nexus/danaco-programs/bin`, a modele muzyczne w
`/danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf`; sam koder MP3 nie wymaga modeli.

## 4. Licencja

Silnik `acestep.cpp` jest na licencji MIT. Zapis MP3 z własnych nagrań nie nakłada dodatkowych ograniczeń; przy cudzych
nagraniach obowiązują prawa do utworu.

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| potrzebne ID3 | polecenie ich nie zapisuje | `lame` |
| potrzebne VBR | tylko stała przepływność | `lame` |
| potrzebny filtr | polecenie nie filtruje | `ffmpeg` lub `sox` |
| zła częstotliwość | polecenie jej nie zmienia | `sox` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-mp3-codec` · danaco-id-0479 · plik `references/ograniczenia-i-alternatywy.md`
