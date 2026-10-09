---
name: biblioteki-dodatki-web
description: "Paczka czterech małych, jednofunkcyjnych skryptów Node z rodziny „biblioteki-dodatki” — anim-klatki (klatki PNG z animacji Rive/Lottie/dotLottie), lottie-pakuj (pliki Lottie do paczki .lottie/dotLottie), tone-render (dźwięk z kodu Tone.js do WAV) i excalidraw-eksport (scena Excalidraw do SVG/PNG). Sięgaj po ten skill, gdy pada „wyciągnij klatki z animacji Lottie/Rive”, „spakuj kilka animacji Lottie w jeden plik”, „wygeneruj dźwięk/sygnał marki z kodu”, „wyeksportuj szkic/diagram Excalidraw do obrazu” — czyli drobne, wyspecjalizowane zadania konwersji/renderowania w headless Chromium, każde zbyt wąskie na osobny skill."
license: Cztery niezależne projekty open source wywoływane przez własne skrypty Danaco — szczegóły licencyjne bibliotek renderujących w sekcji 8. Wszystkie dopuszczają użycie komercyjne.
---

# Biblioteki-dodatki-web: anim-klatki, lottie-pakuj, tone-render, excalidraw-eksport

## 0. Co to jest i kiedy po to sięgać

Cztery jednoplikowe skrypty `.mjs` w `/danaco-nexus/danaco-programs/web/biblioteki-dodatki/program/`, każdy
uruchamia **oficjalną bibliotekę JavaScript danego formatu** (lottie-web, Rive runtime, dotlottie-js,
Tone.js, @excalidraw/utils) — trzy z nich w headless Chromium. Wynik jest więc taki, jaki zobaczy
użytkownik w przeglądarce, a nie przybliżenie z reimplementacji.

| Zadanie | Program | Nie ten program, gdy… |
|---|---|---|
| klatki PNG z Lottie/Rive (miniatury, podgląd, sekwencja do wideo) | `anim-klatki` | potrzebny GIF/wideo wprost z Lottie → `lottie-convert` (skill `lottie-narzedzia`) |
| kilka Lottie w jeden plik do aplikacji | `lottie-pakuj` | jedna animacja serwowana z kompresją HTTP — zostaw `.json` |
| krótki dźwięk UI / sygnał marki z kodu | `tone-render` | produkcja muzyczna, miks wielu ścieżek → `lmms`, `csound`, `python-dzwiek`; mowa → TTS |
| szkic odręczny / diagram ułożony ręcznie | `excalidraw-eksport` | diagram z automatycznym układem → `d2`, `mmdc`, `dot` |

## 1. Uruchamianie i warunki pracy

```
anim-klatki --help        # PLIK.riv|PLIK.lottie|PLIK.json [-o KATALOG] [-r SZERxWYS] [-t 0,0.5,1.2] [-a NAZWA] [--tlo '#HEX']
lottie-pakuj --help       # a.json b.json … -o paczka.lottie
tone-render --help        # utwor.mjs [-o wynik.wav] [-s sekundy] [--kanaly 2] [--bity 16|24] [-p '{...}']
excalidraw-eksport --help # scena.excalidraw -o x.svg|x.png [--tlo '#ffffff'] [--ciemny] [--skala 2] [--margines 24]
```

Nakładki: `/danaco-nexus/danaco-programs/bin/<nazwa>` → `node …/program/<nazwa>.mjs`. Wszystko na CPU, bez sieci,
bez `xvfb-run`.

**Programy z Chromium (`anim-klatki`, `tone-render`, `excalidraw-eksport`) wywołuj z `env -u DISPLAY`.**
Odziedziczony `DISPLAY=:99` (współdzielony ekran wirtualny) potrafi zawiesić render zamiast zgłosić błąd
(opis w skillu `zasoby-frontend-svg-ikony-czcionki`). `lottie-pakuj` nie używa przeglądarki.

