---
name: lv2apply
description: "lv2apply (lilv 0.26): nakłada jedną wtyczkę audio w standardzie LV2 na plik WAV z wiersza poleceń, offline i bez okna, z parametrami przez c SYMBOL WARTOSC: kompresor x42 darc, Calf Compressor, Limiter i Reverb, zmiana wysokości głosu rubberband.lv2, filtry, opóźnienia i efekty modulacyjne. Użyj, gdy pada: nałóż kompresor albo limiter na nagranie lektora, pogłos na plik WAV, zmień wysokość głosu o półtony, przetestuj wtyczkę LV2 bez DAW, sprawdź, które wtyczki działają w hoście wsadowym. Limiter i kompresor LSP, x42 fat1, dpl, fil4 i Dragonfly kończą się błędem. Łańcuch efektów VST3 to pedalboard (python-dzwiek), efekty Airwindows to airwindows, wtyczka na żywo to jalv lub carla-single."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program lv2apply (lilv): licencja ISC; wtyczki mają własne licencje (LSP LGPL-3.0, rubberband GPL-2.0 lub nowsza z licencją komercyjną)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0509
  program: lv2apply
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "lilv 0.26"
---

# lv2apply

Skill opisuje polecenie `lv2apply` z pakietu lilv: bardzo prosty host LV2, który wczytuje jedną wtyczkę po jej URI, przetwarza cały plik audio i zapisuje wynik do drugiego
pliku. Hosty pracy na żywo z serwerem JACK opisują skille `jalv` i `carla-single`.

## Do czego służy

Jedno wywołanie to jedno przetworzenie: bez okna, bez sesji, bez czasu rzeczywistego. To właściwe narzędzie do automatyzacji, w której skrypt stosuje efekt do wielu
plików w pętli. Zastosowania:

- kompresor lub limiter na nagraniu lektora (x42 `darc`, Calf Compressor i Limiter),
- pogłos (Calf Reverb) na pliku WAV,
- zmiana wysokości głosu o półtony bez zmiany tempa (rubberband.lv2),
- filtry, chorus, flanger, phaser, opóźnienia z wtyczek LSP, które działają w tym hoście,
- test wtyczki LV2 przed użyciem w DAW,
- wsadowa obróbka wielu plików z jednakowymi parametrami.

Mocne strony: brak konfiguracji sesji, parametry sterujące z wiersza poleceń (`-c SYMBOL WARTOSC`), przetwarzanie offline szybsze niż czas rzeczywisty, praca na
dowolnej wtyczce LV2 zainstalowanej na dysku.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Dlaczego |
|---|---|---|
| jeden efekt LV2 na plik WAV, wsadowo | `lv2apply` | offline, bez okna |
| wtyczka LV2 na żywo, sterowanie z konsoli | `jalv` | host JACK |
| jedna wtyczka różnych formatów jako klient JACK | `carla-single` | LV2, VST2, VST3, LADSPA, SF2 |
| host z oknem i łańcuchem | `carla` | pełny zestaw funkcji LV2 |
| łańcuch efektów VST3 w skrypcie | `python-dzwiek` (pedalboard) | działają limitery LSP w VST3 |
| efekty Airwindows | `airwindows` | własny zestaw efektów |
| lista wtyczek i opis portów | `lv2ls`, `lv2info` | rozeznanie przed użyciem |
| liniowe wzmocnienie lub normalizacja | `ffmpeg`, `sox` | bez kompresji |
| miks wielościeżkowy | `lmms`, `carla`, `python-dzwiek` | zadanie DAW |

Zasada rozstrzygania: `lv2apply` wybieraj dla prostych wtyczek bez dodatkowych funkcji hosta i dla wsadowej obróbki plików. Gdy wtyczka kończy się błędem portów lub
segfaultem, wybierz hosta z pełną obsługą (`carla`) albo `pedalboard`.

### Czego program nie robi

