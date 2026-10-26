---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/kontrakt-kompozycji.md
temat: "Kontrakt kompozycji HyperFrames: korzeń, atrybuty data-*, jedna zatrzymana oś czasu GSAP, zmienne, podkompozycje, błędy wykrywane przez lint"
---

# Kontrakt kompozycji HyperFrames

## Kiedy czytać ten plik

Czytaj przed napisaniem lub zmianą HTML kompozycji: układ korzenia, czas elementów, oś czasu GSAP,
zmienne, podział na sceny albo gdy `hyperframes lint` lub `check` zgłasza błąd. Wszystkie reguły niżej
sprawdzono na wersji 0.8.72 (lint, check, render na tym serwerze).

## 1. Korzeń kompozycji

Kompozycja to HTML, którego DOM deklaruje czas atrybutami `data-*`, a animacja daje się przewinąć do
dowolnej klatki. Render przewija stronę klatka po klatce w Chrome, więc każda klatka musi wynikać wyłącznie
z czasu.

- Plik główny to `index.html` w katalogu projektu. Bez niego: „No composition found”.
- Korzeń: `<div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="4">`.
  Wymiary płótna podajesz atrybutami `data-width` i `data-height`; w CSS korzeń ma `width: 100%; height: 100%`.
- Długość filmu to `data-duration` korzenia, nie długość osi czasu GSAP: oś dłuższa jest ucinana, krótsza
  trzyma ostatnią klatkę. Wartość korzenia jest czytana raz przy kompilacji; skrypt ani `--variables` jej nie zmienią.
- Plik samodzielny (`index.html`) ma korzeń bezpośrednio w `<body>`, bez `<template>` (lint:
  `standalone_composition_wrapped_in_template`). Plik wczytywany przez `data-composition-src` ma korzeń w `<template>`.

## 2. Atrybuty czasu i mediów

| Atrybut | Znaczenie |
|---|---|
| `data-start="1.5"` | początek elementu w sekundach; sam ten atrybut z czasem trwania czyni element klipem |
| `data-duration="3"` | czas trwania w sekundach |
| `data-track-index="0"` | wyłącznie wiersz w Studio; render go nie czyta i nie rozstrzyga kolejności warstw (użyj `z-index`) |
| `data-media-start="2"` | przesunięcie w nagraniu (początek fragmentu) |
| `data-volume="0.8"` | głośność: 1 = bez zmiany, 0 = cisza, do 3,98 (+12 dB) |
| `data-fade-in="0.5"`, `data-fade-out="1"` | liniowe wejście i wyjście głośności na brzegach klipu |
| `data-has-audio="true"` | film ma ścieżkę dźwięku |
| `data-composition-src="compositions/a.html"` | zamontowanie podkompozycji |
| `data-hidden` | ukrywa element w podglądzie i renderze, nawet w jego oknie czasu |

`class="clip"` na elementach z czasem to konwencja układu (pełny kadr) i wskazówka dla Studio; widoczność
klipu wynika z `data-start`. Klipem rządzi framework: nie animuj na nim `display`, `visibility` ani `autoAlpha`
(lint `gsap_animates_clip_element`) — animuj element potomny albo `opacity`.

## 3. Jedna zatrzymana oś czasu

```js
const tl = gsap.timeline({ paused: true });
tl.from("#tytul", { y: 48, opacity: 0, duration: 0.6, ease: "power3.out" }, 0.2);
window.__timelines["main"] = tl;
```

- Oś zawsze `paused: true`; klucz w `window.__timelines` równa się `data-composition-id` korzenia (przy dwóch
  osiach i błędnym kluczu render zamarza na klatce 0). Nie wołaj `tl.play()`.
- Rejestruj oś dopiero po zbudowaniu (także wewnątrz `document.fonts.ready`); wcześniejszy wpis pustej osi
  daje pustą animację (lint `gsap_timeline_registered_before_async_build`).
- Nie zagnieżdżaj podosi ręcznie: framework sam zagnieżdża osie zarejestrowane przez podkompozycje.
- `repeat: -1` tylko przy skończonym `data-duration` korzenia; liczbę powtórzeń skończonych licz przez
  `Math.floor(czas / cykl) - 1`, nie `ceil` (lint `gsap_repeat_ceil_overshoot`).
- Początkowy stan ustawiaj w tweenie (`fromTo`), nie w CSS: ten sam atrybut w CSS `transform` i w tweenie `x`
  daje błąd `gsap_css_transform_conflict`. Wyśrodkowanie rób flexem albo `inset`, nie `translate(-50%,-50%)`.

## 4. Zasady deterministyczne

