---
name: auto-editor
description: "Automatycznie wycina ciszę albo bezruch z nagrań mowy i filmów (auto-editor 31.6.0): render gotowego MP4 albo oś czasu z cięciami do Kdenlive, Shotcut, DaVinci Resolve (FCPXML) i Premiere, przyspieszanie cichych fragmentów zamiast wycinania, ręczne wycinanie zakresów, statystyki cięć bez renderu. Używaj zawsze, gdy zadanie brzmi: wytnij ciszę i pauzy z nagrania, skróć webinar, wykład, wywiad albo podcast wideo, zrób zgrubny montaż do poprawki w Kdenlive lub Resolve, przyspiesz przerwy w prezentacji. Cięcie w dokładnie wskazanych miejscach robi ffmpeg albo melt, montaż z efektami kdenlive i melt, cięcie po treści wypowiedzi wymaga transkrypcji whisperx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1127
  program: auto-editor
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "31.6.0"
---

# auto-editor — automatyczne cięcie ciszy

`auto-editor` 31.6.0 (`/danaco-nexus/danaco-programs/bin/auto-editor` → natywny program w
`/danaco-nexus/danaco-programs/wideo/auto-editor/program`) mierzy głośność (albo ruch) klatka po
klatce, oznacza fragmenty nieaktywne i wycina je, przyspiesza albo zapisuje cięcia jako oś czasu
edytora. Analiza jest natychmiastowa; czas renderu to czas kodowania wyniku (jak w `ffmpeg`).
Wynik to zgrubny montaż — granice cięć zawsze przejrzyj.

## Kiedy `auto-editor`, a kiedy inny program

| Zadanie | Program |
|---|---|
| wycięcie pauz z webinaru, wykładu, lektora | `auto-editor` |
| oś czasu z cięciami do ręcznej poprawki | `auto-editor --export kdenlive/shotcut/resolve` |
| cięcie w znanych miejscach (timecode) | `ffmpeg -ss/-to`, `melt`, `mkvmerge --split` |
| cięcie po treści („wytnij fragment o cenach”) | `whisperx` (czasy słów), potem `auto-editor --edit none --cut-out` |
| efekty, przejścia, napisy, finalny montaż | `kdenlive`, `melt`, `ffmpeg` |
| wyrównanie głośności po cięciu | `ffmpeg-normalize` |

## Najważniejsze opcje (z `auto-editor --help`)

| Opcja | Domyślnie | Znaczenie |
|---|---|---|
| `--edit audio[:threshold=N]`, `motion`, `none` | `audio` | co jest aktywne; próg względem szczytu pliku (0–1 albo `N%`) |
| `-m`, `--margin` | `0.2s` | bufor wokół mowy; `PRZED,PO` asymetrycznie |
| `-s`, `--smooth` | `0.2s,0.1s` | minimalne cięcie i minimalny klip; `0` wyłącza |
| `-w:0`, `--when-silent` | `cut` | akcja dla ciszy: `cut`, `nil`, `speed:N`, `varispeed:N` |
| `--cut-out`, `--add-in`, `--set-speed` | — | ręczne zakresy `START,STOP` nadpisujące analizę |
| `-ex`, `--export` | render | `kdenlive`, `shotcut`, `resolve`, `premiere`, `v3` |
| `--stats` | — | podsumowanie cięć bez zapisu wyniku |
| `--progress none`, `-q` | — | bez paska postępu w skryptach |
| `-anorm ebu` | — | normalizacja dźwięku tuż przed zapisem |

`--no-open` jest domyślne od 31.x — starsze przykłady z nim nadal działają. Podkomendy (`levels`,
`info`, `desc`, `subdump`, `whisper`, `cache`) stoją **przed** plikiem: `auto-editor levels plik.mp4`.
Odwrotna kolejność kończy się błędem „Input file must have an extension: levels”.

## Przepisy

Przepisy budują nagranie testowe: dźwięk aktywny 2,8 s z każdych 4 s, cisza z lekkim szumem, obraz
`testsrc2` (stała `NAGR`).

### Przepis 1. Statystyki przed renderem