- Nie obsługuje wtyczek wymagających funkcji hosta spoza podstawowego zestawu: kompresory, limitery, korektory i bramki LSP kończą się błędem ochrony pamięci.
- Nie obsługuje portów typu atom (MIDI, komunikacja z interfejsem): kończy się `error: Port N has unsupported type`.
- Nie łączy wtyczek w łańcuch: jedna wtyczka na wywołanie.
- Nie pracuje na żywo i nie przetwarza strumienia.
- Nie dokłada ogona pogłosu po końcu pliku.

## Instalacja i ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenie | `/danaco/programy/bin/lv2apply` (w `PATH`) |
| Wtyczki systemowe | `/usr/lib/lv2`, `/usr/lib/x86_64-linux-gnu/lv2` (LSP, x42, Dragonfly, Calf; ok. 360 sztuk) |
| rubberband.lv2 | bundel w pakiecie Shotcut: `/danaco/programy/wideo/shotcut/program/app/usr/bin/lib/lv2` |
| Wtyczki LSP i Surge XT | `/danaco/programy/dzwiek/wtyczki/lsp-plugins/program`, `/danaco/programy/dzwiek/instrumenty/surge-xt/program` |
| Narzędzia pomocnicze | `lv2ls`, `lv2info` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |

Program jest bezstanowy: czyta WAV i pisze WAV. Pliki wejścia i wyniku trzymaj w katalogu projektu albo w `$TMPDIR`, nie w katalogu domowym konta (`~` ma prawa 0750).

## Zasady uruchamiania

1. **Najpierw `lv2info URI`.** Symbol w `-c` musi odpowiadać polu `Symbol:`, a nie nazwie wyświetlanej.
2. **Próba na 1 s pliku.** Przed użyciem nowej wtyczki sprawdź kod wyjścia na krótkim szumie.
3. **Kanały zgodne z wtyczką.** Wariant `#mono` do pliku mono, `#stereo` do stereo.
4. **Jedna wtyczka na wywołanie.** Łańcuch to kilka wywołań przez pliki pośrednie.
5. **`LV2_PATH` tylko dla bundli spoza systemu.** Ustawiaj na czas jednego polecenia.
6. **Wynik w `$TMPDIR` lub katalogu projektu.** Nie w `~`.
7. **Pogłos z zapasem ciszy.** Dodaj ciszę na końcu pliku przed efektem.
8. **Weryfikacja liczbowa wyniku.** Długość i głośność przed i po.
9. **Po kompresji limiter.** Kompresja z podbiciem może przekroczyć 0 dBTP.
10. **Sprzątaj pliki pośrednie.** Dysk systemowy jest prawie pełny; serie WAV usuwaj po pracy.

## Opcje

| Flaga | Działanie |
|---|---|
| `-i PLIK` | plik wejściowy WAV |
| `-o PLIK` | plik wyjściowy WAV |
| `-c SYMBOL WARTOSC` | ustawienie parametru sterującego; wielokrotnie, po jednej parze na parametr |
| `-h`, `--help` | pomoc |
| `URI` | URI wtyczki na końcu polecenia |

Szczegóły składni, przepisy efektów i obsługę wtyczek opisuje `references/przepisy-efektow.md`. Zgodność wtyczek z hostem: `references/zgodnosc-wtyczek.md`.

## Przepisy

Przepisy uruchamiane używają krótkiego szumu wygenerowanego `sox` i wtyczek systemowych; wyniki trafiają do katalogu roboczego testu.

### Przepis 1: wtyczka x42 darc jest widoczna

```bash przepis
lv2ls | grep -o 'http://gareus.org/oss/lv2/darc#mono' | sort -u
# oczekiwane: http://gareus.org/oss/lv2/darc#mono
```

### Przepis 2: symbol parametru z opisu wtyczki

```bash przepis
lv2info 'http://gareus.org/oss/lv2/darc#mono' | grep -o 'inputgain' | sort -u
# oczekiwane: inputgain
```

### Przepis 3: kompresor na pliku mono

