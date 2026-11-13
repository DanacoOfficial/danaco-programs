---
skill: musescore
danaco-id: danaco-id-0513
program: musescore
plik: references/przepisy-zaawansowane.md
temat: "Transpozycja, metadane, głosy, jedna strona, style, import MIDI, wideo, fluidsynth, LilyPond, wnętrze MSCZ"
---

# MuseScore — przepisy zaawansowane

## Kiedy czytać ten plik

Gdy podstawowy eksport z `SKILL.md` nie wystarcza: trzeba transponować utwór, odczytać metadane
w JSON, wyciągnąć głosy do osobnych PDF, wyeksportować jedną stronę, zmienić format strony stylem,
zaimportować MIDI, zrobić wideo z kursorem, zagrać MIDI innym SoundFontem, przenieść nuty do LilyPond
albo zajrzeć do MSCZ bez uruchamiania programu. Wyniki sprawdzono 29.09.2026 na pliku `kanon.musicxml`
ze skryptu `scripts/kanon.py`.

### 6. Transpozycja

```bash
# do tonacji: targetKey = liczba znaków przykluczowych (dodatnia = krzyżyki, ujemna = bemole)
xvfb-run -a musescore --transpose '{"mode":"by_key","direction":"up","targetKey":2,"transposeKeySignatures":true,"transposeChordNames":true,"useDoubleAccidentals":false}' -o d-dur.mscz kanon.musicxml
xvfb-run -a musescore --transpose '{"mode":"by_key","direction":"down","targetKey":-3,"transposeKeySignatures":true}' -o es.mscz kanon.musicxml
# o interwał: transposeInterval to numer interwału na liście MuseScore, nie liczba półtonów
xvfb-run -a musescore --transpose '{"mode":"by_interval","direction":"up","transposeInterval":4,"transposeKeySignatures":true}' -o iv4.mscz kanon.musicxml
xvfb-run -a musescore --score-meta d-dur.mscz 2>/dev/null | jq '.metadata.keysig'
```

Pierwsze polecenie dało `keysig: 2` (D-dur). Na podglądzie obie partie mają dwa krzyżyki, a nuty
przesunęły się o sekundę wielką w górę. Drugie dało `-3` (Es-dur). Dla `by_interval` w górę od C-dur
sprawdzono te numery:

| `transposeInterval` | Interwał | Tonacja wyniku (`keysig`) |
|---|---|---|
| 4 | sekunda wielka | D-dur (2) |
| 7 | tercja mała | Es-dur (−3) |
| 12 | kwarta zwiększona | Fis-dur (6) |
| 14 | kwinta czysta | G-dur (1) |

Podręcznik opisuje też tryb `"diatonically"` i klucz `useDoubleSharpsFlats`. Wynik transpozycji możesz
od razu zapisać jako PDF. `--score-transpose` zwraca zamiast plików MSCZ i PDF w JSON.

### 7. Metadane partytury w JSON

```bash
xvfb-run -a musescore --score-meta kanon.musicxml 2>/dev/null > meta.json
jq -c '.metadata | {title, measures, duration, keysig, timesig}' meta.json
jq -r '.metadata.parts[] | [.name, .instrumentId, .program] | @tsv' meta.json
```

Wynik: `{"title":"Kanon Danaco","measures":3,"duration":6,"keysig":0,"timesig":"4/4"}` oraz wiersze
`Flet flute 73` i `Fortepian piano 0`, czyli numery programów General MIDI liczone od 0. `pageFormat`
podaje wymiary strony w mm (210x297). `tempo: 0` i pusty `tempoText` oznaczają brak oznaczenia tempa w
pliku, a `duration` liczy się wtedy przy 120 ćwierćnutach na minutę. W pętli po zbiorze nut daje to
katalog (tytuły, liczba stron, instrumenty) bez otwierania plików.

### 8. Głosy jako osobne PDF oraz partytura z głosami

```bash
xvfb-run -a musescore --score-parts-pdf kanon.musicxml 2>/dev/null > glosy.json
python3 - <<'EOF'
import json, base64
d = json.load(open('glosy.json'))
for i, (nazwa, b64) in enumerate(zip(d['parts'], d['partsBin']), 1):
    open(f'glos-{i}.pdf', 'wb').write(base64.b64decode(b64)); print(nazwa, f'glos-{i}.pdf')
open('partytura-z-glosami.pdf', 'wb').write(base64.b64decode(d['scoreFullBin']))
EOF
pdfinfo glos-1.pdf | grep Title          # Kanon Danaco - Flet
qpdf --empty --pages glos-*.pdf -- glosy.pdf
```

MuseScore sam utworzył głosy, choć MusicXML ich nie definiował. Powstały `glos-1.pdf` (Flet),
`glos-2.pdf` (Fortepian) i trzystronicowy `partytura-z-glosami.pdf`. To działający zamiennik `-P`, które
dla tego samego pliku nie zapisało nic. `qpdf` na tym serwerze przyjmuje tylko pliki `.pdf` w
dozwolonych katalogach, m.in. w `$TMPDIR` (szczegóły w skillu `qpdf`).

### 9. Jedna strona

```bash
xvfb-run -a musescore --page 1 -o strona1.pdf dluga.musicxml     # 1 strona z tytułem
xvfb-run -a musescore --page 2 -r 50 -o strona.png dluga.musicxml  # strona.png, bez numeru w nazwie
```