Czasy (sprawdzone 02.10.2026): `lottie-pakuj` 0,1 s; pozostałe 0,7–1,5 s na wywołanie, z czego niemal
całość to start Chromium. Dlatego **wiele klatek podawaj w jednym `-t`**, a nie w pętli wywołań:
90 klatek 512×512 w jednym wywołaniu — 3,7 s; 90 osobnych wywołań — ok. 90 s.

Agent zapisuje wyłącznie w katalogu roboczym zadania; limity `run_program` (600 s, 40 plików, 1,5 GB) —
przy sekwencjach > 40 klatek generuj je w jednym wywołaniu do podkatalogu i od razu składaj w wideo.

## 2. anim-klatki — klatki PNG z Lottie, dotLottie i Rive

### Co program robi naprawdę (sprawdzone 02.10.2026)

- Na stdout wypisuje metadane: dla Lottie `{"klatek":180,"czas_s":3}`, dla Rive listę
  `{"animacje":["simple_shoot","idle","reload","triggerer"],"maszyny_stanow":["rifle"]}`.
  **Zawsze najpierw odpal z `-t 0`, przeczytaj metadane, potem planuj `-t`.**
- `-t` poza czasem trwania nie daje błędu: klatki dla 5 s i 10 s w animacji 3-sekundowej są identyczne
  bit w bit z ostatnią klatką (zamrożony koniec). Literówka w czasie = cicho powtórzona klatka.
- `-r` o innych proporcjach niż animacja: treść jest **wpasowana i wyśrodkowana** (contain), reszta
  przezroczysta — przy `-r 512x256` dla animacji 512×512 rysunek zajmuje środkowe ~210×223 px.
  Proporcje `-r` ustawiaj jak `w`/`h` z pliku Lottie (`python3 -c "import json;d=json.load(open('a.json'));print(d['w'],d['h'],d['fr'])"`).
- `.lottie` czytany bezpośrednio, renderowana jest **pierwsza** animacja paczki.
- `-a` działa tylko dla Rive; przy Lottie jest cicho ignorowane. Nieistniejąca nazwa nie daje błędu —
  porównuj z listą `animacje` z metadanych.
- Tło domyślnie przezroczyste; `--tlo '#0B0D14'` wypełnia je kolorem.

### Kryteria dobrej klatki / sekwencji

1. **Proporcje i rozdzielczość** zgodne z miejscem docelowym (miniatura 2× rozmiaru wyświetlania na ekranach
   HiDPI; wideo — dokładnie rozdzielczość klipu).
2. **Wybór momentu**: miniatura to klatka „najbardziej czytelna” — zwykle po zakończeniu wejścia
   (ok. 40–70% czasu), nie klatka 0 (często pusta lub w trakcie pojawiania się). Sprawdź kilka kandydatów
   i porównaj stopień wypełnienia (niżej).
3. **Pełna sekwencja do wideo**: krok `1/fr` (natywna liczba klatek) albo `1/30` przy docelowych 30 kl/s;
   nie mieszaj — przy 60 kl/s źródła i kroku 1/25 ruch szarpie.
4. **Przezroczystość** świadomie: kodek bez alfy (H.264) zamienia przezroczystość w **czarne tło**
   (sprawdzone: średnia jasność klatki 0,46 zamiast 0,71 przy tle białym). Albo `--tlo`, albo nakładka
   na tło w ffmpeg (przepis 3).

### Przepisy

**1. Rozpoznanie animacji i wybór klatki na miniaturę**
```
env -u DISPLAY anim-klatki anim.json -o kand -r 512x512 -t 0,0.6,1.2,1.8,2.4
for f in kand/*.png; do magick "$f" -alpha extract -format "%f wypełnienie=%[fx:mean]\n" info:; done
```
Wypełnienie (średnia kanału alfa) bliskie 0 = pusta klatka; wybierz klatkę z kompletną kompozycją
(zwykle największe stabilne wypełnienie), potem obejrzyj ją wzrokowo.

