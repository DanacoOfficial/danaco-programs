---
name: aubio
description: "aubio analizuje dźwięk na niskim poziomie: wykrywa początki dźwięków (onset), tempo w BPM i uderzenia (beat), wysokość dźwięku w Hz, MIDI lub centach, transkrybuje proste melodie jednogłosowe do nut, znajduje przejścia cisza-hałas i liczy współczynniki MFCC, a aubiocut tnie plik w wykrytych punktach. Sięgaj po ten skill przy zleceniach: tempo BPM utworu, momenty uderzeń do cięć montażu w rytm muzyki, dobór podkładu do tempa materiału, wysokość dźwięku, prosta transkrypcja melodii, lista znaczników czasu z analizy audio. Wszystko liczy lokalnie na procesorze w ułamku sekundy. Rozdzielanie na wokal, bas i perkusję to demucs, analiza w kodzie Pythona razem z miksem to python-dzwiek, opis stylu i tonacji utworu to acestep-ace-understand."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program aubio: GPL-3.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie aubio; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0482
  program: aubio
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "0.4.9 (apt aubio-tools)"
---

# aubio — onset, tempo, uderzenia, wysokość dźwięku i cięcie w rytm

## 1. Do czego służy i kiedy go użyć

`aubio` to zestaw małych analiz sygnału audio. Każda to osobny, szybki algorytm, a nie model uczenia maszynowego, więc
działa na procesorze w ułamku sekundy i daje liczby gotowe do dalszego przetwarzania: znaczniki czasu, herce, numery MIDI.
Program analizuje dźwięk, ale go nie generuje ani nie przetwarza. Wyjątkiem jest `aubiocut`, który fizycznie tnie plik.

Użyj `aubio`, gdy zlecenie brzmi:

- jakie jest tempo (BPM) tego utworu;
- gdzie wypadają uderzenia do cięć montażu wideo w rytm muzyki;
- jaką tempo ma podkład, który pasuje do materiału klienta;
- jaka jest wysokość dźwięku (Hz, nuta MIDI);
- zapisz prostą melodię jednogłosową jako nuty;
- znajdź moment przejścia z ciszy do dźwięku albo pociętą ścieżkę na wycinki w punktach wykrycia;
- policz cechy MFCC do porównania barwy dźwięku.

## 2. Kiedy inny program

| Potrzeba | Program |
|---|---|
| rozdzielenie nagrania na wokal, bas, perkusję | `demucs` |
| analiza w kodzie Pythona razem z miksem (librosa, beat_this) | `python-dzwiek` |
| opis stylu i tonacji utworu | `acestep-ace-understand` |
| automatyczne wycinanie ciszy z nagrania | `auto-editor` |
| konwersja i obróbka plików audio | `sox`, `ffmpeg` |
| transkrypcja muzyki wielogłosowej | poza zakresem `aubio` (`notes` działa tylko jednogłosowo) |