```bash przepis
NAGR="aevalsrc='0.5*sin(2*PI*300*t)*sin(2*PI*3*t)*(lt(mod(t\,4)\,2.8))+0.003*(random(0)-0.5)':s=48000:d=12"
ffmpeg -v error -f lavfi -i "$NAGR" -f lavfi -i testsrc2=s=320x180:r=25:d=12 -shortest -c:v libx264 -c:a aac nagranie.mp4
auto-editor nagranie.mp4 --progress none --stats | grep -E 'output|amount'
# oczekiwane: output:    0:00:09.40
# oczekiwane: amount:    3
```

`--stats` podaje długość przed i po, liczbę klipów i cięć — w ułamku sekundy, bez kodowania. Gdy
przy zwykłej mowie wycina więcej niż 30–35%, próg jest za wysoki albo margines za mały.

### Przepis 2. Render z wyciętą ciszą i kontrola długości

```bash przepis
NAGR="aevalsrc='0.5*sin(2*PI*300*t)*sin(2*PI*3*t)*(lt(mod(t\,4)\,2.8))+0.003*(random(0)-0.5)':s=48000:d=12"
ffmpeg -v error -f lavfi -i "$NAGR" -f lavfi -i testsrc2=s=320x180:r=25:d=12 -shortest -c:v libx264 -c:a aac nagranie.mp4
auto-editor nagranie.mp4 --margin 0.2s --progress none -o ciete.mp4 >/dev/null
ffprobe -v error -show_entries format=duration -of csv=p=0 ciete.mp4
# oczekiwane: 9.4
```

Długość wyniku ma się zgadzać z `--stats`. Do sieci dodaj `-anorm ebu` albo przepuść wynik przez
`ffmpeg-normalize`.

### Przepis 3. Próg z pomiaru zamiast zgadywania

```bash przepis
NAGR="aevalsrc='0.5*sin(2*PI*300*t)*sin(2*PI*3*t)*(lt(mod(t\,4)\,2.8))+0.003*(random(0)-0.5)':s=48000:d=12"
ffmpeg -v error -f lavfi -i "$NAGR" -f lavfi -i testsrc2=s=320x180:r=25:d=12 -shortest -c:v libx264 -c:a aac nagranie.mp4
python-dzwiek "$SKILL_DIR/scripts/prog.py" nagranie.mp4
auto-editor nagranie.mp4 --edit audio:threshold=0.001 --progress none --stats | grep 'output'
# oczekiwane: proponowany prog 0.04
# oczekiwane: output:    0:00:12.00
```

Próg działa względem szczytu pliku, a szum tła ma własne szczyty: próg poniżej poziomu tła (tu 0,001)
nie wycina nic. Skrypt liczy szczyty w oknach 25 ms, bierze tło (10. percentyl) i mowę (60. percentyl)
i proponuje ich średnią geometryczną.

Pomiar na 53,1 s nagrania lektora z pauzami 0,4–3 s i tłem −50 dBFS (02.10.2026, kontrola WER
whisperx): próg domyślny 0,04 z marginesem 0,2 s skrócił nagranie o 16% przy tempie 2,11 słowa/s
(naturalny rytm lektora); margines 0 s o 27% (2,44 słowa/s — wycięte oddechy, mowa „zszyta”);
margines 0,5 s o 9%; próg 0,01 nie wyciął nic. WER się nie zmienił (4,3%), ale na prawdziwych
nagraniach ciche spółgłoski końcowe („-ść”, „-ch”) giną przy marginesie poniżej 0,2 s — zostań przy
0,2–0,3 s, a w wywiadach 0,3 s albo przyspieszenie zamiast cięcia (przepis 5).

### Przepis 4. Oś czasu do edytora — rozszerzenie narzuca tryb

```bash przepis
NAGR="aevalsrc='0.5*sin(2*PI*300*t)*sin(2*PI*3*t)*(lt(mod(t\,4)\,2.8))+0.003*(random(0)-0.5)':s=48000:d=12"
ffmpeg -v error -f lavfi -i "$NAGR" -f lavfi -i testsrc2=s=320x180:r=25:d=12 -shortest -c:v libx264 -c:a aac nagranie.mp4
auto-editor nagranie.mp4 --export kdenlive -o os.mlt --progress none >/dev/null
ls os.*
sh "$SKILL_DIR/scripts/eksport-osi.sh" nagranie.mp4 os-resolve resolve
sh "$SKILL_DIR/scripts/eksport-osi.sh" nagranie.mp4 os-shotcut shotcut
# oczekiwane: os.kdenlive
# oczekiwane: os-resolve.fcpxml
# oczekiwane: os-shotcut.mlt
```