**2. Pełna sekwencja w jednym wywołaniu**
```
T=$(python3 -c "print(','.join(f'{i/30:.4f}' for i in range(90)))")   # 3 s × 30 kl/s
env -u DISPLAY anim-klatki anim.json -o seq -r 512x512 -t "$T"
ls seq | wc -l    # 90
```
Sprawdzone na `zasoby/motion/lottie/skia-unity-samples/0.json` (512×512, 60 kl/s, 3 s): 3,7 s,
90 plików `klatka_0000.png…0089.png` po 60–110 KB.

**3. Sekwencja + dźwięk → MP4 z kontrolowanym tłem**
```
ffmpeg9 -y -framerate 30 -i seq/klatka_%04d.png -i sygnal.wav \
  -filter_complex "color=c=white:s=512x512:r=30[t];[t][0:v]overlay=shortest=1,format=yuv420p[v]" \
  -map "[v]" -map 1:a -c:v libx264 -crf 20 -c:a aac -shortest film.mp4
```
Sprawdzone: MP4 512×512, 1,5 s (przycięte do dźwięku przez `-shortest`). Bez nakładki tło wychodzi czarne.
Wymiary dla H.264 muszą być parzyste.

**4. Rive: konkretna animacja**
```
env -u DISPLAY anim-klatki postac.riv -o r -r 400x400 -t 0      # najpierw metadane: lista animacji
env -u DISPLAY anim-klatki postac.riv -o r -r 400x400 -a reload -t 0,0.25,0.5
```
Maszyn stanów (interakcje) program nie steruje — renderuje animacje liniowe.

### Typowe błędy w wyniku

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wszystkie klatki identyczne | `-t` poza czasem trwania | sprawdź `czas_s` w metadanych |
| rysunek mały, z pustymi pasami | `-r` o innych proporcjach niż `w:h` | ustaw proporcje źródła |
| czarne tło w wideo | przezroczystość + H.264 | `--tlo` albo nakładka `color=` |
| zła animacja Rive | literówka w `-a` (bez błędu) | porównaj z listą `animacje` |
| obrazki rastrowe w Lottie niewidoczne | zasoby zewnętrzne (`assets[].u`) nie obok pliku | osadź obrazy jako data URI albo użyj `.lottie` z obrazami |

## 3. lottie-pakuj — paczka dotLottie

Pakuje pliki Lottie JSON do `.lottie` (ZIP: `manifest.json` + `a/<id>.json`; budowa przez oficjalne
`@dotlottie/dotlottie-js`). `id` animacji = nazwa pliku bez rozszerzenia — nadawaj pliki o nazwach,
po których aplikacja będzie wybierać animację (`sukces.json`, `blad.json`).

### Kiedy to się opłaca — pomiar (sprawdzone 02.10.2026)

| Wejście | Suma JSON | `.lottie` | Uwagi |
|---|---|---|---|
| 2 syntetyczne animacje | 933 B | 838 B | narzut ZIP prawie zjada zysk |
| 1 mała animacja | 461 B | 512 B | **większy** niż źródło |
| 5 animacji `skia-unity-samples` (0,1,10,11,13) | 1 262 420 B | 146 662 B | 8,6× mniej, 0,11 s |

Ale: sam `0.json` (302 826 B) po `gzip -9` ma 36 498 B — serwer WWW z kompresją HTTP daje podobny zysk
na pojedynczym JSON. Wniosek:
- **Pakuj**, gdy animacje trafiają do aplikacji jako pliki (mobilna, desktop, CDN bez kompresji), gdy
  jest ich kilka i ładowane są razem, albo gdy Lottie ma obrazy rastrowe (paczka trzyma je w środku).
- **Nie pakuj**, gdy jedna animacja idzie przez serwer z gzip/brotli — `.json` jest prostszy i równie mały.
- Odtwarzacz musi obsługiwać dotLottie (`@lottiefiles/dotlottie-web`, `dotlottie-player`); samo
  `lottie-web` nie czyta `.lottie`.

