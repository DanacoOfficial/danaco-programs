---
skill: ffmpeg
danaco-id: danaco-id-1130
program: ffmpeg
plik: references/ciecie-i-laczenie.md
temat: "Cięcie z rekompresją i bez, klatki kluczowe, sklejanie, przejścia xfade z dźwiękiem"
---

# Cięcie i łączenie

## Kiedy czytać ten plik

Gdy trzeba wyciąć fragment, usunąć środek, połączyć klipy albo dodać przejścia — i gdy wynik ma
dokładnie zaczynać się w podanej sekundzie albo nie wolno go przekodować.

## Cięcie: bez rekompresji czy z rekompresją

| Potrzeba | Polecenie | Cecha |
|---|---|---|
| szybkie przycięcie, początek może być wcześniejszy | `-ss 3 -i w.mp4 -t 2 -c copy` | sekundy; zaczyna na klatce kluczowej przed `-ss` |
| dokładny początek i koniec | `-ss 3 -i w.mp4 -t 2 -c:v libx264 -crf 18 -c:a aac` | kodowanie; dokładność do klatki |
| cięcie na klatkach kluczowych bez spóźnienia | `ffprobe -skip_frame nokey` (lista), potem `-ss` równo na klatkę kluczową + `-c copy` | bez strat, dokładnie |
| koniec zamiast długości | `-to 5` po `-i` oznacza czas w wyniku, przed `-i` czas w źródle | uważaj na połączenie z `-ss` |

Zmierzone na 10 s `testsrc2` z GOP 4 s: `-ss 3 -t 2 -c copy` dało 2,16 s i zaczęło się na klatce kluczowej (0 s),
`-c:v libx264` dało dokładnie 2,0 s. Klatki kluczowe: 0, 4, 8 s (`ffprobe -v error -select_streams v -skip_frame nokey
-show_entries frame=pts_time -of csv=p=0 plik.mp4`).

`-ss` przed `-i` przewija po indeksie (szybko) i dokłada dokładne dekodowanie do punktu; po `-i` dekoduje od początku
(wolno, pewnie). W FFmpeg 9 `-ss` przed `-i` jest dokładny przy rekompresji, więc tej kombinacji używaj domyślnie.

Wycięcie środka (usunięcie fragmentu) to dwa cięcia i sklejenie, najlepiej w jednym grafie:

```bash
ffmpeg -nostdin -y -i w.mp4 -filter_complex \
 "[0:v]trim=0:3,setpts=PTS-STARTPS[v1];[0:v]trim=6,setpts=PTS-STARTPS[v2];\
  [0:a]atrim=0:3,asetpts=PTS-STARTPS[a1];[0:a]atrim=6,asetpts=PTS-STARTPS[a2];\
  [v1][a1][v2][a2]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 20 -pix_fmt yuv420p wynik.mp4
```

## Sklejanie

| Sytuacja | Sposób |
|---|---|
| identyczne parametry (kodek, wymiary, kl./s, częstotliwość próbek) | demuxer `concat` + `-c copy`: `printf "file '%s'\n" a.mp4 b.mp4 > lista.txt; ffmpeg -f concat -safe 0 -i lista.txt -c copy w.mp4` |
| różne parametry | filtr `concat` z wyrównaniem (`scale`, `fps`, `setsar=1`, `aresample`) i ponownym kodowaniem |
| z przejściami | `scripts/zlacz-z-przejsciami.sh` |

`concat` z `-c copy` psuje się cicho (zacięcia, rozjazd dźwięku) przy różnych parametrach — przed użyciem porównaj
`ffprobe` obu plików. Ścieżka w pliku `lista.txt` jest względna do listy; `-safe 0` dopuszcza ścieżki bezwzględne.

## Przejścia xfade

`xfade=transition=NAZWA:duration=D:offset=T` łączy dwa strumienie wideo; `acrossfade=d=D` robi to samo dla dźwięku.
Oba strumienie muszą mieć te same wymiary, kl./s, format pikseli i SAR (inaczej `-22`).

Przesunięcie `offset` to czas w strumieniu wyjściowym poprzedniego etapu, w którym zaczyna się przejście:

```
offset_1 = dlugosc(klip0) - D
offset_2 = offset_1 + dlugosc(klip1) - D      # kolejne klipy łańcuchowo
dlugosc_wyniku = suma(dlugosci) - (n-1)*D
```

Klip musi być dłuższy niż 2·D (przejście z obu stron), inaczej xfade zje cały klip.

Nazwy przydatne w praktyce (pełna lista: `ffmpeg -hide_banner -h filter=xfade`):

| Charakter | Nazwy | Uwaga |
|---|---|---|
| neutralne, zmiana miejsca, czasu | `fade`, `fadeblack`, `dissolve` | domyślny wybór; 0,4–0,8 s |
| zmiana tematu, mocniejsza | `fadewhite`, `wipeleft`, `slideleft`, `smoothleft` | 0,5–0,8 s |
| dynamika, rytm | `circleopen`, `circleclose`, `radial`, `pixelize` | nie więcej niż jedno na minutę filmu |
| przejścia „efektowne” | `hblur`, `diagtl`, `zoomin`, `fadegrays` | tylko gdy wynika z koncepcji |

Jedno przejście w całym filmie, powtarzane między wszystkimi klipami, wygląda spójnie; różne w każdym miejscu
wyglądają jak demonstracja edytora. Cięcie proste (bez przejścia) jest w montażu normą i wcale nie jest gorsze.
Własną krzywą przejścia podaje `xfade=transition=custom:expr='…'` (zmienne `P`, `X`, `Y`, `W`, `H`, `A`, `B`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `references/ciecie-i-laczenie.md`
