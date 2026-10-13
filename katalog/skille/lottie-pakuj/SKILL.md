---
name: lottie-pakuj
description: "Pakuje jeden albo kilka plików animacji Lottie JSON do paczki dotLottie (.lottie: ZIP z manifest.json i a/ID.json, oficjalna biblioteka @dotlottie/dotlottie-js 1.8), w której identyfikator animacji to nazwa pliku wejściowego. Używaj, gdy kilka animacji (stany przycisku, ikony, ilustracje) ma trafić do aplikacji mobilnej, desktopowej albo na CDN bez kompresji jako jeden mniejszy plik, gdy trzeba przygotować paczkę dla odtwarzacza dotlottie-web lub dotlottie-player, albo sprawdzić zawartość i manifest paczki. Pojedynczą animację serwowaną z gzip lub brotli zostaw w JSON; klatki z paczki renderuje anim-klatki, konwersję do GIF i wideo robi lottie-convert."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1142
  program: lottie-pakuj
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "skrypt Danaco; dotlottie-js 1.8.0"
---

# lottie-pakuj

Skrypt Node bez przeglądarki: wczytuje pliki JSON, buduje paczkę oficjalną biblioteką dotLottie
i wypisuje rozmiar przed i po. Zysk daje kompresja ZIP — eksport Bodymovin jest już zminifikowany.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lottie-pakuj` → `node /danaco-nexus/danaco-programs/web/biblioteki-dodatki/program/lottie-pakuj.mjs` |
| składnia | `lottie-pakuj a.json [b.json …] -o paczka.lottie`; `-h` pomoc; bez `-o` kod 2 |
| wynik | ZIP: `manifest.json` (`"generator":"@dotlottie/dotlottie-js@1.8.0"`) i `a/<nazwa-pliku>.json` |
| czas | ok. 1–2 s (start Node) |

## Kiedy pakować

| Wejście | JSON razem | `.lottie` |
|---|---|---|
| 2 animacje przycisku z `skia-unity-samples` | 2 023 540 B | 849 258 B |
| 1 animacja przycisku | 1 012 012 B | 424 843 B |
| 1 mała animacja (kilkaset bajtów) | 461 B | 512 B — większy |

- Pakuj, gdy animacje trafiają do aplikacji jako pliki albo na serwer bez kompresji HTTP, gdy jest
  ich kilka ładowanych razem, albo gdy Lottie ma obrazy rastrowe.
- Pojedyncza animacja serwowana przez WWW z gzip lub brotli zyskuje na paczce niewiele — animacja
  przycisku (1 012 012 B) po `gzip -9` ma 525 677 B, w paczce 424 843 B, a odtwarzacz musi wtedy
  obsługiwać dotLottie.
- Odtwarzacz musi obsługiwać dotLottie (`@lottiefiles/dotlottie-web`, `dotlottie-player`); samo
  `lottie-web` nie czyta `.lottie`.

## Przepisy

### Paczka stanów interfejsu

```bash przepis
L=/danaco-nexus/danaco-programs/zasoby/motion/lottie/skia-unity-samples
cp "$L/Button_Check__1_.json" sukces.json; cp "$L/Button_Check__1__1__1.json" blad.json
lottie-pakuj sukces.json blad.json -o stany.lottie
unzip -p stany.lottie manifest.json
# oczekiwane: stany.lottie: 2 animacji, 849258 B (JSON razem 2023540 B)
# oczekiwane: "animations":[{"id":"sukces"},{"id":"blad"}]
```

Identyfikatory to nazwy plików bez rozszerzenia — nadawaj nazwy, po których aplikacja wybiera
animację (`sukces`, `blad`, `ladowanie`).

### Paczka czytana bez strat

```bash przepis
L=/danaco-nexus/danaco-programs/zasoby/motion/lottie/compottie-samples
cp "$L/checkmark.json" ikona.json
lottie-pakuj ikona.json -o ikona.lottie >/dev/null
mkdir rozpakowane && unzip -q ikona.lottie -d rozpakowane
python3 -c "import json,sys; a=json.load(open('ikona.json')); b=json.load(open('rozpakowane/a/ikona.json')); print('treść zgodna' if a==b else 'różnica')"
# oczekiwane: treść zgodna
```

### Mała animacja: paczka większa niż źródło

```bash przepis
printf '%s' '{"v":"5.7.4","fr":30,"ip":0,"op":30,"w":64,"h":64,"nm":"kropka","ddd":0,"assets":[],"layers":[{"ddd":0,"ind":1,"ty":4,"nm":"k","sr":1,"ks":{"o":{"a":0,"k":100},"r":{"a":0,"k":0},"p":{"a":0,"k":[32,32,0]},"a":{"a":0,"k":[0,0,0]},"s":{"a":0,"k":[100,100,100]}},"ao":0,"shapes":[{"ty":"el","p":{"a":0,"k":[0,0]},"s":{"a":0,"k":[20,20]},"nm":"e"},{"ty":"fl","c":{"a":0,"k":[1,0,0,1]},"o":{"a":0,"k":100},"nm":"f"}],"ip":0,"op":30,"st":0,"bm":0}]}' > kropka.json
lottie-pakuj kropka.json -o kropka.lottie >/dev/null
[ $(stat -c %s kropka.lottie) -gt $(stat -c %s kropka.json) ] && echo "paczka większa niż JSON"
# oczekiwane: paczka większa niż JSON
```

### Kontrola renderu paczki

```bash przepis
L=/danaco-nexus/danaco-programs/zasoby/motion/lottie/skia-unity-samples
cp "$L/Button_Check__1_.json" sukces.json
lottie-pakuj sukces.json -o p.lottie >/dev/null
env -u DISPLAY anim-klatki p.lottie -o kontrola -r 128x128 -t 0.5
ls kontrola
# oczekiwane: {"klatek":91,
# oczekiwane: klatka_0000.png
```

`anim-klatki` renderuje pierwszą animację paczki — kolejność animacji to kolejność plików w wywołaniu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `.lottie` większy niż JSON | narzut ZIP przy małej animacji | zostaw JSON |
| odtwarzacz nie wczytuje paczki | `lottie-web` nie zna dotLottie | `dotlottie-web` / `dotlottie-player` |
| aplikacja nie znajduje animacji | identyfikator = nazwa pliku | nazwij pliki jak identyfikatory w kodzie |
| SVG lub GIF na wejściu odrzucony | program przyjmuje tylko Lottie JSON | konwersja `lottie-convert` albo `glaxnimate` |
| pusty plik `.lottie` z glaxnimate | eksport glaxnimate do dotLottie | pakuj tym programem |
| sekcja `fonts` w `a/ID.json` inna niż w źródle | osadzone kroje trafiają do katalogu `f/` paczki | zamierzone; porównuj animację bez `fonts` albo plik wektorowy bez krojów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lottie-pakuj` · danaco-id-1142 · plik `SKILL.md`