Dla trzystronicowej partytury `--page 1` dało pierwszą stronę z tytułem, a `--page 3` ostatnią, więc
strony liczą się od 1. `--page 0` i `--page '{"page":1}'` są ignorowane **bez ostrzeżenia** i powstaje
pełny, trzystronicowy PDF. Przy eksporcie jednej strony PNG nie dostaje przyrostka `-N`.

### 10. Styl: format strony i wielkość nut

```bash
cat > poziomo.mss <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<museScore version="4.70">
  <Style>
    <pageWidth>11.69</pageWidth>
    <pageHeight>8.27</pageHeight>
    <pagePrintableWidth>10.5088</pagePrintableWidth>
    <spatium>2.2</spatium>
  </Style>
</museScore>
EOF
xvfb-run -a musescore -S poziomo.mss -o poziomo.pdf dluga.musicxml
pdfinfo poziomo.pdf | grep 'Page size'     # 842 x 595 pts (A4)
```

Plik stylu może zawierać tylko zmieniane znaczniki, a resztę MuseScore bierze z ustawień domyślnych.
Wymiary podaje się w calach (A4: 8.27x11.69, domyślne marginesy 0.590551). `pagePrintableWidth` to
szerokość strony minus oba marginesy. `spatium` (domyślnie 1.75 mm) skaluje nuty. Pełny styl ze
wszystkimi znacznikami (103 KB) wyciągniesz z dowolnego MSCZ:
`unzip -p wynik.mscz score_style.mss > pelny.mss`.

### 11. MIDI do zapisu nutowego

```bash
xvfb-run -a musescore -o z-midi.pdf kotek.midi       # kod 0, 1 strona
```

Melodię „Wlazł kotek” MuseScore zapisał w metrum 3/4 z oznaczeniem tempa ćwierćnuta = 100. Na stronie nie ma
tytułu, a pod pięciolinią pojawił się pusty napis „creator:”. W metadanych PDF tytułem jest nazwa pliku
(`kotek.midi`). Import kwantyzuje rytm, więc zawsze obejrzyj wynik (PNG). Przy zbiorze plików o jednym
stylu gry przygotuj plik ustawień dla `-M`. Tytuł i opisy łatwiej poprawić po eksporcie do MusicXML, na
przykład w music21.

### 12. Wideo z partyturą i kursorem

```bash
xvfb-run -a musescore --score-video --resolution 360p --fps 24 -o film.mp4 kanon.musicxml
xvfb-run -a musescore --score-video --resolution 360p --fps 24 --ls 1 --ts 1 --no-audio -o film2.mp4 kanon.musicxml
ffprobe -v error -show_entries stream=codec_name,width,height:format=duration -of compact film.mp4
```

Pierwsze polecenie: 640x360, H.264 i AAC 44,1 kHz, 15,05 s (3 s pauzy, 9 s muzyki, 3 s pauzy), 559 KB,
13,3 s pracy przy 604 MB RAM pod `nice` na obciążonym serwerze. Klatka pokazuje stronę partytury z
niebieskim kursorem odtwarzania. Drugie: tylko wideo, 7,96 s (1 s, 6 s nut bez wybrzmienia, 1 s), 1,84 s
pracy. Do filmu w wyższej jakości podaj `--resolution 1080p`.

### 13. Inne brzmienie: MIDI z MuseScore do fluidsynth

```bash
xvfb-run -a musescore -o kanon.mid kanon.musicxml
fluidsynth -ni -F fluid.wav -r 44100 /usr/share/sounds/sf2/FluidR3_GM.sf2 kanon.mid
```

Wynik: `fluid.wav`, 16 bit, 44,1 kHz, 8,57 s. Na serwerze są też `FluidR3_GS.sf2`, `sf_GMbank.sf2` i
`default-GM.sf3` (w `/usr/share/sounds/sf2` i `sf3`). Tak zmienisz brzmienie, którego wbudowany eksport
nie pozwala wybrać.

### 14. Do LilyPond i z powrotem do music21

```bash
musicxml2ly kanon.musicxml -o kanon.ly
FONTCONFIG_FILE=/danaco-nexus/danaco-cache/accounts/$USER/lilypond/fonts.conf lilypond -o kanon-ly kanon.ly
```

`musicxml2ly` (`/usr/bin`) przeniósł tytuł, kompozytora i nazwy instrumentów. Tytuł wpisał też jako
`subtitle`, więc usuń ten wiersz z `.ly`. LilyPond złożył plik bez błędów (`kanon-ly.pdf`), a
`FONTCONFIG_FILE` skraca kompilację z około 10 s do 1 s (skill `lilypond`). MusicXML wyeksportowany z
MuseScore (`-o x.xml`) music21 wczytuje z partiami i taktami: `analyze('key')` rozpoznało C-dur.

### 15. Zajrzyj do MSCZ bez uruchamiania MuseScore

```bash
unzip -l wynik.mscz            # score_style.mss, wynik.mscx, Thumbnails/thumbnail.png, audiosettings.json, …
unzip -p wynik.mscz Thumbnails/thumbnail.png > miniatura.png     # 362x512 PNG
unzip -p wynik.mscz wynik.mscx | grep -c '<Measure'             # 6 = 3 takty × 2 pięciolinie
```

MSCZ to ZIP z partyturą w XML (`.mscx`), stylem i miniaturą pierwszej strony. Miniatury do galerii i
proste statystyki dostaniesz w milisekundach, bez startu Qt.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `musescore` · danaco-id-0513 · plik `references/przepisy-zaawansowane.md`
