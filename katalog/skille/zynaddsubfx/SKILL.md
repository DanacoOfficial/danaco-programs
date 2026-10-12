---
name: zynaddsubfx
description: "ZynAddSubFX 3.0.6 to syntezator programowy (addytywny, subtraktywny, PAD) z 1318 gotowymi brzmieniami w 32 bankach, uruchamiany bez okna (-U) i sterowany przez OSC. Renderuje do WAV bez karty dźwiękowej i bez JACK wbudowanym rejestratorem /HDDRecorder (wyjście -O null); paczka daje skrypty renderuj.py (akord albo sekwencja nut) i przeglad-banku.py. Używaj, gdy trzeba wyrenderować akord, pad, bas, melodię, podkład lub dżingiel z gotowego brzmienia, zrobić dźwięk powiadomienia do strony albo aplikacji, zapisać zestaw wielu instrumentów .xmz albo sterować instrumentem po OSC. Pliki MIDI gra fluidsynth, brzmienia z próbek sfizz, syntezę kodem scsynth, obróbkę gotowych plików sox."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0536
  program: zynaddsubfx
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "3.0.6"
---

# zynaddsubfx

ZynAddSubFX ma trzy silniki: ADDsynth (addytywny, do 8 głosów z modulacją FM), SUBsynth (filtrowany szum:
smyczki, chóry, wiatr) i PADsynth (szerokie plamy: pady, chóry, organy). Ma 16 części (instrumentów),
każdą na swoim kanale MIDI, efekty i 32 banki brzmień. Na serwerze działa bez okna i nagrywa plik
wbudowanym rejestratorem, w czasie rzeczywistym: render trwa tyle, ile nagranie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `zynaddsubfx` → `/danaco-nexus/danaco-programs/bin/zynaddsubfx` (pakiet systemu 3.0.6) |
| banki | `/usr/share/zynaddsubfx/banks/` — 32 katalogi, 1318 plików `.xiz` (Pads, Bass, Brass, Organ, Strings, Plucked, Rhodes, SynthPiano, Drums, Choir and Voice) |
| nazwy plików | z odstępami (`0001-Sine Pad.xiz`) — zawsze w cudzysłowie |
| uruchomienie | `-U -O null -I null -P <wolny port>`; konfiguracja w katalogu domowym nie powstaje |
| wyniki | katalog projektu albo `$TMPDIR`, nigdy `~` |

Kiedy co innego: plik `.mid` w całości — `fluidsynth -F wynik.wav bank.sf2 plik.mid` (zyn nie czyta MIDI);
instrumenty z próbek — `sfizz`, `fluidsynth`; synteza kodem — `scsynth`, `faust`; muzyka z opisu —
`ace-step`; cięcie i format — `sox`, `ffmpeg`; projekt wielościeżkowy — `lmms` (ma zyn jako wtyczkę), `carla`.

## Zasady renderu

1. Proces startuje z `-U -O null -I null`; po `sleep 2` wysyłaj polecenia OSC na port z `-P`.
2. Kolejność: `/load_xiz` → `/HDDRecorder/preparefile` (ścieżka bezwzględna do istniejącego katalogu)
   → `/HDDRecorder/start` → `/noteOn kanał nuta głośność` → `/noteOff` → wybrzmienie → `/HDDRecorder/stop`.
3. Nagłówek WAV ostatniego pliku powstaje przy zakończeniu procesu — zakończ go sygnałem (`kill`, potem
   `wait`) i dopiero wtedy czytaj plik. `scripts/renderuj.py` robi to sam.
4. Nuty MIDI: C4 = 60, półton +1, oktawa +12 (A4 = 69 = 440 Hz); akord durowy `n, n+4, n+7`, molowy
   `n, n+3, n+7`, septymowy `n, n+4, n+7, n+10`; przy 120 BPM ćwierćnuta trwa 0,5 s.

## Koncepcja przed renderem

