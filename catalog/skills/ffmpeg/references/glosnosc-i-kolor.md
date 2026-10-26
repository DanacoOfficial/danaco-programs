---
skill: ffmpeg
danaco-id: danaco-id-1130
program: ffmpeg
plik: references/glosnosc-i-kolor.md
temat: "Głośność EBU R128 i cele platform, pomiar ebur128; korekta barw, LUT, waveform i vectorscope"
---

# Głośność i kolor

## Kiedy czytać ten plik

Gdy film ma „równą” głośność w sieci lub w emisji, gdy materiał jest zbyt cichy albo za głośny, i gdy obraz wymaga
korekty ekspozycji, balansu bieli lub stylu kolorystycznego (LUT).

## Głośność: cele

| Odbiorca | Głośność całkowita | Szczyt prawdziwy | Zakres (LRA) |
|---|---:|---:|---:|
| emisja wg EBU R128 | −23 LUFS | ≤ −1 dBTP | ≤ 15–20 LU |
| sieć, YouTube, strona, social | −14 do −16 LUFS | ≤ −1,5 dBTP | do 11 LU |
| podcast, lektor, kurs | −16 LUFS | ≤ −1,5 dBTP | do 9 LU |

Platformy same zmieniają głośność do własnego celu; materiał głośniejszy niż cel zostaje ściszony, cichszy bywa
(zależnie od platformy) niepodnoszony. Cel −14 do −16 LUFS i szczyt −1,5 dBTP jest bezpiecznym wyborem do sieci.

## loudnorm: dwa przebiegi, nie jeden

Jeden przebieg (`loudnorm=I=-16:TP=-1.5:LRA=11`) działa dynamicznie: dociąga i ściska zakres, co słychać jako
„oddychanie” przy muzyce i pogłosie. Dwa przebiegi — pomiar, potem korekta liniowa z `measured_*` — zmieniają tylko
wzmocnienie i zachowują dynamikę. `scripts/loudnorm-dwuprzebiegowy.sh WE WY -16 -1.5 11` robi oba kroki, kopiuje obraz
i oddaje AAC 192 kb/s 48 kHz.

Ręcznie:

```bash
ffmpeg -nostdin -hide_banner -i we.mp4 -vn -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p'
ffmpeg -nostdin -i we.mp4 -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=…:measured_TP=…:measured_LRA=…:measured_thresh=…:offset=…:linear=true,aresample=48000" -c:a aac -b:a 192k wy.mp4
```

`linear=true` działa tylko, gdy zmierzony LRA mieści się w celu; inaczej loudnorm wraca do trybu dynamicznego (jest to
komunikat w wyjściu). Wtedy podnieś `LRA` albo skompresuj zakres wcześniej (`acompressor`). `aresample=48000` zawsze —
bez niego tryb dynamiczny oddaje 192 kHz.

## Kontrola po normalizacji

```bash
ffmpeg -nostdin -hide_banner -i wy.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12
```

Odczytaj `I:` (całkowita głośność, ± 0,5 LU od celu), `LRA:` i `Peak:` (≤ celu szczytu). Miara spoza progu to powód
do powtórzenia, nie do oddania. Dźwięk w tle (muzyka) pod lektorem: najpierw ściszenie muzyki (`volume=0.25`) albo
`sidechaincompress`, dopiero potem normalizacja całości, nigdy odwrotnie. Wsadowo wiele plików: `ffmpeg-normalize`.

## Kolor: najpierw zobacz, potem koryguj

Obraz oceniasz instrumentami, bo oko szybko przyzwyczaja się do dominanty:

```bash
ffmpeg -nostdin -i film.mp4 -filter_complex "[0:v]split=2[a][b];[a]waveform=mode=column:mirror=1,scale=640:256[wf];[b]vectorscope=mode=color3,scale=640:256[vs];[wf][vs]vstack" -frames:v 1 -update 1 diag.png
```

`waveform` pokazuje ekspozycję: cienie powinny schodzić blisko dołu, światła nie przylegać do górnej krawędzi
(przepalenie). `vectorscope` pokazuje nasycenie i odcień: wszystko skręcone w jedną stronę oznacza dominantę.

| Problem | Filtr | Punkt startu |
|---|---|---|
| za ciemno/za jasno | `eq=brightness=0.05:gamma=1.15` | zmiany o 0,03–0,1 |
| płaski kontrast | `eq=contrast=1.12:saturation=1.08` albo `curves=preset=medium_contrast` | kontrast do 1,2 |
| dominanta barwy | `colorbalance=rs=-0.05:bs=0.05` (cienie), `rh`, `bh` (światła) | zmiany o 0,02–0,08 |
| balans bieli z szarej karty | `colortemperature=temperature=5600` | zakres 1000–40000 K |
| styl koloru | `lut3d=plik.cube:interp=tetrahedral` | `scripts/generuj-lut.py` |
| materiał log/HDR do SDR | `zscale` + `tonemap=hable` (`libplacebo` mocniejszy) | tylko dla filmów HDR/log |

LUT: `scripts/generuj-lut.py cieple|chlodne|kontrast|wyblakle plik.cube` daje punkt wyjścia; tablicę kolorysty (`.cube`)
wczytuje ten sam `lut3d`. Siłę LUT regulujesz mieszając obraz z oryginałem:
`split[a][b];[b]lut3d=plik.cube[c];[a][c]blend=all_expr='A*(1-0.6)+B*0.6'`. Zasada: LUT stosujesz po korekcie ekspozycji,
nie zamiast niej (ciemny kadr po LUT jest dalej ciemny). Przed i po zawsze obok siebie w jednym PNG (przepis 11).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `references/glosnosc-i-kolor.md`
