---
name: audacity
description: "Audacity 4.0 (AppImage, Qt 6) to okienkowy edytor dźwięku dla człowieka: cięcie, efekty, odszumianie, eksport WAV, MP3 i FLAC; bez trybu wsadowego i bez mod-script-pipe, na serwerze tylko na własnym wirtualnym ekranie Xvfb. Sięgaj po ten skill, gdy pada: otwórz to w Audacity, zrób to jak w Audacity, odszum nagranie, usuń szum tła, wyrównaj głośność podcastu, przytnij ciszę, podziel nagranie na utwory, wyeksportuj do MP3, projekt aup3, mod-script-pipe. Każdą operację z menu Audacity wykonujesz wsadowo programami sox, ffmpeg, flac, lame, rubberband, deep-filter i audiowaveform, a okno uruchamiasz tylko dla człowieka albo do zrzutu ekranu."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program Audacity: GPL-2.0-or-later (część kodu GPL-3.0); w paczce AppImage Qt 6 (LGPL-3.0), LAME (LGPL), FLAC (BSD), FFmpeg (LGPL)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0483
  program: audacity
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "4.0.0"
---

# audacity

Skill programu `audacity`: edytor dźwięku z oknem i jego wsadowe odpowiedniki. Ten plik jest rdzeniem i mapą
paczki; szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `audacity`

`audacity` to okienkowy, wielościeżkowy edytor dźwięku: cięcie i sklejanie, efekty (odszumianie, kompresor,
korektor, pogłos), analiza (spektrogram, widmo), nagrywanie i eksport do WAV, MP3, FLAC, OGG i innych. Na serwerze
jest Audacity 4.0.0 (pierwsze wydanie nowej generacji na Qt 6 i QML).

Najważniejsze dla agenta: serwer nie ma ekranu ani karty dźwiękowej, a Audacity 4.0 nie ma trybu wsadowego ani
sterowania skryptem. Wtyczka `mod-script-pipe` z Audacity 3.x w wersji 4.0 nie istnieje.

Wniosek: `audacity` uruchamiasz tylko wtedy, gdy człowiek ma coś zrobić w oknie (zdalny pulpit) albo gdy trzeba
pokazać zrzut okna z przebiegiem nagrania. Każdą operację opisaną słowami z Audacity wykonujesz wsadowo
programami z katalogu: szybciej, powtarzalnie i z pomiarem efektu.

Co robi `audacity` (w oknie, dla człowieka):

- tnie, skleja, miksuje ścieżki, nagrywa (tu bez karty dźwiękowej nie nagra),
- stosuje efekty: odszumianie, kompresor, korektor, pogłos,
- pokazuje przebieg i spektrogram,
- eksportuje do WAV, MP3, FLAC i innych formatów,
- zapisuje projekty (`.aup3`, w wersji 4.0 `.aup4`).

Czego `audacity` nie robi na serwerze:

- nie działa wsadowo ani przez skrypt,
- nie odtwarza i nie nagrywa (brak karty dźwiękowej),
- nie importuje M4A, AAC i Opus przez FFmpeg (brak `libavformat.so.63`).

