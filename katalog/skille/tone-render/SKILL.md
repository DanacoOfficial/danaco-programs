---
name: tone-render
description: "Renderuje do WAV dźwięk zaprogramowany w Tone.js 15 (syntezatory, obwiednie, efekty, limiter, sekwencje nut) offline w Chromium bez okna: plik .mjs z funkcją export default async function (Tone, parametry), długość -s, 16 albo 24 bity, mono lub stereo, warianty z parametrów -p. Używaj, gdy trzeba wygenerować z kodu dżingiel, sygnał marki, dźwięki interfejsu (sukces, błąd, powiadomienie) albo rodzinę wariantów jednego dźwięku, także z kontrolą przesteru, kliknięć i głośności przed oddaniem. Synteza bez przeglądarki to csound, brzmienie wtyczek VST3 python-dawdreamer, muzyka z opisu słownego python-stable-audio, normalizacja głośności ffmpeg-normalize."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0534
  program: tone-render
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "skrypt Danaco; Tone.js 15.1"
---

# tone-render

Plik użytkownika to moduł ESM: `export default async function (Tone, parametry) {…}`. Skrypt
uruchamia go w `Tone.Offline` w Chromium bez okna i zapisuje WAV 44,1 kHz. Sam render trwa ułamki
sekundy, całość ok. 2,5 s (start przeglądarki).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tone-render` → `node /danaco-nexus/danaco-programs/web/biblioteki-dodatki/program/tone-render.mjs` |
| składnia | `tone-render utwor.mjs [-o wynik.wav] [-s sekundy] [--kanaly 2] [--bity 16\|24] [-p '{...}']` |
| domyślnie | 8 s, stereo, 24 bity, 44,1 kHz |
| komunikat | `wynik.wav: 2.2 s, 44100 Hz, 2 kan., szczyt -6.7 dBFS, render 0.21 s` |

Wywołuj z `env -u DISPLAY` — odziedziczony ekran `:99` potrafi zawiesić Chromium.

## Zasady dobrego dźwięku

- **Przester jest cichy:** próbki są przycinane do ±1 bez błędu; komunikat `szczyt 0 dBFS` oznacza
  przester. Domyślny `PolySynth` z 5 nutami dał 577 obciętych próbek.
- Każdy syntezator: `volume` w dB (−12 dla 4–6 głosów), `Tone.Limiter(-1)` na końcu łańcucha,
  obwiednia `attack` ≥ 0,005 s i `release` > 0 (inaczej kliknięcia na początku i końcu).
- `-s` to twarda długość pliku: ucina ogon albo dokłada ciszę. Szacuj: ostatnia nuta + czas + release
  + ogon pogłosu; renderuj z zapasem i przytnij ciszę (`sox … reverse silence 1 0.05 -60d reverse`).
- Efekty asynchroniczne (`Tone.Reverb`) wymagają `await efekt.ready` przed nutami.
- Rodzina dźwięków UI: ta sama barwa, różny kierunek melodii (wznosząca = sukces, opadająca = błąd).
- Dźwięki UI ok. −20…−16 LUFS; do wideo 48 kHz. Dla dźwięków krótszych niż 0,4 s LUFS jest
  niewiarygodny — kontroluj szczyt.

## Przepisy

Przepisy używają sygnału wzorcowego `assets/sygnal.mjs` (trzy nuty z pogłosem i limiterem,
parametr `transpozycja`).

### Sygnał marki bez przesteru

```bash przepis
env -u DISPLAY tone-render "$SKILL_DIR/assets/sygnal.mjs" -o sygnal.wav -s 2.2 | grep -o 'szczyt [-0-9.]*' | awk '{print ($2 < -1) ? "szczyt poniżej -1 dBFS" : "przester"}'
python3 "$SKILL_DIR/scripts/kontrola-wav.py" sygnal.wav
# oczekiwane: szczyt poniżej -1 dBFS
# oczekiwane: obciete=0
```

Zmierzone: szczyt −6,6 do −6,7 dBFS (pogłos ma losową odpowiedź impulsową), `max_skok=0.047`,
`cisza_na_koncu=0.55s` — do przycięcia przed oddaniem.

### Rozpoznanie przesteru i kliknięć

```bash przepis
echo 'export default async function (Tone) { new Tone.PolySynth(Tone.Synth).toDestination().triggerAttackRelease(["C4","E4","G4","B4","D5"], "2n", 0); }' > glosny.mjs
echo 'export default async function (Tone) { new Tone.Synth({ oscillator: { type: "square" }, envelope: { attack: 0, release: 0 } }).toDestination().triggerAttackRelease("A4", 0.3, 0.1); }' > klik.mjs
env -u DISPLAY tone-render glosny.mjs -o glosny.wav -s 1.5 --bity 16 >/dev/null
env -u DISPLAY tone-render klik.mjs -o klik.wav -s 0.6 --bity 16 >/dev/null
python3 "$SKILL_DIR/scripts/kontrola-wav.py" glosny.wav klik.wav
# oczekiwane: glosny.wav: obciete=577
# oczekiwane: klik.wav: obciete=0 max_skok=1.054
```

Progi: `obciete=0`, `max_skok` < 0,3, `cisza_na_koncu` 0,05–0,2 s.

### Warianty z parametrów i format do wideo

```bash przepis
env -u DISPLAY tone-render "$SKILL_DIR/assets/sygnal.mjs" -o sukces.wav -s 1.6 -p '{"transpozycja":0}' >/dev/null
env -u DISPLAY tone-render "$SKILL_DIR/assets/sygnal.mjs" -o blad.wav -s 1.6 -p '{"transpozycja":-5}' >/dev/null
cmp -s sukces.wav blad.wav || echo "warianty różne"
ffmpeg -nostdin -v error -i sukces.wav -af loudnorm=I=-18:TP=-1.5:LRA=7 -ar 48000 -c:a pcm_s16le sukces-48k.wav
ffprobe -v error -show_entries stream=sample_rate,bits_per_sample -of csv=p=0 sukces-48k.wav
# oczekiwane: warianty różne
# oczekiwane: 48000,16
```

### Mono, 16 bitów, krótki dźwięk interfejsu

```bash przepis
cat > klik-ui.mjs <<'MJS'
export default async function (Tone) {
  const lim = new Tone.Limiter(-1).toDestination();
  const s = new Tone.Synth({ oscillator: { type: "sine" }, envelope: { attack: 0.005, decay: 0.05, sustain: 0, release: 0.05 } }).connect(lim);
  s.volume.value = -10;
  s.triggerAttackRelease("E6", 0.05, 0.01);
}
MJS
env -u DISPLAY tone-render klik-ui.mjs -o klik-ui.wav -s 0.25 --kanaly 1 --bity 16 >/dev/null
ffprobe -v error -show_entries stream=channels,bits_per_sample:format=duration -of csv=p=0 klik-ui.wav
python3 "$SKILL_DIR/scripts/kontrola-wav.py" klik-ui.wav | grep -o 'obciete=0'
# oczekiwane: 1,16
# oczekiwane: obciete=0
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `szczyt 0 dBFS` | suma głosów przekracza 1, próbki przycięte | `volume` −12 dB, `Tone.Limiter(-1)` |
| kliknięcia | `attack`/`release` = 0 | ≥ 0,005 s i release > 0 |
| urwane wybrzmienie | za krótkie `-s` | dłuższe `-s`, potem przycięcie ciszy |
| 8 s ciszy w pliku | domyślne `-s 8` | podaj `-s` |
| brak pogłosu | nuty przed `await reverb.ready` | `await` przed nutami |
| program wisi | odziedziczony `DISPLAY` | `env -u DISPLAY` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/sygnal.mjs` | wzorzec sygnału marki (pogłos, limiter, obwiednia, parametr `transpozycja`) — punkt wyjścia do własnych dźwięków |
| `scripts/kontrola-wav.py` | kontrola przed oddaniem: obcięte próbki, kliknięcia, cisza na końcu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tone-render` · danaco-id-0534 · plik `SKILL.md`