Wybór brzmienia wynika z funkcji dźwięku: `Plucked` i `Rhodes` na powiadomienia, `Pads` i `Strings` na tło, `Bass` na linię basową.
Wyrenderuj ten sam krótki motyw (dwa-trzy tony) na trzech brzmieniach o różnym charakterze, zmierz i porównaj; ogon po ostatniej
nucie przytnij. Banały do ominięcia: pierwsze brzmienie z listy, pad głośniejszy niż lektor. Szczegóły:
`references/koncepcja-i-ocena-brzmienia.md`.

## Przepisy

### Akord z gotowego brzmienia

```bash przepis
python3 $SKILL_DIR/scripts/renderuj.py --xiz "/usr/share/zynaddsubfx/banks/Pads/0001-Sine Pad.xiz" --nuty 60,64,67 --czas 2 --wyjscie akord.wav --port 47401
soxi -c akord.wav
sox akord.wav -n stat 2>&1 | grep -c 'RMS     amplitude:     0.0'
# oczekiwane: 2
# oczekiwane: 1
```

Wynik to 2 kanały, 44,1 kHz, około 4 s (2 s trzymania, wybrzmienie, zapas na start i stop rejestratora).

### Melodia z basem i drugim instrumentem

```bash przepis
echo '[[0,0.4,0,60,100],[0.5,0.4,0,62,100],[1.0,0.9,0,64,110],[0,1.9,1,48,80]]' > nuty.json
python3 $SKILL_DIR/scripts/renderuj.py --xiz "/usr/share/zynaddsubfx/banks/Plucked/0001-Plucked 1.xiz" --czesc "1=/usr/share/zynaddsubfx/banks/Bass/0001-Bass 1.xiz" --plik nuty.json --czestotliwosc 48000 --wyjscie melodia.wav --port 47402
soxi -r melodia.wav
# oczekiwane: 48000
```

Plik `nuty.json` to lista `[start_s, czas_s, kanał, nuta, głośność]`; część 1 słucha kanału 1. Dokładność
czasu zależy od harmonogramu systemu (kilka ms); do muzyki z precyzją próbki użyj `fluidsynth -F` albo `scsynth`.

### Przegląd banku

```bash przepis
python3 $SKILL_DIR/scripts/przeglad-banku.py /usr/share/zynaddsubfx/banks/Drums probki 1 47403
ls probki | wc -l
find /usr/share/zynaddsubfx/banks -name '*.xiz' | wc -l
# oczekiwane: 1
# oczekiwane: 1318
```

Jedno brzmienie to około 3,6 s renderu. Człowiekowi podaj sklejkę `sox probki/*.wav przeglad.wav` z listą nazw.

### Własne brzmienie przez edycję pliku .xiz

```bash przepis
zcat "/usr/share/zynaddsubfx/banks/Pads/0001-Sine Pad.xiz" | sed '0,/<par name="volume" value="104"\/>/s//<par name="volume" value="60"\/>/' | gzip > cichy.xiz
zcat cichy.xiz | grep -m1 -o 'name="volume" value="60"'
# oczekiwane: name="volume" value="60"
```

Plik `.xiz` to gzip z XML; pierwszy parametr `volume` to głośność instrumentu 0–127. Własne brzmienia trzymaj
w katalogu projektu, nie w `/usr/share/zynaddsubfx`.

### Powiadomienie z banku i ocena miarami

```bash przepis
# limit: 120
P=$((47000 + RANDOM % 900))
python3 $SKILL_DIR/scripts/renderuj.py --xiz "/usr/share/zynaddsubfx/banks/Plucked/0001-Plucked 1.xiz" --nuty 79,84 --czas 0.4 --wybrzmienie 0.3 --wyjscie ping.wav --port $P > /dev/null 2>&1
bash $SKILL_DIR/scripts/ocena-dzwieku.sh ping.wav efekt || true
# oczekiwane: dlugosc
# oczekiwane: rodzaj: efekt
```

Domyślny ogon (`--wybrzmienie 1.0`) zostawia w pliku nawet 1,4 s ciszy; dla powiadomienia ustaw krótszy i przytnij `sox`.

