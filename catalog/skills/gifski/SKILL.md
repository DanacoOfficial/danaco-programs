---
name: gifski
description: "Koduje animowane GIF najwyższej jakości z klatek PNG albo surowego wideo Y4M, także z potoku ffmpeg (gifski 1.34.0): osobna paleta dla każdej klatki i dithering między klatkami, suwaki jakości -Q, --motion-quality i --lossy-quality, fps, szerokość, pętla i odtwarzanie w przód i w tył, kolor tła dla półprzezroczystości, stały kolor marki w palecie. Przy tej samej jakości SSIM daje plik ok. 40% mniejszy niż palettegen w ffmpeg. Używaj zawsze, gdy zlecenie brzmi „zrób GIF z filmu”, „animowany GIF z klatek”, „GIF do README, maila albo komunikatora”, „zmniejsz GIF”, „pętla w przód i w tył”. Gdy odbiorca przyjmie wideo albo nowoczesny obraz, MP4, WebP i AVIF z ffmpeg są wielokrotnie mniejsze; edycję gotowego GIF robi gifsicle."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1135
  program: gifski
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "1.34.0"
---

# gifski

Dobiera dla każdej klatki własną paletę 256 kolorów i rozprasza błędy kwantyzacji między klatkami,
koduje tylko zmienione fragmenty kolejnych klatek. Przyjmuje wyłącznie PNG albo Y4M — wideo dekoduje
`ffmpeg` i podaje potokiem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gifski` → dowiązanie do `/danaco-nexus/danaco-programs/graphics/gifski/program/gifski` |
| wersja | `gifski 1.34.0` |
| wątki | używa wielu rdzeni bez opcji ograniczenia — długie partie przez `nice -n 10` |
| pliki | pisze tylko plik z `-o` (albo stdout przy `-o -`); bez konfiguracji i pamięci podręcznej |

Kiedy inny program: strona WWW, komunikator, `<video>` — MP4 z `ffmpeg` (na próbnym klipie 0,16 MB
wobec 5,26 MB GIF); animowany WebP — `ffmpeg -c:v libwebp_anim`; animowany AVIF — `avifenc`; edycja
gotowego GIF (klatki, opóźnienia, łączenie) — `gifsicle`; GIF z animacji Lottie — `lottie-convert`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-o PLIK` | wynik; `-o -` = stdout |
| `-r, --fps N` | dla PNG tempo (wszystkie klatki zostają); dla Y4M docelowy klatkaż (klatki pomijane); domyślnie 20 |
| `-Q 1–100` | główny suwak jakości i rozmiaru, domyślnie 90 |
| `--motion-quality`, `--lossy-quality` | niższe = mniej szczegółów w ruchu / szum; mniejszy plik |
| `-W`, `-H` | maksymalne wymiary; **bez nich limit ok. 800×600**; nie powiększa; podawaj jeden wymiar |
| `--repeat N` | `0` bez końca (domyślnie), `-1` raz, `N` — N powtórzeń po pierwszym odtworzeniu |
| `--bounce` | w przód i w tył (12 klatek → 22) |
| `--matte RRGGBB` | tło, z którym miesza półprzezroczyste piksele (GIF ma tylko przezroczystość 0/1) |
| `--fixed-color RRGGBB` | kolor zawsze obecny w palecie |
| `--fast-forward X` | krótsze opóźnienia przy tych samych klatkach |
| `--no-sort` | kolejność klatek z argumentów (domyślnie sortowanie naturalne f1, f2, …, f10) |
| `-q` | bez paska postępu (skrypty) |

## Przepisy

### GIF z filmu przez potok Y4M

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=640x360:r=25:d=2 -c:v libx264 -pix_fmt yuv420p film.mp4
ffmpeg -nostdin -v error -i film.mp4 -vf "fps=15,scale=480:-2:flags=lanczos" -f yuv4mpegpipe - \
  | nice -n 10 gifski -q --fps 15 -Q 85 -o anim.gif -