## 3. Instalacja, ścieżki i wersje

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/aubio` |
| wersja | 0.4.9 (apt aubio-tools) |
| polecenia pakietu | `aubiocut`, `aubiomfcc`, `aubionotes`, `aubioonset`, `aubiopitch`, `aubioquiet`, `aubiotrack` |
| wejście | WAV zawsze; inne formaty najpierw zamień na WAV |
| praca | lokalnie na procesorze, bez sieci i bez modeli AI |

Pakiet ma dwa interfejsy tego samego silnika: nowszy `aubio PODKOMENDA` i starsze osobne programy z własną składnią flag.
Ten skill opisuje nowszy. Wyjątek to cięcie plików: robi je wyłącznie `aubiocut`.

## 4. Podkomendy w skrócie

| Podkomenda | Wynik |
|---|---|
| `aubio onset PLIK` | znaczniki początków dźwięków w sekundach, po jednym w wierszu |
| `aubio tempo PLIK` | jedna liczba, na przykład `120.74 bpm (uncertain)` |
| `aubio beat PLIK` | znaczniki uderzeń; pierwsze sekundy mogą ich nie mieć (rozruch) |
| `aubio pitch PLIK` | czas i wysokość dźwięku w kolejnych ramkach |
| `aubio notes PLIK` | nuty jednogłosowe: numer MIDI, początek, koniec |
| `aubio quiet PLIK` | znacznik `NOISY: CZAS` przy przejściu z ciszy do dźwięku |
| `aubio mfcc PLIK` | 13 współczynników MFCC na ramkę |
| `aubio melbands PLIK` | 40 energii w pasmach melowych na ramkę |
| `aubiocut -c -i PLIK -o KATALOG` | wycinki zapisane do plików |

Plik można podać po `-i` albo jako argument pozycyjny, oba sposoby działają tak samo. Pełne opcje, metody i format wyjścia:
`references/opcje-podkomend.md`.

## 5. Najważniejsze opcje

| Opcja | Podkomendy | Znaczenie |
|---|---|---|
| `-m`, `--method` | onset, pitch | metoda algorytmu (domyślna na początek) |
| `-t`, `--threshold` | onset, aubiocut | czułość; niższy próg daje więcej wykryć |
| `-s`, `--silence` | onset, quiet | próg ciszy w dB |
| `-u`, `--pitch-unit` | pitch | `Hz`, `midi`, `bin`, `cent` |
| `-O` | aubiocut | metoda onsetu (odpowiednik `-m` w `aubio onset`) |
| `-c`, `--cut` | aubiocut | zapisuje wycinki; bez niej tylko wypisuje znaczniki |

## 6. Procedura: tempo i uderzenia pod montaż w rytm

1. Zamień ścieżkę dźwiękową na WAV, jeśli jest w innym formacie.
2. Zbierz uderzenia z pełnego utworu: `aubio beat utwor.wav > uderzenia.txt`. Krótki fragment daje niepewny wynik.
3. Policz tempo z mediany odstępów: `python3 $SKILL_DIR/scripts/tempo-z-uderzen.py uderzenia.txt`. Sprawdź pomyłkę o czynnik 2.
4. Zrób kontrolę odsłuchową: `python-dzwiek $SKILL_DIR/scripts/klik.py utwor.wav uderzenia.txt kontrola.wav`.
5. Wyznacz odcinki cięć: `python3 $SKILL_DIR/scripts/odcinki-z-znacznikow.py uderzenia.txt`.
6. Przekaż odcinki programowi do montażu wideo.
7. W raporcie podaj tempo, liczbę uderzeń, rozrzut odstępów i wynik odsłuchu.

Do cięć montażowych bierz uderzenia (`beat`), nie onsety. Onsety reagują na każdy dźwięk, także na hi-hat.

## 7. Przepisy

Przepisy uruchamiane tworzą materiał testowy skryptem `scripts/material-testowy.sh` (programem `sox`): osiem kliknięć co 0,5 s,
ton 440 Hz, trzy nuty C4-E4-G4 i plik z sekundą ciszy oraz sekundą głośnego dźwięku. Wartości oczekiwane pochodzą z prób na serwerze
z 28 września 2026 (aubio 0.4.9).

**Przepis 1. Wersja programu**

```bash przepis
aubio --version
# oczekiwane: aubio version 0.4.9
```

**Przepis 2. Materiał testowy powstaje skryptem**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh
for plik in klikniecia ton440 melodia cichy_glosny; do test -s "$plik.wav" && echo "ok-$plik"; done
# oczekiwane: ok-klikniecia
# oczekiwane: ok-ton440
# oczekiwane: ok-melodia
# oczekiwane: ok-cichy_glosny
```

**Przepis 3. Początki dźwięków**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio onset klikniecia.wav
# oczekiwane: 0.492336
# oczekiwane: 3.493401
```

Plik ma osiem kliknięć, a wynik osiem znaczników w odstępach około 0,5 s.

**Przepis 4. Ta sama analiza inną metodą i progiem**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio onset -m hfc -t 0.3 klikniecia.wav
# oczekiwane: 0.492109
# oczekiwane: 3.493175
```