## 2. Kiedy użyć `audacity`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| użytkownik chce sam poprawić nagranie w oknie | `audacity` na pulpicie zdalnym |
| zrzut okna edytora z przebiegiem nagrania | `audacity` na własnym Xvfb |
| przytnij, wycisz, fade | `sox` |
| odszumianie mowy | `deep-filter`, `sox noisered` |
| normalizacja głośności | `ffmpeg loudnorm`, `ffmpeg-normalize` |
| kompresor, korektor | `ffmpeg`, `sox compand` |
| zmiana tempa lub wysokości | `rubberband`, `sox tempo` |
| podział po ciszy | `sox silence` |
| eksport MP3, FLAC, OGG, Opus | `ffmpeg`, `lame`, `flac`, `oggenc`, `opusenc` |
| spektrogram, przebieg | `sox spectrogram`, `audiowaveform` |
| rozdzielenie wokalu i podkładu | `demucs`, `audio-separator` |
| transkrypcja | `whisperx` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `audacity` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/audacity` (`program/app/AppRun`) |
| program | `/danaco-nexus/danaco-programs/dzwiek/audacity/program/app/` (rozpakowany AppImage) |
| wersja | `QT_QPA_PLATFORM=offscreen audacity --version` zwraca `Audacity4 4.0.0` |
| dziedzina w rejestrze | dzwiek |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| powiązane programy | `sox`, `ffmpeg`, `deep-filter`, `ffmpeg-normalize`, `carla` |

Gdzie działa:

- na `danaco-nexus` polecenie `audacity` uruchamiasz po nazwie, ale bez ekranu tylko na własnym Xvfb,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Ustawienia: `~/.config/audacity4/`; dane konta w `$XDG_DATA_HOME/audacity4/`; pamięć podręczna w
`$XDG_CACHE_HOME/Audacity`. Pliki robocze trzymaj w katalogu zadania albo w `$TMPDIR`, nigdy w `~`.

## 4. Uruchamianie

```bash
QT_QPA_PLATFORM=offscreen audacity --version
xvfb-run -a -s "-screen 0 1600x1000x24" timeout 40 audacity nagranie.wav
```

Pierwsze polecenie wypisuje wersję bez okna. Drugie uruchamia okno na własnym wirtualnym ekranie; kod 124 oznacza,
że program działał do końca limitu, co dla programu okienkowego jest oczekiwane. Zrzut okna robi skrypt
`scripts/zrzut-okna-audacity.sh`. Szczegóły, okno „Zweryfikuj wtyczki dźwiękowe”, komunikaty ALSA i projekty
`.aup3`: `references/okno-ustawienia-i-projekty.md`.

Ważne opcje programu: `-F` (`--factory-settings`) start z ustawieniami fabrycznymi, `--register-audio-plugin
<ścieżka>` sprawdzenie wtyczki VST3 lub LV2, `--plugin-registration-self-test`. Nie ma opcji eksportu, makr ani
wykonania skryptu.

## 5. Zasady działania

1. Czy człowiek naprawdę musi pracować w oknie? Jeśli nie, użyj przepisów wsadowych.
2. Bez ekranu działa tylko na własnym Xvfb; do sprawdzenia wersji wystarczy `QT_QPA_PLATFORM=offscreen`.
3. Wspólny ekran `:99` nie jest dla agenta, a w piaskownicy Nexusa zmienne `DISPLAY` i `XAUTHORITY` są usuwane.
4. Komunikaty `ALSA lib ... cannot find card '0'` są nieszkodliwe: serwer nie ma karty dźwiękowej. Odsłuch przez
   plik.
5. Wynik operacji wsadowych zapisuj do nowego pliku; oryginał zostaje nietknięty.
6. Zawsze zamykaj uruchomione procesy (`kill`) po zrzucie lub po pracy człowieka.
7. Nie loguj się do chmury audio.com z serwera.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Dźwięk
testowy powstaje w przepisach programem `sox`.

### Przepis 1: wersja programu bez okna

```bash przepis
QT_QPA_PLATFORM=offscreen timeout 10 audacity --version 2>&1
# oczekiwane: Audacity4 4.0.0
```

### Przepis 2: dźwięk testowy i informacja o pliku

```bash przepis
sox -n -r 48000 -c 1 ton.wav synth 3 sine 440 vol 0.5
sox --i ton.wav
# oczekiwane: Sample Rate    : 48000
```

### Przepis 3: przycięcie fragmentu

```bash przepis
sox -n -r 48000 -c 1 ton.wav synth 8 sine 440 vol 0.5
sox ton.wav fragment.wav trim 1.5 3
sox --i -D fragment.wav
# oczekiwane: 3.0
```

### Przepis 4: narastanie i zanikanie

```bash przepis
sox -n -r 48000 -c 1 ton.wav synth 4 sine 440 vol 0.5
sox ton.wav fade.wav fade t 0.5 -0 1.0
test -s fade.wav && echo fade-gotowy
# oczekiwane: fade-gotowy
```

### Przepis 5: pomiar głośności

```bash przepis
sox -n -r 48000 -c 1 ton.wav synth 5 sine 440 vol 0.5
ffmpeg -hide_banner -i ton.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | grep '"input_i"'
# oczekiwane: input_i
```

### Przepis 6: łańcuch obróbki mowy

```bash przepis
sox -n -r 48000 -c 1 mowa.wav synth 5 sine 300 vol 0.5
sh $SKILL_DIR/scripts/lancuch-mowy.sh mowa.wav gotowa.wav
ffprobe -v error -show_entries stream=sample_rate -of csv=p=0 gotowa.wav
# oczekiwane: 48000
```

### Przepis 7: odszumianie profilem szumu

```bash przepis
sox -n -r 48000 -c 1 ton.wav synth 5 sine 440 vol 0.5
sox -n -r 48000 -c 1 szum.wav synth 5 pinknoise vol 0.03
sox -m ton.wav szum.wav nagranie.wav
sox nagranie.wav -n trim 0 0.5 noiseprof szum.prof
sox nagranie.wav czyste.wav noisered szum.prof 0.21
test -s czyste.wav && echo odszumione
# oczekiwane: odszumione
```

### Przepis 8: podział po ciszy

```bash przepis
sox -n -r 48000 -c 1 ton.wav synth 1 sine 440 vol 0.5
sox -n -r 48000 -c 1 cisza.wav trim 0 1
sox ton.wav cisza.wav ton.wav cala.wav
sox cala.wav czesc.wav silence 1 0.1 1% 1 0.5 1% : newfile : restart
test "$(ls czesc*.wav | wc -l)" -ge 2 && echo podzielono
# oczekiwane: podzielono
```

### Przepis 9: spektrogram

```bash przepis
sox -n -r 48000 -c 1 ton.wav synth 3 sine 440 vol 0.5
sox ton.wav -n spectrogram -o spektrogram.png
test -s spektrogram.png && echo spektrogram-gotowy
# oczekiwane: spektrogram-gotowy
```

### Przepis 10: eksport do MP3 i FLAC

```bash przepis
sox -n -r 48000 -c 1 ton.wav synth 3 sine 440 vol 0.5
ffmpeg -hide_banner -loglevel error -y -i ton.wav -c:a libmp3lame -q:a 2 wynik.mp3
ffmpeg -hide_banner -loglevel error -y -i ton.wav -c:a flac wynik.flac
ffprobe -v error -show_entries stream=codec_name -of csv=p=0 wynik.mp3
ffprobe -v error -show_entries stream=codec_name -of csv=p=0 wynik.flac
# oczekiwane: mp3
# oczekiwane: flac
```

### Przepis 11: miks dwóch ścieżek

```bash przepis
sox -n -r 48000 -c 1 glos.wav synth 3 sine 440 vol 0.5
sox -n -r 48000 -c 1 podklad.wav synth 3 sine 220 vol 0.5
sox -m -v 1.0 glos.wav -v 0.3 podklad.wav miks.wav
sox --i -D miks.wav
# oczekiwane: 3.0
```

### Przepis 12: zrzut okna na własnym Xvfb

```bash przepis-bez-uruchomienia
# powód: uruchamia okno programu i serwer Xvfb, czyli proces okienkowy poza zakresem testu
sox -n -r 48000 -c 1 nagranie.wav synth 5 sine 440 vol 0.5
sh $SKILL_DIR/scripts/zrzut-okna-audacity.sh nagranie.wav ekran.png
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `qt.qpa.xcb: could not connect to display` | brak ekranu | `xvfb-run -a ...` albo własny `Xvfb :NN` |
| dziesiątki `ALSA lib ... cannot find card '0'` | brak karty dźwiękowej | ignoruj; odsłuch przez plik |
| plik z wiersza poleceń się nie otworzył | okno „Zweryfikuj wtyczki dźwiękowe” | człowiek klika „Zweryfikuj” lub „Pomiń tym razem” |
| szukasz `/tmp/audacity_script_pipe...` | Audacity 4.0 nie ma `mod-script-pipe` | przepisy wsadowe |
| `sox FAIL ... must have the same sample-rate` | pliki o różnych częstotliwościach | `sox in.wav -r 48000 out.wav` |
| po `loudnorm` plik ma 192 kHz | filtr pracuje na 192 kHz | `-ar 48000` |
| mowa po `noisered` brzmi metalicznie | za duża siła albo zły profil | siła 0,1 do 0,25; `deep-filter` |
| brak `libavformat.so.63`, M4A nie importuje | AppImage bez bibliotek FFmpeg | `ffmpeg -i plik.m4a plik.wav` |
| `Could not find the tokens file ... audiocom_cred.dat` | brak logowania do chmury | informacja, nie błąd |
| uruchomiony Audacity zajmuje pamięć | okno zostało | `kill` procesu i Xvfb |