### Pogłos z syntezatora

```bash przepis
# limit: 120
B="/usr/share/zynaddsubfx/banks/Plucked/0001-Plucked 1.xiz"
python3 $SKILL_DIR/scripts/renderuj.py --xiz "$B" --nuty 72 --czas 0.3 --wybrzmienie 2 --wyjscie sucho.wav --port 47404 > /dev/null
python3 $SKILL_DIR/scripts/renderuj.py --xiz "$B" --nuty 72 --czas 0.3 --wybrzmienie 2 --osc /sysefx0/efftype=1 --osc /Psysefxvol0/part0=127 --wyjscie pogl.wav --port 47405 > /dev/null
sox sucho.wav -n trim 1.5 stat 2>&1 | grep -c 'RMS     amplitude:     0.000000'
sox pogl.wav -n trim 1.5 stat 2>&1 | grep -c 'RMS     amplitude:     0.0[1-9]'
# oczekiwane: 1
# oczekiwane: 1
```

Efekt systemowy słychać dopiero po ustawieniu wysyłki `/Psysefxvol0/part0`; szczegóły i inne efekty:
`references/efekty-i-wysylki.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `soxi … RIFF header not found` zaraz po renderze | nagłówek WAV powstaje przy zakończeniu procesu; kilkanaście sekund czekania nie pomaga | zakończ proces (`kill`, `wait`), potem czytaj |
| plik WAV nie powstał | ścieżka względna albo brak katalogu | ścieżka bezwzględna do istniejącego katalogu |
| cisza na kanałach 1–15 | część nie jest włączona | `/partN/Penabled` z `True` (`--czesc` robi to sam) |
| cisza w ogóle | zła ścieżka `.xiz` (odstępy) albo za krótkie czekanie po starcie | cudzysłowy, `sleep 2` |
| głośność nie zmienia się | liczba całkowita wysłana do parametru `f` | `-20.0` zamiast `-20` |
| drugi egzemplarz nie startuje | ten sam `-P` | inny port; `ss -ulpn` pokazuje zajęte |
| efekt systemowy niesłyszalny | ustawiony typ, ale nie wysyłka z części | `/Psysefxvol0/part0` = 127 |
| nuty wiszą | brak `/noteOff` po przerwaniu skryptu | wyślij `noteOff` albo zakończ proces |
| `Can not lock memory`, `AcquireSelfRealTime error` | brak uprawnień czasu rzeczywistego | nieszkodliwe |

Kilka renderów naraz to osobne procesy na różnych portach; proces bez nut zajmuje około 26 MB. PADsynth po
`/load_xiz` potrzebuje 0,8–1 s na przeliczenie tablic.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/koncepcja-i-ocena-brzmienia.md` | dobór brzmienia z banków do funkcji dźwięku, przycięcie wybrzmienia, ocena miarami |
| `scripts/ocena-dzwieku.sh` | po renderze: szczyt, RMS, przesterowanie, DC, cisza na początku i końcu z uwagami |
| `scripts/renderuj.py` | render akordu albo sekwencji nut z brzmienia `.xiz` do WAV (uruchamia i kończy syntezator) |
| `scripts/przeglad-banku.py` | próbka każdego brzmienia banku do odsłuchu |
| `scripts/osc.py` | własne skrypty OSC: `from osc import Zyn` |
| `references/osc-i-parametry.md` | opcje wiersza poleceń, części i zestawy `.xmz`, głośność, dokumentacja OSC, edycja `.xiz`, JACK |
| `references/efekty-i-wysylki.md` | pogłos, echo i inne efekty wbudowane: efekt instrumentu, efekt systemowy z wysyłką, `--osc` w `renderuj.py` |
| `references/obrobka-wyniku.md` | cisza, pogłos, normalizacja, Opus i AAC, przegląd banków, dźwięk powiadomienia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zynaddsubfx` · danaco-id-0536 · plik `SKILL.md`