**Przepis 5. Tempo**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio tempo klikniecia.wav
aubio tempo -i klikniecia.wav
# oczekiwane: 120.7
# oczekiwane: bpm
```

Zaprojektowane tempo to 120 BPM (osiem kliknięć w czterech sekundach). Napis `(uncertain)` oznacza niską pewność estymacji
na krótkim materiale, a nie błąd.

**Przepis 6. Uderzenia i faza rozruchu**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio beat klikniecia.wav
# oczekiwane: 1.508458
# oczekiwane: 3.496190
```

Pierwszy znacznik pojawia się po około 1,5 s: algorytm śledzenia potrzebuje kilku cykli na rozruch.

**Przepis 7. Wysokość dźwięku, metoda domyślna**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio pitch ton440.wav
# oczekiwane: 463.751678
# oczekiwane: 440.760803
```

**Przepis 8. Wysokość dźwięku, metoda yin i wartość odstająca**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio pitch -m yin ton440.wav
# oczekiwane: 88200.000000
# oczekiwane: 441.804871
```

Wartość 88200 w czwartej ramce to dwukrotność częstotliwości próbkowania pliku (44100 Hz), czyli artefakt metody `yin`
przy braku pewnego kandydata. Odrzucaj kilka pierwszych ramek.

**Przepis 9. Wysokość dźwięku w jednostkach MIDI**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio pitch -u midi ton440.wav
# oczekiwane: 69.910187
```

Ton ustabilizował się przy około 69,07, a numer MIDI 69 to A4, czyli 440 Hz.

**Przepis 10. Transkrypcja melodii jednogłosowej**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio notes melodia.wav
# oczekiwane: 60.000000
# oczekiwane: 64.000000
# oczekiwane: 67.000000
```

Trzy nuty (C4, E4, G4) rozpoznane z dokładnymi numerami MIDI.

**Przepis 11. Przejście z ciszy do dźwięku, kalibracja progu**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio quiet -s -20 cichy_glosny.wav
aubio quiet -s -30 cichy_glosny.wav
# oczekiwane: NOISY: 0.998458
# oczekiwane: NOISY: 0.000000
```

Próg -20 dB trafił w granicę zaprojektowaną na 1,0 s. Próg -30 dB uznał cały plik za głośny. Próg zawsze kalibruj na materiale
reprezentatywnym dla zlecenia.

**Przepis 12. Współczynniki MFCC**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio mfcc ton440.wav
# oczekiwane: -11.94
```

**Przepis 13. Energie w pasmach melowych**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio melbands ton440.wav > melbands.txt
test -s melbands.txt && echo wynik-niepusty
# oczekiwane: wynik-niepusty
```

**Przepis 14. Cięcie wymaga flagi -c**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
mkdir bez-c z-c
aubiocut -i klikniecia.wav -o bez-c 2>&1
echo bez-c=$(find bez-c -name '*.wav' | wc -l)
aubiocut -c -i klikniecia.wav -o z-c 2>&1
echo z-c=$(find z-c -name '*.wav' | wc -l)
# oczekiwane: found 8 timestamps
# oczekiwane: bez-c=0
# oczekiwane: created 8 slices
# oczekiwane: z-c=8
```

Bez `-c` program wypisuje znaczniki i kończy bez błędu, a katalog wyjściowy zostaje pusty. Po cięciu zawsze sprawdzaj pliki na dysku.

**Przepis 15. Pomyłka flagi między interfejsami**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio onset -O hfc klikniecia.wav 2>&1; echo kod=$?
# oczekiwane: unrecognized arguments
# oczekiwane: kod=2
```

Metodę wybiera `-m` w `aubio onset` i `aubio pitch`, a `-O` w `aubiocut`. Błąd obejmuje całą dalszą część polecenia, także nazwę pliku.

**Przepis 16. Tempo z mediany odstępów między uderzeniami**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio beat klikniecia.wav > uderzenia.txt
python3 $SKILL_DIR/scripts/tempo-z-uderzen.py uderzenia.txt
# oczekiwane: uderzenia: 5
# oczekiwane: tempo: 120.6 BPM
# oczekiwane: sprawdź pomyłkę o czynnik 2: 60.3 lub 241.3 BPM
```

