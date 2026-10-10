---
name: fpcalc
description: "Liczy odcisk akustyczny Chromaprint (fpcalc 1.6.0, AcoustID) z treści dźwięku dowolnego pliku audio lub wideo: tekst, JSON albo surowe liczby 32-bitowe, bloki czasowe, algorytmy 1–5. Skompresowany odcisk jest identyczny tylko przy bezstratnej zmianie formatu, więc kopie po stratnym przekodowaniu, ściszeniu albo przycięciu wykrywaj porównaniem surowych odcisków skryptem paczki (zgodność 0,97–1,0 wobec ok. 0,6 dla innego nagrania). Sięgaj po ten skill zawsze przy: wykryj duplikaty utworów w bibliotece, czy dwa pliki audio to to samo nagranie, od której sekundy fragment pasuje do oryginału, czy podkład w filmie to ten sam utwór, odcisk do AcoustID. Identyczność bajtów sprawdza sha256sum, znaczniki biblioteki beet, treść mowy whisperx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0499
  program: fpcalc
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "1.6.0"
---

# fpcalc — odcisk akustyczny Chromaprint

`fpcalc` (pakiet `libchromaprint-tools` 1.6.0, `/danaco-nexus/danaco-programs/bin/fpcalc` →
`/usr/bin/fpcalc`) dekoduje dźwięk wbudowanym FFmpeg, zamienia go na 11 025 Hz mono i liczy ciąg
32-bitowych wartości opisujących zmiany widma — ok. 8 wartości na sekundę (1 wartość ≈ 0,124 s).
Działa bez sieci, nie zapisuje plików: wynik na stdout, błędy na stderr.

## Kiedy `fpcalc`, a kiedy inny program

| Zadanie | Program |
|---|---|
| duplikaty w bibliotece, także przekodowane i przycięte | `fpcalc` + `scripts/duplikaty.py` |
| czy dwa pliki to to samo nagranie, przesunięcie fragmentu | `fpcalc` + `scripts/porownaj.py` |
| pliki identyczne co do bajtu | `sha256sum` (najpierw — jest tańszy) |
| katalogowanie, znaczniki, MusicBrainz | `beet` (wtyczka `chroma` nie działa: brak modułu `acoustid`) |
| treść mowy | `whisperx` |
| tempo, tonacja, głośność | `python-dzwiek`, `ffmpeg-normalize` |
| krótkie efekty (< 3 s), cisza, czyste tony | fpcalc zawodzi — porównuj widmo w `python-dzwiek` |

## Opcje (sprawdzone na 1.6.0)

| Opcja | Działanie |
|---|---|
| (domyślnie) | `DURATION=219` (całkowite) i `FINGERPRINT=AQAD…` |
| `-json` | `{"duration": 219.87, "fingerprint": "…"}` |
| `-plain` | sam odcisk |
| `-raw` | odcisk nieskompresowany: liczby 32-bitowe (w JSON tablica) |
| `-signed` | `-raw` jako liczby ze znakiem (typ `int4` w bazie, `pg_acoustid`) |
| `-length SEK` | analizuj pierwsze SEK sekund (domyślnie 120); `0` — cały plik |
| `-chunk SEK`, `-overlap`, `-ts` | odciski kolejnych bloków; `-ts` daje czas UNIX przetwarzania (strumienie na żywo) |
| `-algorithm N` | 1–5, domyślnie 2 (AcoustID); prefiks odcisku: `AA` 1, `AQ` 2, `Ag` 3, `Aw` 4, `BA` 5 |

Kody wyjścia: 0 sukces, 2 m.in. `ERROR: Empty fingerprint`. Przy kilku plikach w jednym wywołaniu
**wynik nie ma nazw plików**, a pierwszy błąd kończy cały proces — zawsze jeden plik na wywołanie.

## Przepisy

Przepisy tworzą nieokresową melodię testową filtrem `aevalsrc` (stała `MEL`); czysty ton albo szum
nie nadają się do prób, bo dają odciski z samych zer albo przypadkowe.

### Przepis 1. Odcisk w tekście, JSON i postaci surowej

```bash przepis
MEL="aevalsrc='0.4*sin(2*PI*(200+8*t+55*floor(mod(floor(t*4)*floor(t*4)*7\,11)))*t)':s=44100:d=40"
ffmpeg -v error -f lavfi -i "$MEL" utwor.wav
fpcalc utwor.wav | cut -c1-14
fpcalc -json utwor.wav | jq -c '{duration, dl: (.fingerprint | length)}'
fpcalc -raw -json -length 10 utwor.wav | jq '.fingerprint | length'
# oczekiwane: FINGERPRINT=AQ
# oczekiwane: "duration":40
# oczekiwane: 59
```

