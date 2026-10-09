---
name: zynaddsubfx
description: "ZynAddSubFX 3.0.6 na serwerze Danaco: programowy syntezator (addytywny, subtraktywny, PAD) z 32 bankami gotowych brzmień, uruchamiany bez okna (-U) i sterowany OSC; renderuje do WAV bez karty dźwiękowej i bez JACK przez wbudowany rejestrator /HDDRecorder (wyjście -O null). Użyj, gdy pada: syntezator programowy, wyrenderuj melodię, akord albo podkład z brzmienia Pads/Bass/Brass, dźwięk interfejsu, dżingiel, instrument sterowany po OSC, zestaw .xmz, instrument .xiz, dokumentacja poleceń OSC. Nie odtwarza plików MIDI sam (sekwencer w Pythonie z tego skilla); do brzmień z próbek SFZ/SF2 – sfizz i fluidsynth; do partytur kodem – scsynth; do obróbki gotowych plików – sox, ffmpeg, lv2apply."
license: "ZynAddSubFX – GNU GPL v2 lub nowsza; banki brzmień w /usr/share/zynaddsubfx/banks mają własne, wolne licencje autorów; wygenerowany dźwięk nie podlega licencji programu."
---

# ZynAddSubFX – syntezator bez okna, render do WAV

## 1. Do czego służy i kiedy nie

ZynAddSubFX to pełny syntezator programowy z trzema silnikami: **ADDsynth** (addytywny, do 8 głosów
z modulacją FM), **SUBsynth** (filtrowany szum – smyczki, chóry, wiatr) i **PADsynth** (bogate, „szerokie”
plamy – pady, chóry, organy). Ma 16 części (instrumentów), każda na swoim kanale MIDI, efekty (pogłos,
echo, chorus, zniekształcenie, korektor) i 32 banki gotowych brzmień.

Na serwerze działa bez okna (`-U`). Steruje się nim przez **OSC** (UDP), a dźwięk zapisuje wbudowanym
rejestratorem `/HDDRecorder` do pliku WAV – **bez JACK i bez karty dźwiękowej** (sprawdzone 01.10.2026).

| Zadanie | Narzędzie |
|---|---|
| Syntetyczny akord, pad, bas, dżingiel, dźwięk powiadomienia z gotowego brzmienia | **zynaddsubfx** (ten skill) |
| Instrument z próbek (fortepian SFZ, zestaw SF2, General MIDI) | `sfizz`, `fluidsynth` |
| Odtworzenie pliku `.mid` w całości | `fluidsynth -F wynik.wav soundfont.sf2 plik.mid` (zyn nie czyta `.mid`) |
| Algorytmiczna partytura, synteza od zera kodem | `scsynth` (SuperCollider), `faust` |
| Muzyka generowana z opisu słownego | `ace-step`, `stable-audio` |
| Obróbka gotowego nagrania (normalizacja, cięcie, format) | `sox`, `ffmpeg`, `lv2apply` |
| Projekt utworu z wieloma ścieżkami | `lmms` (zawiera ZynAddSubFX jako wtyczkę), `carla` |

Kiedy **nie** używać: gdy potrzebny jest realistyczny instrument akustyczny (próbki brzmią lepiej), gdy
render musi być szybszy niż czas rzeczywisty (zyn renderuje w tempie odtwarzania), gdy trzeba odtworzyć
gotowy plik MIDI bez pisania sekwencera.

## 2. Co jest na serwerze

| Element | Ścieżka / wartość |
|---|---|
| Polecenie | `zynaddsubfx` (`/danaco-nexus/danaco-programs/bin/zynaddsubfx` → `/usr/bin/zynaddsubfx`, pakiet systemu 3.0.6-7.1) |
| Banki brzmień | `/usr/share/zynaddsubfx/banks/` – 32 katalogi, pliki `.xiz` (instrumenty) |
| Wybrane banki | `Pads`, `Bass`, `Brass`, `Organ`, `Drums`, `Strings`, `Choir and Voice`, `SynthPiano`, `Rhodes`, `Plucked`, `Reed and Wind`, `Guitar`, `Arpeggios`, `Noises`, `Synth` |
| Konfiguracja | zyn nie zapisuje pliku konfiguracji przy pracy `-U` z `-O null` (sprawdzone – w domu konta nic nie powstaje) |
| Wyniki | katalog projektu albo `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/<konto>/tmp`) – nigdy `~` |