### Przepis
```
lottie-pakuj sukces.json blad.json ladowanie.json -o stany.lottie
unzip -l stany.lottie                 # manifest.json + a/sukces.json …
unzip -p stany.lottie manifest.json   # {"version":"2",…,"animations":[{"id":"sukces"},…]}
env -u DISPLAY anim-klatki stany.lottie -o kontrola -r 256x256 -t 0.5   # kontrola renderu 1. animacji
```
Rozpakowanie: zwykłe `unzip stany.lottie -d rozpakowane`. Minifikacja JSON (`json.dumps(…,
separators=(',',':'))`) na pliku z eksportu Bodymovin nic nie dała (302 826 → 302 826 B — eksport już
jest zminifikowany); zysk daje dopiero kompresja ZIP/HTTP.

## 4. tone-render — dźwięk UI i sygnał marki z kodu Tone.js

Plik użytkownika to moduł ESM `export default async function (Tone, parametry) {…}`; render odbywa się
offline (`Tone.Offline`) — 3 nuty w 0,03 s, cały proces ok. 1,4 s. Wynik: WAV 44,1 kHz, domyślnie
**24 bit, stereo**, czas = `-s` (domyślnie **8 s**). `-p '{"tonacja":"D"}'` przekazuje parametry do
funkcji — jeden plik, wiele wariantów.

**Ważne:** skrypt przy zapisie **przycina próbki do ±1** — przester nie zgłosi błędu, tylko obetnie
szczyty (komunikat pokaże `szczyt 0 dBFS`). Komunikat `szczyt 0 dBFS` = przester.

### Kryteria jakości krótkiego dźwięku

| Cecha | Próg | Jak sprawdzić |
|---|---|---|
| brak przesteru | 0 obciętych próbek, szczyt ≤ −1 dBFS (true peak) | `ebur128=peak=true`, skrypt niżej |
| głośność | dźwięki UI ok. −20…−16 LUFS (ciszej niż treść); sygnał marki w wideo dopasuj do ścieżki (np. −16 LUFS web, −23 LUFS nadawanie) | `ffmpeg9 … -af ebur128` |
| brak trzasków | narastanie i wybrzmienie ≥ 5 ms; brak skoków między próbkami > ok. 0,3 | skrypt niżej (`max_skok`) |
| długość | ogon wybrzmienia mieści się w `-s`, cisza na końcu ≤ 0,2 s | skrypt niżej (`cisza_na_koncu`) |
| czytelność na małych głośnikach | podstawa ≥ ok. 300 Hz (C4 = 262 Hz to dolna granica), krótko: UI 50–300 ms, sygnał marki 1–3 s | odsłuch na słuchawkach i głośniku laptopa |

### Pomiar trzech wariantów (sprawdzone 02.10.2026)

| Wariant | Komunikat programu | LUFS (I) | Obcięte próbki | Max skok | Ocena |
|---|---|---|---|---|---|
| `PolySynth` 5 nut, ustawienia domyślne | szczyt 0 dBFS | −6,7 | 577 | 0,15 | przester, za głośno, ogon ucięty przez `-s 1.5` |
| to samo + `volume=-12` + `Limiter(-1)` + attack 5 ms, release 0,4 s | szczyt −7,2 dBFS | −18,7 | 0 | 0,03 | poprawny dźwięk UI |
| `Synth` prostokątny, attack 0, release 0 | szczyt 0 dBFS | −2,3 | 0 | 1,23 | słyszalne kliknięcia na początku i końcu |

Wniosek: **domyślne syntezatory Tone.js są za głośne do akordów** — każdy głos dodaje się do sumy.
Zawsze: `volume` w dB na syntezatorze (−12 dB dla 4–6 głosów), `Tone.Limiter(-1)` na końcu łańcucha,
obwiednia z attack ≥ 0,005 s i release > 0.