## 8. Weryfikacja wyniku

1. Wejście zmierzone przed obróbką (`sox --i`, `loudnorm` z `print_format=json`).
2. Wynik w nowym pliku, oryginał nietknięty.
3. Częstotliwość i format wyjścia zgodne z zamówieniem (`ffprobe`).
4. Głośność zgodna z normą (−16, −14 lub −23 LUFS) i True Peak nie większy niż −1 dBTP.
5. Spektrogram przed i po obróbce porównany.
6. Dla pracy w oknie: procesy `audacity` i `Xvfb` zamknięte, zrzut zapisany.

## 9. Scenariusze zleceń

### Scenariusz A: wyrównaj głośność podcastu

1. Pomiar `loudnorm` z `print_format=json`.
2. Normalizacja w dwóch przebiegach z `-ar 48000`.
3. Sprawdź wynik pomiarem.

### Scenariusz B: usuń szum tła z nagrania mowy

1. `deep-filter nagranie.wav -o wynik/`.
2. Alternatywa: `noiseprof` z fragmentu samej ciszy i `noisered` o sile 0,1 do 0,25.
3. Porównaj spektrogramy.

### Scenariusz C: podziel nagranie na części

1. `sox ... silence 1 0.1 1% 1 0.5 1% : newfile : restart`.
2. Próg ciszy dobierz do szumu tła.
3. Dla mowy rozważ podział według transkrypcji (`whisperx`).