Lista brzmień banku: `ls "/usr/share/zynaddsubfx/banks/Pads/"` (nazwy z odstępami – zawsze w cudzysłowie,
np. `0001-Sine Pad.xiz`, `0003-Bass 3 _analog_.xiz`).

## 3. Opcje wiersza poleceń

| Opcja | Znaczenie |
|---|---|
| `-U` | bez okna – zawsze podawaj na serwerze (bez `-U` program też startuje, ale próbuje uruchomić zewnętrzny interfejs; `-U` daje przewidywalne zachowanie) |
| `-O null` / `-O jack` | silnik wyjścia: `null` do renderu przez `/HDDRecorder`, `jack` do pracy na żywo |
| `-I null` / `-I jack` | wejście MIDI: `null` gdy sterujesz tylko OSC |
| `-P PORT` | preferowany port OSC (UDP); w logu `lo server running on PORT` |
| `-r 48000` | częstotliwość próbkowania (domyślnie 44100) – ustala też częstotliwość pliku WAV |
| `-b 256` | rozmiar bufora (ziarnistość czasowa zdarzeń) |
| `-o 1024` | rozmiar oscylatora ADsynth (jakość kosztem pamięci) |
| `-l plik.xmz` | wczytaj cały zestaw (16 części + efekty) |
| `-L plik.xiz` | wczytaj jeden instrument do części 0 |
| `-M plik.xlz` | przypisania MIDI learn |
| `-A N` | zapis automatyczny co N sekund (0 = wyłączony) |
| `-e skrypt` | polecenia wykonywane po starcie |
| `-a`, `-N`, `-p` | JACK: autopołączenie, nazwy portów, PID w nazwie klienta |
| `-d plik.xml` | zrzut dokumentacji OSC (ok. 120 kB XML) – program działa dalej, użyj `timeout` |
| `-D plik.json` | schemat OSC w JSON |
| `-S` | zamiana kanałów lewy/prawy |

`zynaddsubfx --version` wypisuje tylko nagłówek z prawami autorskimi; wersję pokazuje `dpkg -s zynaddsubfx`.

## 4. Przepisy (sprawdzone na serwerze 01.10.2026)

Wszystkie przepisy korzystają z małej biblioteki OSC w czystym Pythonie (bez dodatkowych pakietów).
Zapisz ją jako `osc.py` w katalogu projektu:

```python
# osc.py – minimalny nadawca OSC (UDP) dla ZynAddSubFX
import socket, struct, time
def pad(b): return b + b"\0" * (-len(b) % 4)
def typ(a):
    if a is True:  return "T"            # bool sprawdzany PRZED int (bool to podklasa int)
    if a is False: return "F"
    if isinstance(a, int):   return "i"
    if isinstance(a, float): return "f"
    return "s"
def wiad(sciezka, *arg):
    dane = b""
    for a in arg:
        t = typ(a)
        if t == "i": dane += struct.pack(">i", a)
        elif t == "f": dane += struct.pack(">f", a)
        elif t == "s": dane += pad(a.encode() + b"\0")   # T/F nie mają danych
    tt = "," + "".join(typ(a) for a in arg)
    return pad(sciezka.encode() + b"\0") + pad(tt.encode() + b"\0") + dane
class Zyn:
    def __init__(self, port, host="127.0.0.1"):
        self.adr = (host, port); self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    def __call__(self, sciezka, *arg, pauza=0.05):
        self.s.sendto(wiad(sciezka, *arg), self.adr); time.sleep(pauza)
```

