---
skill: danaco-icon
danaco-id: danaco-id-0095
program: danaco-icon
plik: references/icon-size-and-accessibility-selection.md
temat: "Dobór konkretnej ikony do funkcji interfejsu, rozmiary, kolor i grubość obrysu, dostępność SVG, sprite i favicon"
---

# Dobór ikony, rozmiar, kolor i dostępność

**Kiedy czytać ten plik.** Sięgnij po niego, gdy szukasz ikony dla konkretnej funkcji interfejsu, ustalasz rozmiar i kolor, wstawiasz SVG do HTML albo składasz sprite i favicon. Nazwy z tabeli `lucide` sprawdzono 02.10.2026 na danaco-nexus.

## Szukanie po angielsku, znaczeniem z konwencji interfejsu

Nazwy ikon są angielskie. Polskie słowo trafia w przypadkowe podłańcuchy:

- `szukaj strzalka` daje 0 wyników z komunikatem „nazwy ikon są po angielsku”;
- `szukaj dom` znajduje `file-icons:dom`, `lucide:dome` i `material-symbols:domain`;
- właściwy motyw domu to `house` (alias `home`).

Zawsze przejrzyj kilka pierwszych wyników i obejrzyj je na arkuszu porównawczym, zanim wybierzesz ikonę.

Słownik najczęstszych funkcji interfejsu z nazwami ikon `lucide` oraz zasady rozpoznawalności leżą w `SKILL.md`, w rozdziale 5.

## Rozmiar, kolor, grubość

### Rozmiary

- Siatka zestawów UI to 24 × 24.
- 16 px: tekst w tabeli, etykiety.
- 20 px: przyciski, pola formularza.
- 24 px: nawigacja, paski narzędzi.
- 32–48 px: puste stany, kafelki.
- Przy 16 px ikony obrysowe 2 px są nadal czytelne, Phosphor regular robi się bardzo cienki, a gęste ikony `mdi` zlewają się w plamę; wybieraj prostsze motywy.
- Unikaj rozmiarów 17 i 18 px, bo ikona się rozmywa.

### Kolor

- Najlepiej pomiń `--kolor` i zostaw `currentColor`; kolor ustaw w CSS rodzica.
- Ikona przejmie wtedy kolor tekstu, stan `:hover`, `:disabled` i tryb ciemny bez generowania nowych plików.
- `--kolor` wpisuje kolor na sztywno; używaj go do plików statycznych (favicon, PDF, e-mail).
- Mechanizm koloru zależy od zestawu: `lucide` i `tabler` ustawiają `stroke` na `<g>`, `mdi` i `material-symbols` ustawiają `fill` na `<path>`, a `logos` ma kolory zaszyte.

### Grubość obrysu

- Polecenie nie ma opcji grubości.
- Gdy przy 16 px ikona wygląda za grubo, zmień atrybut:
  `danaco-icon svg lucide:bell --rozmiar 16 | sed 's/stroke-width="2"/stroke-width="1.75"/'`.
- Zmieniaj grubość jednakowo dla wszystkich ikon danego rozmiaru, nie pojedynczo.

### Kontrast i cel dotykowy

- Ikona niosąca informację (status, błąd) potrzebuje kontrastu co najmniej 3:1 z tłem (WCAG 1.4.11); dekoracyjna nie.
- Cel dotykowy przycisku z samą ikoną: co najmniej 24 × 24 px (WCAG 2.2 AA), zalecane 44 × 44 na telefonie.
- Powiększaj obszar `padding`iem przycisku, nie samą ikonę.

## Dostępność: SVG z polecenia jej nie zawiera

Wynik polecenia `svg` to `<svg xmlns=… width=… height=… viewBox=…>` bez `aria-*`, `role` ani `<title>`. Dodaj je w HTML:

```html
<!-- ikona obok tekstu: dekoracyjna, czytnik ją pomija -->
<button><svg aria-hidden="true" focusable="false" …>…</svg> Usuń</button>

<!-- przycisk z samą ikoną: nazwa na przycisku, nie w SVG -->
<button aria-label="Usuń pozycję"><svg aria-hidden="true" focusable="false" …>…</svg></button>

<!-- samodzielna ikona niosąca informację -->
<svg role="img" aria-label="Błąd" …>…</svg>
```

Wstawianie dekoracyjnej ikony inline z Pythona:

```python
import subprocess
svg = subprocess.run(["danaco-icon", "svg", "lucide:trash-2", "--rozmiar", "20"],
                     capture_output=True, text=True, check=True).stdout.strip()
svg = svg.replace("<svg ", '<svg aria-hidden="true" focusable="false" class="ikona" ', 1)
html = f'<button type="button">{svg}<span>Usuń</span></button>'
```

## Sprite zamiast wielu plików

Przy 10 i więcej ikonach na stronie złóż je w jeden plik i odwołuj się przez `<use>`:

```
svg-sprite --symbol --symbol-dest . --symbol-sprite ikony.svg src/ikony/*.svg -D public
```

- Wynik `public/ikony.svg` zawiera `<symbol id="house" viewBox="0 0 24 24">…`, gdzie `id` to nazwa pliku.
- W HTML: `<svg aria-hidden="true" class="ikona"><use href="/ikony.svg#house"/></svg>`.
- W React zamiast plików użyj pakietu `lucide-react` (ten sam rysunek, tree-shaking); nazwy różnią się zapisem: `trash-2` to `Trash2`.

## Favicon i PNG

```
danaco-icon svg lucide:house --rozmiar 64 --kolor '#7c3aed' --wyjscie dom.svg
resvg -w 512 dom.svg dom-512.png
```

- Z SVG renderuj zawsze w docelowym rozmiarze, nie skaluj PNG.
- Ikona UI jako favicon jest za cienka przy 16 px karty przeglądarki.
- Dla faviconu weź wariant wypełniony albo pogrubiony (`ph:house-bold`, `tabler:home-filled`) i sprawdź PNG 16 px wzrokiem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-icon` · danaco-id-0095 · plik `references/icon-size-and-accessibility-selection.md`
