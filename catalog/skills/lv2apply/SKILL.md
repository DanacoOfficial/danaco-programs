---
name: lv2apply
description: "Nakłada jedną wtyczkę audio LV2 na plik WAV z wiersza poleceń, offline i bez okna (lilv 0.26.2), z parametrami -c SYMBOL WARTOSC: kompresor x42 darc, Calf Compressor, Limiter i Reverb, zmiana wysokości głosu rubberband.lv2, filtry, opóźnienia, chorus i flanger LSP. Używaj zawsze, gdy pada: nałóż kompresor albo limiter na nagranie lektora, dodaj pogłos do pliku WAV, podnieś lub obniż głos o półtony, przetestuj wtyczkę LV2 bez DAW, przerób serię plików tym samym efektem. Kompresory, limitery i korektory LSP, x42 dpl, fil4, fat1 i Dragonfly kończą się w tym hoście błędem. Listę wtyczek daje lv2ls, symbole parametrów lv2info, łańcuch efektów VST3 python-dzwiek (pedalboard), efekty Airwindows airwindows."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0509
  program: lv2apply
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "lilv 0.26.2"
---

# lv2apply

Minimalny host LV2 z pakietu lilv: wczytuje jedną wtyczkę po URI, przetwarza cały plik WAV i zapisuje wynik
do drugiego pliku. Bez sesji, bez okna, szybciej niż czas rzeczywisty — dobre do skryptów i pętli wsadowych.
Ponieważ host jest minimalny, część wtyczek w nim nie działa; zawsze sprawdzaj kod wyjścia na krótkiej próbie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lv2apply` → `/danaco-nexus/danaco-programs/bin/lv2apply` → `/usr/bin/lv2apply` (pakiet `lilv-utils`) |
| wersja | lilv 0.26.2 |
| wtyczki systemowe | `/usr/lib/lv2`, `/usr/lib/x86_64-linux-gnu/lv2`: 360 wtyczek (LSP, x42, Calf, Dragonfly) |
| rubberband.lv2 | `/danaco-nexus/danaco-programs/video/shotcut/program/app/usr/bin/lib/lv2` (wymaga `LV2_PATH`) |
| opcje | `-i WEJŚCIE`, `-o WYJŚCIE`, `-c SYMBOL WARTOŚĆ` (wielokrotnie), na końcu URI wtyczki |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| lista zainstalowanych wtyczek i ich URI | `lv2ls` |
| symbole, zakresy i wartości domyślne parametrów | `lv2info URI` |
| łańcuch efektów, kompresory i limitery LSP w VST3, mastering | `python-dzwiek` (pedalboard) |
| graf efektów i instrumentów w Pythonie | `python-dawdreamer` |
| efekty Airwindows (barwa, mastering) | `airwindows` |
| zmiana tempa i wysokości całego pliku najwyższą jakością | `rubberband-r3` |
| wzmocnienie, normalizacja, cisza, konwersja kanałów | `sox`, `ffmpeg`, `ffmpeg-normalize` |

## Kody wyjścia

| Kod | Komunikat | Co zrobić |
|---|---|---|
| 0 | — | sprawdź długość i głośność wyniku |
| 3 | `error: Plugin <URI> not found` | literówka w URI albo bundel poza `LV2_PATH`; szukaj w `lv2ls` |
| 5 / 6 | `Port N has unsupported type`, `Unable to map 2 inputs to 1 ports` | port atom/MIDI albo zła liczba kanałów: wariant `#stereo` lub plik mono |
| 7 | ``error: Unknown port `x'`` | symbol z `lv2info` (pole `Symbol:`), wielkość liter ma znaczenie |
| 139 | błąd ochrony pamięci | wtyczka wymaga funkcji hosta (LSP dynamika i EQ) — użyj `python-dzwiek` |

## Przepisy

### Kompresor na pliku mono, długość bez zmian

```bash przepis
sox -n -r 48000 -c 1 -b 24 we.wav synth 1 pinknoise vol 0.3
lv2apply -i we.wav -o wy.wav -c inputgain -6 'http://gareus.org/oss/lv2/darc#mono'
soxi -D wy.wav
# oczekiwane: 1.000000
```

### Ten sam efekt skryptem z kontrolą wyniku

`scripts/zastosuj-efekt.sh WEJ WYJ URI [SYMBOL WARTOŚĆ]...` wypisuje `wynik=`, `dlugosc_we=`, `dlugosc_wy=`
i kończy się kodem 1, gdy efekt się nie powiódł — wygodne w pętli wsadowej.

```bash przepis
sox -n -r 48000 -c 1 -b 24 we.wav synth 1 pinknoise vol 0.3
sh "$SKILL_DIR/scripts/zastosuj-efekt.sh" we.wav wy.wav 'http://gareus.org/oss/lv2/darc#mono' inputgain -6 > raport.txt
cat raport.txt
kod=0; sh "$SKILL_DIR/scripts/zastosuj-efekt.sh" nie-ma.wav x.wav 'http://gareus.org/oss/lv2/darc#mono' 2>/dev/null || kod=$?
echo "brak-pliku-kod=$kod"
# oczekiwane: wynik=OK
# oczekiwane: dlugosc_wy=1.000000
# oczekiwane: brak-pliku-kod=1
```

### Pogłos Calf na pliku stereo z zapasem na ogon

Host nie dokłada ogona po końcu pliku, więc przed pogłosem dopełnij plik ciszą.

```bash przepis
sox -n -r 48000 -c 2 -b 24 we.wav synth 1 pinknoise vol 0.3
sox we.wav z-cisza.wav pad 0 2
lv2apply -i z-cisza.wav -o poglos.wav -c decay_time 1.5 -c amount 0.3 http://calf.sourceforge.net/plugins/Reverb
soxi -D poglos.wav
# oczekiwane: 3.000000
```

### Zmiana wysokości głosu o oktawę (rubberband.lv2)

```bash przepis
sox -n -r 48000 -c 1 -b 24 we.wav synth 1 sine 220 vol 0.3
LV2_PATH=/danaco-nexus/danaco-programs/video/shotcut/program/app/usr/bin/lib/lv2 \
  lv2apply -i we.wav -o wyzej.wav -c semitones 12 'http://breakfastquay.com/rdf/lv2-rubberband#mono'