Krótka pauza po każdej wiadomości (50 ms) chroni przed zgubieniem pakietów UDP przy serii poleceń;
w sekwencerze (przepis 2) podaj `pauza=0`, bo czas pilnuje harmonogram.

### Przepis 1. Akord z gotowego brzmienia do WAV – bez JACK

```bash
cd "$TMPDIR" && mkdir -p zyn && cd zyn
zynaddsubfx -U -O null -I null -P 47312 > zyn.log 2>&1 & Z=$!
sleep 2                                   # start i wczytanie banków
python3 - <<'PY'
import time; from osc import Zyn
z = Zyn(47312)
z("/load_xiz", 0, "/usr/share/zynaddsubfx/banks/Pads/0001-Sine Pad.xiz"); time.sleep(1)
z("/HDDRecorder/preparefile", "/danaco-nexus/danaco-cache/konta/admin/tmp/zyn/akord.wav")   # ścieżka bezwzględna
z("/HDDRecorder/start")
for n in (60, 64, 67): z("/noteOn", 0, n, 100)      # kanał, nuta MIDI, głośność 1–127
time.sleep(2)
for n in (60, 64, 67): z("/noteOff", 0, n)
time.sleep(1)                                       # wybrzmienie (release)
z("/HDDRecorder/stop"); time.sleep(1)
PY
kill $Z; wait $Z 2>/dev/null       # nagłówek WAV ostatniego pliku powstaje dopiero przy zakończeniu procesu!
soxi akord.wav
```

Wynik próby: `akord.wav` 2 kanały, 44 100 Hz, 16 bit, 4,84 s; amplituda maks. 0,54, RMS 0,089.
Render trwa tyle, ile nagranie (czas rzeczywisty) – planuj czas zadania według długości utworu.

### Przepis 2. Melodia z prostego sekwencera (lista nut → zdarzenia z czasem)

```python
# melodia.py PORT WYJŚCIE.wav
import sys, time; from osc import Zyn
z = Zyn(int(sys.argv[1])); wyj = sys.argv[2]
# (start_s, czas_s, kanał, nuta, głośność)
nuty = [(0.0,0.4,0,60,100),(0.5,0.4,0,62,100),(1.0,0.4,0,64,100),(1.5,0.9,0,67,110),
        (0.0,2.4,1,48,80)]
zd = sorted([(t,1,k,n,g) for t,d,k,n,g in nuty] + [(t+d,0,k,n,0) for t,d,k,n,g in nuty])
z("/HDDRecorder/preparefile", wyj); z("/HDDRecorder/start")
t0 = time.monotonic()
for t, wl, k, n, g in zd:
    time.sleep(max(0, t0 + t - time.monotonic()))     # planowanie względem startu, bez dryfu
    z("/noteOn", k, n, g, pauza=0) if wl else z("/noteOff", k, n, pauza=0)
time.sleep(1.5); z("/HDDRecorder/stop"); time.sleep(1)
```

Uruchomienie z zestawem i 48 kHz: `zynaddsubfx -U -O null -I null -r 48000 -P 47314 -l zestaw.xmz &`,
po 2 s `python3 melodia.py 47314 "$PWD/melodia.wav"`. Wynik próby: 48 000 Hz, 5,03 s. Dokładność czasu
zależy od harmonogramu systemu (kilka ms) – do muzyki z precyzją sampli użyj `fluidsynth -F` lub `scsynth`
w trybie nierzeczywistym. Tempo: przy 120 BPM ćwierćnuta = 0,5 s; przelicznik `s = takty*4*60/BPM`.

Numery nut MIDI: C4 (środkowe C) = 60, każdy półton +1, oktawa +12 (C3 = 48, C5 = 72, A4 = 69 = 440 Hz).
Akordy od podstawy `n`: dur `n, n+4, n+7`; moll `n, n+3, n+7`; septymowy `n, n+4, n+7, n+10`.

