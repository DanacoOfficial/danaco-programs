---
name: fpcalc
description: "fpcalc 1.6.0 (Chromaprint, pakiet libchromaprint-tools) — odcisk akustyczny nagrania liczony z treści dźwięku przez wbudowany FFmpeg (MP3, FLAC, Opus, AAC, WAV, dźwięk z filmów), wynik tekstowy, JSON albo surowe liczby 32-bitowe. Skompresowany odcisk jest identyczny tylko przy bezstratnej zmianie formatu — kopie po stratnym przekodowaniu, ściszeniu albo przycięciu wykrywa się porównaniem surowych odcisków (zgodność bitów 0,94–0,99 wobec 0,50 dla różnych utworów). Sięgaj po ten skill przy „wykryj duplikaty utworów w bibliotece”, „czy dwa pliki audio to to samo nagranie”, „odcisk AcoustID do identyfikacji utworu”, „czy podkład w filmie to ten sam utwór”, „od której sekundy fragment pasuje do oryginału”. Nie do sprawdzania identyczności bajtów (sha256sum) ani do krótkich efektów i ciszy."
---

# fpcalc 1.6.0 — odcisk akustyczny Chromaprint

`fpcalc` dekoduje dźwięk (FFmpeg w bibliotece), zamienia go na 11 025 Hz mono i liczy ciąg
32-bitowych wartości opisujących zmiany widma w czasie — ok. 8 wartości na sekundę. Ten ciąg
(skompresowany do tekstu base64 albo surowy) identyfikuje nagranie niezależnie od kontenera
i kodeka. Na serwerze Danaco to pakiet systemowy Ubuntu, działa bez sieci.

## 1. Do czego służy i kiedy go używać

- **Duplikaty w bibliotece muzyki i podkładów** — także te same utwory w innym formacie, przepływności,
  głośności lub przycięte (przepisy 3–5, 9).
- **Czy dwa pliki to to samo nagranie** — liczba zgodności bitów z surowych odcisków (przepis 3).
- **Gdzie fragment pasuje do oryginału** — przesunięcie najlepszego dopasowania to przesunięcie w czasie
  (przepis 4: fragment od 30. sekundy wyszedł jako −242 wartości ≈ 30 s).
- **Podkład w filmie** — fpcalc czyta ścieżkę dźwiękową z MP4 bezpośrednio (przepis 6).
- **Odcisk do usługi AcoustID** (`-json`, algorytm domyślny 2) — samo zapytanie wymaga klucza API
  i sieci; na serwerze nie ma do tego gotowego narzędzia (sekcja 6).

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Czy pliki są identyczne co do bajtu | `sha256sum`, `b3sum` |
| Katalogowanie, znaczniki, import biblioteki | `beet` (beets 2.14.1 — wtyczka `chroma` nie działa, brak modułu `acoustid`, sekcja 6) |
| Treść mowy (co jest powiedziane) | `whisperx` |
| Głośność, analiza muzyczna (tempo, tonacja) | `python-dzwiek` (librosa, pyloudnorm), `ffmpeg-normalize` |
| Parametry pliku (długość, kodek, kanały) | `ffprobe`, `soxi` |
| Krótkie efekty (< 3 s), cisza, czyste tony | fpcalc tu zawodzi (przepis 7) — porównuj widmo w `python-dzwiek` |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `fpcalc` → `/danaco-nexus/danaco-programs/bin/fpcalc` (dowiązanie) → `/usr/bin/fpcalc` |
| Pakiet | `libchromaprint-tools 1.6.0-2build1` (+ `libchromaprint1`) z repozytorium Ubuntu |
| Wersja | `fpcalc -version` → `fpcalc version 1.6.0 (FFmpeg Lavc62.11.100 Lavf62.3.100 SwR6.1.100)` — dekodery z systemowego FFmpeg, nie z `/danaco-nexus/danaco-programs/wideo/ffmpeg` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/dzwiek.json`, wpis `fpcalc` (dział `dzwiek`); wywołanie: `fpcalc -json -length 120 utwor.mp3` |
| Konfiguracja | brak plików i zmiennych |
| Muzyka do prób | `/danaco-nexus/danaco-programs/zasoby/media/muzyka` (148 plików, m.in. Kevin MacLeod, CC BY) — tylko do odczytu, kopie w `$TMPDIR` |

## 3. Pliki tymczasowe i pamięć podręczna

- fpcalc nie zapisuje niczego: czyta plik (albo stdin), wypisuje wynik na stdout, błędy na stderr.
- Pamięć podręczną odcisków (np. JSON z odciskami całej biblioteki, żeby nie liczyć ich przy każdym
  porównaniu) trzymaj w projekcie albo w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`, czyszczony po 2 dniach);
  nigdy w `~` ani w katalogu zasobów.
