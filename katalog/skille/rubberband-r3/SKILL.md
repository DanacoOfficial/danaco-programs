---
name: rubberband-r3
description: "Zmienia tempo i wysokość nagrania niezależnie od siebie silnikiem R3 biblioteki Rubber Band 4.0.0 (najwyższa jakość; alias rubberband = ten sam program z szybszym silnikiem R2): rozciąganie do dokładnej długości w sekundach (-D), tempo ×X (-T), transpozycja o półtony z zachowaniem barwy głosu (-p, -F), mapa czasu (-M), lepszy środek stereo (--centre-focus). Używaj zawsze, gdy pada: dopasuj podkład albo lektora z muzyką do długości ujęcia, przyspiesz lub zwolnij muzykę bez efektu wiewiórki, transponuj podkład o półtony, podnieś głos bez zmiany tempa, zwolnij dźwięk do slow motion. Samą mowę bez podkładu lepiej przyspiesza ffmpeg atempo, efekt LV2 rubberband w łańcuchu daje lv2apply, zmianę barwy głosu python-glos-konwersja."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0530
  program: rubberband-r3
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "4.0.0"
---

# rubberband-r3

Rubber Band zmienia tempo i wysokość dźwięku w dziedzinie częstotliwości, każde niezależnie. `rubberband-r3`
domyślnie używa silnika R3 (dokładniejszy, ok. 3–4 razy wolniejszy od R2, ale wciąż wielokrotnie szybszy niż
czas rzeczywisty). Działa na CPU, bez modeli i sieci.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rubberband-r3` → `/usr/bin/rubberband-r3` (pakiet `rubberband-cli`), wersja 4.0.0 |
| alias | `rubberband` → `/usr/bin/rubberband`: ten sam program, domyślnie silnik R2 (`-2`) |
| wejście / wyjście | WAV, FLAC, AIFF i inne formaty libsndfile; format, częstotliwość i liczba kanałów wyniku jak wejście |
| komunikaty | `Using time ratio …` i postęp idą na stderr; `-q` ucisza postęp |
| kody wyjścia | 0 sukces; 1 błąd pliku (`ERROR: Failed to open input file`); 2 brak opcji czasu lub wysokości |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| przyspieszenie lub zwolnienie samej mowy (lektor bez podkładu) | `ffmpeg -af atempo=X` — wyższa jakość na mowie |
| zmiana barwy lub tożsamości głosu | `python-glos-konwersja` |
| zmiana wysokości jako efekt LV2 w łańcuchu | `lv2apply` z rubberband.lv2 |
| przycięcie, zapętlenie, cisza, konwersja | `sox`, `ffmpeg` |
| tempo i takty utworu przed rozciągnięciem | `python-dzwiek` (beat_this, essentia) |

Pomiary uzasadniające ten podział (Audiobox PQ, WER, F0): `references/pomiary-jakosci.md`.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-D S` | długość wyniku dokładnie S sekund |
| `-T X` / `-T X:Y` | tempo ×X (2 = dwa razy szybciej) / z tempa X na Y |
| `-t X` | długość ×X (2 = dwa razy dłużej) |
| `-p N` / `-f X` | wysokość o N półtonów (ułamki dozwolone) / częstotliwość ×X |
| `-F` | zachowanie formantów (barwy) przy zmianie wysokości — dla głosu zawsze |
| `-3` / `-2` | silnik R3 (domyślny dla `rubberband-r3`) / R2 (domyślny dla `rubberband`) |
| `--centre-focus` | lepsza ostrość środka stereo (wokal, lektor w miksie) |
| `-M PLIK` | mapa czasu: wiersze `próbka_źródła próbka_wyniku`; wymaga też `-t`, `-T` albo `-D` |
| `--pitchmap PLIK` | zmienna wysokość; włącza tryb czasu rzeczywistego, długość nie jest dokładna |
| `-q` | bez paska postępu |
| `-H` | pełna pomoc z opcjami strojenia R2 (`-c 0–6` ostrość transjentów i inne) |

## Przepisy

### Dokładna długość w sekundach

```bash przepis
sox -n -r 48000 -c 1 -b 16 ton.wav synth 4 sine 440 vol 0.5
rubberband-r3 -q -D 3 ton.wav krotszy.wav 2>/dev/null
soxi -D krotszy.wav
# oczekiwane: 3.000000
```

### Transpozycja o oktawę bez zmiany długości

```bash przepis
sox -n -r 48000 -c 1 -b 16 ton.wav synth 4 sine 440 vol 0.5
rubberband-r3 -q -p 12 ton.wav wyzej.wav 2>/dev/null
sox wyzej.wav -n stat 2>&1 | awk '/Rough/ {print ($3 > 860 && $3 < 900) ? "okolo-880-Hz" : $3}'
soxi -D wyzej.wav
# oczekiwane: okolo-880-Hz
# oczekiwane: 4.000000
```