soxi -D wyzej.wav
# oczekiwane: 1.000000
```

`LV2_PATH` ustawiaj tylko na czas jednego polecenia: zmienna zastępuje ścieżki wyszukiwania, więc
w tym wywołaniu widoczny jest wyłącznie wskazany katalog.

### Błędy, które trzeba rozpoznać w skrypcie

```bash przepis
sox -n -r 48000 -c 1 -b 24 mono.wav synth 1 pinknoise vol 0.3
sox -n -r 48000 -c 2 -b 24 stereo.wav synth 1 pinknoise vol 0.3
k=0; lv2apply -i mono.wav -o x.wav -c nie_ma 1 'http://gareus.org/oss/lv2/darc#mono' 2>/dev/null || k=$?; echo "zly-symbol=$k"
k=0; lv2apply -i stereo.wav -o x.wav 'http://gareus.org/oss/lv2/darc#mono' 2>/dev/null || k=$?; echo "zle-kanaly=$k"
k=0; lv2apply -i mono.wav -o x.wav 'http://nie.ma/wtyczki' 2>/dev/null || k=$?; echo "brak-wtyczki=$k"
k=0; (lv2apply -i mono.wav -o x.wav http://lsp-plug.in/plugins/lv2/limiter_mono) > /dev/null 2>&1 || k=$?; echo "lsp-limiter=$k"
# oczekiwane: zly-symbol=7
# oczekiwane: zle-kanaly=6
# oczekiwane: brak-wtyczki=3
# oczekiwane: lsp-limiter=139
```

### Pętla wsadowa z listą błędów

```bash przepis
mkdir -p nagrania wyniki
for n in 1 2 3; do sox -n -r 48000 -c 1 -b 16 nagrania/plik$n.wav synth 1 pinknoise vol 0.2; done
for plik in nagrania/*.wav; do
  sh "$SKILL_DIR/scripts/zastosuj-efekt.sh" "$plik" "wyniki/$(basename "$plik")" 'http://gareus.org/oss/lv2/darc#mono' inputgain -3 > /dev/null \
    || basename "$plik" >> wyniki/bledy.txt
done
echo "gotowe=$(ls wyniki/*.wav | wc -l) bledy=$(cat wyniki/bledy.txt 2>/dev/null | wc -l)"
# oczekiwane: gotowe=3 bledy=0
```

### Własny spis zgodności wtyczek

```bash przepis-bez-uruchomienia
# powód: trwa około 4 minut i wywołuje ponad sto błędów ochrony pamięci; uruchamiaj tylko po aktualizacji pakietów wtyczek
mkdir -p "$TMPDIR/spis" && cd "$TMPDIR/spis" && sh "$SKILL_DIR/scripts/spis-wtyczek.sh"
```

## Wtyczki sprawdzone w tym hoście

| Wtyczka (URI) | Parametry (symbole) | Uwagi |
|---|---|---|
| `http://gareus.org/oss/lv2/darc#mono`, `#stereo` | `inputgain`, `threshold`, `Ratio`, `attack`, `release` | kompresor; `Ratio` wielką literą |
| `http://calf.sourceforge.net/plugins/Compressor`, `Limiter` | z `lv2info` | stereo |
| `http://calf.sourceforge.net/plugins/Reverb` | `decay_time`, `room_size`, `amount`, `dry`, `predelay` | stereo, bez ogona |
| `http://breakfastquay.com/rdf/lv2-rubberband#mono` | `semitones`, `cents`, `octaves`, `formant` | wymaga `LV2_PATH` |
| LSP `chorus`, `flanger`, `phaser`, `filter`, `slap_delay`, `impulse_reverb` | z `lv2info` | działają |

Nie działają: kompresory, limitery, korektory i noise gate'y LSP (kod 139), x42 `dpl`, `fil4`, `fat1` i wtyczki
MIDI (porty atom), pogłosy Dragonfly. Pełny spis z liczbami: `references/plugin-compatibility.md`.

## Procedura dla zlecenia

1. Ustal liczbę kanałów pliku (`soxi -c`) i dobierz wariant wtyczki `#mono` albo `#stereo`.
2. Odczytaj symbole parametrów: `lv2info URI | grep -E 'Symbol|Minimum|Maximum|Default'`.
3. Zrób próbę na 1 s szumu i sprawdź kod wyjścia; kod 139 lub 5–6 oznacza zmianę narzędzia, nie parametrów.
4. Nałóż efekt na właściwy plik (wynik zawsze do nowego pliku, w katalogu projektu albo `$TMPDIR`).
5. Zmierz wynik: długość (`soxi -D`), szczyt i średnią (`ffmpeg -af volumedetect`); po kompresji
   z podbiciem dołóż limiter albo normalizację, bo szczyt może przekroczyć 0 dBFS.
6. W raporcie podaj URI, wszystkie pary symbol–wartość i pomiary — bez nich efektu nie da się powtórzyć.

## Pułapki

- Parametr po nazwie wyświetlanej (`Name:`) zamiast symbolu daje kod 7.
- Łańcuch to kilka wywołań przez pliki pośrednie; jedna wtyczka na wywołanie.
- Pogłos bez dopełnienia ciszą ucina ogon na końcu pliku.
- Lista `lv2ls` nie mówi, czy wtyczka zadziała bez okna — decyduje próba.
- Brak `LV2_PATH` dla bundla spoza systemu: „Plugin not found”, kod 3.

## Pliki paczki

- `references/effect-recipes.md` — sięgnij przy doborze parametrów kompresora, pogłosu i zmiany wysokości, budowie łańcucha i pomiarze wyniku.
- `references/plugin-compatibility.md` — sięgnij, gdy wybierasz wtyczkę według zgodności z hostem albo dostajesz kod 139 lub 5–6.
- `scripts/zastosuj-efekt.sh` — nakłada wtyczkę i od razu sprawdza kod wyjścia i długość wyniku; używaj w pętlach.
- `scripts/spis-wtyczek.sh` — buduje własny spis zgodności wszystkich wtyczek (ok. 4 minuty), tylko po aktualizacji pakietów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lv2apply` · danaco-id-0509 · plik `SKILL.md`