**Przepis 17. Za mało uderzeń, żeby ocenić tempo**

```bash przepis
printf '%s\n' 1.0 2.0 > uderzenia.txt
python3 $SKILL_DIR/scripts/tempo-z-uderzen.py uderzenia.txt 2>&1; echo kod=$?
# oczekiwane: za mało uderzeń do oceny tempa: 2
# oczekiwane: kod=1
```

**Przepis 18. Odcinki co drugi znacznik z odcinkiem do końca materiału**

```bash przepis
printf '%s\n' 0.0 0.5 1.0 1.5 2.0 > znaczniki.txt
python3 $SKILL_DIR/scripts/odcinki-z-znacznikow.py znaczniki.txt --co 2 --dlugosc 3
# opcja-spoza-pomocy: --co — scripts/odcinki-z-znacznikow.py (argparse, co N-ty znacznik)
# opcja-spoza-pomocy: --dlugosc — scripts/odcinki-z-znacznikow.py (argparse, długość materiału w sekundach)
# oczekiwane: 0.000 1.000
# oczekiwane: 1.000 2.000
# oczekiwane: 2.000 3.000
```

**Przepis 19. Znaczniki czasu muszą rosnąć**

```bash przepis
printf '%s\n' 1.0 0.5 > znaczniki.txt
python3 $SKILL_DIR/scripts/odcinki-z-znacznikow.py znaczniki.txt 2>&1; echo kod=$?
# oczekiwane: znaczniki czasu muszą rosnąć
# oczekiwane: kod=1
```

**Przepis 20. Kliknięcia nałożone na plik do kontroli odsłuchowej**

```bash przepis
sh $SKILL_DIR/scripts/material-testowy.sh > /dev/null
aubio beat klikniecia.wav > uderzenia.txt
python-dzwiek $SKILL_DIR/scripts/klik.py klikniecia.wav uderzenia.txt kontrola.wav
test -s kontrola.wav && echo plik-kontrolny
# oczekiwane: 5 kliknięć
# oczekiwane: plik-kontrolny
```

**Przepis 21. Uderzenia w utworze klienta**

```bash przepis-bez-uruchomienia
# powód: wymaga pliku utworu klienta, którego nie ma w katalogu przepisu
aubio beat utwor.wav > uderzenia.txt
python3 $SKILL_DIR/scripts/tempo-z-uderzen.py uderzenia.txt
```

## 8. Wzorzec: tempo wielu plików

Ilustracja, nie przepis paczki. Każdy plik analizuje się osobno, a wynik zbiera do jednej tabeli:

```bash
for plik in utwory/*.wav; do
    aubio beat "$plik" > uderzenia.txt
    printf '%s\t' "$plik"
    python3 "$SKILL_DIR/scripts/tempo-z-uderzen.py" uderzenia.txt | grep '^tempo:'
done
```

Przy masowym przetwarzaniu liczy się narzut startu interpretera Pythona na każde wywołanie, nie sama analiza. Plik poniżej
kilkunastu sekund daje niepewne tempo, więc takie pliki oznacz w raporcie.

## 9. Typowe błędy: objaw, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `aubiocut` kończy się bez błędu, katalog pusty | brak `-c` | dodaj `-c`, sprawdź zawartość katalogu |
| `unrecognized arguments` | flaga z innego interfejsu (`-O` w `aubio onset`) | użyj `-m` w `aubio onset` i `aubio pitch` |
| tempo z napisem `(uncertain)` | krótki materiał | analizuj cały utwór |
| tempo dwa razy za duże lub za małe | pomyłka o czynnik 2 | sprawdź połowę i podwojenie, potwierdź odsłuchem |
| brak uderzeń w pierwszych sekundach | rozruch algorytmu śledzenia | analizuj pełny utwór, uwzględnij rozruch |
| w `pitch` wartość 88200 | artefakt `yin` na początku | odrzuć kilka pierwszych ramek |
| za dużo wykryć w `onset` | zbyt niski próg lub hi-hat | podnieś `-t`, rozważ `beat` |
| `notes` zwraca przypadkowe nuty | akord lub materiał wielogłosowy | użyj materiału jednogłosowego |
| `quiet` zwraca 0.000000 | próg `-s` zbyt liberalny | skalibruj próg na próbce materiału |
| utwór nie jest WAV | `aubio` czyta WAV bezpiecznie | zamień na WAV programem `sox` lub `ffmpeg` |