Dla głosu dodaj `-F`: bez niego formanty przesuwają się razem z wysokością i głos brzmi jak „mniejsza krtań”.

### Podkład stereo do długości montażu z zachowaniem formatu

```bash przepis
sox -n -r 48000 -c 2 -b 24 podklad.wav synth 2 sine 300 sine 500
rubberband-r3 -q --centre-focus -T 1.25 podklad.wav szybciej.wav 2>/dev/null
echo "kanaly=$(soxi -c szybciej.wav) bity=$(soxi -b szybciej.wav) dlugosc=$(soxi -D szybciej.wav)"
# oczekiwane: kanaly=2 bity=24 dlugosc=1.600000
```

Zmiana tempa muzyki zmienia BPM (120 × 1,1 = 132). Gdy montaż jest „na rytm”, przelicz uderzenia albo tnij
na granicy taktu zamiast rozciągać.

### Mapa czasu: zwolnij tylko początek

```bash przepis
sox -n -r 48000 -c 1 -b 16 ton.wav synth 4 sine 440 vol 0.5
printf '48000 72000\n' > mapa.txt
rubberband-r3 -q -D 5 -M mapa.txt ton.wav mapa.wav 2>/dev/null
soxi -D mapa.wav
# oczekiwane: 5.000000
```

Pierwsza sekunda źródła trwa w wyniku 1,5 s, reszta jest rozciągnięta tak, by całość miała 5 s. Nie zaczynaj
mapy od wiersza `0 0` — program wypisuje wtedy ostrzeżenie `NaN or Inf presented for time ratio` i ignoruje
fragment.

### R2 (alias rubberband) do szybkiej wersji roboczej

```bash przepis
sox -n -r 48000 -c 1 -b 16 ton.wav synth 4 sine 440 vol 0.5
rubberband -q -T 2 ton.wav r2.wav 2> log.txt
grep -o 'time ratio 0.5' log.txt
soxi -D r2.wav
# oczekiwane: time ratio 0.5
# oczekiwane: 2.000000
```

### Błędy w skrypcie

```bash przepis
sox -n -r 48000 -c 1 -b 16 ton.wav synth 1 sine 440
k=0; rubberband-r3 -q ton.wav x.wav > /dev/null 2>&1 || k=$?; echo "bez-opcji=$k"
k=0; rubberband-r3 -q -t 2 brak.wav x.wav > /dev/null 2>&1 || k=$?; echo "brak-pliku=$k"
# oczekiwane: bez-opcji=2
# oczekiwane: brak-pliku=1
```

## Procedura: lektor z podkładem do długości ujęcia

1. Zmierz długości: `ffprobe -v error -show_entries format=duration -of csv=p=0 ujecie.mp4` i to samo dla dźwięku.
2. Policz współczynnik. Do ±15% zmiana jest niezauważalna, ±15–25% słyszalna; powyżej skróć tekst albo
   wygeneruj lektora ponownie.
3. Sama mowa: `ffmpeg -i lektor.wav -af atempo=X wynik.wav`. Mowa z podkładem albo muzyka:
   `rubberband-r3 -q -D SEKUNDY we.wav wynik.wav`.
4. Sprawdź długość (`soxi -D`) i odsłuchaj transjenty (perkusja, spółgłoski „t”, „k”) — tam słychać rozmycie.
5. Dopiero potem normalizacja głośności (`ffmpeg-normalize`) i montaż.

## Pułapki

- Rubberband na samej mowie daje „metaliczną” barwę — tam `atempo`.
- `--pitchmap` przełącza w tryb czasu rzeczywistego: długość wyniku nie jest dokładna, sprawdź `soxi -D`.
- Transpozycja muzyki o więcej niż ±3 półtony słyszalnie zmienia charakter instrumentów.
- MP3 na wejściu bywa czytane przez libsndfile, ale do obróbki trzymaj WAV albo FLAC.
- W pętlach wielu długich plików przetwarzaj je po kolei; R3 zajmuje pełny rdzeń.

## Pliki paczki

- `references/pomiary-jakosci.md` — sięgnij, gdy wybierasz między R3, R2 i `ffmpeg atempo` albo oceniasz spadek jakości po obróbce (Audiobox PQ, WER, F0, środek widma).

## Aliasy

`rubberband` — to samo narzędzie z domyślnym silnikiem R2 (`-2`); szybsze, na muzyce porównywalne z R3, na mowie
gorsze. Opcje identyczne; `rubberband -3` działa jak `rubberband-r3`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rubberband-r3` · danaco-id-0530 · plik `SKILL.md`