```bash przepis
sox -n -r 48000 -c 1 -b 24 we.wav synth 1 pinknoise vol 0.3
lv2apply -i we.wav -o wy.wav -c inputgain -6 'http://gareus.org/oss/lv2/darc#mono'
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 4: długość wyniku równa długości wejścia

```bash przepis
sox -n -r 48000 -c 1 -b 24 we.wav synth 1 pinknoise vol 0.3
lv2apply -i we.wav -o wy.wav -c inputgain -6 'http://gareus.org/oss/lv2/darc#mono'
soxi -D wy.wav
# oczekiwane: 1.000000
```

### Przepis 5: ten sam efekt skryptem z paczki

```bash przepis
sox -n -r 48000 -c 1 -b 24 we.wav synth 1 pinknoise vol 0.3
sh "$SKILL_DIR/scripts/zastosuj-efekt.sh" we.wav wy.wav 'http://gareus.org/oss/lv2/darc#mono' inputgain -6 | head -n 1
# oczekiwane: wynik=OK
```

### Przepis 6: brak pliku wejściowego

```bash przepis
sh "$SKILL_DIR/scripts/zastosuj-efekt.sh" nie-ma.wav wy.wav 'http://gareus.org/oss/lv2/darc#mono' > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=1
```

### Przepis 7: złożona wtyczka LSP kończy się błędem ochrony pamięci

```bash przepis
sox -n -r 48000 -c 1 -b 24 we.wav synth 1 pinknoise vol 0.3
sh -c "lv2apply -i we.wav -o x.wav http://lsp-plug.in/plugins/lv2/limiter_mono" > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=139
```

### Przepis 8: nieznany symbol parametru

```bash przepis
sox -n -r 48000 -c 1 -b 24 we.wav synth 1 pinknoise vol 0.3
lv2apply -i we.wav -o wy.wav -c nie_ma_takiego 1 'http://gareus.org/oss/lv2/darc#mono' > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=1
```

### Przepis 9: zmiana wysokości głosu o oktawę

```bash przepis-bez-uruchomienia
# powód: wymaga bundla rubberband.lv2 z pakietu Shotcut, którego położenie zależy od instalacji
LV2_PATH="/danaco/programy/wideo/shotcut/program/app/usr/bin/lib/lv2" \
  lv2apply -i wejscie.wav -o wyzej.wav -c semitones 12 'http://breakfastquay.com/rdf/lv2-rubberband#mono'
```

### Przepis 10: łańcuch dwóch efektów

```bash przepis-bez-uruchomienia
# powód: łączy wtyczki z dwóch różnych bundli, z których drugi zależy od instalacji Shotcut
lv2apply -i we.wav -o krok1.wav -c inputgain -6 'http://gareus.org/oss/lv2/darc#mono'
LV2_PATH="/danaco/programy/wideo/shotcut/program/app/usr/bin/lib/lv2" \
  lv2apply -i krok1.wav -o krok2.wav -c semitones -2 'http://breakfastquay.com/rdf/lv2-rubberband#mono'
```

### Przepis 11: własny spis zgodności wtyczek

```bash przepis-bez-uruchomienia
# powód: trwa około 4 minut i wywołuje ponad sto błędów ochrony pamięci; uruchamiaj tylko po aktualizacji pakietów wtyczek
mkdir -p "$TMPDIR/spis" && cd "$TMPDIR/spis" && sh "$SKILL_DIR/scripts/spis-wtyczek.sh"
```

## Scenariusze zleceń

### A. Kompresor na nagraniu lektora

1. Sprawdź liczbę kanałów pliku (`ffprobe`); dobierz wariant `#mono` lub `#stereo`.
2. Obejrzyj parametry (`lv2info 'http://gareus.org/oss/lv2/darc#mono'`).
3. Nałóż efekt skryptem `scripts/zastosuj-efekt.sh` z `threshold` i `Ratio`.
4. Zmierz głośność i true peak przed i po; po kompresji użyj limitera lub normalizacji.
5. Oddaj wynik z zapisem parametrów.

### B. Zmiana wysokości głosu

