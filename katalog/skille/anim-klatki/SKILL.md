---
name: anim-klatki
description: "Renderuje klatki PNG (z przezroczystością albo na kolorze tła) z animacji Lottie JSON, paczek dotLottie i plików Rive .riv przez oficjalne runtime'y web (lottie-web, dotlottie-web 0.80, Rive 2.43) w Chromium bez okna, podając też metadane: liczbę klatek i czas Lottie, nazwy animacji i maszyn stanów Rive. Używaj, gdy trzeba wyciągnąć klatki z animacji Lottie lub Rive, wybrać miniaturę albo kadr podglądu, przygotować sekwencję PNG do złożenia w wideo z dźwiękiem, sprawdzić, jak animacja naprawdę wygląda w przeglądarce. Gotowy GIF, WebP lub MP4 wprost z Lottie robi lottie-convert, edycję animacji glaxnimate, paczkę .lottie z wielu plików lottie-pakuj."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1126
  program: anim-klatki
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "skrypt Danaco; rive 2.43, dotlottie-web 0.80"
---

# anim-klatki

Skrypt Node uruchamia oficjalną bibliotekę formatu w Chromium bez okna, więc klatka wygląda tak,
jak w przeglądarce użytkownika. Prawie cały czas wywołania (ok. 4 s) to start przeglądarki —
wszystkie potrzebne czasy podawaj w jednym `-t`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `anim-klatki` → `node /danaco-nexus/danaco-programs/web/biblioteki-dodatki/program/anim-klatki.mjs` |
| składnia | `anim-klatki PLIK.riv\|PLIK.lottie\|PLIK.json [-o KATALOG] [-r 1080x1080] [-t 0,0.5,1.2] [-a NAZWA] [--tlo '#RRGGBB']` |
| wyjście | `KATALOG/klatka_0000.png…` (RGBA) i metadane JSON na stdout |
| czas | ok. 4 s na wywołanie; 90 klatek 512×512 w jednym wywołaniu ok. 4 s, w 90 wywołaniach ok. 90 s |
| przykłady | animacje Lottie: `/danaco-nexus/danaco-programs/zasoby/motion/lottie/` |

Wywołuj z `env -u DISPLAY`: odziedziczony `DISPLAY=:99` potrafi zawiesić Chromium zamiast zgłosić błąd.

## Zachowanie, które trzeba znać

- Metadane: Lottie `{"klatek":180,"czas_s":3}`, Rive `{"animacje":[…],"maszyny_stanow":[…]}` —
  najpierw `-t 0`, potem planuj czasy.
- `-t` w sekundach; czas poza animacją nie daje błędu, tylko powtarza ostatnią klatkę.
- `-r` domyślnie 1080×1080; inne proporcje niż animacja — treść wpasowana i wyśrodkowana, reszta
  przezroczysta. Ustaw `-r` jak `w`×`h` z pliku Lottie.
- `-a` działa tylko dla Rive; nieistniejąca nazwa nie daje błędu. Maszyn stanów (interakcji)
  program nie steruje.
- `.lottie` — renderowana jest pierwsza animacja paczki.
- Przezroczystość w H.264 staje się czarnym tłem — `--tlo` albo nakładka na tło w `ffmpeg`.

## Przepisy

### Metadane i klatki Lottie

```bash przepis
L=/danaco-nexus/danaco-programs/zasoby/motion/lottie/compottie-samples/polystar.json
env -u DISPLAY anim-klatki "$L" -o klatki -r 256x256 -t 0,0.5,1.5
ls klatki | wc -l
ffprobe -v error -show_entries stream=width,height,pix_fmt -of csv=p=0 klatki/klatka_0001.png
# oczekiwane: {"klatek":180,"czas_s":3}
# oczekiwane: 3
# oczekiwane: 256,256,rgba
```

### Czas poza animacją powtarza ostatnią klatkę

```bash przepis
L=/danaco-nexus/danaco-programs/zasoby/motion/lottie/compottie-samples/polystar.json
env -u DISPLAY anim-klatki "$L" -o koniec -r 128x128 -t 3,5 >/dev/null
cmp -s koniec/klatka_0000.png koniec/klatka_0001.png && echo "klatki identyczne"
# oczekiwane: klatki identyczne
```

Literówka w czasie (np. `15` zamiast `1.5`) da więc cicho powieloną klatkę końcową.

### Rive: lista animacji i wybrana animacja

```bash przepis
RIV=/danaco-nexus/danaco-programs/zasoby/web/kolekcja/szablony/astro-bento-portfolio/zrodlo/src/riveAnimations/rifle.riv
env -u DISPLAY anim-klatki "$RIV" -o rive -r 200x200 -a reload -t 0,0.3
ls rive
# oczekiwane: "animacje":["simple_shoot","idle","reload","triggerer"]
# oczekiwane: klatka_0001.png
```

### Sekwencja do wideo na białym tle

```bash przepis
L=/danaco-nexus/danaco-programs/zasoby/motion/lottie/compottie-samples/polystar.json
T=$(awk 'BEGIN{for(i=0;i<30;i++) printf "%s%.4f", (i?",":""), i/30}')
env -u DISPLAY anim-klatki "$L" -o seq -r 256x256 -t "$T" >/dev/null
ffmpeg -nostdin -v error -framerate 30 -i seq/klatka_%04d.png \
  -filter_complex "color=c=white:s=256x256:r=30[t];[t][0:v]overlay=shortest=1,format=yuv420p" -c:v libx264 -crf 20 film.mp4
ffprobe -v error -count_frames -show_entries stream=nb_read_frames -of csv=p=0 film.mp4
# oczekiwane: 30
```

Krok czasu `1/kl./s` docelowego filmu; przy sekwencji dłuższej niż kilkadziesiąt klatek nadal jedno
wywołanie. Wymiary dla H.264 muszą być parzyste. Dźwięk dołóż `-i dzwiek.wav -c:a aac -shortest`.

### Wybór klatki na miniaturę

```bash
env -u DISPLAY anim-klatki anim.json -o kand -r 512x512 -t 0,0.6,1.2,1.8,2.4
for f in kand/*.png; do ffmpeg -v error -i "$f" -vf "alphaextract,signalstats,metadata=print:key=lavfi.signalstats.YAVG" -f null - 2>&1 | grep -o 'YAVG=[0-9.]*'; done
```

Średnia kanału alfa bliska 0 = pusta klatka; wybierz klatkę z pełną kompozycją (zwykle 40–70% czasu)
i obejrzyj ją. Miniatura w rozdzielczości 2× rozmiaru wyświetlania.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| program wisi | odziedziczony `DISPLAY=:99` | `env -u DISPLAY` |
| wszystkie klatki identyczne | `-t` poza czasem animacji | `czas_s` z metadanych |
| rysunek mały, puste pasy | `-r` o innych proporcjach | proporcje `w`:`h` źródła |
| czarne tło w wideo | alfa w H.264 | `--tlo` albo nakładka `color=` |
| zła animacja Rive | literówka w `-a` | porównaj z listą `animacje` |
| obrazy rastrowe Lottie niewidoczne | zasoby `assets[].u` nie obok pliku | obrazy jako data URI albo `.lottie` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `anim-klatki` · danaco-id-1126 · plik `SKILL.md`