### Przepis 3. Zestaw wielu instrumentów (.xmz) – włączanie części

`/load_xiz` do części innej niż 0 **nie włącza jej** – nuta na kanale 1 dała ciszę (RMS 0,000000), po
wysłaniu `/part1/Penabled T` – dźwięk (RMS 0,027). Dopiero włączona część trafia w całości do zapisu
`.xmz` (wyłączone zapisują się jako `<PART id="1"><par_bool name="enabled" value="no"/>`).

```python
import time; from osc import Zyn
z = Zyn(47313)
z("/load_xiz", 0, "/usr/share/zynaddsubfx/banks/Bass/0001-Bass 1.xiz")
z("/load_xiz", 1, "/usr/share/zynaddsubfx/banks/Pads/0001-Sine Pad.xiz"); time.sleep(1)
z("/part1/Penabled", True)                                     # włącz część 1 (typ T, bez danych)
z("/part1/Prcvchn", 1)                                         # część 1 słucha kanału 1
z("/save_xmz", "/danaco-nexus/danaco-cache/konta/admin/tmp/zyn/zestaw.xmz"); time.sleep(1)
```

Plik `.xmz` to XML spakowany gzipem (`zcat zestaw.xmz | less`; próba: 3 214 B → 23 323 B XML).
Do kolejnych renderów: `zynaddsubfx -U -O null -I null -l zestaw.xmz`.

### Przepis 4. Głośność całości i części

Wartości są **bezwzględne, w dB** (liczba zmiennoprzecinkowa – w Pythonie pisz `-20.0`, nie `-20`):

```python
z("/Volume", -20.0)          # głośność główna (master)
z("/part0/Volume", -20.0)    # głośność części 0
z("/Pvolume", 40)            # stary parametr 0–127 (zgodność z 2.x), działa nadal
```

Próba (Sine Pad, jedna nuta, RMS): bez zmian 0,0418; `/Volume -20.0` → 0,0116; `/part0/Volume -20.0`
→ 0,0048; `/Pvolume 40` → 0,0054. Domyślne poziomy są dość niskie (szczyt melodii 0,15) – zamiast
podbijać głośność w syntezatorze (ryzyko przesterowania sumy) normalizuj gotowy plik (przepis 5).

### Przepis 5. Obróbka po renderze: cisza, pogłos, wyciszenie, głośność, format

```bash
# 1) obcięcie ciszy na początku i końcu (próg -60 dB)
sox melodia.wav ciete.wav silence 1 0.01 -60d reverse silence 1 0.01 -60d reverse
# 2) pogłos, krótkie wyciszenia, normalizacja do -1 dBFS (osobne wywołanie – patrz pułapka)
sox ciete.wav gotowe.wav reverb 40 fade t 0.01 -0 0.3 norm -1
# 3) głośność wg EBU R128 i Opus do sieci
ffmpeg -v error -y -i gotowe.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:a libopus -b:a 96k gotowe.opus
# kontrola
ffmpeg -hide_banner -i gotowe.opus -af ebur128=framelog=quiet -f null - 2>&1 | grep ' I:'
```

Wynik próby: 5,03 s → 2,41 s po obcięciu, obie operacje sox 0,15 s, Opus 37 kB, zmierzone **-16,0 LUFS**.
Pułapka: `fade` z wyciszeniem na końcu w tym samym łańcuchu co `silence … reverse` kończy się błędem
`sox FAIL fade: audio length is unknown` – długość jest nieznana, więc rozdziel na dwa wywołania.
MP3: `-c:a libmp3lame -q:a 2`; FLAC: `-c:a flac`; dźwięki interfejsu WWW – Opus/WebM i AAC/M4A dla Safari.

### Przepis 6. Przegląd banku – próbka każdego brzmienia

