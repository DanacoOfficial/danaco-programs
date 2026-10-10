---
skill: kokoro
danaco-id: danaco-id-0502
program: kokoro
plik: references/api-kpipeline.md
temat: "API KPipeline: wyniki z fonemami i czasami słów, mieszanie głosów, dialog, wsad komunikatów, wersje A/B"
---

# Kokoro w kodzie Pythona

Kiedy czytać ten plik: gdy `scripts/lektor.py` nie wystarcza — potrzebna własna barwa (mieszanie
głosów), dialog kilku głosów, wsad wielu komunikatów albo seria próbek do wyboru. Uruchamiaj
interpreterem `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python`.

## Potok i wynik

```python
import numpy as np, soundfile as sf
from kokoro import KPipeline
p = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")         # ok. 0,7 s
for r in p(tekst, voice="af_heart", speed=1.0, split_pattern=r"\n+"):
    r.graphemes, r.phonemes, r.audio, r.tokens                     # tekst, fonemy, tensor 24 kHz, słowa
```

`r.tokens` to słowa z `text`, `phonemes`, `start_ts`, `end_ts` (sekundy od początku fragmentu) —
z nich `scripts/lektor.py` buduje napisy. `KPipeline(..., model=False)` ładuje sam G2P (przegląd wymowy).

## Mieszanie głosów — barwa marki

```python
mix = 0.6 * p.load_voice("af_heart") + 0.4 * p.load_voice("am_michael")
import torch; torch.save(mix, "glos-marki.pt")                      # potem voice="glos-marki.pt"
```

Mieszaj głosy tego samego języka; zapisz wagi w projekcie, bo to część identyfikacji dźwiękowej marki.

## Dialog dwóch głosów

```python
scena = [("af_heart", "Hi! Is this the Danaco studio?"), ("am_michael", "Yes, how can I help you today?")]
out = []
for glos, kwestia in scena:
    out.append(np.concatenate([r.audio.numpy() for r in p(kwestia, voice=glos)]))
    out.append(np.zeros(int(24000 * 0.35), dtype=np.float32))
sf.write("dialog.wav", np.concatenate(out), 24000)
```

Sprawdzone (01.10.2026): 4 kwestie, 12,15 s dźwięku w 1,6 s. Głosy brytyjskie wymagają osobnego
potoku `lang_code="b"`. Nakładanie głosów — miks z przesunięciem (`sox -m`, `ffmpeg amix`).

## Wsad komunikatów

```python
import json
for nazwa, t in json.load(open("komunikaty.json")).items():
    sf.write(f"wy/{nazwa}.wav", np.concatenate([r.audio.numpy() for r in p(t, voice="af_heart")]), 24000)
```

Model wczytuje się raz; 100 krótkich komunikatów to kilkanaście sekund zamiast 100 × 3 s.

## Próbki A/B

```python
for glos in ("af_heart", "af_bella", "am_michael"):
    for v in (0.95, 1.05):
        a = np.concatenate([r.audio.numpy() for r in p(tekst, voice=glos, speed=v)])
        sf.write(f"probka_{glos}_{v}.wav", a, 24000)
```

Parametry w nazwie pliku pozwalają odtworzyć wybór klienta bez notatek.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kokoro` · danaco-id-0502 · plik `references/api-kpipeline.md`