auto-editor bierze z `-o` tylko rdzeń nazwy i dokleja rozszerzenie trybu: `kdenlive` → `.kdenlive`,
`resolve` → `.fcpxml`, `premiere` → `.xml`, `shotcut` → `.mlt`, `v3` → `.v3` (JSON). Skrypt
`eksport-osi.sh` wylicza właściwą nazwę i sprawdza, czy plik powstał. Oś czasu odwołuje się do
źródła ścieżką bezwzględną — nie przenoś nagrania po eksporcie. Plik `.mlt` renderuje `melt`
(`melt os.mlt -consumer avformat:wynik.mp4`; w próbie 02.10.2026 długość równa bezpośredniemu renderowi).

### Przepis 5. Przyspieszenie ciszy i ręczne wycięcie zakresu

```bash przepis
NAGR="aevalsrc='0.5*sin(2*PI*300*t)*sin(2*PI*3*t)*(lt(mod(t\,4)\,2.8))+0.003*(random(0)-0.5)':s=48000:d=12"
ffmpeg -v error -f lavfi -i "$NAGR" -f lavfi -i testsrc2=s=320x180:r=25:d=12 -shortest -c:v libx264 -c:a aac nagranie.mp4
auto-editor nagranie.mp4 -w:0 speed:4 --progress none -o szybciej.mp4 >/dev/null
auto-editor nagranie.mp4 --edit none --cut-out 0,2sec --progress none -o bez-poczatku.mp4 >/dev/null
for f in szybciej.mp4 bez-poczatku.mp4; do echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")"; done
# oczekiwane: bez-poczatku.mp4 10.0
```

`-w:0 speed:4` gra przerwy czterokrotnie szybciej zamiast je usuwać — rozmowa zachowuje oddech,
a nagranie i tak się skraca. `--edit none` wyłącza analizę, a `--cut-out` usuwa tylko wskazane
zakresy (przejęzyczenie, dane poufne) — czasy weź z transkrypcji `whisperx`.

### Przepis 6. Surowe poziomy do własnej analizy

```bash przepis
NAGR="aevalsrc='0.5*sin(2*PI*300*t)*sin(2*PI*3*t)*(lt(mod(t\,4)\,2.8))+0.003*(random(0)-0.5)':s=48000:d=12"
ffmpeg -v error -f lavfi -i "$NAGR" -f lavfi -i testsrc2=s=320x180:r=25:d=12 -shortest -c:v libx264 -c:a aac nagranie.mp4
auto-editor levels --edit audio nagranie.mp4 2>/dev/null > poziomy.txt
grep -c '@start' poziomy.txt
echo "wartosci=$(grep -cE '^[0-9.]+$' poziomy.txt)"
# oczekiwane: wartosci=360
```

`levels` wypisuje po znaczniku `@start` po jednej wartości 0–1 na krok analizy — w próbie 30 na
sekundę (12 s → 360), niezależnie od 25 kl./s obrazu. Dane do wykresu i własnej decyzji o progu.

## Weryfikacja wyniku

- Długość: `ffprobe -v error -show_entries format=duration -of csv=p=0 wynik.mp4` zgodna ze `--stats`.
- Granice cięć: klatka i 2 s dźwięku wokół 3–4 cięć (`ffmpeg -ss CZAS -i wynik.mp4 -frames:v 1 k.jpg`)
  i odsłuch — algorytm nie rozumie treści, szept albo celowa pauza mogą zniknąć.
- Mowa: tempo słów na sekundę z transkrypcji `whisperx` (lektor 2–2,5) i WER względem oryginału
  (różnica powyżej 2 punktów oznacza ucięte słowa).

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/prog.py` | gdy trzeba dobrać `--edit audio:threshold` do nagrania z szumem tła (przepis 3) |
| `scripts/eksport-osi.sh` | gdy skrypt eksportuje oś czasu i potrzebuje pewnej nazwy wyniku (przepis 4) |
| `references/flagi-i-wzorce.md` | gdy potrzebna jest pełna lista opcji osi czasu, kontenera, kodowania i podkomend albo wzorzec kontroli jakości przed renderem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `auto-editor` · danaco-id-1127 · plik `SKILL.md`
