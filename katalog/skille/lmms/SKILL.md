---
name: lmms
description: "LMMS 1.2.2 (AppImage) na serwerze Danaco: sekwencer muzyczny z syntezatorami (TripleOscillator, LB302, Organic, ZynAddSubFX i inne), samplami i efektami, używany bez okna: render projektów .mmp/.mmpz do WAV, OGG albo MP3 (render), osobno ścieżka po ścieżce (rendertracks), rozpakowanie projektu do XML (upgrade) oraz projekty generowane kodem w Pythonie (melodia z presetu .xpf + perkusja z sampli) i zmiany tempa/głośności przez edycję XML. Użyj, gdy pada: wyrenderuj projekt LMMS, podkład z pliku .mmpz, stemy/ścieżki osobno, zmień tempo projektu, wygeneruj prosty podkład z nut i sampli perkusji. Import MIDI bez okna nie działa (zawiesza się) – plik .mid renderuj przez fluidsynth; muzyka z opisu słownego – ace-step, stable-audio; pojedyncze brzmienie syntezatora – zynaddsubfx."
license: "LMMS – GNU GPL v2 lub nowsza; wyrenderowany dźwięk nie podlega licencji programu; przykładowe projekty, presety i sample mają licencje autorów (projekty demonstracyjne w większości CC BY-SA / CC BY – sprawdź przed użyciem komercyjnym)."
---

# LMMS – projekty muzyczne bez okna: render, ścieżki, generowanie kodem

## 1. Do czego służy i kiedy nie

LMMS to cyfrowa stacja robocza (DAW) z wbudowanymi syntezatorami, odtwarzaczem sampli, sekwencerem
perkusji (Beat/Bassline), mikserem i efektami (LADSPA, wbudowane). Na serwerze pracuje **bez okna**:
renderuje gotowe projekty, rozdziela je na ścieżki i przyjmuje projekty wygenerowane skryptem (projekt to
zwykły XML).

| Zadanie | Narzędzie |
|---|---|
| Render projektu `.mmp`/`.mmpz` (od człowieka, z demo, z generatora) | **lmms render** |
| Osobne pliki ścieżek (stemy) do miksu lub wideo | **lmms rendertracks** |
| Prosty podkład z nut i sampli perkusji, zapisany kodem | **lmms** + generator (przepis 5) |
| Odtworzenie pliku `.mid` z bankiem SF2 | `fluidsynth -F wynik.wav bank.sf2 plik.mid` |
| Pojedynczy akord/dźwięk z brzmienia syntezatora | `zynaddsubfx` (render przez `/HDDRecorder`) |
| Muzyka z opisu słownego | skille `ace-step`, `acestep-cpp`; polecenie `stable-audio` |
| Nuty do druku | `lilypond`, `musescore` |
| Obróbka gotowego nagrania | `sox`, `ffmpeg` |

Kiedy **nie** używać: do importu MIDI bez okna (zawiesza się – przepis 9), do edycji projektu „ręcznie”
(to praca człowieka w oknie na komputerze właściciela), do miksu na poziomie profesjonalnego masteringu
(LMMS nie ma limitera na sumie – pilnuj poziomów, przepis 7).

## 2. Co jest na serwerze

