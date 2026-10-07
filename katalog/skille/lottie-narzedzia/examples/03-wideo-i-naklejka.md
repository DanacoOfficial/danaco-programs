# Przykład 3: ta sama animacja jako wideo (social, montaż) i naklejka Telegram

**Wideo.**
```bash
python-lottie $S/lottie-do-wideo.py logo-wejscie.json wideo --szerokosc 1920
```
Wynik (5,2 s łącznie, `nice`): `logo-wejscie.mp4` 32 005 B (h264, yuv420p, 96 klatek, 60 fps,
1920×492), `-alfa.webm` 86 517 B (VP9, `alpha_mode=1`, klatka 60 po dekodowaniu: `srgba`,
nieprzezroczysta = False), `-alfa.mov` 6 219 582 B (ProRes 4444, yuva444p12le).
Porównanie: `lottie-convert logo-wejscie.json x.mp4` → kodek `mpeg4`, 97 klatek – nie na stronę.
Błąd złapany pomiarem: pierwsza wersja dawała MP4 z 40 klatkami (tło lavfi w 25 fps) – `ffprobe
nb_frames` jest obowiązkową kontrolą.

**Naklejka.**
```bash
python-lottie $S/naklejka-tgs.py logo-wejscie.json brzoza.tgs
```
Wynik: `brzoza.tgs: 3617 B, 512×512, 60 fps, 1.60 s, skala 1.110 – OK`. Render python-lottie
i przeglądarkowy (`anim-klatki` na rozpakowanym JSON) – logo wyśrodkowane, identyczne.
Uwaga projektowa: na naklejkę (oglądaną w 100–160 px) lepszy jest sam sygnet z większym ruchem
niż poziome logo z drobnym deskryptorem.