Stan obrazu nie może zależeć od: `Date.now()`, `performance.now()`, `Math.random()` bez ziarna, sieci,
najechania myszą, przewijania ani fokusu. Obraz ma wynikać z czasu, bo ten sam kadr bywa renderowany
równolegle przez kilka procesów (`-w`). Zasoby wymagane w kadrze (skrypty, czcionki, obrazy) leżą w projekcie
(rozdział „Praca bez sieci” w `references/tryb-offline-i-serwer.md`).

## 5. Układ i tekst

- Najpierw zbuduj stan końcowy w statycznym HTML i CSS, potem animuj do niego i od niego.
- Układ z flex, grid, `padding`, `max-width`; `position: absolute` dla warstw i ozdób.
- Elementy transformowane (`scale`, `x`) muszą być blokowe i mieć rozmiar; na `<span>` w linii transformacja nie działa.
- Bez `<br>` w tekście ciągłym: złamanie wiersza ignoruje rzeczywistą szerokość czcionki. Tekst zawija `max-width`.
- Ozdoby pulsujące i z przeregulowaniem (`yoyo`, `back.out`) potrzebują miejsca przy największym rozmiarze i
  nie mogą przecinać krawędzi `overflow: hidden`.
- Dopasowanie napisu do ramki: `window.__hyperframes.fitTextFontSize(tekst, { maxWidth, fontFamily, fontWeight })`.
- Nazwana czcionka w CSS wymaga `@font-face` do pliku z projektu (lint `font_family_without_font_face`).

## 6. Zmienne

Dwa różne atrybuty:

- `data-composition-variables` na `<html>`: tablica deklaracji `[{"id","type","label","default"}]` (typy m.in.
  `string`, `color`); definiuje schemat i wartości domyślne. Stosuj tablicę deklaracji, jak w dokumentacji programu (`hyperframes docs compositions`).
- `data-variable-values` na gospodarzu podkompozycji: obiekt `{"id": wartość}` dla jednego zamontowania.

Odczyt w skrypcie: `window.__hyperframes.getVariables()`. Pierwszeństwo od najniższego: wartości domyślne,
`data-variable-values` gospodarza, `--variables` / `--variables-file` / `--batch` (tylko render najwyższego
poziomu). `--strict-variables` zamienia ostrzeżenia o nieznanym kluczu lub złym typie w błąd.

## 7. Podkompozycje (sceny w osobnych plikach)

Pliki w `compositions/`, montowane w `index.html` elementem z `data-composition-src`, `data-start`,
`data-duration`, `data-width`, `data-height`. Wzór działającego projektu: `assets/sceny-glowny.html` i
`assets/sceny-scena.html` (dwie sceny z jednego pliku, różne zmienne).

- Runtime klonuje tylko zawartość `<template>`; `<style>`, `<script>` i znaczniki z `<head>` pliku sceny giną.
  Styl i skrypt umieść wewnątrz `<template>`. Objaw błędu: tekst bez stylu w lewym górnym rogu.
- `data-composition-id` gospodarza, korzenia w szablonie i klucz `window.__timelines` mają tę samą wartość.
- Korzeń sceny stylizuj po `#id`, nie po klasie. Identyfikatory elementów prefiksuj nazwą sceny
  (`scena-tytul`), bo po złożeniu strony muszą być unikalne.
- Oś sceny nie animuje elementów korzenia gospodarza.
- `<video data-start>` nie może mieć przodka ze zwykłym `data-start` (błąd `video_nested_in_timed_element`);
  czas ustaw na opakowaniu albo na filmie. Gospodarz podkompozycji jest wyjątkiem.
- Cztery elementy w jednej ścieżce pliku wywołały ostrzeżenie lintu `timeline_track_too_dense`: wyodrębnij sceny do plików.
- `hyperframes timeline` wypisuje ścieżki i klipy projektu (zamiast czytać cały HTML), `--json` dla skryptu.

## 8. Media

- Każde `<audio>` ma `id`: bez niego mikser go nie widzi, a render jest cichy (lint `media_missing_id`, błąd).
- Bez `crossorigin` na `<video>` i `<audio>` (lint `media_crossorigin_breaks_preview`).
- Film lub dźwięk w kompozycji: `src` względny w projekcie, czas `data-start`/`data-duration`, wycinek
  `data-media-start`. Montażu materiału HyperFrames nie robi — przytnij wcześniej `ffmpeg`.
- Po błędzie lintu audyty układu i kontrastu są wyłączone: `check` pokazuje wtedy `0 text checks`, co wygląda
  jak czysty plik, a znaczy brak kontroli. Usuń błędy lintu, zanim zaufasz tym liczbom.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/kontrakt-kompozycji.md`