```python
# przeglad.py PORT KATALOG_BANKU KATALOG_WYJŚCIA [limit]
import sys, os, time, glob; from osc import Zyn
z = Zyn(int(sys.argv[1])); bank, wyj = sys.argv[2], sys.argv[3]
lim = int(sys.argv[4]) if len(sys.argv) > 4 else 999
os.makedirs(wyj, exist_ok=True)
for xiz in sorted(glob.glob(os.path.join(bank, "*.xiz")))[:lim]:
    nazwa = os.path.splitext(os.path.basename(xiz))[0].replace(" ", "_")
    z("/load_xiz", 0, xiz); time.sleep(0.8)            # PADsynth liczy tablice – daj mu czas
    z("/HDDRecorder/preparefile", os.path.join(os.path.abspath(wyj), nazwa + ".wav"))
    z("/HDDRecorder/start")
    for n in (48, 60, 64, 67): z("/noteOn", 0, n, 100, pauza=0)
    time.sleep(1.2)
    for n in (48, 60, 64, 67): z("/noteOff", 0, n, pauza=0)
    time.sleep(0.8); z("/HDDRecorder/stop"); time.sleep(0.6)
    print(nazwa, flush=True)
```

```bash
zynaddsubfx -U -O null -I null -P 47360 >/dev/null 2>&1 & Z=$!; sleep 2
python3 przeglad.py 47360 /usr/share/zynaddsubfx/banks/Brass probki 4; kill $Z; wait $Z
sox probki/*.wav proba-banku.wav            # jeden plik do odsłuchu przez człowieka
```

Próba: 4 brzmienia Brass w 14,4 s (ok. 3,6 s na brzmienie), pliki 2,7–3,6 s, RMS 0,06–0,13; sklejka
13,5 s. Wszystkie banki mają **1318** instrumentów (np. Pads 16, Bass 9, Brass 18, Organ 34, Strings 39,
SynthPiano 24, Rhodes 26, Drums 1) – pełny przegląd to ok. 80 minut, więc ogranicz się do banków
pasujących do zadania. Człowiekowi podaj sklejkę z listą nazw w kolejności.

### Przepis 7. Dokumentacja OSC i szukanie parametru

```bash
timeout 15 zynaddsubfx -U -O null -I null -P 47311 -d oscdoc.xml     # ok. 122 kB XML
grep -o 'pattern="[^"]*"' oscdoc.xml | sed 's/pattern=//' | grep -i filter | sort -u | head
```

Wzorce mają zakresy: `/part[0,15]/kit[0,15]/adpars/VoicePar[0,7]/…`; obok opisu jest `typetag`
(`i`, `f`, `T`/`F`, `s`) i zakres `range_min_max`. Uwaga: zrzut **nie zawiera** poleceń warstwy
pośredniej – `/load_xiz`, `/save_xmz`, `/noteOn`, `/noteOff`, `/HDDRecorder/*`, `/part0/Volume`,
`/Volume` działają (sprawdzone), choć w XML ich nie ma. Pozostałe parametry brzmienia łatwiej zmieniać
w pliku `.xiz` (gzip + XML) niż przez OSC – rozpakuj, popraw `par name=…`, spakuj gzipem i wczytaj.

### Przepis 8. Praca na żywo przez JACK (gdy potrzebny strumień, nie plik)

```bash
export JACK_NO_AUDIO_RESERVATION=1
jackd -d dummy -r 48000 -p 1024 &                       # serwer JACK bez karty dźwiękowej
zynaddsubfx -U -O jack -I jack -a -P 47302 -L '/usr/share/zynaddsubfx/banks/Pads/0001-Sine Pad.xiz'
```

Na serwerze nie ma `jack_connect`, `jack_lsp` ani `jack_capture` (pakiety jack-tools nie są
zatwierdzone), więc nagrywanie z JACK jest niewygodne – do plików zawsze wybieraj `-O null` +
`/HDDRecorder`. JACK przydaje się, gdy zyn ma grać razem z `carla` lub `lmms` w jednym grafie.
Ostrzeżenia `Can not lock memory` i `AcquireSelfRealTime error` oznaczają brak uprawnień czasu
rzeczywistego – nie przeszkadzają.