`DURATION` w tekście jest liczbą całkowitą, w JSON ma setne części. `duration` to zawsze długość
całego pliku, nawet gdy odcisk obejmuje tylko pierwsze 120 s (`-length`).

### Przepis 2. Porównanie tekstowe łapie tylko kopie bezstratne

```bash przepis
MEL="aevalsrc='0.4*sin(2*PI*(200+8*t+55*floor(mod(floor(t*4)*floor(t*4)*7\,11)))*t)':s=44100:d=40"
ffmpeg -v error -f lavfi -i "$MEL" utwor.wav
flac -s -8 utwor.wav -o kopia.flac
ffmpeg -v error -i utwor.wav -c:a libopus -b:a 48k kopia.opus
a=$(fpcalc -plain utwor.wav)
for f in kopia.flac kopia.opus; do [ "$a" = "$(fpcalc -plain "$f")" ] && echo "$f identyczny" || echo "$f inny"; done
# oczekiwane: kopia.flac identyczny
# oczekiwane: kopia.opus inny
```

Grupowanie po `-plain` (`sort | uniq -d`) znajduje tylko dokładne kopie dźwięku i przeoczy wersje
MP3, Opus, AAC i ściszone — do nich przepis 3. W próbie z prawdziwym utworem (220 s) identyczny
odcisk dało tylko dekodowanie do WAV mono; Opus 48k, AAC 96k i ściszenie o 6 dB dały inne.

### Przepis 3. Zgodność surowych odcisków i przesunięcie w czasie

```bash przepis
MEL="aevalsrc='0.4*sin(2*PI*(200+8*t+55*floor(mod(floor(t*4)*floor(t*4)*7\,11)))*t)':s=44100:d=40"
ffmpeg -v error -f lavfi -i "$MEL" utwor.wav
ffmpeg -v error -i utwor.wav -c:a libopus -b:a 48k kopia.opus
ffmpeg -v error -ss 10 -i utwor.wav -c:a libmp3lame -b:a 128k od10s.mp3
ffmpeg -v error -f lavfi -i "aevalsrc='0.4*sin(2*PI*(330+40*floor(mod(t*5\,7)))*t)':s=44100:d=40" inny.wav
for f in kopia.opus od10s.mp3 inny.wav; do echo "$f $(python3 "$SKILL_DIR/scripts/porownaj.py" utwor.wav "$f" 120)"; done
# oczekiwane: kopia.opus zgodnosc=0.99
# oczekiwane: przesuniecie=-81
```

Wynik próby: Opus 0,999 przy przesunięciu 0; MP3 od 10. sekundy 0,969 przy −81 (81 × 0,124 s ≈ 10 s,
czyli miejsce cięcia); inne nagranie 0,57. Na prawdziwej muzyce: kopie 0,94–1,0, różne utwory ok. 0,50.
Próg ok. 0,85 oddziela kopie od różnych nagrań — sprawdź go na własnych danych. Zakres przesunięć
(trzeci argument) musi obejmować spodziewane przesunięcie (8 wartości na sekundę), a obie wersje muszą
mieć wspólny fragment w analizowanych sekundach — dla dalszych przesunięć zwiększ `-length`
(czwarty argument, `0` = cały plik).

### Przepis 4. Duplikaty w katalogu

```bash przepis
MEL="aevalsrc='0.4*sin(2*PI*(200+8*t+55*floor(mod(floor(t*4)*floor(t*4)*7\,11)))*t)':s=44100:d=40"
mkdir -p bib && ffmpeg -v error -f lavfi -i "$MEL" bib/oryginal.wav
ffmpeg -v error -i bib/oryginal.wav -c:a aac -b:a 96k bib/kopia.m4a
ffmpeg -v error -f lavfi -i "aevalsrc='0.4*sin(2*PI*(330+40*floor(mod(t*5\,7)))*t)':s=44100:d=40" bib/inny.wav
ffmpeg -v error -ss 3 -t 1.5 -i bib/oryginal.wav bib/krotki.wav
python3 "$SKILL_DIR/scripts/duplikaty.py" bib 0.85 100 2>&1 | sed 's/^[0-9.]*\t//'
# oczekiwane: bib/kopia.m4a	bib/oryginal.wav
# oczekiwane: POMINIETY (brak odcisku): bib/krotki.wav
```

Skrypt liczy odciski czterema wątkami, pomija pliki bez odcisku (stderr) i wypisuje pary powyżej progu.
Na katalogu 8 plików z prawdziwą muzyką (oryginał, Opus, AAC, wersja od 30. s, fragment 1,5 s, trzy
inne utwory) znalazł wszystkie 6 par wersji tego samego utworu (0,940–0,971) bez fałszywych par,
w 3,1 s. Koszt rośnie kwadratowo z liczbą plików: przy setkach najpierw grupuj po `duration`
(± kilka sekund) albo zmniejsz zakres przesunięć. Wynik to kandydaci do przeglądu — nic nie usuwaj
automatycznie.