| Element | Ścieżka / wartość |
|---|---|
| Polecenie | `lmms` → `/danaco/programy/bin/lmms` (AppImage rozpakowany w `/danaco/programy/dzwiek/lmms/program/app`) |
| Dane LMMS | `/danaco/programy/dzwiek/lmms/program/app/usr/share/lmms/` (dalej `$LM`) |
| Przykładowe projekty | `$LM/projects/demos/` (27, np. `Root84-Initialize.mmpz`, `unfa-Spoken.mmpz`), `$LM/projects/shorties/` (8, np. `Root84-TrancyLoop.mmpz`) |
| Szablony | `$LM/projects/templates/` (`default.mpt`, `Empty.mpt`, `TR808.mpt`, `CR8000.mpt`, `AcousticDrumset.mpt`, `ClubMix.mpt`) |
| Presety instrumentów `.xpf` | `$LM/presets/<instrument>/` – TripleOscillator 72, OpulenZ 15, BitInvader 14, Kicker 10, Organic 10, LB302 6, SID 6, AudioFileProcessor 6, Nescaline 5, Monstro 4, Watsyn 3, Vibed 2; ZynAddSubFX – 954 pliki `.xiz` w podkatalogach |
| Sample | `$LM/samples/` – `drums` (np. `kick01.ogg`, `snare01.ogg` – 17 werbli, `hihat_closed01.ogg`, `clap01.ogg`, `crash01.ogg`), `basses`, `bassloops`, `beats`, `drumsynth`, `effects`, `instruments`, `latin`, `misc`, `shapes`, `stringsnpads`, `waveforms` |
| Wtyczki | `/danaco/programy/dzwiek/lmms/program/app/usr/lib/lmms/` – m.in. tripleoscillator, lb302, organic, zynaddsubfx, sf2player, audiofileprocessor, kicker, monstro, watsyn, reverbsc, delay, eq, bitcrush, dynamicsprocessor, ladspaeffect, midiimport, midiexport |
| Wersja | `lmms --version` → `LMMS 1.2.2` |
| Konfiguracja | zawsze `-c ./lmmsrc` (plik w katalogu roboczym) – dom konta jest zamknięty do zapisu |

Komunikaty przy każdym starcie (`Carla appears to be installed…`, `Jack appears to be installed…`,
`Notice: could not set realtime priority.`) pochodzą ze skryptu AppImage i są nieszkodliwe.

## 3. Akcje i opcje wiersza poleceń

| Akcja | Działanie |
|---|---|
| `render <projekt>` | jeden plik dźwiękowy (`-o plik`) |
| `rendertracks <projekt>` | plik na każdą ścieżkę (`-o katalog` – **katalog musi istnieć**), nazwy `1_Melodia.wav`, `2_Stopa.wav` |
| `upgrade <wej> [wyj]` | zapis projektu w bieżącym formacie; z `.mmpz` daje czytelny XML `.mmp` – **bez ekranu** |
| `dump <wej>` | XML skompresowanego projektu na wyjście – wymaga ekranu (`xvfb-run -a`); wygodniej `upgrade` |
| bez akcji | okno edytora (tylko człowiek; na serwerze nie używać) |

| Opcja renderu | Znaczenie |
|---|---|
| `-f wav\|ogg\|mp3` | format; `flac` jest w pomocy, ale ta wersja zwraca `Invalid output format flac.` – FLAC przez ffmpeg |
| `-o` | plik/katalog wyjścia – **bez `-o` render nadpisuje plik projektu** |
| `-b 192` | przepływność OGG/MP3 w kb/s (domyślnie 160) |
| `-s 48000` | częstotliwość (44100–192000) |
| `-a` | WAV 32-bit float (zapas na dalszą obróbkę) |
| `-i sincbest` | interpolacja (`linear`, `sincfastest` – domyślna, `sincmedium`, `sincbest`) |
| `-x 1\|2\|4\|8` | nadpróbkowanie (domyślnie 2) |
| `-l` | render jako pętla (długość według znaczników pętli) |
| `-m s\|j\|m` | stereo MP3: stereo, joint (domyślnie), mono |
| `-p plik` | profilowanie renderu |
| `-c plik` | plik konfiguracji (opcja globalna – zawsze `-c ./lmmsrc`) |

## 4. Przepisy (sprawdzone na serwerze 01.10.2026)

Wszystkie polecenia zakładają katalog roboczy projektu (np. `$TMPDIR/lmms` albo katalog zadania) i
`LM=/danaco/programy/dzwiek/lmms/program/app/usr/share/lmms`.

### Przepis 1. Render gotowego projektu do WAV, MP3, OGG

