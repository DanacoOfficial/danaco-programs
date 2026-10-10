---
name: remotion
description: "Renderuje wideo z komponentów React (Remotion 4.0: @remotion/cli na Node, Chrome Headless Shell bez okna) do MP4, WebM, GIF, ProRes z alfą, sekwencji PNG i pojedynczych klatek: animacje interpolate i spring, napisy, karty produktowe, Lottie, three.js, warianty z danych przez --props albo skrypt wsadowy. Używaj zawsze, gdy zlecenie brzmi „wideo z szablonu albo danych”, „seria klipów produktowych”, „animowany napis lub plansza z kodu React”, „miniatura z kompozycji”, także gdy użytkownik nie wymienia Remotion. Montaż gotowych nagrań to ffmpeg albo melt, animacja matematyczna manim, plansza HTML i GSAP hyperframes."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1166
  program: remotion
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "@remotion/cli 4.0.532 (pakiety szablonu 4.0.524)"
---

# remotion

Każda klatka to render komponentu React dla numeru klatki (`useCurrentFrame()`), animacja to funkcja
czasu (`interpolate`, `spring`), dane wchodzą jako props — jeden szablon daje wiele wariantów.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `remotion` → `/danaco-nexus/danaco-programs/kod/node/lib/node_modules/@remotion/cli` (`@remotion/cli 4.0.532`, Node v26.8.2) |
| alias | `remotionb` — to samo CLI uruchamiane przez Bun |
| szablon | `/danaco-nexus/danaco-programs/wideo/remotion/szablon` — `package.json` i `node_modules` (pakiety `@remotion/*` 4.0.524), bez kodu |
| przeglądarka | pierwsze `compositions`/`render` w nowym `node_modules` pobiera Chrome Headless Shell (ok. 220 MB, sieć) do `node_modules/.remotion` |
| czas | `compositions` 10–40 s (bundle), `still` ok. 10 s, 30 klatek 1080p przy `--concurrency=2` ok. 20 s (serwer obciążony) |

**Nigdy nie renderuj w katalogu szablonu ani przez dowiązanie do niego** — Remotion zapisuje
w `node_modules` przeglądarkę i pamięć webpacka, czyli w katalogu programów. Projekt zakłada skrypt
paczki: kod z `assets/projekt`, a `node_modules` jako dowiązanie do jednej kopii szablonu na koncie
(`$REMOTION_KOPIA`, domyślnie `$TMPDIR/remotion-node-modules`; pierwsze wywołanie kopiuje ok. 750 MB).

Kiedy inny program: montaż nagrań — `ffmpeg`, `melt`; animacja matematyczna — `manim`; plansza HTML
i GSAP — `hyperframes`; animacja Lottie do aplikacji — `python-lottie`, `glaxnimate`.

## Przepisy

### Projekt i lista kompozycji

```bash przepis
# limit: 600
"$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt >/dev/null
cd projekt && nice -n 10 remotion compositions src/index.jsx 2>/dev/null | grep -E 'Karta|NapisCzcionka'
# oczekiwane: Karta            30      1920x1080      150 (5.00 sec)
# oczekiwane: NapisCzcionka
```

Projekt wzorcowy: `Karta` (karta produktu 1920×1080, 5 s, zdjęcie z Ken Burns, napis sprężysty, cena
z opóźnieniem) i `NapisCzcionka` (klatka z krojem z `public/`).

### Klatka kontrolna z krojem lokalnym

```bash przepis
# limit: 600
"$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt >/dev/null
cd projekt && nice -n 10 remotion still src/index.jsx NapisCzcionka napis.png --log=error
ffprobe -v error -show_entries stream=width,height -of csv=p=0 napis.png
# oczekiwane: 1200,400
```

Obejrzyj PNG narzędziem Read: „Zażółć gęślą” krojem IBM Plex Serif. Kroje ładuj z `public/` przez
`FontFace` + `delayRender`/`continueRender` — `@remotion/google-fonts` pobiera pliki z sieci przy
imporcie modułu i bez sieci psuje render całego projektu.

### Render fragmentu z danymi i przestrzenią barw BT.709