### Przepisy

**1. Szablon sygnału marki (bezpieczny głośnościowo)**
```
cat > sygnal.mjs << 'MJS'
export default async function (Tone, p) {
  const lim = new Tone.Limiter(-1).toDestination();
  const rev = new Tone.Reverb({ decay: 1.2, wet: 0.2 }).connect(lim);
  await rev.ready;                                  // pogłos musi wygenerować odpowiedź impulsową
  const s = new Tone.PolySynth(Tone.Synth, {
    oscillator: { type: "triangle" },
    envelope: { attack: 0.005, decay: 0.2, sustain: 0.3, release: 0.6 } }).connect(rev);
  s.volume.value = -12;
  const t = 0.05;                                   // mały zapas przed pierwszą nutą
  s.triggerAttackRelease(["C5"], "8n", t);
  s.triggerAttackRelease(["E5"], "8n", t + 0.15);
  s.triggerAttackRelease(["G5", "C6"], "4n", t + 0.30);
}
MJS
env -u DISPLAY tone-render sygnal.mjs -o sygnal.wav -s 2.2
```
Sprawdzone 02.10.2026: szczyt −6,7 dBFS, 0 obciętych próbek, `max_skok` 0,047, ale 0,54 s ciszy na końcu.
Długość `-s` szacuj jako ostatnia nuta + jej czas + release + ogon pogłosu; najprościej renderować
z zapasem i przyciąć ciszę: `sox sygnal.wav przyciety.wav reverse silence 1 0.05 -60d reverse`
(tu 2,2 s → 1,23 s). Za krótkie `-s` ucina wybrzmienie — słychać urwanie, a kontrola pokaże
`cisza_na_koncu=0.00s`.

**2. Kontrola wyniku — obowiązkowo przed oddaniem**
```
ffmpeg9 -hide_banner -nostats -i sygnal.wav -af ebur128=peak=true -f null - 2>&1 | tail -12   # I (LUFS), Peak
python-dzwiek kontrola_wav.py sygnal.wav
```
`kontrola_wav.py` (kopia w `references/kontrola_wav.py`; numpy jest w środowisku `python-dzwiek`, w systemowym `python3` go nie ma):
```python
import sys, wave, numpy as np
for p in sys.argv[1:]:
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth(); b = w.readframes(n)
    if sw == 3:
        a = np.frombuffer(b, np.uint8).reshape(-1, 3).astype(np.int32)
        x = a[:, 0] | (a[:, 1] << 8) | (a[:, 2] << 16); x[x >= 2**23] -= 2**24; x = x / 8388607
    else:
        x = np.frombuffer(b, np.int16) / 32767
    x = x.reshape(-1, ch)[:, 0]
    nz = np.nonzero(np.abs(x) > 1e-4)[0]
    print(f"{p}: obciete={(np.abs(x) >= 0.9999).sum()} max_skok={np.abs(np.diff(x)).max():.3f} "
          f"cisza_na_koncu={(n - nz[-1]) / w.getframerate() if len(nz) else 0:.2f}s")
```
Progi: `obciete=0`, `max_skok` < 0,3 (przy 1,23 klik był wyraźnie słyszalny), `cisza_na_koncu` 0,05–0,2 s
(0,00 przy dźwięku z release = ogon ucięty).

**3. Normalizacja do docelowej głośności i format dystrybucji**
```
ffmpeg9 -i sygnal.wav -af loudnorm=I=-18:TP=-1.5:LRA=7 -ar 48000 -c:a pcm_s16le sygnal_48k.wav   # do wideo
ffmpeg9 -i sygnal.wav -af loudnorm=I=-18:TP=-1.5 -c:a libopus -b:a 96k sygnal.ogg                  # web
```
Sprawdzone: sygnał z przepisu 1 po pierwszym poleceniu ma I = −18,0 LUFS, szczyt −4,1 dBFS; Opus 96k
— 42 KB. Dla dźwięków UI krótszych niż ~0,4 s pomiar LUFS jest niewiarygodny (okno 400 ms) — ustaw
`volume` w kodzie i kontroluj szczyt. Wideo wymaga 48 kHz;
16 bit wystarcza do dystrybucji (`--bity 16` albo konwersja), 24 bit zostaw na plik roboczy.