### Przepis 9. Własna wersja brzmienia przez edycję .xiz

```bash
zcat "/usr/share/zynaddsubfx/banks/Pads/0001-Sine Pad.xiz" \
  | sed '0,/<par name="volume" value="104"\/>/s//<par name="volume" value="60"\/>/' \
  | gzip > cichy.xiz
```

Pierwszy `volume` w pliku to głośność instrumentu (0–127). Próba: oryginał RMS 0,0418, wersja z 60 –
0,0027 (ta sama nuta). Tak samo zmienisz `panning` (64 = środek), nazwę (`<string name="name">`) czy
parametry filtrów. Własne brzmienia trzymaj w katalogu projektu (np. `brzmienia/`), nie w
`/usr/share/zynaddsubfx` – katalog systemowy nadpisze aktualizacja pakietu.

### Przepis 10. Krótki dźwięk powiadomienia do strony lub aplikacji

```python
# powiad.py PORT WYJŚCIE.wav – dwie nuty w górę (E6 → H6), brzmienie szarpane
import sys, time; from osc import Zyn
z = Zyn(int(sys.argv[1]))
z("/load_xiz", 0, "/usr/share/zynaddsubfx/banks/Plucked/0001-Plucked 1.xiz"); time.sleep(1)
z("/HDDRecorder/preparefile", sys.argv[2]); z("/HDDRecorder/start")
z("/noteOn", 0, 76, 110, pauza=0); time.sleep(0.12); z("/noteOn", 0, 83, 110, pauza=0); time.sleep(0.25)
z("/noteOff", 0, 76, pauza=0); z("/noteOff", 0, 83, pauza=0); time.sleep(0.6)
z("/HDDRecorder/stop")
```

```bash
sox pow.wav pow-c.wav silence 1 0.005 -50d reverse silence 1 0.005 -50d reverse
sox pow-c.wav pow-g.wav fade t 0.003 -0 0.15 norm -3 remix -     # mono, -3 dBFS
ffmpeg -v error -y -i pow-g.wav -c:a libopus -b:a 48k pow.webm
ffmpeg -v error -y -i pow-g.wav -c:a aac -b:a 64k pow.m4a
```

Wynik próby: 0,82 s, WebM/Opus 8,7 kB, M4A/AAC 8,0 kB (WAV 72 kB). Dźwięki interfejsu: krótkie (<1 s),
ciche (-3 do -6 dBFS lub ok. -20 LUFS), mono, bez długiego pogłosu; na stronie oba formaty w `<audio>`
z kilkoma `<source>`.

## 5. Integracja z innymi programami serwera

- `sox`, `ffmpeg` – obróbka i kodowanie wyników (przepis 5); `ffmpeg … ebur128` – pomiar głośności.
- `fluidsynth`, `sfizz` – brzmienia z próbek; mieszanie warstw: osobne rendery + `sox -m a.wav b.wav wynik.wav`.
- `lmms` – ZynAddSubFX jako wtyczka w projekcie `.mmp` (render całego utworu bez okna: `lmms render projekt.mmp -f wav`).
- `carla` – host wtyczek LV2 i grafu JACK; `lv2apply` – efekt LV2 na gotowym pliku.
- `scsynth`, `faust` – synteza kodem, gdy brzmienia z banków nie wystarczają.
- `audacity` (skill) – ręczna obróbka przez człowieka na komputerze właściciela.
- Wideo: `ffmpeg -i film.mp4 -i gotowe.wav -map 0:v -map 1:a -c:v copy -shortest wynik.mp4`.

## 6. Wydajność

