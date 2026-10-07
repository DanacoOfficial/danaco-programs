---
skill: lmms
danaco-id: danaco-id-0508
program: lmms
plik: references/publikacja-midi-i-integracje.md
temat: "Wynik renderu LMMS: poziomy i przester, pętle, publikacja, plik MIDI zamiast importu, współpraca z innymi programami, wydajność i licencje"
---

# Publikacja, MIDI i integracje

## Kiedy czytać ten plik

Czytaj go, gdy wynik renderu ma trafić do odbiorcy (podkład do wideo, pętla do strony lub gry, utwór do
serwisu), gdy wynik jest przesterowany lub cichy, gdy zlecenie dotyczy pliku `.mid`, gdy trzeba połączyć
`lmms` z innymi programami serwera albo ocenić czas, pamięć i licencje.

## Spis treści

1. Poziomy i przester
2. Głośność docelowa
3. Pętle
4. Plik MIDI
5. Współpraca z innymi programami
6. Wydajność
7. Licencje

## 1. Poziomy i przester

LMMS nie ma limitera na sumie. Kilka głośnych ścieżek łatwo przesteruje wynik, a kod wyjścia 0 nic o tym nie
mówi. Procedura:

1. Zmierz wynik programem `sox` z efektem `stats`. Wartość `Pk lev dB` bliska 0,00 i duża `Pk count` (tysiące
   próbek) oznaczają przester.
2. Wyrenderuj ścieżki osobno akcją `rendertracks` i znajdź tę z najwyższym poziomem.
3. Obniż jej `vol` w projekcie (patrz `references/format-projektu-xml.md`).
4. Wyrenderuj ponownie z zapasem, czyli ze szczytem w okolicach -3 dBFS, i dopiero potem ustaw głośność
   docelową.

Próba na prostym projekcie pokazała, że stemy mają różne poziomy: melodia miała szczyt -0,00 dB i RMS -18,73 dB,
stopa szczyt -0,00 dB i RMS -11,64 dB, werbel szczyt -1,96 dB i RMS -26,98 dB. Taka tabela od razu wskazuje
ścieżki, które przesterowują sumę.

## 2. Głośność docelowa

| Zastosowanie | Głośność całkowita |
|---|---|
| serwisy muzyczne | około -14 LUFS |
| wideo w sieci | od -14 do -16 LUFS |
| podcast | -16 LUFS |
| radio i telewizja (EBU R128) | -23 LUFS |

Szczyt prawdziwy pilnuj na poziomie około -1 dBTP. Normalizację wykonuje `ffmpeg` z filtrem `loudnorm`, a
pomiar kontrolny filtr `ebur128`; opcje filtrów opisuje skill `ffmpeg-9`, a normalizację hurtem skill
`ffmpeg-normalize`. Filtr `loudnorm` pracuje wewnętrznie z wysoką częstotliwością próbkowania, więc w poleceniu
podawaj docelową częstotliwość wyjścia (`-ar 48000`).

## 3. Pętle

Opcja `-l` renderuje utwór jako pętlę, czyli dokładnie od znacznika `lp0pos` do `lp1pos` bez ogona wybrzmienia.
Próba: utwór dwutaktowy przy 110 uderzeniach na minutę z `-l` trwał 4,362 s (obliczenie: 4,364 s), a bez `-l`
6,545 s. Efekt `repeat 3` programu `sox` wydłuża taki plik czterokrotnie do 17,45 s bez przerw.

Formaty pętli dla odbiorcy: w przeglądarce Opus w WebM albo AAC w M4A, w grach często OGG Vorbis (`-f ogg`).
Pętlę trzeba sprawdzić odsłuchem u człowieka albo oscylogramem na styku końca z początkiem; kod wyjścia nie
mówi nic o płynności zapętlenia.

## 4. Plik MIDI

Import MIDI bez okna (`--import plik.mid -e` na wirtualnym ekranie) zawiesza się: przerwanie po 60 s limitu
czasu, bez wyniku, bo edytor czeka na okno dialogowe. Zamiast tego:

- cały plik `.mid` z bankiem General MIDI renderuje `fluidsynth` (skill `fluidsynth`); próba: gama ośmiu nut
  dała 4,9 s WAV w 0,3 s, a wynik był cichy (RMS -42 dB), więc normalizuj go po renderze;
- nuty z MIDI do projektu LMMS odczytaj w Pythonie (biblioteka `mido` w środowisku projektu) i wpisz jako
  elementy `note` generatorem; przeliczenie pozycji i klawisza: sekcja 5 w `references/format-projektu-xml.md`;
- człowiek z oknem importuje MIDI w edytorze LMMS na swoim komputerze.

Do podkładu z samego pliku MIDI wystarczą `fluidsynth` albo `sfizz_render`; `lmms` wybieraj, gdy źródłem jest
projekt LMMS albo gdy melodia ma grać brzmieniami syntezatorów LMMS.

## 5. Współpraca z innymi programami

| Program | Rola przy `lmms` |
|---|---|
| `sox` | pomiar poziomów i długości, sklejanie przeglądów, powtarzanie pętli, miks stemów (`sox -m`) |
| `ffmpeg` | kodowanie do FLAC i innych formatów, normalizacja, dołączenie muzyki do wideo |
| `fluidsynth` | render plików MIDI z bankiem SF2; LMMS ma też wtyczkę `sf2player` |
| `sfizz_render` | render instrumentów z próbek |
| `zynaddsubfx` | pojedyncze brzmienia i dźwięki; wynik WAV może być samplem w LMMS (ścieżka bezwzględna) |
| `lilypond`, `musescore` | nuty do druku z tej samej melodii |
| `acestep-ace-synth`, `python-stable-audio` | podkład z opisu słownego, bez projektu |
| `audacity` | ręczna obróbka wyniku przez człowieka |

Dołączenie podkładu do filmu bez przekodowania obrazu: wejścia `film.mp4` i `podklad.wav`, mapowanie obrazu z
pierwszego i dźwięku z drugiego wejścia, kopiowanie obrazu (`-c:v copy`), dźwięk AAC (`-c:a aac`) i opcja
`-shortest`.

## 6. Wydajność

Pomiary renderu do OGG, jeden proces:

| Projekt | Długość utworu | Czas renderu | Pamięć |
|---|---|---|---|
| `shorties/Root84-TrancyLoop.mmpz` | 9 s | 0,7 s | brak pomiaru |
| `demos/TobyDox-Psycho.mmpz` | 176 s | 8,6 s | 96 MB |
| `demos/Root84-Initialize.mmpz` | 365 s | 20,1 s | 158 MB |
| `demos/unfa-Spoken.mmpz` | 401 s | 53,0 s | 482 MB |

Render jest od 7 do 20 razy szybszy niż czas rzeczywisty, zależnie od liczby instrumentów i efektów. Proste
projekty z generatora renderują się w ułamku sekundy. Opcje `-x 1` i `-i linear` skracają render kosztem
jakości (podgląd), a `-x 4 -i sincbest` dają wersję końcową. Kilka renderów naraz to osobne procesy, z których
każdy używa głównie jednego rdzenia; wyniki muszą mieć różne nazwy.

## 7. Licencje

Program `lmms` jest na licencji GNU GPL w wersji 2 lub nowszej, a dźwięk wyrenderowany przez program należy do
autora projektu. Projekty demonstracyjne (`demos`, `shorties`) mają licencje autorów, zwykle Creative Commons
(CC BY, CC BY-SA, CC BY-NC). Pliki licencji zwykle nie leżą obok; element `projectnotes` w XML podaje
najwyżej autora i źródło, na przykład `unfa - Spoken released for LMMS 1.0.0 2014-02-05`. Demo traktuj jako
materiał do nauki i prób, a w materiałach komercyjnych używaj własnych projektów. Sample i presety dostarczone z
programem są na licencjach wolnych (GPL, CC); przy redystrybucji samych sampli zachowaj ich licencję.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lmms` · danaco-id-0508 · plik `references/publikacja-midi-i-integracje.md`