### Przepis 5. Granice: cisza, ton i bardzo krótkie nagrania

```bash przepis
ffmpeg -v error -f lavfi -i anullsrc=r=44100:cl=stereo -t 10 cisza.wav
ffmpeg -v error -f lavfi -i sine=frequency=440:duration=10 ton.wav
ffmpeg -v error -f lavfi -i sine=frequency=440:duration=1.5 krotki.wav
fpcalc -plain cisza.wav | grep -c 'AAAAAAAAAAAA'
fpcalc -plain ton.wav | grep -c 'AAAAAAAAAAAA'
kod=0; fpcalc krotki.wav 2>&1 || kod=$?; echo "kod=$kod"
# oczekiwane: ERROR: Empty fingerprint
# oczekiwane: kod=2
```

Cisza i czyste tony dają odciski z długimi ciągami `A` (zera) — dowolne dwa takie pliki wyglądają
„identycznie”. Nagranie 1,5 s nie daje odcisku (kod 2). Przed porównaniem odrzucaj odciski z długim
ciągiem `A` i nagrania krótsze niż kilka sekund.

### Przepis 6. Dźwięk z filmu, potok i wiele plików

```bash przepis
MEL="aevalsrc='0.4*sin(2*PI*(200+8*t+55*floor(mod(floor(t*4)*floor(t*4)*7\,11)))*t)':s=44100:d=20"
ffmpeg -v error -f lavfi -i "$MEL" utwor.wav
ffmpeg -v error -f lavfi -i testsrc2=s=160x120:r=10:d=20 -i utwor.wav -c:v libx264 -c:a aac -shortest film.mp4
python3 "$SKILL_DIR/scripts/porownaj.py" utwor.wav film.mp4 10
[ "$(fpcalc -plain utwor.wav)" = "$(fpcalc -plain - < utwor.wav)" ] && echo "potok zgodny"
for f in utwor.wav film.mp4; do fpcalc -json "$f" | jq -c --arg f "$f" '{plik: $f, duration}'; done
# oczekiwane: przesuniecie=0
# oczekiwane: potok zgodny
# oczekiwane: {"plik":"film.mp4","duration":
```

`fpcalc` sam wybiera ścieżkę dźwiękową kontenera. `-` czyta stdin, więc odcisk strumienia nie wymaga
zapisu. Nazwę pliku dopisuj do wyniku samodzielnie (`jq --arg`), bo fpcalc jej nie podaje.

## Bloki i algorytmy

- `fpcalc -chunk 30 -length 120 -json plik` daje cztery odciski z `timestamp` 0, 30, 60, 90 — do
  szukania, który fragment długiego nagrania (sesji, audycji) powtarza się w innym pliku.
  `-overlap` wydłuża bloki do 32 s.
- Odcisków z różnych `-algorithm` nie wolno porównywać; AcoustID używa domyślnego algorytmu 2.
- Zapytanie do usługi AcoustID wymaga klucza aplikacji i sieci (`api.acoustid.org`, dane: `duration`
  i odcisk z `-json`) — na serwerze niesprawdzone.

## Wydajność (29.09.2026, obciążony serwer)

| Pomiar | Wynik |
|---|---|
| utwór 220 s, `-length 120` | 0,13–0,15 s |
| 40 utworów po kolei | 4,5 s |
| 40 utworów `xargs -0 -n1 -P4` | 1,1 s (z `-length 0` 1,7 s) |

Wąskim gardłem są porównania par, nie fpcalc: zapisz odciski raz (JSONL w projekcie albo `$TMPDIR`)
i porównuj z pliku.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| przekodowane kopie nie wykryte | porównanie `-plain` | surowe odciski (przepisy 3–4) |
| `ERROR: Empty fingerprint`, kod 2 | nagranie za krótkie | pomiń plik |
| ciche pliki „identyczne” | odcisk z samych zer | odrzucaj takie odciski |
| wyniki bez nazw, część plików pominięta | kilka plików w jednym wywołaniu | jeden plik na wywołanie, `xargs -n1` |
| zgodność ok. 0,5 dla przyciętej kopii | przesunięcie poza zakresem albo brak wspólnego fragmentu | większy zakres, `-length 0` |
| odciski tego samego utworu nie pasują | różne `-algorithm` | zawsze ten sam (prefiks `AQ` = 2) |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/porownaj.py` | gdy trzeba ocenić, czy dwa pliki to to samo nagranie, i ustalić przesunięcie fragmentu (przepis 3) |
| `scripts/duplikaty.py` | gdy trzeba znaleźć pary podobnych nagrań w katalogu (przepis 4) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fpcalc` · danaco-id-0499 · plik `SKILL.md`