```bash
lmms render projekt.mmpz -f wav -o podklad.wav -c ./lmmsrc 2>render.err      # WAV 16 bit, 44,1 kHz
lmms render projekt.mmpz -f mp3 -b 192 -o podklad.mp3 -c ./lmmsrc 2>>render.err
lmms render projekt.mmpz -f ogg -o podklad.ogg -c ./lmmsrc 2>>render.err
lmms render projekt.mmpz -f wav -a -s 48000 -o podklad32.wav -c ./lmmsrc 2>>render.err   # float, 48 kHz
ffmpeg -v error -i podklad32.wav -c:a flac podklad.flac                     # FLAC zamiast -f flac
soxi -D podklad.wav; sox podklad.wav -n stats 2>&1 | grep -E 'Pk lev|RMS lev'
```

Na stderr LMMS wypisuje pasek postępu (setki linii `|----   | 42%`) – zawsze przekierowuj `2>plik`,
bo zaleje dziennik zadania. Pomiary (render OGG, jeden proces):

| Projekt | Długość utworu | Czas renderu | Pamięć |
|---|---|---|---|
| `shorties/Root84-TrancyLoop.mmpz` | 9 s | 0,7 s | – |
| `demos/TobyDox-Psycho.mmpz` | 176 s | 8,6 s | 96 MB |
| `demos/Root84-Initialize.mmpz` | 365 s | 20,1 s | 158 MB |
| `demos/unfa-Spoken.mmpz` | 401 s | 53,0 s | 482 MB |

Render jest szybszy od czasu rzeczywistego (7–20×), zależnie od liczby instrumentów i efektów.

### Przepis 2. Stemy – każda ścieżka osobno

```bash
mkdir -p sciezki                                   # bez tego: "Could not open file ./sciezki/3_Werbel.wav"
lmms rendertracks projekt.mmp -f wav -o sciezki -c ./lmmsrc 2>/dev/null
for f in sciezki/*.wav; do echo "$f $(sox "$f" -n stats 2>&1 | awk '/Pk lev dB/{print "pk="$4} /RMS lev dB/{print "rms="$4}' | tr '\n' ' ')"; done
```

Próba (projekt z przepisu 5): `1_Melodia.wav pk=-0.00 rms=-18.73`, `2_Stopa.wav pk=-0.00 rms=-11.64`,
`3_Werbel.wav pk=-1.96 rms=-26.98` – od razu widać, które ścieżki przesterowują sumę. Stemy przydają się
do miksu w `sox -m`, do montażu wideo (muzyka bez perkusji pod lektora) i do diagnozy ciszy.

### Przepis 3. Projekt jako czytelny XML (bez ekranu)

```bash
lmms upgrade "$LM/projects/shorties/Root84-TrancyLoop.mmpz" tr.mmp -c ./lmmsrc >/dev/null 2>&1
grep -o '<head [^>]*>' tr.mmp            # tempo (bpm), głośność (mastervol), transpozycja (masterpitch)
python3 -c "import xml.etree.ElementTree as E; [print(t.get('type'), t.get('name')) for t in E.parse('tr.mmp').getroot().iter('track')]"
```

Wynik próby: 49 kB XML, `bpm="133"`, `mastervol="10"`, ścieżki: `1 Beat/Bassline 0`, sample perkusji,
`0 Bass`, `0 Pads`, `0 Lead`, `6 Automation track`. Typy ścieżek: 0 instrument, 1 Beat/Bassline,
2 sample (audio), 5/6 automatyka. Bez LMMS: `.mmpz` to 4 bajty długości + zlib:
`python3 -c "import zlib,sys; sys.stdout.write(zlib.decompress(open('p.mmpz','rb').read()[4:]).decode())"`.

### Przepis 4. Zmiana tempa, głośności, wyciszenie ścieżki – edycja XML