- Render w czasie rzeczywistym: długość pliku ≈ czas pracy + start (ok. 2 s) + czekanie na wybrzmienie.
- Proces bez nut: ok. 26 MB RSS, kilka % jednego rdzenia (pętla wyjścia `null` działa cały czas).
- Wczytanie instrumentu PADsynth trwa dłużej (generowanie tablic) – daj 0,8–1 s po `/load_xiz`.
- Kilka renderów naraz: osobne procesy na **różnych portach** (`-P`); każdy zajmuje jeden wątek.
- Długie utwory (minuty) zlecaj w tle (`run_in_background`) i sprawdzaj plik po czasie trwania.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `soxi … RIFF header not found` zaraz po renderze | nagłówek WAV (`RIFF`) ostatniego nagrania zapisuje się dopiero przy zakończeniu procesu albo kolejnym `preparefile` – sprawdzone: 10 s czekania po `stop` nie wystarczyło | `kill $Z; wait $Z`, dopiero potem odczyt |
| Plik WAV nie powstał | ścieżka względna albo katalog nie istnieje | podawaj ścieżkę bezwzględną do istniejącego katalogu |
| Cisza na kanale 1–15 | część nie jest włączona | `/partN/Penabled` z `True` (przepis 3) |
| Cisza w ogóle | zła ścieżka `.xiz` (odstępy!), za krótkie czekanie po starcie | cudzysłowy, `sleep 2` przed pierwszym poleceniem |
| Głośność nie zmienia się | wysłana liczba całkowita do parametru `f` | `-20.0` zamiast `-20` |
| Drugi egzemplarz nie startuje / zajęty port | ten sam `-P` | inny port; sprawdź `ss -ulpn | grep PORT` |
| Nuty wiszą bez końca | brak `/noteOff` (np. przerwany skrypt) | wyślij `noteOff` dla wszystkich nut albo zakończ proces |
| `sox FAIL fade: audio length is unknown` | `fade … -0` po `reverse` w jednym łańcuchu | dwa wywołania sox (przepis 5) |
| `Can not lock memory`, `AcquireSelfRealTime error` | brak uprawnień RT | nieszkodliwe |
| Brak `/load_xiz` w `-d oscdoc.xml` | zrzut obejmuje tylko porty silnika | polecenia warstwy pośredniej działają mimo to |

## 8. Checklista

- [ ] Uruchomienie `-U -O null -I null -P <wolny port>`; `sleep 2` przed pierwszym poleceniem.
- [ ] Brzmienie wybrane z banku (przepis 6), ścieżka w cudzysłowie, ewentualnie `Penabled` dla części >0.
- [ ] `preparefile` ze ścieżką bezwzględną → `start` → nuty → wybrzmienie → `stop` → `kill` + `wait`.
- [ ] `soxi` i `sox -n stat` – długość, częstotliwość, brak ciszy (RMS > 0) i przesteru (maks. < 1).
- [ ] Obróbka: obcięcie ciszy, normalizacja/LUFS, format docelowy.
- [ ] Wyniki w katalogu projektu; proces zyn zakończony (`kill`), żaden nie wisi w tle.

## 9. Ścieżka nauki

1. Przepis 1 – jedna nuta i akord do pliku; zrozum kolejność rejestratora.
2. Przepisy 4–6 – głośność, obróbka i przegląd banków; wybór brzmienia do zadania.
3. Przepisy 2–3 – sekwencer i zestaw wielu instrumentów.
4. Przepisy 7 i 9 – parametry OSC i edycja brzmień; przepis 8 tylko przy pracy z JACK.

Zasada: syntezator jest tylko źródłem – jakość końcowa powstaje w obróbce (przepis 5) i wyborze brzmienia.

## 10. Licencja

ZynAddSubFX – GNU GPL v2 lub nowsza; użycie na serwerze i dźwięk wygenerowany przez program nie są objęte
GPL (wynik działania programu należy do użytkownika). Banki brzmień mają licencje autorów (w większości
wolne – GPL/CC); przed sprzedażą samych próbek brzmień (np. jako pakietu sampli) sprawdź licencję banku.
Muzyka i dźwięki stworzone przy ich użyciu mogą być używane komercyjnie.
