---
name: sfizz
description: Renderuje plik MIDI na realistyczny dźwięk WAV przy użyciu bibliotek instrumentów SFZ (fortepian koncertowy Salamander, orkiestra symfoniczna Sonatina, VSCO-2, VCSL, perkusja Virtuosity) — polecenie `sfizz_render` na serwerze Danaco. Użyj, gdy trzeba zamienić partyturę/kompozycję MIDI (własną, wygenerowaną programowo, albo eksportowaną z `musescore`/`lilypond`) w realistycznie brzmiące audio bez żywych muzyków ani drogich bibliotek komercyjnych — podkład fortepianowy, smyczki, dęte, perkusja orkiestrowa do materiału wideo/reklamy/prezentacji. Nie do syntezy ogólnego General MIDI z prostym SoundFontem (od tego `fluidsynth` z GeneralUser GS — szybsze, ale mniej realistyczne brzmienie), nie do generowania samej kompozycji/nut (od tego `musescore`/`lilypond`/`music21`), nie do miksowania/masteringu gotowego audio (od tego `sox`/`pedalboard` w `python-dzwiek`).
---

# sfizz_render — render MIDI przez biblioteki instrumentów SFZ

## 1. Do czego służy i mocne strony

`sfizz_render` (silnik sfizz, implementacja formatu SFZ — otwartego standardu opisu próbkowanych
instrumentów) zamienia plik MIDI na plik WAV, odtwarzając każdą nutę realną próbką nagranego instrumentu
zgodnie z regułami zdefiniowanymi w pliku `.sfz` (który sam nutę mapuje na konkretny plik nagrania, z
uwzględnieniem velocity, key-switchingu, warstw dynamiki itd.). W przeciwieństwie do syntezy SoundFont
(`fluidsynth` + `.sf2`), biblioteki SFZ na tym serwerze (Sonatina Symphonic Orchestra, VSCO-2, VCSL,
Salamander Grand Piano, Virtuosity Drums) oferują znacznie bogatsze, realistyczniejsze próbkowanie —
wielokrotne warstwy dynamiki, round-robin (różne próbki tej samej nuty losowane przy powtórzeniach), realne
pluck/legato dla instrumentów smyczkowych.

**Mocne strony:**

- **Realistyczne brzmienie orkiestrowe bez muzyków/studia nagraniowego** — Sonatina Symphonic Orchestra
  (dęte, smyczki, perkusja orkiestrowa), VSCO-2 Community Edition (podobny zakres), VCSL (Versilian
  Community Sample Library — szeroki wachlarz instrumentów świata), Virtuosity Drums (zestaw perkusyjny z
  wieloma wariantami miksu mikrofonowego), Salamander Grand Piano (koncertowy fortepian Yamaha C5).
- **Pełna kontrola technicznych parametrów renderu**: częstotliwość próbkowania wyjścia, jakość
  resamplingu, rozmiar bloku przetwarzania, limit polifonii (maksymalna liczba jednocześnie brzmiących
  głosów — istotne dla kontroli obciążenia CPU przy gęstej fakturze).
- **Bardzo szybki render** — dla krótkich fragmentów (kilka sekund) czas przetwarzania to ułamki sekund;
  nawet dłuższy utwór (1:43 minuty) wyrenderował się w niecałe 6 sekund (rozdz. 4).
- **Tryb gadatliwy (`-v`)** wypisuje diagnostykę: liczbę regionów SFZ załadowanych, liczbę ścieżek MIDI,
  liczbę zapisanych klatek — przydatne do automatycznej kontroli poprawności renderu bez odsłuchu.
- Format WAV wyjściowy gotowy do dalszej obróbki (miks, mastering, konwersja do finalnego formatu dostawy).

### Kiedy NIE używać i czym zastąpić

- **Ogólny render General MIDI (np. podgląd roboczy aranżacji, gdzie realizm brzmienia nie ma znaczenia)** —
  `fluidsynth` z SoundFontem `GeneralUser-GS.sf2` (`/danaco-nexus/danaco-programs/zasoby/media/instrumenty/generaluser-gs/`)
  jest szybszy i prostszy (jeden plik `.sf2` obsługuje wszystkie 128 programów GM naraz, bez potrzeby
  wybierania osobnego pliku `.sfz` na instrument).
- **Komponowanie/notacja muzyczna** — `musescore`/`lilypond` do zapisu nutowego i eksportu MIDI/MusicXML;
  `sfizz_render` przychodzi PO gotowej kompozycji, żeby ją „ożywić" brzmieniowo.
