---
skill: remotion
danaco-id: danaco-id-1166
program: remotion
plik: references/wzorce-animacji-i-danych.md
temat: "interpolate i spring, Sequence i Series, masowa generacja wariantów, pakiety dodatkowe szablonu, debugowanie klatkami"
---

# Wzorce animacji, masowa generacja i pakiety dodatkowe — pogłębienie

Kiedy czytać ten plik: gdy budujesz własną kompozycję (dobór interpolate albo spring, kolejne sceny), generujesz serię filmów z CSV lub JSON albo szukasz pakietu `@remotion/*` z szablonu (przejścia, Lottie, three.js, napisy).

## `interpolate` vs `spring` — dwa podstawowe narzędzia animacji

**`interpolate`** (użyte w kompozycji testowej głównego pliku) — liniowe (albo z krzywą easing)
mapowanie zakresu klatek na zakres wartości:
```jsx
const opacity = interpolate(frame, [0, 20], [0, 1], { extrapolateRight: "clamp" });
```
Deterministyczne, przewidywalne, dobre do prostych przejść (fade in/out, przesunięcie liniowe).
`extrapolateRight: "clamp"` jest ważne — bez tego wartość kontynuowałaby ekstrapolację poza zakres
[0,1] dla klatek > 20, co zwykle nie jest zamierzone.

**`spring`** — animacja fizyczna (sprężynowa), bardziej naturalny ruch niż czysto liniowy:
```jsx
import { spring, useCurrentFrame, useVideoConfig } from "remotion";

const frame = useCurrentFrame();
const { fps } = useVideoConfig();
const skala = spring({ frame, fps, config: { damping: 12, stiffness: 100 } });
```
Lepsze do elementów UI „wskakujących" na scenę (karty, przyciski, logo) — naturalniejszy odbiór niż
sztywne `interpolate` z krzywą easing. `damping`/`stiffness` kontrolują „sprężystość" — niższe
`damping` daje więcej odbić/oscylacji, wyższe `stiffness` szybszy, bardziej gwałtowny ruch.

## Sekwencjonowanie wielu scen — `<Sequence>` i `<Series>`

Dla wideo złożonego z kilku następujących po sobie scen (np. intro → treść → outro), zamiast ręcznie
liczyć zakresy klatek w jednym komponencie:

```jsx
import { Series } from "remotion";

export const Reklama = () => (
  <Series>
    <Series.Sequence durationInFrames={30}>
      <Intro />
    </Series.Sequence>
    <Series.Sequence durationInFrames={90}>
      <TrescGlowna />
    </Series.Sequence>
    <Series.Sequence durationInFrames={30}>
      <Outro />
    </Series.Sequence>
  </Series>
);
```

`<Series>` automatycznie oblicza offsety klatek dla kolejnych scen — dużo czytelniejsze i mniej
podatne na błędy niż ręczne zarządzanie zakresami klatek przy kilku scenach, zwłaszcza gdy czas
trwania którejś sceny się zmienia (reszta automatycznie się przesuwa).

Dla scen nakładających się (np. przejście krzyżowe między dwoma klipami) użyj zamiast tego
`<TransitionSeries>` z pakietu `@remotion/transitions` (zainstalowanego w szablonie Danaco) —
gotowe efekty przejść (fade, wipe, slide) bez ręcznego liczenia nakładających się zakresów klatek.

## Masowa generacja wariantów wideo z danych — wzorzec dla projektów Danaco

Typowy przypadek: wygenerować krótki klip produktowy dla każdego produktu z listy (np. z eksportu
CSV/bazy sklepu klienta):

```bash
#!/usr/bin/env bash
export PATH=/danaco-nexus/danaco-programs/code/node/bin:$PATH
cd katalog-roboczy-zadania

python3 -c "
import json, csv
with open('produkty.csv') as f:
    for wiersz in csv.DictReader(f):
        dane = {'nazwa': wiersz['nazwa'], 'cena': wiersz['cena'], 'zdjecie': wiersz['url_zdjecia']}
        print(json.dumps(dane))
" | while read -r props; do
    nazwa_pliku=$(echo "$props" | python3 -c "import json,sys; print(json.load(sys.stdin)['nazwa'].replace(' ','_'))")
    remotion render src/index.jsx KartaProduktu "wyniki/${nazwa_pliku}.mp4" --props="$props" --concurrency=2
done
```