- Przekodowania do prób (`ffmpeg … w-opus48.opus`) twórz w `$TMPDIR`; oryginałów z
  `/danaco-nexus/danaco-programs/zasoby` nie modyfikuj.

## 4. Przegląd opcji i podkomend

Składnia: `fpcalc [OPCJE] PLIK [PLIK…]`; `-` jako plik czyta stdin.

| Opcja | Działanie (sprawdzone na 1.6.0) |
|---|---|
| (domyślnie) / `-text` | `DURATION=219` (liczba całkowita) i `FINGERPRINT=AQAD…` |
| `-json` | `{"duration": 219.87, "fingerprint": "…"}` — długość z dokładnością do setnych |
| `-plain` | sam odcisk, bez etykiet |
| `-raw` | odcisk nieskompresowany: liczby 32-bitowe rozdzielone przecinkami (w JSON — tablica) |
| `-signed` | `-raw` jako liczby ze znakiem (zgodność z `pg_acoustid`) |
| `-length SEK` | analizuj pierwsze SEK sekund (domyślnie 120); `-length 0` — cały plik |
| `-chunk SEK` | osobny odcisk dla kolejnych bloków (JSON z polem `timestamp`) |
| `-overlap` | bloki lekko zachodzą na siebie (przy `-chunk 30` długość bloku 32 s) |
| `-ts` | przy blokach znaczniki czasu UNIX (dla strumieni na żywo) |
| `-algorithm N` | wariant algorytmu 1–5, domyślnie 2 (AcoustID); pierwsze znaki odcisku kodują numer: `AA…` 1, `AQ…` 2, `Ag…` 3, `Aw…` 4, `BA…` 5 |
| `-format`, `-rate`, `-channels` | parametry wejścia bez nagłówka (surowe PCM) |
| `-version`, `-h` | wersja, pomoc |

Kody wyjścia: `0` — sukces; `2` — np. `ERROR: Empty fingerprint` (za krótkie nagranie). Przy kilku
plikach w jednym wywołaniu **brak nazw plików w wyniku** (ani `FILE=`, ani pola `file` w JSON),
a pierwszy błąd kończy cały proces — pozostałe pliki nie są przetwarzane (przepis 8).

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 w `$TMPDIR/fpcalc` na kopii utworu „Cloud Dancer.mp3” (219,9 s, 256 kb/s)
i „Evening.mp3” z `/danaco-nexus/danaco-programs/zasoby/media/muzyka/incompetech-kevin-macleod/korporacyjny`.

### Przepis 1. Odcisk pliku — tekst i JSON

```bash
M=/danaco-nexus/danaco-programs/zasoby/media/muzyka/incompetech-kevin-macleod/korporacyjny
mkdir -p "$TMPDIR/fpcalc" && cd "$TMPDIR/fpcalc" && cp "$M/Cloud Dancer.mp3" utwor.mp3
fpcalc utwor.mp3 | cut -c1-80
fpcalc -json utwor.mp3 | jq -c '{duration, dl: (.fingerprint|length)}'
```

Wynik: `DURATION=219`, `FINGERPRINT=AQADtEkSSWIm…`; JSON `{"duration":219.87,"dl":3387}` (3 387 znaków
odcisku skompresowanego), 0,13–0,15 s. Odcisk obejmuje tylko pierwsze 120 s — `duration` to jednak
długość całego pliku.

### Przepis 2. Porównanie „na sztywno” działa tylko dla przekodowania bezstratnego

```bash
ffmpeg -v error -y -i utwor.mp3 -c:a libopus -b:a 48k w-opus48.opus
ffmpeg -v error -y -i utwor.mp3 -ac 1 -ar 22050 w-mono22k.wav
ffmpeg -v error -y -i utwor.mp3 -c:a aac -b:a 96k w-aac96.m4a
ffmpeg -v error -y -i utwor.mp3 -af volume=-6dB -c:a libmp3lame -b:a 128k w-cichszy.mp3
a=$(fpcalc -plain utwor.mp3); for f in w-*; do [ "$a" = "$(fpcalc -plain "$f")" ] && echo "$f IDENTYCZNY" || echo "$f inny"; done
```