- **Miks wielu ścieżek z efektami (reverb, EQ, kompresja)** — `sfizz_render` renderuje surowy dźwięk
  instrumentu(ów) z jednego pliku SFZ; dalszy miks/mastering to `sox`, `pedalboard` (w `python-dzwiek`),
  albo `carla` (host wtyczek LV2/VST3 do ręcznego łańcucha efektów).
- **Synteza dźwięku od podstaw (bez próbek, czysto syntetyczna)** — `csound`/`faust`, nie sfizz (sfizz
  zawsze odtwarza nagrane próbki, nie generuje fal syntezatorem).
- **Śpiew/wokal** — biblioteki SFZ na serwerze to instrumenty, nie głosy; do wokalu `python-lektor-*`
  (mowa) albo `acestep-ace-lm` + `acestep-ace-synth` (śpiew w piosenkach generowanych AI, skill `acestep-cpp`).

## 2. Uruchamianie na serwerze Nexusa

- Polecenie: `sfizz_render` w `/danaco-nexus/danaco-programs/bin` (PATH).
- Wersja: brak flagi `--version` w tym buildzie (sprawdzone: `sfizz_render --help` nie wymienia takiej
  opcji) — traktuj jako aktualną instalację serwera, bez potrzeby jawnego numeru wersji w zadaniach.
- **Biblioteki instrumentów SFZ w nowym układzie katalogów**: `/danaco-nexus/danaco-programs/zasoby/media/instrumenty/`
  zawiera: `salamander-grand-piano/` (plik główny: `Salamander Grand Piano V3.sfz`), `sfz-sso/Sonatina
  Symphonic Orchestra/` (osobny plik `.sfz` na każdy instrument/artykulację, np. `Concert Harp.sfz`,
  `Trumpet Solo Legato.sfz`), `vsco-2-ce/` (osobne pliki w podkatalogach `Strings/`, `Brass/`, `Woodwinds/`,
  `Percussion/`, `Keys/`), `vcsl/` (osobne pliki w podkatalogach wg klasyfikacji instrumentów: `Chordophones/`,
  `Aerophones/`, `Membranophones/`, `Idiophones/`, `Electrophones/`), `virtuosity-drums/Programs/` (kilka
  wariantów zestawu perkusyjnego wg miksu mikrofonowego, np. `01-basic-kit.sfz`, `08-vintage-mic.sfz`).
  **Uwaga**: `generaluser-gs/` w tym samym katalogu to plik **SoundFont `.sf2`**, nie SFZ — dla niego użyj
  `fluidsynth`, nie `sfizz_render`.
- Praca bez okna, CPU, bardzo lekka dla typowych fragmentów — testy poniżej to ułamki sekund do
  pojedynczych sekund nawet dla ponad-minutowego utworu. Nie wymaga `nice`/`ionice`/`timeout` w praktyce dla
  pojedynczych renderów; przy wsadowym renderowaniu wielu długich utworów naraz zastosuj ogólną zasadę
  serwera (jeden ciężki proces naraz).

## 3. Przegląd opcji istotnych w praktyce

Wzorzec: `sfizz_render --sfz plik.sfz --midi plik.mid --wav wyjscie.wav [opcje]`.