1. Ustal bundel rubberband (`find` po pakietach `.lv2`).
2. Nałóż wtyczkę z `semitones` lub `cents`; przy głosie rozważ `formant`.
3. Sprawdź, że długość pliku się nie zmieniła.
4. Odsłuch wyniku przez człowieka.

### C. Pogłos na pliku

1. Dodaj ciszę na końcu pliku (`sox we.wav z-cisza.wav pad 0 2`), aby ogon pogłosu się zmieścił.
2. Nałóż Calf Reverb z parametrami zgodnymi z `lv2info`.
3. Zmierz poziom i brak przesterowania.

### D. Test wtyczki przed użyciem w produkcji

1. Wygeneruj 1 s szumu w liczbie kanałów wtyczki.
2. Uruchom wtyczkę i odczytaj kod wyjścia: 0 oznacza, że działa; 139 lub 5 oznacza, że host jest zbyt prosty.
3. Dla wtyczek, które nie działają, przejdź na `carla` lub `pedalboard`.

### E. Wsad wielu plików

1. Ustal wtyczkę i parametry na jednym pliku próbnym.
2. W pętli wywołaj skrypt `zastosuj-efekt.sh` dla każdego pliku, zapisując wyniki w katalogu `$TMPDIR`.
3. Zbierz kody wyjścia; pliki z błędem opisz w raporcie.
4. Po pracy usuń pliki pośrednie.

## Najczęstsze pułapki

1. **Parametr po nazwie wyświetlanej.** Błąd `Unknown port`; użyj symbolu z `lv2info`.
2. **Wielkość liter w symbolu.** `Ratio` to nie `ratio`.
3. **Wtyczka mono na pliku stereo.** Błąd inicjalizacji portu; dopasuj wariant.
4. **Złożone wtyczki LSP.** Błąd ochrony pamięci (kod 139) w każdym teście.
5. **Wtyczki z portami atom.** `unsupported type`, kod 5 lub 6.
6. **Pogłos bez zapasu ciszy.** Ogon jest ucięty na końcu pliku.
7. **Kompresja bez limitera.** Przekroczenie 0 dBTP.
8. **Oczekiwanie liniowego wzmocnienia od `darc`.** To kompresor z obwiednią.
9. **Brak `LV2_PATH` dla bundli spoza systemu.** Wtyczka niewidoczna, bez błędu.
10. **Pozostawione pliki pośrednie.** Zapełniają dysk.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `error: Port N has unsupported type` | port atom lub CV | wtyczka zgodna z hostem albo `jalv`/`carla` |
| błąd ochrony pamięci, kod 139 | wtyczka z funkcjami hosta spoza zestawu | `carla` lub `pedalboard` |
| `error: Unknown port 'x'` | zły symbol lub wielkość liter | `lv2info URI`, pole `Symbol:` |
| URI wtyczki nieznane | literówka lub wtyczka niewidoczna | `lv2ls`, ustaw `LV2_PATH` dla bundla |
| wynik cichy lub pusty | niezgodność kanałów | zgodny wariant wtyczki, `ffmpeg -ac` |
| ogon pogłosu ucięty | brak ciszy na końcu | `sox ... pad 0 2` przed efektem |
| `Permission denied` przy zapisie | zapis do `~` | `-o "$TMPDIR/..."` |
| efekt nieznacznie słyszalny | parametry domyślne wtyczki | zmień parametry według `lv2info` |
| potrzeba łańcucha | jedna wtyczka na wywołanie | pliki pośrednie albo `carla` |

## Weryfikacja wyniku

1. Kod wyjścia 0; kod 139 oznacza wtyczkę niezgodną z hostem.
2. Plik wynikowy istnieje i ma tę samą długość co wejście (`soxi -D`).
3. Głośność przed i po zgodna z oczekiwaniem (`ffmpeg -af volumedetect`).
4. Brak przesterowania (`max_volume` poniżej 0 dB).
5. Odsłuch wyniku przez człowieka dla zleceń, w których liczy się brzmienie.
6. W raporcie: wtyczka (URI), parametry, kanały, wyniki pomiarów.