```python
import xml.etree.ElementTree as ET
t = ET.parse("tr.mmp"); root = t.getroot()
h = root.find("head"); h.set("bpm", "100")             # tempo
h.set("mastervol", "10")                               # głośność główna w % (projekt miał 10)
for tr in root.iter("track"):
    if tr.get("name") == "Lead": tr.set("muted", "1")   # wycisz ścieżkę po nazwie
t.write("tr100.mmp", encoding="unicode", xml_declaration=True)
```

Próba: ten sam projekt przy 133 BPM – 9,02 s, przy 100 BPM – 12,00 s (stosunek 1,33 zgodny z tempem).
Zapis bez `<!DOCTYPE lmms-project>` LMMS przyjmuje bez ostrzeżeń. Transpozycja całości: `masterpitch`
w półtonach (np. `-2`); głośność ścieżki: atrybut `vol` w `instrumenttrack` (procent, 0–200).

### Przepis 5. Podkład wygenerowany kodem: melodia z presetu + perkusja z sampli

Projekt LMMS to XML, więc prosty podkład można zbudować skryptem i wyrenderować. Ticki: takt 4/4 = 192,
ćwierćnuta = 48, ósemka = 24. Klawisze LMMS: **57 = A4 (440 Hz)**, 60 = C5 – numeracja przesunięta
o 12 względem MIDI (MIDI A4 = 69).

```python
# generuj.py – projekt LMMS (.mmp) z kodu: melodia z presetu .xpf + perkusja z sampli AudioFileProcessor
import xml.etree.ElementTree as ET, copy, sys
LM = "/danaco/programy/dzwiek/lmms/program/app/usr/share/lmms"
TAKT = 192; CW = TAKT // 4          # ticki: takt 4/4 = 192, ćwierćnuta = 48

def sciezka_z_presetu(xpf, nazwa, vol=None):
    it = ET.parse(xpf).getroot().find("instrumenttracksettings/instrumenttrack")
    if vol is not None: it.set("vol", str(vol))       # głośność ścieżki 0–200 (%)
    t = ET.Element("track", type="0", name=nazwa, muted="0", solo="0")
    t.append(copy.deepcopy(it)); return t

def sciezka_sampla(plik, nazwa, vol=100):
    t = ET.Element("track", type="0", name=nazwa, muted="0", solo="0")
    it = ET.SubElement(t, "instrumenttrack", vol=str(vol), pan="0", fxch="0", pitch="0", basenote="57",
                       pitchrange="1", usemasterpitch="1")
    ins = ET.SubElement(it, "instrument", name="audiofileprocessor")
    ET.SubElement(ins, "audiofileprocessor", src=plik, sframe="0", eframe="1", lframe="0",
                  stutter="0", amp="100", reversed="0", looped="0", interp="1")
    ET.SubElement(it, "fxchain", numofeffects="0", enabled="0")
    return t

def wzorzec(t, pos, nuty, nazwa="p"):
    """nuty: lista (pozycja_ticki, klawisz, dlugosc_ticki, glosnosc 0-200); klawisz 57 = A4 (440 Hz)."""
    p = ET.SubElement(t, "pattern", pos=str(pos), name=nazwa, muted="0", type="1", steps="16")
    for poz, k, d, v in nuty:
        ET.SubElement(p, "note", pos=str(poz), key=str(k), len=str(d), vol=str(v), pan="0")

bpm = int(sys.argv[2]) if len(sys.argv) > 2 else 110
proj = ET.Element("lmms-project", version="1.0", creator="LMMS", creatorversion="1.2.2", type="song")
ET.SubElement(proj, "head", bpm=str(bpm), mastervol="100", masterpitch="0", timesig_numerator="4", timesig_denominator="4")
song = ET.SubElement(proj, "song")
tc = ET.SubElement(song, "trackcontainer", type="song")

PRESET = sys.argv[3] if len(sys.argv) > 3 else "TripleOscillator/Bell.xpf"
mel = sciezka_z_presetu(f"{LM}/presets/{PRESET}", "Melodia", vol=20)
gama = [57, 59, 60, 62, 64, 62, 60, 59]           # A4 H4 C5 D5 E5 D5 C5 H4
for takt in range(2):                               # 2 takty ósemek
    wzorzec(mel, takt * TAKT, [(i * (CW // 2), gama[(i + takt * 4) % 8], CW // 2, 100) for i in range(8)], f"m{takt}")
tc.append(mel)
stopa = sciezka_sampla("drums/kick01.ogg", "Stopa", vol=40)
wzorzec(stopa, 0, [(b * CW, 57, CW // 2, 100) for b in range(8)])
tc.append(stopa)
werbel = sciezka_sampla("drums/snare01.ogg", "Werbel", vol=60)
wzorzec(werbel, 0, [(b * CW, 57, CW // 2, 100) for b in (1, 3, 5, 7)])
tc.append(werbel)
ET.SubElement(song, "fxmixer").append(ET.Element("fxchannel", num="0", name="Master", volume="1", muted="0", soloed="0"))
ET.SubElement(song, "timeline", lp0pos="0", lp1pos=str(2 * TAKT), lpstate="0")
ET.SubElement(song, "controllers")
ET.indent(proj)
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0"?>\n<!DOCTYPE lmms-project>\n'); f.write(ET.tostring(proj, encoding="unicode"))
```