Dla dużej liczby wariantów (setki produktów) rozważ `nice -n 19`/przetwarzanie partiami zamiast
wszystkiego naraz — każdy render to osobny proces Chrome, sumaryczne obciążenie CPU rośnie liniowo z
liczbą równoległych renderów.

## Pakiety dodatkowe zainstalowane w szablonie Danaco — kiedy które

| Pakiet | Do czego | Kiedy sięgnąć |
|---|---|---|
| `@remotion/captions` | Generowanie i renderowanie napisów zsynchronizowanych z audio | Wideo z lektorem/dialogiem wymagające wypalonych napisów w obrazie |
| `@remotion/lottie` | Odtwarzanie animacji Lottie (JSON z After Effects/Bodymovin) wewnątrz kompozycji | Gotowe animacje wektorowe od grafika, które trzeba połączyć z dynamicznymi danymi |
| `@remotion/three` + `@react-three/fiber`/`drei` | Grafika 3D (WebGL) w kompozycji wideo | Produkty/logo w 3D, efekty przestrzenne wykraczające poza CSS 2D |
| `@remotion/transitions` | Gotowe przejścia między scenami (fade, wipe, slide) | Wielo-scenowe wideo z płynnymi przejściami zamiast twardych cięć |
| `@remotion/motion-blur` | Rozmycie ruchu dla szybko poruszających się elementów | Naturalniejszy odbiór szybkiego ruchu (bez tego szybkie animacje wyglądają „przeskakująco") |
| `@remotion/google-fonts` | Ładowanie krojów Google Fonts bezpośrednio w kompozycji | Spójna typografia marki bez ręcznego zarządzania plikami czcionek |
| `@remotion/noise` | Proceduralne wzory szumu (Perlin/Simplex) do teł/efektów | Organiczne, nie-powtarzalne tła zamiast statycznych gradientów |
| `@remotion/paths` | Operacje na ścieżkach SVG (animacja rysowania linii, interpolacja kształtów) | Logo „rysujące się" na ekranie, animowane ikony wektorowe |
| `@remotion/shapes` | Gotowe komponenty kształtów geometrycznych (koła, gwiazdy, wielokąty) z animowalnymi właściwościami | Szybkie budowanie prostych elementów graficznych bez ręcznego SVG |
| `@remotion/media-utils`/`media-parser` | Analiza plików audio/wideo (długość, waveform) do synchronizacji animacji z dźwiękiem | Wizualizacja dźwięku (equalizer), synchronizacja cięć z rytmem muzyki |
| `@remotion/tailwind-v4` | Integracja z Tailwind CSS w kompozycjach | Projekty stylizowane klasami Tailwind zamiast inline styles/CSS modułów |

Wszystkie te pakiety są już zainstalowane w skopiowanym `node_modules` szablonu — `import` bezpośrednio
w komponencie, bez dodatkowego `npm install`, o ile pracujesz na kopii szablonu (patrz krytyczna
zasada w głównym pliku), nie na pustym projekcie od zera.

## Debugowanie animacji bez pełnego renderu za każdą zmianą

Zamiast renderować cały klip po każdej poprawce kodu animacji, użyj `still` na kilku kluczowych
klatkach (start, środek, koniec efektu) do szybkiej iteracji:

```bash
for klatka in 0 10 20 30; do
  remotion still src/index.jsx Powitanie "podglad-${klatka}.png" --frame=$klatka
done
```

Każde wywołanie `still` to kilka sekund (przepis „Klatka kontrolna” w SKILL.md) — znacznie szybsza pętla iteracji niż
pełny render 2-sekundowego klipu (2,8 s) przy każdej drobnej korekcie krzywej animacji, a przy
dłuższych/bardziej złożonych kompozycjach różnica rośnie proporcjonalnie do całkowitej liczby klatek.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `remotion` · danaco-id-1166 · plik `references/wzorce-animacji-i-danych.md`