### Scenariusz D: człowiek poprawia nagranie w oknie

1. Przygotuj pliki w katalogu projektu.
2. Uruchom pulpit zdalny (skill `pulpit-zdalny-x11`).
3. Na tym ekranie uruchom `audacity plik.wav`.
4. Po pracy sprawdź wyeksportowany wynik pomiarem.

### Scenariusz E: plik z projektu `.aup3`

1. Poproś użytkownika o eksport ścieżek do WAV lub FLAC.
2. Alternatywnie otwórz projekt w oknie na pulpicie i wyeksportuj.
3. Nie składaj dźwięku z bazy projektu: nie było sprawdzane.

## 10. Lista kontrolna

- [ ] okno tylko wtedy, gdy człowiek naprawdę go potrzebuje,
- [ ] wejście zmierzone przed obróbką,
- [ ] wynik w nowym pliku,
- [ ] kolejność dla mowy: odszumianie, korektor, kompresor, głośność, limiter,
- [ ] głośność zgodna z platformą i True Peak nie większy niż −1 dBTP,
- [ ] procesy `audacity` i `Xvfb` zamknięte.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| Xvfb | wirtualny ekran w pamięci, bez monitora |
| AppImage | program zapakowany w jeden plik, tu rozpakowany |
| LUFS | jednostka głośności odbieranej |
| True Peak | prawdziwy szczyt sygnału w dBTP |
| LRA | zakres dynamiki głośności |
| noiseprof | profil szumu z fragmentu ciszy |
| `.aup3`, `.aup4` | formaty projektów Audacity |
| `mod-script-pipe` | wtyczka sterowania z Audacity 3.x, której w 4.0 nie ma |