## Łączenie z innymi programami

1. `lv2ls` i `lv2info` służą do rozeznania wtyczek i parametrów.
2. `ffmpeg` i `ffprobe` konwertują kanały i mierzą wynik.
3. `sox` i `soxi` przygotowują pliki próbne, dopełniają ciszą i sprawdzają długość.
4. `jalv` i `carla-single` uruchamiają wtyczki LV2 na żywo na serwerze JACK.
5. `carla` jest hostem z oknem i łańcuchem.
6. `python-dzwiek` (pedalboard) buduje łańcuchy efektów VST3 w skrypcie.
7. `airwindows` oferuje własny zestaw efektów do mastering i barwy.

## Listy kontrolne

### Przed nałożeniem efektu

- [ ] Wtyczka sprawdzona w `lv2info` (symbole, zakresy, kanały).
- [ ] Próba na 1 s pliku zakończona kodem 0.
- [ ] Liczba kanałów pliku zgodna z wariantem wtyczki.
- [ ] Miejsce zapisu w `$TMPDIR` lub katalogu projektu.

### Po nałożeniu efektu

- [ ] Długość wyniku zgodna z wejściem.
- [ ] Poziom i szczyt zmierzone.
- [ ] Pliki pośrednie usunięte.
- [ ] Parametry zapisane w raporcie.

## Wzór raportu

| Pole | Treść |
|---|---|
| Wtyczka | URI i dostawca |
| Parametry | pary symbol-wartość |
| Wejście | plik, kanały, długość |
| Wynik | plik, długość, głośność przed i po |
| Kod wyjścia | 0 albo opis błędu |
| Uwagi | ograniczenia hosta, licencja wtyczki |

## Rozstrzyganie niejasności w zleceniu

- „Nałóż kompresor”: ustal, czy wystarczy x42 `darc` lub Calf Compressor; kompresory LSP wymagają `pedalboard` lub `carla`.
- „Dodaj pogłos”: Calf Reverb; pamiętaj o ciszy na końcu pliku.
- „Zmień ton głosu”: rubberband.lv2 z `semitones`.
- „Zrób master”: `lv2apply` to prosty host; do masteringu wskaż `pedalboard` lub `airwindows`.
- „Użyj wtyczki X”: sprawdź jej zgodność w `references/zgodnosc-wtyczek.md`.

## Najczęstsze pytania

**Dlaczego limiter LSP się wysypuje?**
Wtyczka deklaruje funkcje hosta, których `lv2apply` nie zapewnia; to ograniczenie hosta, a nie usterka wtyczki.

**Jak sprawdzić nazwy parametrów?**
`lv2info URI`, pole `Symbol:`.

**Czy mogę nałożyć dwie wtyczki naraz?**
Nie; wykonaj dwa wywołania przez plik pośredni.

**Dlaczego `lv2ls` nic nie pokazuje?**
Wtyczka leży poza katalogami systemowymi; ustaw `LV2_PATH` na jej bundel.

**Czy program działa w czasie rzeczywistym?**
Nie; użyj `jalv` lub `carla-single` z serwerem JACK.

## Słownik pojęć

- **LV2:** otwarty standard wtyczek audio.
- **URI wtyczki:** unikalny adres identyfikujący wtyczkę.
- **Symbol portu:** identyfikator parametru używany w `-c`.
- **Port atom:** port komunikatów (MIDI, interfejs), niewspierany przez `lv2apply`.
- **Host:** program uruchamiający wtyczkę.
- **True peak:** szczyt sygnału po interpolacji, mierzony w dBTP.

## Kolejność działań przy zleceniu

1. Ustal efekt, który ma być nałożony, i format pliku wejściowego.
2. Sprawdź, czy wtyczka jest zgodna z hostem (`references/zgodnosc-wtyczek.md`).
3. Odczytaj parametry (`lv2info`) i ustal wartości.
4. Wykonaj próbę na 1 s pliku i sprawdź kod wyjścia.
5. Nałóż efekt na właściwy plik, najlepiej skryptem z paczki.
6. Zmierz wynik i porównaj z wejściem.
7. Dopasuj parametry, jeśli efekt nie jest zgodny z oczekiwaniem.
8. Usuń pliki pośrednie i opisz wynik w raporcie.

