---
skill: lv2apply
danaco-id: danaco-id-0509
program: lv2apply
plik: references/effect-recipes.md
temat: "Przepisy efektów lv2apply: lv2ls lv2info, LV2_PATH, kompresor darc, rubberband zmiana wysokości, łańcuch, kanały mono stereo, pomiar wyniku"
---

# Przepisy efektów i obsługa wtyczek w lv2apply

## Kiedy czytać ten plik

Czytaj go, gdy szukasz wtyczki i jej parametrów, gdy nakładasz kompresor, pogłos lub zmianę wysokości głosu, gdy budujesz łańcuch kilku efektów albo gdy mierzysz wynik
przetwarzania. Wybór wtyczek według zgodności opisuje `references/plugin-compatibility.md`.

## Składnia

```
lv2apply [OPCJE] URI_WTYCZKI
  -i PLIK_WEJSCIOWY
  -o PLIK_WYJSCIOWY
  -c SYMBOL WARTOSC
```

URI wtyczki podajesz na końcu polecenia, a flagi `-i`, `-o` i `-c` przed nim. Każdy parametr ma osobną parę `-c SYMBOL WARTOSC`. Opcji `--version` w praktyce nie
używaj do potwierdzenia wersji: sam `lv2apply --help` potwierdza obecność programu.

## Szukanie wtyczki i parametrów

| Potrzeba | Polecenie |
|---|---|
| lista URI wszystkich widocznych wtyczek | `lv2ls` |
| lista nazw wtyczek | `lv2ls -n` |
| opis wtyczki: porty, symbole, zakresy | `lv2info URI` |
| symbole i zakresy parametrów | `lv2info URI \| grep -E 'Symbol\|Minimum\|Maximum'` |

Nazwa po `-c` musi dokładnie odpowiadać polu `Symbol:` z wyniku `lv2info`, a nie nazwie wyświetlanej (`Name:`). Symbole są wrażliwe na wielkość liter: x42 `darc`
ma `Ratio`, nie `ratio`, a `ratio` daje `error: Unknown port 'ratio'`.

## LV2_PATH

`lv2apply` i `lv2ls` szukają wtyczek przez zmienną `LV2_PATH`. Na tym serwerze wtyczki systemowe (`/usr/lib/lv2`, `/usr/lib/x86_64-linux-gnu/lv2`) są widoczne
bez ustawiania zmiennej. Dla wtyczek z innych katalogów, na przykład bundla `rubberband.lv2` dostarczanego z pakietem Shotcut, ustaw zmienną na czas jednego polecenia:

```bash
LV2_PATH="/danaco-nexus/danaco-programs/video/shotcut/program/app/usr/bin/lib/lv2" lv2ls
```

Położenie pakietów `.lv2` sprawdzaj poleceniem `find /danaco-nexus/danaco-programs -maxdepth 5 -iname '*.lv2' -type d`, bo numer wersji w ścieżce może się zmienić po aktualizacji.

## Kompresor x42 darc

```bash
lv2apply -i wejscie.wav -o cichszy.wav -c inputgain -6 'http://gareus.org/oss/lv2/darc#mono'
lv2apply -i lektor.wav -o lektor-komp.wav -c threshold -20 'http://gareus.org/oss/lv2/darc#mono'
```

Wersja `#mono` wymaga pliku jednokanałowego, wariant `#stereo` dwukanałowego. Parametr `inputgain` (dB, zakres -10 do +30, domyślnie 0) działa jak przedwzmocnienie.
Pomiar: `inputgain -6` obniżył średnią głośność z -6,0 do -11,9 dB, a szczyt tylko z -3,0 do -3,4 dB, bo `darc` jest kompresorem z obwiednią (atak domyślnie 10 ms), a nie
statycznym wzmacniaczem. Do czystego, liniowego wzmocnienia użyj `ffmpeg -af volume=-6dB`.

## Zmiana wysokości głosu: rubberband.lv2

```bash
LV2_PATH="/danaco-nexus/danaco-programs/video/shotcut/program/app/usr/bin/lib/lv2" \
  lv2apply -i wejscie.wav -o wyzej.wav -c semitones 12 'http://breakfastquay.com/rdf/lv2-rubberband#mono'
```

Wysokość zmienia się niezależnie od tempa, więc długość pliku pozostaje taka sama. Warianty URI: `#mono`, `#stereo` (wysoka jakość), `#r3mono` i `#r3stereo` (silnik R3,
jeszcze wyższa jakość), `#livemono` i `#livestereo` (niższe opóźnienie). Parametry: `cents`, `semitones`, `octaves`, `crispness`, `formant`, `wetdry`; podawaj tylko te,
które chcesz zmienić względem wartości domyślnych z `lv2info`.

## Pogłos Calf

Pogłos Calf Reverb nakłada się na plik, ale wynik ma długość wejścia i nie dokłada ogona po końcu nagrania. Przed efektem dodaj ciszę:

```bash
sox we.wav wy.wav pad 0 2
```

## Łańcuch efektów

`lv2apply` nakłada jedną wtyczkę na wywołanie. Łańcuch zbuduj z kilku wywołań przez pliki pośrednie w `$TMPDIR`:

```bash
lv2apply -i we.wav -o krok1.wav -c inputgain -6 'http://gareus.org/oss/lv2/darc#mono'
LV2_PATH="/danaco-nexus/danaco-programs/video/shotcut/program/app/usr/bin/lib/lv2" \
  lv2apply -i krok1.wav -o krok2.wav -c semitones -2 'http://breakfastquay.com/rdf/lv2-rubberband#mono'
```

Zmienna `LV2_PATH` jest odczytywana przy każdym starcie, więc kolejne efekty mogą pochodzić z różnych bundli. Pliki pośrednie usuń po pracy.

## Kanały

Liczba kanałów pliku musi pasować do wariantu wtyczki. Sprawdź ją i w razie potrzeby przekonwertuj:

```bash
ffprobe -v error -show_entries stream=channels -of default=noprint_wrappers=1 plik.wav
ffmpeg -i stereo.wav -ac 1 mono.wav -y
```

Niedopasowanie kanałów daje błąd inicjalizacji portu, nie zawsze z czytelnym komunikatem.

## Pomiar wyniku

```bash
soxi -D wynik.wav
ffmpeg -i wynik.wav -af volumedetect -f null - 2>&1 | grep volume
```

Sprawdź długość (czy wtyczka niczego nie ucięła ani nie wydłużyła) oraz poziom głośności przed i po. Sam brak błędu nie dowodzi, że efekt zmienił dźwięk tak, jak
oczekiwano. Po kompresji wykonaj limiter albo normalizację, bo kompresja z podbiciem może podnieść true peak powyżej 0 dBTP.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lv2apply` · danaco-id-0509 · plik `references/effect-recipes.md`