## 12. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| wersja Audacity | `QT_QPA_PLATFORM=offscreen audacity --version` |
| informacja o pliku | `sox --i plik.wav` |
| przytnij | `sox in.wav out.wav trim OD DŁUGOŚĆ` |
| fade | `sox in.wav out.wav fade t 0.5 -0 1.0` |
| pomiar głośności | `ffmpeg -i in.wav -af loudnorm=...:print_format=json -f null -` |
| normalizacja | `ffmpeg -i in.wav -af loudnorm=... -ar 48000 out.wav` |
| odszumianie mowy | `deep-filter in.wav -o wynik/` |
| tempo | `rubberband -T 1.1 in.wav out.wav` |
| podział po ciszy | `sox in.wav out.wav silence ... : newfile : restart` |
| MP3 | `ffmpeg -i in.wav -c:a libmp3lame -q:a 2 out.mp3` |
| spektrogram | `sox in.wav -n spectrogram -o s.png` |
| łańcuch dla mowy | `sh scripts/lancuch-mowy.sh in.wav out.wav` |

## 13. Wzorce wywołań

Łańcuch obróbki mowy po odszumieniu:

```bash
sh scripts/lancuch-mowy.sh mowa.wav gotowa.wav
```

Pomiar głośności przed i po:

```bash
ffmpeg -hide_banner -i gotowa.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | grep -E '"input_(i|tp)"'
```

Zrzut okna dla człowieka:

```bash
sh scripts/zrzut-okna-audacity.sh nagranie.wav ekran.png
```

Nazwy plików zastąp wartościami ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Brak ekranu.** Własny Xvfb albo `xvfb-run -a`.
2. **Plik się nie otwiera.** Okno weryfikacji wtyczek blokuje start; człowiek je zamyka.
3. **M4A lub Opus nie importuje.** Skonwertuj `ffmpeg` do WAV.
4. **Metaliczny dźwięk po odszumieniu.** Zmniejsz siłę albo użyj `deep-filter`.
5. **Zła głośność.** Pomiar i drugi przebieg z `measured_*`.
6. **Plik 192 kHz po normalizacji.** Dodaj `-ar 48000`.

## 15. Szablon notatki z obróbki nagrania

1. Plik wejściowy: częstotliwość, kanały, długość.
2. Pomiar głośności przed obróbką.
3. Kolejność użytych operacji i polecenia.
4. Pomiar po obróbce.
5. Format i miejsce zapisu wyniku.

Zasady notatki: polecenia zapisuj dosłownie; nagrania klienta nie opuszczają serwera.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| człowiek chce zrobić to sam w oknie | pulpit zdalny |
| zlecenie opisane słowami z menu Audacity | sox i ffmpeg wsadowo |
| mowa z szumem | `deep-filter` |
| muzyka z szumem | `noisered` z ostrożną siłą |
| podcast na platformę | −16 lub −14 LUFS i True Peak −1 |
| projekt `.aup3` | eksport z okna |

## 17. Czego nie robić

- Nie szukaj `mod-script-pipe` w Audacity 4.0.
- Nie uruchamiaj okna bez potrzeby.
- Nie loguj się do chmury audio.com z serwera.
- Nie nadpisuj oryginalnych nagrań.
- Nie zostawiaj uruchomionych procesów `audacity` i `Xvfb`.

## 18. Pomiary

Sprawdzone 01.10.2026:

| Element | Wynik |
|---|---|
| `audacity --version` | `Audacity4 4.0.0` |
| okno główne na Xvfb | po około 1 s, rozmiar 1150 x 800 |
| operacje wsadowe na nagraniu 8 s | od 0,00 do 0,22 s (najwolniejszy `loudnorm` z pomiarem) |
| nagranie testowe | −11,75 LUFS, True Peak −7,96 dBTP, LRA 2,0 |

## 19. Łączenie z innymi programami

- `sox`, `ffmpeg`: cięcie, efekty, normalizacja, eksport.
- `deep-filter`: odszumianie mowy.
- `rubberband`: tempo i wysokość.
- `flac`, `lame`, `oggenc`, `opusenc`: kodeki.
- `audiowaveform`: obraz przebiegu.
- `demucs`, `audio-separator`, `whisperx`: separacja źródeł i transkrypcja.
- `pulpit-zdalny-x11`: praca człowieka w oknie.

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Odszum nagranie” | `deep-filter` albo `noisered`, porównanie widm |
| „Wyrównaj głośność” | `loudnorm` w dwóch przebiegach |
| „Przytnij ciszę z początku i końca” | `sox ... silence` lub `trim` |
| „Wyeksportuj do MP3” | `ffmpeg -c:a libmp3lame -q:a 2` |
| „Pokaż, jak wygląda nagranie” | `spectrogram` lub `audiowaveform` |

Po każdym zleceniu zapisz w raporcie: polecenia, pomiary przed i po oraz miejsce zapisu wyniku.

## 21. Kolejność pracy od początku

1. Zmierz plik wejściowy.
2. Odszum, jeśli trzeba.
3. Korektor, kompresor, normalizacja, limiter.
4. Pomiar końcowy.
5. Eksport do wymaganego formatu.

## 21a. Pytania do zleceniodawcy

1. Czy nagranie to mowa, czy muzyka?
2. Jaka jest docelowa platforma i głośność (podcast, YouTube, radio)?
3. Jaki format wyjścia jest wymagany (MP3, FLAC, WAV, częstotliwość)?
4. Czy człowiek chce pracować w oknie, czy ma to być obróbka wsadowa?
5. Czy nagrania zawierają dane osobowe (głos osób), które nie mogą opuścić serwera?

Odpowiedzi przesądzają o łańcuchu operacji, normie głośności i o tym, czy uruchamiać pulpit zdalny.

## 21b. Typowe skutki pomyłek

| Pomyłka | Skutek |
|---|---|
| szukanie `mod-script-pipe` | strata czasu: w wersji 4.0 nie istnieje |
| nadpisanie oryginału | utrata nagrania |
| `loudnorm` bez `-ar 48000` | plik 192 kHz |
| zbyt silne `noisered` | metaliczny dźwięk |
| zostawione procesy okna | zajęta pamięć i procesor |

## 22. Licencja programu

Audacity: GPL-2.0-or-later (fragmenty GPL-3.0); w paczce AppImage Qt 6 (LGPL-3.0), LAME (LGPL), FLAC (BSD),
FFmpeg (LGPL). Użycie komercyjne dozwolone; dystrybucja zmodyfikowanego programu wymaga udostępnienia źródeł.
Pliki dźwiękowe tworzone w programie należą do autora nagrania.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/odpowiedniki-menu-sox-ffmpeg.md` | gdy zlecenie jest opisane słowami z menu Audacity i trzeba je wykonać wsadowo |
| `references/glosnosc-i-odszumianie.md` | gdy chodzi o normalizację głośności, normy LUFS albo odszumianie |
| `references/okno-ustawienia-i-projekty.md` | gdy człowiek ma pracować w oknie, potrzebny jest zrzut, plik nie otwiera się albo chodzi o projekt `.aup3` |
| `scripts/lancuch-mowy.sh` | gdy trzeba przepuścić mowę przez korektor, kompresor, normalizację i limiter (przepis 6) |
| `scripts/zrzut-okna-audacity.sh` | gdy trzeba zrobić zrzut okna na własnym Xvfb (przepis 12) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audacity` · danaco-id-0483 · plik `SKILL.md`