Wynik: identyczny odcisk skompresowany dał tylko `w-mono22k.wav` (dekodowanie bezstratne do mono);
Opus 48k, AAC 96k i wersja ściszona o 6 dB — **inne**. Grupowanie plików po `-plain` (`sort | uniq`)
znajduje więc tylko dokładne kopie dźwięku, a przeoczy przekodowane duplikaty — do tego przepis 3.

### Przepis 3. Zgodność bitowa surowych odcisków

```python
#!/usr/bin/env python3
"""porownaj.py A B [maks_przesuniecie] - podobieństwo dwóch nagrań z surowych odcisków fpcalc."""
import json, subprocess, sys

def odcisk(sciezka):
    w = subprocess.run(["fpcalc", "-raw", "-json", sciezka], capture_output=True, text=True, check=True)
    return json.loads(w.stdout)["fingerprint"]

def zgodnosc(a, b, maks=80):
    najlepsza = (0.0, 0)
    for przes in range(-maks, maks + 1):
        pary = [(a[i], b[i + przes]) for i in range(len(a)) if 0 <= i + przes < len(b)]
        if len(pary) < 20:
            continue
        rozne = sum(bin(x ^ y).count("1") for x, y in pary)
        wynik = 1 - rozne / (32 * len(pary))
        if wynik > najlepsza[0]:
            najlepsza = (wynik, przes)
    return najlepsza

if __name__ == "__main__":
    maks = int(sys.argv[3]) if len(sys.argv) > 3 else 80
    w, p = zgodnosc(odcisk(sys.argv[1]), odcisk(sys.argv[2]), maks)
    print(f"zgodnosc={w:.3f} przesuniecie={p}")
```

```bash
for f in w-opus48.opus w-mono22k.wav w-aac96.m4a w-cichszy.mp3 inny.mp3; do printf "%s: " $f; python3 porownaj.py utwor.mp3 $f 10; done
```

Wynik: Opus 48k 0,971; mono 22 kHz 1,000; AAC 96k 0,966; ściszony o 6 dB 0,986; **inny utwór 0,500**
(czyli przypadek). Próg ok. 0,85 wyraźnie oddziela kopie od różnych nagrań w tej próbie. Porównanie
bierze najlepsze przesunięcie z zakresu ±`maks` wartości (1 wartość ≈ 0,125 s).

### Przepis 4. Fragment od innej sekundy — przesunięcie w czasie

```bash
ffmpeg -v error -y -ss 30 -i utwor.mp3 -c:a libmp3lame -b:a 192k w-od30s.mp3
python3 porownaj.py utwor.mp3 w-od30s.mp3 300
```

Wynik: `zgodnosc=0.954 przesuniecie=-242` — 242 wartości × ok. 0,124 s ≈ 30 s, czyli dokładnie miejsce
cięcia. Zakres `maks` musi obejmować spodziewane przesunięcie (8 wartości na sekundę), a obie próbki
muszą mieć wspólny fragment w analizowanych 120 s — dla dalszych przesunięć zwiększ `-length`.

### Przepis 5. Długość analizy

```bash
fpcalc -raw -json utwor.mp3 | jq '.fingerprint | length'               # 948  (120 s)
fpcalc -raw -json -length 30 utwor.mp3 | jq '.fingerprint | length'     # 221
fpcalc -raw -json -length 0 utwor.mp3 | jq '.duration, (.fingerprint|length)'   # 219.87, 1754
```

Domyślne 120 s wystarcza do rozpoznania utworu i porównań kopii; `-length 0` (cały plik) daje dwa
razy dłuższy odcisk i jest potrzebne przy szukaniu fragmentów z końca nagrania.

### Przepis 6. Dźwięk z pliku wideo i z potoku

```bash
ffmpeg -v error -y -f lavfi -i testsrc2=s=320x240:r=10:d=40 -i utwor.mp3 -t 40 -c:v libx264 -c:a aac -b:a 128k -shortest film.mp4
python3 porownaj.py utwor.mp3 film.mp4 10                 # zgodnosc=0.981 przesuniecie=0
cat utwor.mp3 | fpcalc -plain -length 30 - | cut -c1-30   # ten sam odcisk co z pliku
```

fpcalc sam wybiera ścieżkę dźwiękową kontenera — nie trzeba jej wycinać ffmpegiem. `-` jako nazwa pliku
czyta dane ze stdin (odcisk zgodny z odczytem z pliku), co pozwala liczyć odciski strumieni bez zapisu.