**4. Warianty jednym plikiem (`-p`)**
```
// w utworze: const k = p.transpozycja ?? 0; s.triggerAttackRelease(Tone.Frequency("C5").transpose(k), "8n", t);
env -u DISPLAY tone-render sygnal.mjs -o sukces.wav -s 1.5 -p '{"transpozycja":0}'
env -u DISPLAY tone-render sygnal.mjs -o blad.wav    -s 1.5 -p '{"transpozycja":-5}'
```
Rodzina dźwięków UI powinna mieć wspólną barwę (ten sam syntezator), a różnić się kierunkiem melodii:
wznosząca = sukces, opadająca = błąd/anulowanie, pojedyncza nuta = powiadomienie neutralne.

## 5. excalidraw-eksport — scena Excalidraw do SVG/PNG

Program tylko **eksportuje** gotową scenę (współrzędne zapisane w pliku). Scenę agent może też napisać
sam — minimalny, sprawdzony szkielet (02.10.2026: render 0,7 s, polskie znaki poprawne):

```json
{"type":"excalidraw","version":2,"elements":[
 {"id":"a","type":"rectangle","x":0,"y":0,"width":200,"height":80,"strokeColor":"#1e1e1e",
  "backgroundColor":"#a5d8ff","fillStyle":"solid","strokeWidth":2,"roughness":1,"seed":1,
  "roundness":{"type":3},"boundElements":[{"type":"text","id":"t"}]},
 {"id":"t","type":"text","x":50,"y":28,"width":100,"height":25,"text":"Zażółć gęślą","fontSize":20,
  "fontFamily":5,"textAlign":"center","verticalAlign":"middle","containerId":"a","seed":2,"strokeColor":"#1e1e1e"},
 {"id":"b","type":"rectangle","x":320,"y":0,"width":200,"height":80,"strokeColor":"#1e1e1e",
  "backgroundColor":"transparent","fillStyle":"solid","strokeWidth":2,"roughness":0,"seed":3},
 {"id":"s","type":"arrow","x":200,"y":40,"width":120,"height":0,"points":[[0,0],[120,0]],
  "strokeColor":"#1e1e1e","strokeWidth":2,"roughness":1,"seed":4,"endArrowhead":"arrow"}
],"appState":{"viewBackgroundColor":"#ffffff"},"files":{}}
```
- `fontFamily`: 5 = Excalifont (odręczny, domyślny w nowych wersjach), 6 = Nunito, 8 = Comic Shanns
  (mono). `roughness`: 0 = czyste linie, 1 = odręczne, 2 = bardzo szkicowe.
- Tekst w ramce: `containerId` w tekście + `boundElements` w kształcie — inaczej tekst nie jest wyśrodkowany.
- `seed` stały = powtarzalny „odręczny” kształt między eksportami (ważne przy porównaniach wersji).
- Brakujące pola (opacity, angle…) dostają wartości domyślne — szkielet wyżej wystarcza.

### Przepisy
```
env -u DISPLAY excalidraw-eksport scena.excalidraw -o scena.svg 2>/dev/null
env -u DISPLAY excalidraw-eksport scena.excalidraw -o scena.png --skala 2 --margines 40
env -u DISPLAY excalidraw-eksport scena.excalidraw -o ciemna.png --ciemny --tlo '#0B0D14' --skala 2
```
Na stderr pojawia się `Failed to use workers for subsetting … WorkerInTheMainChunkError` — nieszkodliwe
(podzbiór fontu liczy się w wątku głównym). O sukcesie świadczy kod wyjścia 0 i plik.
`--ciemny` odwraca kolory jak tryb ciemny Excalidraw (także obrysy i tekst), `--tlo` ustawia samo tło.