```bash
python3 generuj.py utwor.mmp 110                                   # domyślnie TripleOscillator/Bell
python3 generuj.py utwor.mmp 120 LB302/AcidLead.xpf                # inny preset z $LM/presets
lmms render utwor.mmp -f wav -o utwor.wav -c ./lmmsrc 2>/dev/null
```

Wyniki prób: 2 takty przy 110 BPM → 6,55 s (z wybrzmieniem), render 0,2 s. Pierwsza wersja z
głośnościami 45/100/80 dawała **przester** (szczyt 0 dBFS, 2 040 próbek na granicy) – po zmianie na
20/40/60: szczyt -0,67 dBFS, RMS -18,3 dB. Presety: `LB302/AcidLead.xpf` pk -0,48, `Organic/organ_blues.xpf`
pk -1,66. Sample: ścieżka względna (`drums/kick01.ogg`) liczy się od `$LM/samples`; własny plik podawaj
**ścieżką bezwzględną** (sprawdzone z WAV wygenerowanym przez zynaddsubfx). Presetów ZynAddSubFX
(`.xiz`) ta funkcja nie wczyta – to inny format; brzmienie Zyn renderuj skillem `zynaddsubfx`.

### Przepis 6. Pętla do strony, gry albo wideo

```bash
lmms render utwor.mmp -l -f wav -o petla.wav -c ./lmmsrc 2>/dev/null   # dokładnie od lp0pos do lp1pos
sox petla.wav petla4.wav repeat 3                                       # 4 powtórzenia bez przerw
ffmpeg -v error -y -i petla.wav -c:a libopus -b:a 96k petla.webm
```

Próba: z `-l` – 4,362 s (teoria: 2 takty × 4 × 60 / 110 = 4,364 s), bez `-l` – 6,545 s (z ogonem
pogłosu i wybrzmienia). `repeat 3` → 17,45 s. Znaczniki pętli: `<timeline lp0pos="0" lp1pos="384">` w
tickach. Do pętli w przeglądarce Opus/WebM i AAC/M4A; w grach często OGG Vorbis (`-f ogg`).

### Przepis 7. Poziomy i przygotowanie do publikacji

LMMS **nie ma limitera** na sumie – kilka głośnych ścieżek łatwo przesteruje wynik, a kod wyjścia 0
nic o tym nie mówi. Procedura:

1. `sox wynik.wav -n stats` – `Pk lev dB` blisko 0,00 i duży `Pk count` (tysiące) = przester.
2. `rendertracks` (przepis 2) – znajdź ścieżkę z najwyższym poziomem, obniż jej `vol` (przepis 4/5).
3. Render z zapasem (szczyt ok. -3 dBFS) i dopiero potem głośność docelowa:
   `ffmpeg -i wynik.wav -af loudnorm=I=-14:TP=-1:LRA=11 -ar 48000 publikacja.wav` (serwisy muzyczne
   ok. -14 LUFS, wideo w sieci -14…-16, podcast -16, radio/telewizja EBU R128 -23).
4. Kontrola: `ffmpeg -i publikacja.wav -af ebur128=framelog=quiet -f null - 2>&1 | grep ' I:'`.

### Przepis 8. Przegląd brzmień presetów (wybór instrumentu)

```bash
for p in TripleOscillator/Bell.xpf LB302/AcidLead.xpf Organic/organ_blues.xpf Organic/pad_rich.xpf; do
  n=$(basename "$p" .xpf)
  python3 generuj.py "pr_$n.mmp" 110 "$p" && lmms render "pr_$n.mmp" -f wav -o "pr_$n.wav" -c ./lmmsrc 2>/dev/null
done
sox pr_*.wav przeglad.wav          # jeden plik do odsłuchu; kolejność = kolejność nazw plików
```

Próba: 4 presety → sklejka 26,2 s; każdy preset to 0,2–0,5 s renderu. Człowiekowi podaj sklejkę i listę nazw; wybrane brzmienie wpisz do
generatora. Pełna lista: `ls $LM/presets/*/`.

### Przepis 9. Plik MIDI – czego nie robić i co zamiast

`xvfb-run -a lmms -c ./lmmsrc --import plik.mid -e` **zawiesza się** (próba: przerwane po 60 s
`timeout`, bez wyniku – edytor czeka na okno dialogowe). Zamiast tego:

- cały plik `.mid` z bankiem General MIDI: `fluidsynth -ni -F wynik.wav -r 48000 /usr/share/sounds/sf2/FluidR3_GM.sf2 plik.mid`
  (skill `fluidsynth`; próba: gama 8 nut → 4,9 s WAV w 0,3 s; wynik cichy, RMS -42 dB – normalizuj);
- nuty z MIDI do projektu LMMS: odczytaj zdarzenia (np. `mido` w środowisku Pythona projektu) i wpisz
  je jako `<note pos key len vol>` generatorem z przepisu 5 (pozycja w tickach LMMS = tick MIDI × 48 / PPQ,
  klawisz LMMS = nuta MIDI − 12);
- człowiek z oknem: import MIDI w edytorze LMMS na swoim komputerze.

## 5. Integracja z innymi programami serwera

- `sox`, `ffmpeg` – pomiar poziomów, sklejki, pętle, kodowanie (przepisy 1, 6, 7).
- `zynaddsubfx` – pojedyncze brzmienia i dźwięki; wynik WAV jako sampel w LMMS (ścieżka bezwzględna).
- `fluidsynth`, `sfizz` – render plików MIDI i instrumentów z próbek; LMMS ma też wtyczkę `sf2player`.
- `lilypond`, `musescore` – nuty do druku z tej samej melodii (lista nut z generatora → zapis `.ly`).
- `ace-step`, `stable-audio` – podkład z opisu, który można potem połączyć ze stemami LMMS (`sox -m`).
- Wideo: `ffmpeg -i film.mp4 -i podklad.wav -map 0:v -map 1:a -c:v copy -c:a aac -shortest film-z-muzyka.mp4`.
- `audacity` – ręczna obróbka przez człowieka.

## 6. Wydajność