```bash przepis
# limit: 600
"$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt >/dev/null
cd projekt && nice -n 10 remotion render src/index.jsx Karta karta.mp4 --frames=0-29 --concurrency=2 --color-space=bt709 \
  --log=error --props='{"nazwa":"Sofa Łódź","cena":"3 450 zł","akcent":"#0e7490"}'
ffprobe -v error -show_entries stream=codec_name,pix_fmt,color_space,width,height,nb_frames -of csv=p=0 karta.mp4
# oczekiwane: h264,1920,1080,yuv420p,bt709,30
```

Bez `--color-space=bt709` wynik ma `yuvj420p`, pełny zakres i macierz BT.601 — część odtwarzaczy
pokaże inny kontrast. `--concurrency` powyżej 4 prawie nie przyspiesza, a obciąża serwer.

### Seria wariantów z jednego bundla

```bash
export PATH=/danaco-nexus/danaco-programs/kod/node/bin:$PATH
cp "$SKILL_DIR/scripts/wsad.mjs" projekt/ && cd projekt
nice -n 10 node wsad.mjs src/index.jsx Karta warianty.json wyniki 2
```

Skrypt musi leżeć w katalogu projektu (importy `@remotion/bundler` i `@remotion/renderer`
rozwiązują się względem pliku). Zmierzone: 2 warianty po 5 s — 80 s przy obciążonym serwerze.
Przy kilku wariantach wystarczy pętla `remotion render … --props`; skrypt opłaca się przy setkach.

## Inne wyjścia

| Wywołanie | Wynik |
|---|---|
| `remotion render … klatki --sequence` | katalog PNG (nazwa bez rozszerzenia) |
| `--codec=vp9` | WebM |
| `--codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le` | MOV z alfą (sam profil 4444 alfy nie daje) |
| `--codec=gif --every-nth-frame=2` | GIF z co drugiej klatki |
| `--crf=18`, `--x264-preset=slow` | jakość H.264 |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zapis w katalogu programów | render w szablonie albo dowiązanie do niego | `scripts/przygotuj-projekt.sh` |
| `ERR_INTERNET_DISCONNECTED`, nic się nie renderuje | Google Fonts albo zasoby z URL | kroje i obrazy w `public/` |
| tekst w kroju zastępczym | krój niezaładowany przed zrzutem | `delayRender`/`continueRender` |
| migające obrazy | ładowanie bez `<Img>` | `<Img src={staticFile(…)}>` |
| wartości animacji poza zakresem | brak `clamp` | `extrapolateRight: "clamp"` |
| różny kontrast w odtwarzaczach | `yuvj420p`, BT.601 | `--color-space=bt709` |
| `output directory … cannot have an extension` | `--sequence` z nazwą `.png` | nazwa katalogu bez rozszerzenia |
| `--browser-executable=…/bin/chrome` „got no response” | zwykły Chrome zamiast headless shell | zostaw pobrany headless shell |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/przygotuj-projekt.sh` | zawsze przed pracą: nowy projekt z kodem wzorcowym, `warianty.json`, `public/` i bezpiecznym `node_modules` |
| `scripts/wsad.mjs` | seria filmów z pliku JSON wariantów (jeden bundle, wiele `renderMedia`) |
| `assets/projekt/src/index.jsx` | punkt wejścia (`registerRoot`) — kopiowany do każdego projektu bez zmian |
| `assets/projekt/src/Root.jsx` | rejestr kompozycji (`<Composition>`: wymiary, kl./s, długość, domyślne props) — zmieniaj przy dodawaniu kompozycji |
| `assets/projekt/src/Karta.jsx` | wzorzec karty produktu: spring bez odbicia, Ken Burns, opóźnione wejście ceny, wyjście w czerń |
| `assets/projekt/src/NapisCzcionka.jsx` | wzorzec ładowania kroju z `public/` przez `FontFace` i `delayRender` (praca bez sieci) |
| `references/wzorce-animacji-i-danych.md` | interpolate i spring, `<Series>`, `<TransitionSeries>`, generacja z CSV, pakiety dodatkowe szablonu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `remotion` · danaco-id-1166 · plik `SKILL.md`