### Przenośność SVG — pułapka krojów (sprawdzone 02.10.2026)

SVG osadza podzbiór kroju jako `@font-face` (data URI). Przeglądarki go użyją, ale **`rsvg-convert` (a więc
narzędzia na librsvg) ignoruje osadzony krój** i rysuje tekst krojem zastępczym (na serwerze: maszynowy
monospace) — szkic traci charakter. Decyzja:
- strona WWW, dokument HTML → SVG;
- PDF przez WeasyPrint/rsvg, pakiety biurowe, e-mail, prezentacje → **PNG `--skala 2`** z tego programu;
- druk → PNG `--skala 3–4` (ok. 300 ppi przy szerokości elementu w mm / 25,4 × 300).

### Kryteria dobrego szkicu
- jeden kierunek czytania (lewo→prawo albo góra→dół), strzałki bez krzyżowań;
- najwyżej 3 kolory wypełnień + czerń obrysu; kolor niesie znaczenie, nie dekorację;
- tekst ≥ 16 px przy skali 1 (po eksporcie `--skala 2` czytelny na slajdzie);
- odstępy między blokami ≥ połowa wysokości bloku; elementy wyrównane do siatki 20 px;
- `--margines` ≥ 24 px, żeby groty strzałek przy krawędzi nie były przycięte.

## 6. Łączenie z innymi programami

- **Animowane logo z dźwiękiem**: `anim-klatki` (sekwencja) + `tone-render` (sygnał, `loudnorm`) →
  `ffmpeg9` (przepis 3 sekcji 2). Długość sygnału = długość animacji; akcent dźwiękowy w momencie
  kulminacji animacji (moment odczytany z klatek kandydatów).
- **Ikony animowane do aplikacji**: Lottie z `zasoby/motion/lottie/` → `lottie-pakuj` → kontrola
  `anim-klatki` na paczce.
- **Diagram do dokumentacji**: `excalidraw-eksport` SVG (HTML) albo PNG ×2 (PDF/DOCX) → `quarto`,
  `vivliostyle`, `pandoc`.
- **Dalsza obróbka Lottie** (zmiana kolorów, konwersja do GIF/WebM): skill `lottie-narzedzia`.
- **Kontrast kolorów na klatce/szkicu**: `apca` w tym samym katalogu programu (skill `narzedzia-koloru-i-tekstur`).

## 7. Najważniejsze pułapki (skrót)

- brak `env -u DISPLAY` → możliwe zawieszenie programów z Chromium;
- `szczyt 0 dBFS` w komunikacie `tone-render` = przester (próbki przycinane po cichu);
- `-s` w `tone-render` to twarda długość pliku: ucina ogon albo dokłada ciszę; domyślnie 8 s;
- `-t` poza czasem animacji i błędne `-a` nie dają błędu;
- przezroczystość w H.264 = czarne tło;
- SVG z Excalidraw w rsvg traci krój — do PDF dawaj PNG;
- `.lottie` dla jednej małej animacji jest większy niż JSON.

## 8. Licencje

- lottie-web (MIT), Rive runtime (MIT), `@dotlottie/dotlottie-js` (MIT), Tone.js (MIT),
  `@excalidraw/utils` (MIT) — użycie komercyjne bez ograniczeń.
- Krój Excalifont osadzany w SVG: OFL-1.1 (wolno osadzać w dokumentach).
- Skrypty `.mjs` to wewnętrzne narzędzia Danaco. Wygenerowane pliki (PNG, WAV, `.lottie`, SVG) nie mają
  dodatkowych zastrzeżeń; licencja animacji źródłowej (np. z LottieFiles) obowiązuje dalej — sprawdź ją
  w `zasoby/motion/lottie/*/LICENSE` lub w indeksie zasobów.