- Render 7–20× szybciej niż czas rzeczywisty (tabela w przepisie 1); proste projekty z generatora – ułamek sekundy.
- Pamięć: od ok. 100 MB (proste) do ok. 0,5 GB (rozbudowane demo z wieloma instrumentami).
- `-x 1` i `-i linear` skracają render kosztem jakości (do szybkich podglądów); `-x 4 -i sincbest` – wersja końcowa.
- Kilka renderów naraz to osobne procesy; każdy używa głównie jednego rdzenia – można uruchamiać równolegle
  (osobne pliki `-c` nie są wymagane, ale wyniki muszą mieć różne nazwy).

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Projekt nadpisany plikiem dźwiękowym | brak `-o` przy `render` | zawsze `-o`; oryginał trzymaj w kopii |
| `Could not open file ./sciezki/1_….wav for writing` | katalog dla `rendertracks` nie istnieje | `mkdir -p sciezki` |
| `Invalid output format flac.` | ta wersja nie ma FLAC mimo pomocy | WAV + `ffmpeg -c:a flac` |
| Tysiące linii `|---  | 42%` w dzienniku | pasek postępu na stderr | `2>/dev/null` albo `2>render.err` |
| Próba zapisu `~/.lmmsrc` / `Permission denied` | brak `-c` | `-c ./lmmsrc` w każdym wywołaniu |
| `Cannot load library …libcarlabase.so` | brak bibliotek Carla dla wtyczek Carla | nieszkodliwe; projekty z wtyczkami Carla zagrają bez nich |
| Wynik przesterowany (Pk 0 dB) | suma ścieżek bez limitera | obniż `vol` ścieżek (przepis 7) |
| Cisza w wyniku, kod 0 | instrument niedostępny (VST, Carla), zła ścieżka sampla | `rendertracks`, sprawdź ścieżki `src=` w XML |
| `--import plik.mid -e` wisi | import wymaga okna | przepis 9 |
| `dump` kończy się błędem ekranu | `dump` wymaga X | `upgrade` (przepis 3) albo `xvfb-run -a` |
| Melodia o oktawę za wysoko/nisko | numeracja klawiszy LMMS ≠ MIDI | klawisz LMMS = nuta MIDI − 12 |

## 8. Checklista

- [ ] Każde wywołanie: `-c ./lmmsrc`, `-o` z nazwą wyniku, stderr przekierowany.
- [ ] Wynik: `soxi -D` (długość zgodna z oczekiwaną), `sox -n stats` (brak ciszy i przesteru).
- [ ] Stemy przez `rendertracks` do istniejącego katalogu, gdy wynik ma iść do miksu lub montażu.
- [ ] Głośność docelowa (`loudnorm`) i format dla odbiorcy (MP3/Opus/AAC/OGG).
- [ ] Licencja projektu/sampli sprawdzona, jeśli użyto demo lub sampli LMMS w materiale komercyjnym.
- [ ] Wyniki w katalogu projektu; brak plików w `~`.

## 9. Ścieżka nauki

1. Przepis 1 i 3 – render demo i podgląd struktury XML.
2. Przepisy 2 i 7 – stemy i poziomy (najczęstsze źródło złych wyników).
3. Przepisy 4–6 – zmiany projektu kodem, własny generator, pętle.
4. Przepisy 8–9 – dobór brzmień i praca z MIDI przez fluidsynth.

Zasada: kod wyjścia 0 z LMMS nie oznacza dobrego dźwięku – każdy wynik mierz `sox … stats` i porównuj
długość z oczekiwaną.

## 10. Licencja

LMMS – GNU GPL v2 lub nowsza; dźwięk wyrenderowany przez program należy do autora projektu. Projekty
demonstracyjne (`$LM/projects/demos`, `shorties`) mają licencje autorów – zwykle Creative Commons
(CC BY / CC BY-SA / CC BY-NC). W samych plikach licencji zwykle nie ma – `<projectnotes>` w XML podaje
najwyżej autora i źródło (np. `unfa - Spoken released for LMMS 1.0.0 2014-02-05`). Demo traktuj jako
materiał do nauki i prób; w materiałach komercyjnych używaj tylko własnych projektów (przepis 5). Sample i presety dostarczone z LMMS są na licencjach
wolnych (GPL/CC) – w praktyce można ich używać w utworach, przy redystrybucji samych sampli zachowaj licencję.
