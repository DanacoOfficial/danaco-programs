---
name: python-lottie
description: "Python 3.12 z biblioteką lottie 0.7.2 do tworzenia i przerabiania animacji Lottie kodem: kształty, grupy z SVG, klatki kluczowe z wyhamowaniem, Trim Path, render klatek przez cairo; gotowe skrypty animacji logo z SVG (wejście ze staggerem i przestrzeleniem, rysowanie konturu, puls, kołysanie), eksport do wideo H.264, WebM VP9 z alfą i ProRes 4444, naklejka Telegram TGS 512×512 z kontrolą limitów, test pętli bez szwu. Używaj zawsze, gdy pada: animowane logo na stronę, logo reveal, loader z sygnetem, animacja Lottie generowana kodem, seria animacji ikon z szablonu, Lottie do MP4 albo WebM z przezroczystością, naklejka Telegram z logo. Prostą konwersję formatów i audyt wagi robi lottie-convert, edycję wizualną glaxnimate, odbiór w odtwarzaczu webowym anim-klatki."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1163
  program: python-lottie
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "lottie 0.7.2"
---

# python-lottie

Interpreter Pythona ze środowiskiem biblioteki `lottie`: wywołujesz go jak `python3`, a skrypty mogą mieć
shebang `#!/usr/bin/env python-lottie`. Biblioteka buduje animację jako obiekty (warstwy, grupy, kształty,
transformacje), importuje SVG i Lottie, zapisuje JSON, TGS i dotLottie i renderuje klatki przez cairo.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-lottie` → `/danaco-nexus/danaco-programs/video/python-lottie/srodowisko/bin/python` |
| wersje | Python 3.12.14, `lottie` 0.7.2; w środowisku także Pillow i cairosvg |
| render | cairo na CPU; logo 406×104, 96 klatek: ok. 1 s na import i zapis, kilka sekund na klatki |
| wideo | skrypt woła systemowy `ffmpeg` (H.264, VP9 z alfą, ProRes 4444) |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| konwersja gotowego pliku (GIF, WebP, PNG, dotLottie), audyt wagi i zgodności | `lottie-convert` |
| ręczna korekta krzywych ruchu, animowany SVG, Lottie ↔ Rive | `glaxnimate` |
| klatki z prawdziwego odtwarzacza webowego (odbiór zgodności) | `anim-klatki` |
| wiele animacji i motywów w jednym `.lottie` | `lottie-pakuj` |
| animacja HTML/CSS/GSAP renderowana do wideo | `hyperframes`, `remotion` |
| logo w krzywych z grupami `sygnet` i `logotyp` | `inkscape` |

## Przepisy

### Animacja zbudowana kodem

```bash przepis
cat > kolo.py <<'KONIEC'
from lottie import objects
from lottie.objects import easing
from lottie.nvector import NVector
an = objects.Animation(60, 30)
g = an.add_layer(objects.ShapeLayer()).add_shape(objects.Group())
g.add_shape(objects.Ellipse(NVector(256, 256), NVector(120, 120)))
g.add_shape(objects.Fill(NVector(0.18, 0.49, 0.31)))
g.transform.position.add_keyframe(0, NVector(0, 0), easing.EaseOut(0.6))
g.transform.position.add_keyframe(59, NVector(0, -100))
from lottie.exporters.core import export_lottie; export_lottie(an, "kolo.json")
KONIEC
python-lottie kolo.py
jq -c '[.fr, .op, .layers[0].shapes[0].it[0].ty]' kolo.json
# oczekiwane: [30,60,"el"]
```

Barwy podaje się w zakresie 0–1, nie 0–255; interpolacja klatki kluczowej dotyczy odcinka od niej do następnej.
API, easing i pułapki (anchor w układzie rodzica, Trim tylko w grupie ze ścieżkami): `references/python-lottie-api.md`.

### Animowane logo z SVG: wejście ze staggerem

```bash przepis
# opcja-spoza-pomocy: --styl — pomoc skryptu scripts/animuj-logo.py (argparse)
# opcja-spoza-pomocy: --grupy — pomoc skryptu scripts/animuj-logo.py (argparse)
python-lottie "$SKILL_DIR/scripts/animuj-logo.py" "$SKILL_DIR/assets/logo-krzywe.svg" logo.json --styl wejscie --grupy sygnet,logotyp
# oczekiwane: logo.json:
# oczekiwane: 96 kl. @ 60 fps (1.60 s), grupy: ['sygnet', 'logotyp']
```

Style: `wejscie` (skala 60 → 104 → 100% i krycie, kolejne grupy z opóźnieniem `--opoznienie`), `rysowanie`
(kontur Trim 0 → 100%, potem wypełnienie), `puls` i `kolysanie` (pętle). `--grupy` to identyfikatory `<g id>`
z SVG w kolejności opowiadania (znak → nazwa). Ostrzeżenie o mniej niż 35% czasu na odczytanie: wydłuż `--czas`.

### Pętla bez szwu

```bash przepis
# opcja-spoza-pomocy: --styl — pomoc skryptu scripts/animuj-logo.py (argparse)
python-lottie "$SKILL_DIR/scripts/animuj-logo.py" "$SKILL_DIR/assets/logo-krzywe.svg" puls.json --styl puls > /dev/null
python-lottie "$SKILL_DIR/scripts/petla.py" puls.json
# oczekiwane: pierwsza vs ostatnia klatka: 0.00%
```

Pętla bez szwu ma różnicę poniżej 1%; intro (`wejscie`, `rysowanie`) ma kilkadziesiąt procent i tak ma być.

### Wideo: MP4 H.264, WebM z alfą, ProRes 4444

```bash przepis
# limit: 300
# opcja-spoza-pomocy: --styl — pomoc skryptu scripts/animuj-logo.py (argparse)
python-lottie "$SKILL_DIR/scripts/animuj-logo.py" "$SKILL_DIR/assets/logo-krzywe.svg" logo.json --styl wejscie > /dev/null
nice -n 10 python-lottie "$SKILL_DIR/scripts/lottie-do-wideo.py" logo.json wideo --szerokosc 640 > /dev/null
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,pix_fmt,nb_frames -of csv=p=0 wideo/logo.mp4
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 wideo/logo-alfa.mov
# oczekiwane: h264,yuv420p,96
# oczekiwane: prores
```

Nie używaj `lottie-convert x.json x.mp4`: daje kodek `mpeg4`, którego przeglądarki nie odtwarzają.
`--tlo brak` zostawia tylko wersje z alfą, `--powtorz N` zapętla animację w wideo.

### Naklejka Telegram

```bash przepis
# opcja-spoza-pomocy: --styl — pomoc skryptu scripts/animuj-logo.py (argparse)
python-lottie "$SKILL_DIR/scripts/animuj-logo.py" "$SKILL_DIR/assets/logo-krzywe.svg" logo.json --styl wejscie > /dev/null
python-lottie "$SKILL_DIR/scripts/naklejka-tgs.py" logo.json naklejka.tgs
zcat naklejka.tgs | jq -c '[.w, .h, .fr]'
# oczekiwane: 512×512, 60 fps
# oczekiwane: OK – spełnia wymagania naklejki
# oczekiwane: [512,512,60]
```

Skrypt wyśrodkowuje animację z marginesem (warstwa null ze skalą), przycina do 3 s, zaokrągla liczby
i sprawdza limit 64 KB, rastry i wyrażenia. Na naklejkę (oglądaną w 100–160 px) lepiej nadaje się sam sygnet.

## Procedura: animowane logo na stronę

1. Logo w krzywych, grupy nazwane `<g id="sygnet">`, `<g id="logotyp">` (tekst zamieniony na ścieżki).
2. `animuj-logo.py` ze stylem dobranym do marki: poważna — bez przestrzelenia, krótszy `--czas 1.2`.
3. Podgląd: `lottie-convert logo.json podglad.gif` albo klatka `--frame N` do PNG; pętle sprawdź `petla.py`.
4. Audyt wagi i zgodności (zaokrąglenie liczb do 2 miejsc daje ok. −45% bez zmiany renderu) — `lottie-convert`.
5. Odbiór w odtwarzaczu webowym (`anim-klatki`) i kod osadzenia z `prefers-reduced-motion`: `references/motion-and-quality.md`.

## Pułapki

- `export_svg` z animacją wymaga modułu glaxnimate, którego w środowisku nie ma — animowany SVG zrób w `glaxnimate`.
- Biblioteka nie sprawdza poprawności sceny; każdy JSON zweryfikuj renderem klatki.
- `op` jest wyłączne: klatki animacji to `range(ip, op)`; renderowanie klatki `op` daje skok na końcu pętli.
- Gradient to `GradientFill`, nie `Fill` — przy animacji krycia szukaj obu typów.
- Kolejność kształtów w Lottie jest odwrotna do kolejności malowania w SVG.

## Pliki paczki

- `references/python-lottie-api.md` — sięgnij przy pisaniu własnego skryptu: szkielet, klatki kluczowe, easing, pułapki anchor i Trim, render klatek.
- `references/motion-and-quality.md` — sięgnij przy projektowaniu ruchu logo, ocenie wagi i zgodności odtwarzaczy i przy kodzie osadzenia na stronie.
- `scripts/animuj-logo.py` — animacja logo SVG w czterech stylach (`--styl`, `--grupy`, `--czas`, `--fps`, `--opoznienie`, `--kreska`).
- `scripts/petla.py` — różnica pierwszej i ostatniej klatki (test pętli bez szwu).
- `scripts/lottie-do-wideo.py` — MP4 H.264, WebM VP9 z alfą i MOV ProRes 4444 z animacji (`--szerokosc`, `--tlo`, `--margines`, `--powtorz`).
- `scripts/naklejka-tgs.py` — naklejka Telegram 512×512 z wyśrodkowaniem i kontrolą limitów (`--margines`).
- `assets/logo-krzywe.svg` — wzorcowe logo w krzywych z grupami `sygnet` i `logotyp`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lottie` · danaco-id-1163 · plik `SKILL.md`