| Opcja | Znaczenie |
|---|---|
| `--sfz <plik>` | plik instrumentu SFZ (wymagany) |
| `--midi <plik>` | plik MIDI wejściowy (wymagany) |
| `--wav <plik>` | plik WAV wyjściowy (wymagany) |
| `-s`, `--samplerate <Hz>` | częstotliwość próbkowania wyjścia (domyślnie 48000) |
| `-b`, `--blocksize <N>` | rozmiar bloku przetwarzania (wpływa na precyzję/wydajność, rzadko trzeba zmieniać) |
| `-q`, `--quality <N>` | jakość resamplingu wewnętrznego próbek |
| `-p`, `--polyphony <N>` | maksymalna liczba jednocześnie brzmiących głosów — ogranicz przy gęstej fakturze, żeby kontrolować zużycie CPU/pamięci |
| `-v`, `--verbose` | wypisz diagnostykę: liczbę regionów SFZ, ścieżek MIDI, zapisanych klatek |
| `--log <plik>` | zapisz logi do pliku |
| `--use-eot` | zakończ render na ostatnim komunikacie End-of-Track MIDI (przydatne, gdy plik MIDI ma „ogon" ciszy do przycięcia) |

## 4. Przetestowane przepisy krok po kroku

Testy na fortepianie Salamander
Grand Piano V3 i perkusji Virtuosity Drums, z krótkim MIDI wygenerowanym programowo (4 nuty) oraz demo MIDI
z biblioteki GeneralUser GS (1:43 min, wieloinstrumentalny).

### Przepis 1 — render fortepianowy z gotowego pliku MIDI (typowy podkład)

```bash
sfizz_render --sfz "/danaco-nexus/danaco-programs/zasoby/media/instrumenty/salamander-grand-piano/Salamander Grand Piano V3.sfz" \
  --midi utwor.mid --wav podklad_piano.wav
```

**Wynik próby**: dla 1:43-minutowego, wieloinstrumentalnego demo MIDI (SFZ interpretuje wszystkie ścieżki
jako fortepian, niezależnie od oryginalnych programów GM w pliku) — **5,79 s czasu rzeczywistego**, wynik
WAV 48 kHz/16-bit/stereo, 19,9 MB, długość dokładnie zgodna z długością MIDI (1:43,64). Bardzo dobry stosunek
czasu renderu do długości materiału (ok. 18× szybciej niż czas rzeczywisty odtwarzania).

### Przepis 2 — kontrola częstotliwości próbkowania wyjścia (np. pod standard 44,1 kHz do płyty/streamingu)

```bash
sfizz_render --sfz piano.sfz --midi krotki.mid --wav wynik_44k1.wav -s 44100
```

**Wynik próby**: 0,165 s dla 4,7-sekundowego fragmentu, wynik potwierdzony przez `soxi` jako 44100 Hz —
domyślne 48 kHz (standard produkcji wideo) łatwo nadpisać na 44,1 kHz (standard muzyczny/CD) bez dodatkowego
kroku resamplingu przez `sox`/`ffmpeg`.

### Przepis 3 — render perkusji orkiestrowej/zestawu bębnów

```bash
sfizz_render --sfz "/danaco-nexus/danaco-programs/zasoby/media/instrumenty/virtuosity-drums/Programs/01-basic-kit.sfz" \
  --midi rytm.mid --wav perkusja.wav
```

**Wynik próby**: 0,441 s dla krótkiego fragmentu. **Ważne**: mapowanie nut MIDI na konkretne elementy
zestawu (stopa, werbel, hi-hat itd.) jest zdefiniowane w pliku `.sfz` zgodnie z konwencją General MIDI
Percussion (nuta 36 = stopa, 38 = werbel, 42 = zamknięty hi-hat itd.) — pisząc/generując partię perkusyjną
programowo, trzymaj się tego mapowania, żeby trafić w oczekiwane brzmienia; inaczej dostaniesz przypadkowe
dźwięki z zestawu.

### Przepis 4 — limit polifonii (kontrola obciążenia przy gęstej fakturze orkiestrowej)

```bash
sfizz_render --sfz orkiestra.sfz --midi partytura.mid --wav wynik.wav --polyphony 32 -v
```

**Wynik próby** (z `-v`, limit 8 na krótkim materiale): log potwierdził `Polyphony Max: 8`,
`1121 regions in the SFZ` (liczba zdefiniowanych regionów próbek w pliku fortepianu — miara złożoności
instrumentu), `1 tracks in the SMF`, `Wrote 225280 frames`. Dla gęstych partytur orkiestrowych z wieloma
nakładającymi się głosami warto podnieść limit (np. do 64–128), żeby uniknąć ucinania nut przy przekroczeniu
domyślnego limitu; dla prostych podkładów solo domyślna wartość wystarcza.

### Przepis 5 — łańcuch: render → konwersja do MP3 finalnej dostawy

```bash
sfizz_render --sfz piano.sfz --midi utwor.mid --wav surowy.wav
lame -q 2 surowy.wav finalny.mp3
```

**Wynik próby**: render 0,165 s + kodowanie LAME (jakość `-q 2`, wysoka) — plik MP3 128 kbps, 75,6 KB dla
4,7 s materiału. Standardowy łańcuch dostawy: render SFZ → WAV bezstratny (do dalszej edycji/miksu) → MP3/AAC
dopiero na samym końcu, po ewentualnym miksie z innymi ścieżkami.

### Przepis 6 — obsługa błędu brakującego pliku SFZ (kontrola w skrypcie)

```bash
sfizz_render --sfz nieistniejacy.sfz --midi utwor.mid --wav wynik.wav
echo "kod wyjścia: $?"
```

**Wynik próby**: komunikat `SFZ file <ścieżka> does not exist or is not a regular file`, **kod wyjścia
255** — jednoznaczny sygnał błędu do sprawdzenia w skrypcie/agencie przed próbą dalszego przetwarzania
nieistniejącego pliku wynikowego.

### Przepis 7 — render z ograniczeniem do End-of-Track (przycięcie „ogona" ciszy)

```bash
sfizz_render --sfz instrument.sfz --midi utwor_z_cisza_na_koncu.mid --wav przyciety.wav --use-eot
```

Przydatne, gdy plik MIDI eksportowany z sekwencera ma sztuczną ciszę na końcu (np. przez marker końca
utworu ustawiony za daleko) — `--use-eot` kończy render dokładnie na ostatnim komunikacie End-of-Track,
zamiast dodawać zbędną ciszę na końcu pliku WAV.

### Przepis 8 — dobór biblioteki wg instrumentacji (praktyczny przewodnik wyboru)

| Potrzebny instrument | Ścieżka SFZ |
|---|---|
| Fortepian koncertowy | `salamander-grand-piano/Salamander Grand Piano V3.sfz` |
| Smyczki/dęte/harfa orkiestrowe (solo) | `sfz-sso/Sonatina Symphonic Orchestra/<Instrument>.sfz` |
| Szerszy wybór smyczków/dętych/klawiszy | `vsco-2-ce/<Kategoria>/<Instrument>.sfz` |
| Instrumenty świata (etniczne, perkusjonalia) | `vcsl/<Klasyfikacja>/<Instrument>.sfz` |
| Zestaw perkusyjny (różne miksy mikrofonowe) | `virtuosity-drums/Programs/<wariant>.sfz` |

Każda ścieżka zawiera wiele wariantów artykulacji (np. w SSO osobne pliki dla legato/staccato/marcato tego
samego instrumentu) — przed renderem przejrzyj katalog (`find <ścieżka> -iname "*.sfz"`), żeby wybrać
artykulację pasującą do frazy w partyturze.

### Przepis 9 — render wieloma instrumentami przez osobne ścieżki i miks (orkiestra warstwowa)

```bash
sfizz_render --sfz smyczki.sfz --midi smyczki_partia.mid --wav smyczki.wav
sfizz_render --sfz trabka.sfz --midi trabka_partia.mid --wav trabka.wav
sox -m smyczki.wav trabka.wav miks.wav
```

`sfizz_render` renderuje jeden plik MIDI przez jeden instrument SFZ naraz — pełną orkiestrację (kilka
instrumentów grających razem) buduje się przez osobny render każdej partii na osobny plik MIDI, a potem miks
(`sox -m` = mix, sumowanie ścieżek) albo złożenie w DAW/`ffmpeg` z kontrolą poziomów każdej ścieżki osobno.

## 5. Jakość studyjna, wydajność, limity i pułapki

- **Jeden plik SFZ = jeden instrument** — nie ma wbudowanego multi-instrumentu jak w SoundFont GM; do
  utworu wieloinstrumentalnego trzeba renderować każdą partię osobno (przepis 9) i zmiksować.
- **Mapowanie GM Percussion trzeba zachować przy komponowaniu partii perkusyjnej** — inaczej losowe
  brzmienia zamiast oczekiwanych elementów zestawu (przepis 3).
- **1121 regionów w samym pliku fortepianu** (test przepisu 4) pokazuje, jak złożone bywają biblioteki SFZ
  — pierwsze wywołanie na dużej bibliotece może zająć nieco więcej czasu na wczytanie/analizę regionów niż
  kolejne, choć w testach różnica była niezauważalna przy krótkich fragmentach.
- **Domyślna częstotliwość 48 kHz** (standard wideo) — dla materiału muzycznego/streamingu pamiętaj o `-s
  44100`, jeśli to wymóg dostawy.
- **Brak wbudowanych efektów (reverb, EQ)** — surowy render SFZ bywa „suchy" (bez pogłosu sali koncertowej);
  dla brzmienia studyjnego dodaj pogłos/EQ w dalszym kroku (`sox reverb`, `pedalboard` w `python-dzwiek`,
  albo wtyczka LV2 przez `lv2apply`/`carla`).
- **Wydajność**: renderowanie jest szybsze niż czas rzeczywisty odtwarzania (ok. 15–20×) nawet na tym CPU
  serwera — nie stanowi wąskiego gardła nawet dla dłuższych utworów wieloinstrumentalnych renderowanych
  partiami.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuchy:**

1. `musescore`/`lilypond` (komponowanie/eksport MIDI z partytury) → `sfizz_render` (render brzmieniowy) →
   `sox -m` (miks partii) → `sox reverb`/`pedalboard` (przestrzeń/efekty) → `lame`/`ffmpeg` (finalny format).
2. `acestep-cpp`/`python-stable-audio` (generowanie AI całego podkładu) vs. `sfizz_render` (dokładna,
   kontrolowana kompozycja nuta po nucie) — wybór zależy od tego, czy potrzebna jest precyzyjna kontrola
   nutowa (sfizz) czy szybka generacja z opisu tekstowego (AI).
3. `sfizz_render` (render instrumentu) → `demucs`/`python-dzwiek` (jeśli trzeba połączyć z istniejącym
   nagraniem wokalnym rozdzielonym z innego materiału) → finalny miks.
4. `fluidsynth` (szybki szkic roboczy GM) → akceptacja aranżacji → `sfizz_render` (finalny, realistyczny
   render tych samych partii MIDI przez biblioteki SFZ) — typowy przepływ „szkic szybko, finalny render
   dokładnie".

**Weryfikacja wyniku:**

- **`soxi wynik.wav`** — kontrola długości (powinna odpowiadać długości MIDI wejściowego, ewentualnie z
  ogonem pogłosu/wybrzmiewania instrumentu na końcu), częstotliwości próbkowania, liczby kanałów.
- **Tryb `-v`** — `1121 regions in the SFZ` (poprawne wczytanie biblioteki), `N tracks in the SMF`
  (zgodność z liczbą ścieżek w pliku MIDI), `Wrote N frames` (niepusty wynik).
- **Kod wyjścia** — 255 przy brakującym/błędnym pliku wejściowym (przepis 6); zawsze sprawdzaj przed
  dalszym przetwarzaniem.
- **Kontrola wzrokowa/słuchowa spektrogramu** — `sox wynik.wav -n spectrogram -o spektrogram.png` do
  szybkiej kontroli, że nagranie nie jest ciszą/klipuje (widoczne przycięcie szczytów na spektrogramie).

## 7. Licencja

Sfizz (silnik) jest wydawany na licencji **BSD 2-Clause** — pełne użycie komercyjne bez ograniczeń.
Biblioteki instrumentów mają **zróżnicowane i nierównoważne** licencje — sprawdzone bezpośrednio w plikach
`LICENSE` każdej biblioteki na serwerze:

- **Salamander Grand Piano** — Creative Commons **Attribution 3.0 (CC-BY 3.0)** — użycie komercyjne
  dozwolone, ale **wymaga uznania autorstwa** (podania źródła próbek) w materiale, w którym są użyte.
- **VSCO-2 Community Edition** — **CC0 1.0** (domena publiczna, bez żadnych ograniczeń, bez wymogu
  atrybucji).
- **VCSL (Versilian Community Sample Library)** — **CC0 1.0** (domena publiczna).
- **Virtuosity Drums** — **CC0 1.0** (domena publiczna).
- **Sonatina Symphonic Orchestra** — ⚠️ **Creative Commons Sampling Plus 1.0**, NIE CC0/CC-BY. Ta licencja
  jest istotnie węższa: pozwala swobodnie próbkować, remiksować i tworzyć na jej podstawie nowe utwory
  (także komercyjnie), ale **nie daje jasnego, ogólnego prawa do komercyjnego wykorzystania renderu
  odtwarzającego niezmieniony/rozpoznawalny fragment biblioteki jako gotowy podkład** (np. wprost jako
  ścieżka dźwiękowa reklamy bez przetworzenia) — traktuj SSO jako **wymagające dodatkowej weryfikacji
  prawnej przed użyciem w materiale komercyjnym klienta**, w odróżnieniu od pozostałych czterech bibliotek
  na tym serwerze, które są bezpiecznie CC0/CC-BY. Do bezpiecznego komercyjnego podkładu orkiestrowego
  pierwszym wyborem powinno być **VSCO-2** lub **VCSL** (obie CC0), nie SSO.

**Zawsze sprawdź plik `LICENSE` w konkretnym katalogu biblioteki** (`/danaco-nexus/danaco-programs/zasoby/media/
instrumenty/<biblioteka>/LICENSE`) przed dostawą materiału klientowi — nie zakładaj, że wszystkie biblioteki
SFZ na serwerze mają tę samą, prostą licencję.
