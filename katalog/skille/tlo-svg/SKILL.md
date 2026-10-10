---
name: tlo-svg
description: "tlo-svg to offline'owy generator teł SVG i PNG w stylu Haikei: fale, warstwy fal, szczyty, blob, sceny blobów, siatka gradientowa (mesh) z ziarnem i rozmyte plamy (aurora), z paletą marki albo z kolekcji WebGradients, uiGradients, CoolHue i Nice Color Palettes. Ten sam tekst ziarna daje ten sam obraz. Paczka daje skrypt zestaw-tel.sh (hero, przekładka, blob i siatka z jednej palety marki z kontrolą plików) i fragmenty HTML do osadzenia. Używaj przy tle sekcji hero, fali między sekcjami, plamie za ilustracją, grafice social z siatką gradientową albo gdy płaski kolor jest za nijaki. Wzory powtarzalne to Hero Patterns, tła ruchome to Vanta lub tsParticles."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (node, resvg); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0617
  program: tlo-svg
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.0 (2026-09-29)"
---

# tlo-svg

`tlo-svg` generuje tła, których płaski kolor nie zastąpi: fale na przejściach sekcji, warstwowe hero, miękkie plamy za ilustracją, siatkę gradientową z ziarnem. Działa offline w Node, PNG robi resvg.
Wynik zależy od kolorów i ziarna, więc ten sam tekst ziarna daje zawsze ten sam obraz, a inny tekst inny wariant.

## Kiedy tlo-svg, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| tło hero, przekładka falą, plama za ilustracją, siatka gradientowa | `tlo-svg` |
| wzory powtarzalne (kropki, kratka) | Hero Patterns, Pattern Monster |
| tło ruchome | Vanta, tsParticles |
| tekstura zdjęciowa | zasoby tekstur |
| proceduralne tło w 4K z kodu shadera | `glslViewer` |
| prosty gradient liniowy | CSS `linear-gradient` w `oklch` |
| optymalizacja gotowego SVG | `svgo` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tlo-svg` → `/danaco-nexus/danaco-programs/bin/tlo-svg` → Node, skrypt `…/zasoby/web/wzory/tlo-svg/tlo-svg.mjs` |
| wyjście | SVG (stdout lub `-o plik.svg`), PNG (`-o plik.png`, resvg), reguła CSS (`--css`) |
| ziarno | domyślne `danaco` (każde wywołanie bez `--ziarno` daje ten sam obraz); `--ziarno marka` dla własnego |
| rozmiar | domyślnie 1600×900, fale 1600×400; wynik 400–1300 B dla fal i blobu |
| kolory | `--kolory "#tło,#k1,#k2"` w cudzysłowie (`#` zaczyna komentarz powłoki) |

## Przepisy

### Zestaw teł z jednej palety marki

```bash przepis
$SKILL_DIR/scripts/zestaw-tel.sh tla '#0f172a' '#6366f1' '#ec4899' marka
ls tla
# oczekiwane: OK hero.svg
# oczekiwane: OK przekladka.svg
# oczekiwane: OK siatka.png (1200x630
# oczekiwane: przekladka.svg
```

Skrypt tworzy hero (`warstwy`), przekładkę (`fale`: kolor tła poprzedniej sekcji pierwszy, kolor następnej drugi), plamę za ilustracją (`blob`) i siatkę gradientową jako PNG, i sprawdza każdy plik. Pierwszy kolor jest tłem.

### Ziarno: powtarzalność i warianty

```bash przepis
a=$(tlo-svg fale --ziarno marka | md5sum); b=$(tlo-svg fale --ziarno marka | md5sum); c=$(tlo-svg fale --ziarno inne | md5sum)
[ "$a" = "$b" ] && echo "to samo ziarno, ten sam obraz"
[ "$a" != "$c" ] && echo "inne ziarno, inny wariant"
# oczekiwane: to samo ziarno, ten sam obraz
# oczekiwane: inne ziarno, inny wariant
```

Domyślne ziarno `danaco` oznacza, że wszystkie wywołania bez `--ziarno` dają identyczny obraz: dla stron kilku klientów podawaj ziarno z nazwy marki.

### Paleta z kolekcji i wymiary

```bash przepis
tlo-svg palety ocean | head -2
tlo-svg warstwy --paleta webgradients:"Night Fade" --tlo '#1e1b4b' --szer 1200 --wys 600 -o hero.svg > /dev/null 2>&1
grep -o 'viewBox="[^"]*"' hero.svg | head -1
# oczekiwane: uigradients:Red Ocean
# oczekiwane: viewBox="0 0 1200 600"
```

`tlo-svg palety fraza` przeszukuje cztery kolekcje (`--zrodlo webgradients|uigradients|coolhue|nice`, `--limit`). Nazwy z odstępami w cudzysłowie.

### PNG i reguła CSS

```bash przepis
tlo-svg fale -o fala.png --png-szer 800 > /dev/null 2>&1
magick identify -format '%wx%h\n' fala.png
tlo-svg blob --css | head -1
# oczekiwane: 800x200
# oczekiwane: .tlo-svg {
```

PNG przez resvg zachowuje proporcje (fala 1600×400 daje 800×200). `--css` wypisuje regułę z obrazem w data-URI, dobrą dla małych teł.

### Nieznana paleta

```bash przepis
tlo-svg warstwy --paleta nie:ma 2>&1 | grep -o "nieznane źródło palety" || true
# oczekiwane: nieznane źródło palety
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| każdy obraz wygląda tak samo | domyślne ziarno `danaco` | `--ziarno` z nazwą marki |
| `zły kolor: #true` albo urwane wywołanie | `#` bez cudzysłowu zaczyna komentarz powłoki | kolory w apostrofach |
| fala rozciągnięta w pionie | osadzenie jako `object-fit: cover` | tło o stałej wysokości `center / 100% 100%` |
| strona zwalnia przy przewijaniu | filtry `--szum` i `--rozmycie` na pełnym ekranie | PNG lub WebP zamiast SVG z filtrem |
| tło za duże lub za małe | domyślne 1600×900 | `--szer` i `--wys` pod konkretną sekcję |
| paleta z kolekcji nie znaleziona | nazwa z odstępem bez cudzysłowu | `--paleta webgradients:"Night Fade"`, listę daje `tlo-svg palety fraza` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/zestaw-tel.sh` | komplet teł strony z jednej palety marki z kontrolą plików |
| `assets/hero-sekcja.html` | gotowa sekcja hero z tłem, blobem i przekładką do skopiowania |
| `assets/przekladka-fali.html` | fala między sekcją a stopką z fragmentem CSS |
| `references/rodzaje-i-opcje.md` | rodzaje teł, wszystkie opcje, palety, ziarno i warianty |
| `references/osadzanie-na-stronie.md` | osadzanie w HTML i CSS, wydajność filtrów, dostępność, błędy proporcji fali |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tlo-svg` · danaco-id-0617 · plik `SKILL.md`