## 10. Scenariusze zleceń

| Zlecenie | Działanie |
|---|---|
| „jakie jest tempo tego utworu” | `aubio beat`, `tempo-z-uderzen.py`, sprawdzenie czynnika 2 |
| „potnij wideo w rytm muzyki” | `aubio beat`, `odcinki-z-znacznikow.py`, kontrola odsłuchowa |
| „dobierz podkład do tego materiału” | tempo ścieżki referencyjnej, potem wybór podkładu o zbliżonym tempie |
| „jaka to wysokość dźwięku” | `aubio pitch -u Hz`, odrzucenie pierwszych ramek |
| „zapisz melodię jako nuty” | `aubio notes` tylko dla materiału jednogłosowego |
| „znajdź moment, gdy zaczyna się dźwięk po ciszy” | `aubio quiet -s PRÓG` z kalibracją |
| „potnij nagranie na wycinki” | `aubiocut -c`, sprawdzenie plików |
| „rozdziel wokal i perkusję” | `demucs` |

## 11. Czego nie robić

- Nie ufaj samemu tekstowi `created N slices` po cięciu: sprawdź pliki w katalogu wyjściowym.
- Nie przenoś flag między `aubio PODKOMENDA` a `aubiocut`: nazwy się różnią.
- Nie bierz pierwszej ramki `pitch` za reprezentatywną.
- Nie przyjmuj tempa z jednej komendy za fakt dla muzyki z rubato, w metrum trzy czwarte lub ze swingiem.
- Nie używaj `aubio notes` do akordów i polifonii.
- Nie tnij wideo w rytm na podstawie onsetów, jeśli utwór ma gęsty hi-hat: użyj uderzeń.
- Nie analizuj krótkiego fragmentu zamiast całego utworu, gdy wynik ma być miarodajny.

## 12. Weryfikacja wyniku

1. Dla `onset`, `beat` i `notes` policz zdarzenia i porównaj z oczekiwaną liczbą (znana liczba uderzeń w znanym takcie).
2. Dla `tempo` sprawdź napis `(uncertain)` i czynnik 2 (60–80 oraz 120–160 BPM).
3. Dla `pitch` i `mfcc` sprawdź, czy wartości mieszczą się w sensownym zakresie dla materiału (głos ludzki: 80–400 Hz).
4. Dla `aubiocut -c` wypisz zawartość katalogu wyjściowego i porównaj liczbę plików z `created N slices`.
5. Dla montażu w rytm wykonaj kontrolę odsłuchową: kliknięcia powinny wypadać na stopie lub werblu.
6. Raport zawiera polecenie, parametry (metoda, próg), wynik liczbowy i uwagi o pewności.

## 13. Odczyt wyników skryptów paczki

| Skrypt | Kod 0 | Kod różny od 0 |
|---|---|---|
| `material-testowy.sh` | pliki testowe zapisane w katalogu | 2: błędne argumenty; inny kod: błąd `sox` |
| `tempo-z-uderzen.py` | wypisane uderzenia, mediana, tempo i alternatywy | 1: za mało uderzeń lub znaczniki nie rosną |
| `odcinki-z-znacznikow.py` | wypisane pary początek koniec | 1: znaczniki nie rosną, zła długość lub za mało znaczników; 2: błędne argumenty |
| `klik.py` | zapisany plik z kliknięciami, wypisana liczba kliknięć | 1: błędne argumenty; inny kod: błąd czytania pliku |

## 14. Pytania, które padają najczęściej