### Przepis 7. Granice: cisza i bardzo krótkie nagrania

```bash
ffmpeg -v error -y -f lavfi -i anullsrc=r=44100:cl=stereo -t 10 cisza.wav
fpcalc cisza.wav                               # FINGERPRINT=AQAAO0mUaEkSRZEGAAAA…AAAA, kod 0
ffmpeg -v error -y -ss 5 -t 1.5 -i utwor.mp3 krotki.wav
fpcalc krotki.wav; echo $?                     # ERROR: Empty fingerprint, kod 2
```

Cisza daje odcisk z samych zer (`AAAA…`) — dowolne dwa ciche pliki, a także czyste tony, wyglądają
„identycznie”. Fragment 1,5 s nie daje odcisku wcale (kod 2), 3 s — krótki odcisk. Przed porównywaniem
odrzucaj odciski z długim ciągiem `A` i nagrania krótsze niż kilka sekund.

### Przepis 8. Wiele plików — jeden plik na wywołanie

```bash
fpcalc -json -length 30 utwor.mp3 krotki.wav inny.mp3     # tylko pierwszy wynik, potem błąd, kod 2
while IFS= read -r f; do
  if o=$(fpcalc -json "$f" 2>/dev/null); then jq -c --arg f "$f" '{plik: $f, duration, fingerprint}' <<<"$o"
  else echo "BLAD: $f" >&2; fi
done < lista.txt > odciski.jsonl
```

W wywołaniu z kilkoma plikami fpcalc nie podaje, który wynik jest z którego pliku, a na
`krotki.wav` przerwał pracę — `inny.mp3` nie został przetworzony. Bezpiecznie: pętla po jednym pliku,
nazwa dopisana przez `jq`, błędy na stderr.

### Przepis 9. Duplikaty w bibliotece (także przekodowane i przycięte)

```python
#!/usr/bin/env python3
"""duplikaty.py KATALOG [prog] - pary nagrań o podobnym odcisku."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROZSZ = (".mp3", ".flac", ".ogg", ".opus", ".m4a", ".wav", ".mp4", ".mkv")

def odcisk(p):
    w = subprocess.run(["fpcalc", "-raw", "-json", p], capture_output=True, text=True)
    return p, (json.loads(w.stdout)["fingerprint"] if w.returncode == 0 else None)

def zgodnosc(a, b, maks):
    best = 0.0
    for s in range(-maks, maks + 1):
        pary = [(a[i], b[i + s]) for i in range(len(a)) if 0 <= i + s < len(b)]
        if len(pary) >= 50:
            best = max(best, 1 - sum(bin(x ^ y).count("1") for x, y in pary) / (32 * len(pary)))
    return best

katalog, prog = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.85
pliki = sorted(os.path.join(r, f) for r, _, fs in os.walk(katalog) for f in fs if f.lower().endswith(ROZSZ))
with ThreadPoolExecutor(4) as pula:
    odciski = list(pula.map(odcisk, pliki))
for p, o in odciski:
    if o is None:
        print(f"POMINIETY (brak odcisku): {p}", file=sys.stderr)
dobre = [(p, o) for p, o in odciski if o]
for i in range(len(dobre)):
    for j in range(i + 1, len(dobre)):
        z = zgodnosc(dobre[i][1], dobre[j][1], 300)
        if z >= prog:
            print(f"{z:.3f}\t{dobre[i][0]}\t{dobre[j][0]}")
```

Wynik na katalogu z 8 plikami (oryginał, Opus, AAC, wersja od 30. s, fragment 1,5 s i trzy inne
utwory), 3,1 s: wszystkie 6 par czterech wersji tego samego utworu (zgodność 0,940–0,971), żadnej
fałszywej pary, `POMINIETY (brak odcisku): …/krotki.wav` na stderr. Porównanie każdej pary z ±300
przesunięciami rośnie kwadratowo z liczbą plików — przy setkach plików najpierw zgrupuj je po długości
(`duration` ± kilka sekund) albo porównuj z mniejszym `maks`. Nie usuwaj niczego automatycznie:
lista to kandydaci do przeglądu.

### Przepis 10. Odciski bloków dłuższego nagrania

```bash
fpcalc -chunk 30 -length 120 -json utwor.mp3 | jq -c '{timestamp, duration, dl: (.fingerprint|length)}'
fpcalc -chunk 30 -overlap -ts -length 90 utwor.mp3 | grep -E 'TIMESTAMP|DURATION'
```

