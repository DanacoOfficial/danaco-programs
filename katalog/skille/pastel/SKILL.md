---
name: pastel
description: "Przelicza i przekształca kolory w terminalu (pastel 0.12.0): konwersje HEX, RGB, HSL, Lab, OKLCh i z powrotem, rozjaśnianie, przyciemnianie, nasycenie, ustawienie jasności OKLab, mieszanie dwóch kolorów, gradienty w przestrzeniach Lab, OkLab, LCh, HSL i RGB, kolor tekstu na tle, symulacja daltonizmu, sortowanie i zestawy odróżnialnych barw. Używaj zawsze, gdy trzeba zbudować odcienie lub gradient palety marki, zapisać kolor marki jako oklch() do CSS, dobrać jaśniejszy lub ciemniejszy wariant przycisku, sprawdzić kolor dla daltonistów albo przeliczyć format koloru w skrypcie, także gdy użytkownik nie wymienia programu. Paletę ze zdjęcia wyciąga okolors, ΔE2000 i CAM16 liczy python-kolor, kontrast APCA apca-kontrast."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0588
  program: pastel
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.12.0"
---

# pastel — kolory w terminalu

Każde polecenie przyjmuje kolory jako argumenty albo ze standardowego wejścia, więc łączy się je
potokiem: `pastel gradient … | pastel lighten 0.1 | pastel format hex`. Na terminalu wynik to próbki
z kodami ANSI — w skryptach zawsze kończ potok `pastel format hex` (albo `-m off`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pastel` → `/danaco-nexus/danaco-programs/bin/pastel` |
| wersja | 0.12.0 |
| wejście | `#7c5cff`, `7c5cff`, `rgb(…)`, `hsl(…)`, `oklch(0.6 0.23 286)`, nazwy CSS, `-` ze stdin |

Kiedy co innego: paleta dominujących kolorów zdjęcia — `okolors`; różnica ΔE2000, CAM16, przestrzenie
spoza sRGB — `python-kolor`; kontrast APCA tekstu — `apca-kontrast`; gradacja zdjęć paletą — `lutgen`;
tokeny kolorów do CSS i platform — `style-dictionary`, `terrazzo`.

## Polecenia

| Polecenie | Działanie |
|---|---|
| `format hex\|rgb\|hsl\|lab\|oklch\|lch\|name` | zapis w innym formacie |
| `lighten`, `darken`, `saturate`, `desaturate` `0.1` | zmiana o wartość (w HSL i Lab, skala 0–1) |
| `set oklab-l 0.45` | ustawia jasność OKLab (0–1); `set lightness 30` to L* Lab w skali 0–100 |
| `mix A B -f 0.8 [-s OkLab]` | mieszanie; `-f` to udział **pierwszego** koloru |
| `gradient -n 7 [-s Lab\|OkLab\|LCh\|HSL\|RGB] A [B …] C` | sekwencja z przystankami; domyślnie Lab |
| `textcolor` | czarny albo biały tekst według kontrastu WCAG 2 |
| `colorblind prot\|deuter\|trit` | symulacja daltonizmu |
| `complement`, `rotate 30` | dopełnienie, obrót odcienia |
| `sort-by luminance\|hue\|chroma` | sortowanie listy |
| `distinct 6` | maksymalnie różne barwy — wynik losowy, nie do powtarzalnych skryptów |

## Przepisy

### 1. Kolor marki w formatach do CSS

```bash przepis
pastel format oklch '#7c5cff'
pastel format hsl '#7c5cff'
pastel format hex 'oklch(0.5 0.2 286)'
# oczekiwane: OkLCh(0.5991, 0.2300, 286.2092)
# oczekiwane: hsl(252, 100.0%, 68.0%)
# oczekiwane: #6044cd
```

Do CSS przepisz wynik jako `oklch(59.91% 0.23 286.21)`.

### 2. Gradient: przestrzeń decyduje o środku

Kolory dopełniające w Lab i OkLab przechodzą przez szarość (`#8a9b92`), w LCh zachowują nasycenie,
ale odcień idzie najkrótszą drogą po kole. Przejście przez wybrany odcień wymuszasz przystankiem.

```bash przepis
pastel gradient -n 5 -s OkLab '#0057B8' '#FFD100' | pastel format hex | tr '\n' ' '; echo
pastel gradient -n 5 '#0057B8' '#FFD100' | pastel format hex | sed -n 3p
pastel gradient -n 5 -s LCh '#0057B8' '#00A8A8' '#FFD100' | pastel format hex | sed -n 3p
# oczekiwane: #0056b8 #4f7ca9 #8a9b92 #c4b76f #ffd000
# oczekiwane: #af8f7c
# oczekiwane: #00a8a8
```

Ta sama reguła dotyczy CSS: `linear-gradient(in oklch, …)`.

### 3. Warianty przycisku i tła z koloru marki

`mix … -f 0.8` zostawia 80% pierwszego koloru; `set oklab-l` ustawia jasność bez zmiany odcienia,
co daje przewidywalne stany najechania i wciśnięcia.

```bash przepis
pastel mix '#7c5cff' white -f 0.8 | pastel format hex
pastel lighten 0.1 '#7c5cff' | pastel format hex
pastel set oklab-l 0.4 '#7c5cff' | pastel format hex
# oczekiwane: #9f7cff
# oczekiwane: #a58fff
# oczekiwane: #4903b9
```

### 4. Tekst na kolorze i symulacja daltonizmu

`textcolor` liczy kontrast WCAG 2 i dla nasyconego fioletu wybiera czarny, choć biały tekst czyta się
na nim lepiej (APCA: biały Lc −75, czarny Lc 34,6). Dla kolorów o jasności OKLCh 0,5–0,65 rozstrzygaj
`apca-kontrast`, a WCAG traktuj jako wymóg formalny.

```bash przepis
pastel textcolor '#7c5cff' | pastel format hex
pastel colorblind deuter '#e30613' | pastel format hex
pastel sort-by luminance '#ffffff' '#000000' '#7c5cff' | pastel format hex | tr '\n' ' '; echo
# oczekiwane: #000000
# oczekiwane: #958600
# oczekiwane: #000000 #7c5cff #ffffff
```

Czerwień `#e30613` widziana przy deuteranopii jest oliwkowa — statusy „błąd/sukces” rozróżniaj też
kształtem lub tekstem, nie samym kolorem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| śmieci `\x1b[…` w pliku | próbki ANSI | `pastel format hex` na końcu albo `-m off` |
| `set lightness 0.3` daje prawie czarny | `lightness` to L* 0–100 | `set lightness 30` albo `set oklab-l 0.3` |
| `mix -f 0.2` daje prawie biel | `-f` to udział pierwszego koloru | `-f 0.8` dla 20% domieszki |
| gradient przez szarość | interpolacja w Lab | `-s LCh` i przystanek |
| `distinct` za każdym razem inny | losowy start | zapisz wynik, nie generuj ponownie |
| `textcolor` wybiera czarny na fiolecie | kryterium WCAG 2 | sprawdź `apca-kontrast` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pastel` · danaco-id-0588 · plik `SKILL.md`