**Czy to model AI?**
Nie. To klasyczne algorytmy sygnałowe: szybkie, deterministyczne, bez sieci.

**Który format pliku?**
WAV zawsze działa. Inne formaty zamień na WAV programem `sox` lub `ffmpeg`.

**Dlaczego `aubio beat` nie zwraca uderzeń na początku?**
Algorytm śledzenia potrzebuje kilku cykli na rozruch. W pliku czterosekundowym pierwszy znacznik pojawił się po 1,5 s.

**Jak zmienić jednostkę czasu w wyniku?**
Opcją `-T` (`samples`, `ms`, `seconds`), domyślnie sekundy.

**Czy mogę wyciąć fragmenty na uderzeniach?**
Tak: `aubiocut -c -b -i utwor.wav -o wycinki`. Po cięciu sprawdź pliki w katalogu.

**Czym się różni `mfcc` od `melbands`?**
`melbands` daje energie surowe, łatwe do interpretacji. `mfcc` dodaje transformatę kosinusową i służy jako wejście klasyfikatorów.

## 15. Wzór raportu z analizy

```text
Plik: utwor.wav, długość 3:05
Polecenie: aubio beat (metoda domyślna), aubio 0.4.9
Uderzenia: 371, rozrzut odstępów od 0.490 s do 0.512 s
Tempo: 120.6 BPM (mediana odstępów), alternatywy 60.3 i 241.3 BPM odrzucone odsłuchem
Kontrola odsłuchowa: kliknięcia na stopie i werblu
Uwagi: brak uderzeń w pierwszej sekundzie (rozruch algorytmu)
```

Liczby w przykładzie zastąp wartościami z analizy.

## 16. Łączenie z innymi programami

- `python-dzwiek`: analiza w kodzie Pythona (librosa, beat_this), kontrola odsłuchowa (`klik.py`), porównanie tempa.
- `sox`: konwersja do WAV i generowanie materiału testowego.
- `ffmpeg`: cięcie wideo w punktach wyznaczonych z uderzeń.
- `auto-editor`: wycinanie ciszy; `aubio quiet` i `aubio onset` dają surowe dane do własnej, dokładniejszej logiki.
- `demucs`: rozdzielenie ścieżek przed analizą, gdy tempo ma wynikać tylko z perkusji.
- `acestep-ace-understand`: opis stylu i tonacji utworu.

## 17. Licencja programu

`aubio` i `libaubio` mają licencję GPL-3.0. Wywoływanie programu jako osobnego procesu wiersza poleceń nie nakłada GPL na projekt,
który korzysta z jego wyniku. Linkowanie `libaubio` bezpośrednio z własnym programem, na przykład przez wiązania Pythona,
podlega warunkom GPL-3.0 i wymaga odrębnej analizy przed użyciem w zamkniętym produkcie dystrybuowanym klientowi.

## 18. Pliki paczki

- `references/opcje-podkomend.md` — sięgnij, gdy trzeba dostroić analizę (próg, metoda onsetu lub wysokości, jednostki), zrozumieć format wyjścia podkomend albo uniknąć pomyłki flag między `aubio` a `aubiocut`.
- `references/muzyka-i-montaz-na-rytm.md` — sięgnij przy analizie prawdziwej muzyki, ocenie wiarygodności tempa i przy montażu wideo w rytm; zawiera porównanie z innymi metodami i kontrolę odsłuchową.
- `scripts/material-testowy.sh` — generuje pliki testowe `sox` (kliknięcia, ton 440 Hz, melodia, cisza i hałas) dla przepisów.
- `scripts/tempo-z-uderzen.py` — liczy tempo z mediany odstępów między uderzeniami i podaje alternatywy o czynnik 2.
- `scripts/odcinki-z-znacznikow.py` — zamienia znaczniki czasu na odcinki początek i koniec do cięć montażowych.
- `scripts/klik.py` — nakłada kliknięcia na nagranie w miejscach uderzeń do kontroli odsłuchowej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `aubio` · danaco-id-0482 · plik `SKILL.md`