Wynik: cztery bloki z `timestamp` 0, 30, 60, 90 i `duration` 30. Z `-overlap` bloki mają 32 s,
a `-ts` zamienia znacznik na czas UNIX chwili przetwarzania (np. `TIMESTAMP=1790682267.14`) — to tryb
dla strumieni na żywo, w plikach używaj `-json` bez `-ts`. Bloki pozwalają ustalić, który fragment
długiego nagrania (np. sesji) powtarza się w innym pliku.

### Przepis 11. Algorytmy i format dla bazy

```bash
for a in 1 2 3 4 5; do printf "alg $a: "; fpcalc -algorithm $a -length 30 -plain utwor.mp3 | cut -c1-24; done
fpcalc -raw -signed -plain -length 10 utwor.mp3 | cut -d, -f1-4
```

Wynik: prefiksy `AAAA`, `AQAA`, `AgAA`, `AwAA`, `BAAB` — odcisków z różnych algorytmów nie wolno
porównywać. Usługa AcoustID używa algorytmu 2 (domyślnego). `-signed` zmienia zapis `-raw` na liczby ze
znakiem (typ `int4` w bazie; pierwsze wartości tej próby były dodatnie, więc wyglądały tak samo).

### Przepis 12. Partia z równoległością

```bash
find "$M" -name '*.mp3' | head -40 > lista.txt
time (while IFS= read -r f; do fpcalc -json "$f" > /dev/null; done < lista.txt)          # 4,5 s
time (tr '\n' '\0' < lista.txt | xargs -0 -n1 -P4 fpcalc -json > /dev/null)            # 1,1 s
time (tr '\n' '\0' < lista.txt | xargs -0 -n1 -P4 fpcalc -length 0 -json > /dev/null)  # 1,7 s
```

`-n1` jest konieczne (jeden plik na proces — przepis 8). W prawdziwej partii zapisuj wynik z nazwą
pliku (pętla z przepisu 8 uruchomiona przez `xargs -P4 sh -c …` albo `ThreadPoolExecutor` jak w przepisie 9).

## 6. Integracja z innymi programami serwera

- **`ffmpeg`/`ffprobe`**: przygotowanie wariantów do prób, wycięcie fragmentu (`-ss`, `-t`) przed
  porównaniem, `ffprobe` do długości i kodeka — długość pomaga wstępnie grupować kandydatów.
- **`beet`** (beets 2.14.1, wtyczki: `musicbrainz`): katalogowanie i znaczniki. Wtyczka `chroma`
  (odciski AcoustID w beets) wymaga modułu `acoustid` (pyacoustid), którego w środowisku
  `/danaco-nexus/danaco-programs/dzwiek/beets/srodowisko` nie ma (`ModuleNotFoundError: No module named 'acoustid'`).
  Duplikaty wykrywaj przepisem 9, a wynik przenieś do beets ręcznie.
- **AcoustID**: odcisk z `fpcalc -json` (algorytm 2) i `duration` to dane do zapytania
  `api.acoustid.org` — wymaga klucza aplikacji i sieci; na serwerze niesprawdzone.
- **`python-dzwiek`** (librosa, pyloudnorm): gdy fpcalc zawodzi (krótkie efekty, cisza) albo potrzebna
  jest analiza muzyczna, nie tożsamość.
- **`sha256sum`**: najpierw bajtowe kopie (tanie), potem fpcalc dla reszty.
- **`jq`**: obróbka `-json` i list odcisków (`odciski.jsonl`).
- `bramka` nie dotyczy (to nie jest narzędzie do kodu).

## 7. Wydajność

| Pomiar (29.09.2026, load average ≈ 27) | Wynik |
|---|---|
| jeden utwór 220 s, `-length 120` | 0,13–0,15 s |
| 40 utworów po kolei | 4,5 s (ok. 0,11 s na plik) |
| 40 utworów, `xargs -P4` | 1,1 s; z `-length 0` (całe pliki) 1,7 s |
| `duplikaty.py` na 8 plikach (28 par, ±300 przesunięć) | 3,1 s — koszt rośnie kwadratowo z liczbą plików |

- Dekodowanie i odcisk to ułamek sekundy na plik; przy dużych bibliotekach wąskim gardłem jest
  porównywanie par, nie fpcalc. Zapisz odciski raz (`odciski.jsonl`) i porównuj z pliku.