## Dane i prywatność

- Program działa lokalnie i niczego nie wysyła na zewnątrz.
- Nagrania mogą zawierać dane osobowe; pliki pośrednie trzymaj w `$TMPDIR` i usuń po pracy.
- Wtyczki mają własne licencje; sprawdź je przed użyciem wyniku w produkcie komercyjnym.

## Granice zastosowania

`lv2apply` jest narzędziem prostym i wsadowym. Do masteringu, korekcji i dynamiki na poziomie produkcyjnym użyj `pedalboard` z wtyczkami VST3, a do pracy z oknem i łańcuchem
`carla`. Ocena brzmienia należy do człowieka: narzędzia mierzą tylko poziomy i długości.

## Parametry wtyczek najczęściej używanych

| Wtyczka | Parametr (symbol) | Zakres lub uwagi |
|---|---|---|
| x42 `darc#mono`, `darc#stereo` | `inputgain` | dB, od -10 do +30, domyślnie 0 |
| x42 `darc` | `threshold` | próg kompresji w dB; sprawdź zakres w `lv2info` |
| x42 `darc` | `Ratio` | od 0 do 1; wielka litera w symbolu |
| rubberband.lv2 | `semitones` | przesunięcie w półtonach |
| rubberband.lv2 | `cents` | przesunięcie w centach |
| rubberband.lv2 | `octaves` | przesunięcie w oktawach |
| rubberband.lv2 | `crispness`, `formant`, `wetdry` | jakość transjentów, formanty, udział efektu |

Zakresy i wartości domyślne zawsze potwierdzaj poleceniem `lv2info URI | grep -E 'Symbol|Minimum|Maximum|Default'`; tabela podaje tylko parametry, które były używane
w sprawdzonych przepisach. Pominięte parametry zostają na wartościach domyślnych.

## Typowe zlecenia i sposób ich wykonania

| Zlecenie | Sposób | Uwaga |
|---|---|---|
| "wyrównaj głośność lektora" | `darc` z `threshold` i `Ratio`, potem normalizacja | zmierz true peak po efekcie |
| "podnieś głos o dwa półtony" | rubberband `semitones 2` | długość pliku bez zmian |
| "dodaj pogłos jak w małej sali" | Calf Reverb po dopełnieniu ciszą | wynik ma długość wejścia |
| "przetestuj wtyczkę" | próba na 1 s szumu, kod wyjścia | 139 i 5 oznaczają niezgodność z hostem |
| "zrób mastering" | wskaż `pedalboard` lub `airwindows` | host wsadowy to nie mastering |
| "przerób 200 plików" | pętla ze skryptem `zastosuj-efekt.sh` | kody wyjścia zbierz do raportu |

## Przykład pętli wsadowej

```bash przepis-bez-uruchomienia
# powód: wymaga zestawu plików WAV zamawiającego; ilustruje wzorzec zbierania kodów wyjścia
mkdir -p "$TMPDIR/wyniki"
for plik in nagrania/*.wav; do
  nazwa=$(basename "$plik")
  sh "$SKILL_DIR/scripts/zastosuj-efekt.sh" "$plik" "$TMPDIR/wyniki/$nazwa" 'http://gareus.org/oss/lv2/darc#mono' inputgain -3 \
    || echo "$nazwa" >> "$TMPDIR/wyniki/bledy.txt"
done
```

Plik `bledy.txt` zawiera nazwy plików, dla których efekt się nie powiódł; po pętli opisz je w raporcie i ustal, czy przyczyną jest liczba kanałów, czy uszkodzony plik.

## Pytania do zamawiającego przed obróbką