ffprobe -v error -count_frames -show_entries stream=width,height,nb_read_frames -of csv=p=0 anim.gif
# oczekiwane: 480,270,30
```

Przycinaj (`-ss`, `-t`) i skaluj w `ffmpeg`, a ten sam klatkaż podaj w obu programach. Plik `.y4m`
na dysku zajmuje dziesiątki MB na sekundę — używaj potoku.

### GIF z klatek PNG i sortowanie naturalne

```bash przepis
mkdir kl
for i in $(seq 1 12); do ffmpeg -nostdin -v error -f lavfi -i "color=c=0x$(printf '%02x' $((i*20)))4080:s=200x120" -frames:v 1 kl/f$i.png; done
gifski -q --fps 5 -o po-kolei.gif kl/*.png
ffmpeg -nostdin -v error -i po-kolei.gif -vf "select=eq(n\,1)" -frames:v 1 -update 1 druga.png
ffmpeg -nostdin -hide_banner -nostats -i druga.png -i kl/f2.png -lavfi "[0][1]psnr" -f null - 2>&1 | grep -o 'average:[a-z0-9.]*'
# oczekiwane: average:inf
```

Glob powłoki daje kolejność f1, f10, f11, f12, f2…; gifski bez `--no-sort` sortuje naturalnie, więc
druga klatka GIF to `f2.png` (identyczna, PSNR nieskończony). `--no-sort` tylko z jawną listą plików.

### Pętla, odtwarzanie w przód i w tył, pauza na końcu

```bash przepis
mkdir kl
for i in $(seq -w 1 12); do ffmpeg -nostdin -v error -f lavfi -i "color=c=0x$(printf '%02x' $((10#$i*20)))4080:s=160x90" -frames:v 1 kl/k$i.png; done
gifski -q --bounce --fps 10 -o tam-i-z-powrotem.gif kl/k*.png
ffprobe -v error -count_frames -show_entries stream=nb_read_frames -of csv=p=0 tam-i-z-powrotem.gif
{ ls kl/k*.png; for n in $(seq 1 10); do echo kl/k12.png; done; } > lista.txt
gifski -q --no-sort --fps 10 -o pauza.gif $(cat lista.txt)
ffprobe -v error -count_frames -show_entries stream=nb_read_frames -of csv=p=0 pauza.gif
# oczekiwane: 22
# oczekiwane: 12
```

Identyczne kolejne klatki gifski łączy w jedną z dłuższym opóźnieniem: 22 pozycje listy dały 12
klatek, a ostatnia trwa 1,1 s — pauza przed powtórzeniem pętli bez kosztu w bajtach.

### Jakość a rozmiar

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=480x270:r=15:d=2 -f yuv4mpegpipe film.y4m
for q in 90 50; do gifski -q -Q $q --fps 15 -o q$q.gif film.y4m; done
gifski -q -Q 90 --motion-quality 50 --fps 15 -o ruch50.gif film.y4m
[ $(stat -c %s q50.gif) -lt $(stat -c %s q90.gif) ] && [ $(stat -c %s ruch50.gif) -lt $(stat -c %s q90.gif) ] && echo "mniejsze przy niższej jakości"
# oczekiwane: mniejsze przy niższej jakości
```

Kolejność oszczędności: niższy fps (12–15 zamiast 25), mniejsza szerokość, `--motion-quality`
(przy ruchu całego kadru −47% przy zachowanym `-Q 90`), dopiero potem `-Q`. Tabela pomiarów
i porównanie z innymi formatami: `references/quality-and-formats.md`.

### Przezroczystość na znanym tle

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i "color=c=red@0.5:s=100x100,format=rgba" -frames:v 1 a1.png
cp a1.png a2.png
gifski -q --matte ffffff --fps 2 -o na-bialym.gif a1.png a2.png
ffmpeg -nostdin -v error -i na-bialym.gif -frames:v 1 -vf "crop=1:1:50:50,format=rgb24" -f rawvideo - | od -An -tu1
# oczekiwane: 255
```

Bez `--matte` piksel o kryciu 50% staje się w pełni czerwony (twarde krawędzie cieni); z `--matte
ffffff` jest mieszany z białym tłem strony, na której GIF będzie wyświetlany.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| gifski nie czyta MP4 | wejście to tylko PNG albo Y4M | `ffmpeg … -f yuv4mpegpipe - \| gifski … -` |
| GIF mniejszy niż źródło | limit ok. 800×600 | `-W SZEROKOŚĆ` |
| klatki w złej kolejności | `--no-sort` z globem | bez `--no-sort` albo nazwy z zerami |
| postrzępione krawędzie cieni | półprzezroczystość spłaszczona | `--matte KOLOR_TŁA` |
| po `gifsicle -O3` plik większy | ponowna kwantyzacja | nie optymalizuj ponownie; zmień parametry gifski |
| megabajty na sekundę | ruch całego kadru, wysoki fps | niższy fps, `-W`, `--motion-quality` albo MP4/WebP |
| pasek postępu w logu | domyślny postęp | `-q` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/quality-and-formats.md` | dobór `-Q` do progu SSIM, tabela rozmiarów i czasów, porównanie GIF z WebP, AVIF i MP4, animacje interfejsu, `--fixed-color` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gifski` · danaco-id-1135 · plik `SKILL.md`