- Ograniczenie `-length 30` skraca odcisk cztery razy, ale zmniejsza wspólny fragment przy
  przesuniętych kopiach — do duplikatów zostań przy 120 s.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Przekodowane kopie nie są wykrywane jako duplikaty | porównanie skompresowanego `-plain` | zgodność bitów surowych odcisków (przepisy 3, 9) |
| `ERROR: Empty fingerprint`, kod 2 | nagranie za krótkie (1,5 s w próbie) | pomiń plik; odciski mają sens od kilku sekund |
| Wszystkie ciche pliki „identyczne” | odcisk ciszy/czystych tonów to same zera (`AAAA…`) | odrzucaj takie odciski przed porównaniem |
| Przy kilku plikach wyniki bez nazw, część plików pominięta | fpcalc nie wypisuje nazw i przerywa na pierwszym błędzie | jeden plik na wywołanie (przepis 8), `xargs -n1` |
| Zgodność ok. 0,5 dla przyciętej kopii | przesunięcie większe niż zakres `maks` albo brak wspólnego fragmentu w 120 s | większe `maks`, `-length 0` (przepisy 4–5) |
| Odciski „nie pasują” mimo tego samego utworu | różne `-algorithm` | zawsze ten sam algorytm (prefiks `AQ…` = 2) |
| `-ts` daje dziwne czasy | znacznik to czas UNIX przetwarzania, nie pozycja w pliku | w plikach `-json` z polem `timestamp` bez `-ts` |
| `beet … chroma` nie działa | brak modułu `acoustid` w środowisku beets | fpcalc + własny skrypt (przepis 9) |

## 9. Checklista

- [ ] Kopie bajtowe odsiane wcześniej `sha256sum`; fpcalc dla reszty.
- [ ] Jeden plik na wywołanie fpcalc, nazwa pliku zapisana obok odcisku, błędy obsłużone (kod 2).
- [ ] Porównanie na surowych odciskach (`-raw`) z przesunięciem, próg ok. 0,85 sprawdzony na własnych danych.
- [ ] Odrzucone odciski ciszy (`AAAA…`) i nagrania kilkusekundowe.
- [ ] Ten sam algorytm (domyślny 2) i ta sama długość analizy we wszystkich odciskach.
- [ ] Odciski zapisane raz (plik JSONL w projekcie lub `$TMPDIR`), porównania z pliku.
- [ ] Wynik to lista kandydatów do przeglądu — nic nie jest usuwane automatycznie.
- [ ] Oryginały w `/danaco-nexus/danaco-programs/zasoby` tylko do odczytu; próby w `$TMPDIR`.

## 10. Ścieżka nauki

1. **Odcisk.** Przepis 1: tekst i JSON jednego utworu; porównaj `DURATION` z `ffprobe`; policz długość
   odcisku `-raw` dla `-length 30`, `120` i `0` (przepis 5).
2. **Co zmienia odcisk.** Przepis 2: cztery przekodowania i sprawdzenie, który daje identyczny
   `-plain`. Wniosek: porównanie tekstowe tylko dla dokładnych kopii dźwięku.
3. **Podobieństwo.** Przepisy 3–4: skrypt `porownaj.py`, zgodność dla kopii i dla innego utworu,
   przesunięcie przyciętej kopii przeliczone na sekundy.
4. **Granice metody.** Przepisy 6–7 i 11: dźwięk z filmu, cisza, krótki fragment, algorytmy.
5. **Biblioteka.** Przepisy 8, 9 i 12: bezpieczna pętla po plikach, zapis odcisków do JSONL,
   `duplikaty.py` na katalogu z celowo podrzuconymi kopiami; zmierz czas i zastanów się nad
   wstępnym grupowaniem po długości przy tysiącach plików.
6. **Zaawansowane.** Bloki `-chunk` do szukania powtarzających się fragmentów w długich nagraniach
   (przepis 10); format `-signed` do bazy danych; przygotowanie zapytania AcoustID (klucz API, sieć —
   poza serwerem albo po zgodzie właściciela).

## 11. Licencja

Chromaprint/fpcalc — licencja MIT (Expat) według `/usr/share/doc/libchromaprint-tools/copyright`
(dołączone biblioteki kissfft i googletest — BSD-3-clause). Odciski wysyłane do AcoustID podlegają
warunkom tej usługi. Muzyka z `/danaco-nexus/danaco-programs/zasoby/media/muzyka/incompetech-kevin-macleod` —
CC BY 4.0 (plik `ATRYBUCJA.md` w tym katalogu; przy publikacji podaj autora).