1. Jakiego efektu oczekuje zamawiający i na jakim materiale (mowa, muzyka)?
2. Ile plików i w jakim formacie (mono, stereo, częstotliwość próbkowania)?
3. Czy dopuszczalne są wtyczki z licencją GPL w produkcie komercyjnym?
4. Jaki poziom głośności i szczytu jest docelowy?
5. Kto oceni wynik odsłuchem?

Odpowiedzi decydują, czy wystarczy `lv2apply`, czy potrzebny jest `pedalboard`. Bez znajomości docelowej głośności nie oddawaj wyniku jako gotowego do publikacji.

## Interpretacja pomiarów

| Wskaźnik | Gdzie sprawdzić | Znaczenie |
|---|---|---|
| `mean_volume` | `ffmpeg -af volumedetect` | średnia głośność; spadek po kompresji bywa mniejszy niż wartość `inputgain` |
| `max_volume` | `ffmpeg -af volumedetect` | szczyt próbki; 0,0 dB oznacza przesterowanie |
| długość | `soxi -D` | zgodność wyniku z wejściem |
| liczba kanałów | `soxi -c` | zgodność z wariantem wtyczki |
| częstotliwość próbkowania | `soxi -r` | `lv2apply` zachowuje ją z pliku wejściowego |

Różnica między spadkiem średniej a spadkiem szczytu jest normalna dla kompresora z obwiednią: szczyt na początku pliku nie jest jeszcze w pełni skompresowany.

## Dobre praktyki

1. Zapisuj w raporcie URI wtyczki i wszystkie parametry, aby efekt dało się powtórzyć.
2. Nie nadpisuj plików źródłowych: wynik zapisuj do osobnego pliku.
3. Dla serii plików najpierw dobierz parametry na jednym reprezentatywnym pliku.
4. Po aktualizacji pakietów wtyczek sprawdź zgodność na krótkim pliku.
5. Nie ufaj sygnałom ostrzegawczym bez próby: zgodność wtyczki potwierdza wyłącznie uruchomienie.
6. Preferuj wtyczki z listy działających w `references/zgodnosc-wtyczek.md`.

## Granice odpowiedzialności wykonawcy

- Wykonawca nakłada efekty i mierzy ich skutki liczbowo.
- Wykonawca nie ocenia artystycznie brzmienia: to decyzja człowieka po odsłuchu.
- Wykonawca nie obiecuje działania wtyczek spoza listy zgodnych i zgłasza niezgodność hosta jako ograniczenie narzędzia.
- Wykonawca zgłasza ograniczenia licencyjne wtyczek, jeśli wynik ma trafić do produktu komercyjnego.

## Pliki paczki

- `references/przepisy-efektow.md`: sięgnij po nią, gdy szukasz wtyczki i jej parametrów, nakładasz kompresor, pogłos lub zmianę wysokości, budujesz łańcuch albo mierzysz wynik.
- `references/zgodnosc-wtyczek.md`: sięgnij po nią, gdy wybierasz wtyczkę według zgodności z hostem, gdy dostajesz kod 139 lub błąd portów albo planujesz własny spis zgodności.
- `scripts/zastosuj-efekt.sh`: uruchom go, żeby nałożyć wtyczkę na plik WAV i od razu sprawdzić kod wyjścia i długość wyniku.
- `scripts/spis-wtyczek.sh`: uruchom go po aktualizacji pakietów wtyczek, żeby zbudować własny spis zgodności (trwa około 4 minut).

## Licencja programu

`lv2apply` (projekt lilv) jest wydawany na licencji ISC, bez ograniczeń komercyjnych. Wtyczki mają własne licencje: LSP Plugins na LGPL-3.0, Surge XT na GPL-3.0, rubberband.lv2
(Breakfast Quay) na GPL-2.0 lub nowszej, z dostępną licencją komercyjną od autora. Sprawdź warunki przed użyciem w produkcie komercyjnym rozprowadzanym poza serwerem;
wewnętrzne przetwarzanie na serwerze nie podlega tym ograniczeniom.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lv2apply` · danaco-id-0509 · plik `SKILL.md`
