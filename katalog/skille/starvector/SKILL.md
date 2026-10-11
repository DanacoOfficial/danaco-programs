---
name: starvector
description: "Zamienia prostą ikonę lub piktogram (obraz rastrowy z jednym lub dwoma kształtami) na SVG pisany przez model StarVector 1B im2svg na CPU, bez GPU i bez sieci: model wypisuje kod SVG z prymitywami i łukami, a nie obrys pikseli. Znak z łukiem i kropką dał 2 elementy i 416 bajtów w 73 sekundy (vtracer: 3 elementy, 2225 bajtów), znacznik wyboru w kole jedną ścieżkę 591 bajtów w 129 sekund. Używaj, gdy ikona ma stać się małym, czytelnym SVG do edycji; obrazy z kilkoma kształtami i kolorami wektoryzuj vtracer albo potrace."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie starvector, CPU, ok. 7 GB RAM; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1302
  program: starvector
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "StarVector 1B im2svg"
---

# starvector

`starvector` to nakładka na model StarVector 1B im2svg (koder obrazu CLIP i dekoder StarCoder 1B, float32).
Obraz skaluje do 224 × 224 px, a model pisze kod SVG token po tokenie, tak jak człowiek rysuje ikonę:
`<circle>`, `<rect>`, ścieżka z łukami. Nie obrysowuje pikseli, więc prosty znak daje kilka elementów, a nie dziesiątki węzłów.
Domyślnie wybiera najbardziej prawdopodobny token (wynik powtarzalny); `--losowanie` włącza losowanie z ziarnem.

## Kiedy starvector, a kiedy sąsiad

Zmierzone 11.10.2026 na obrazach 256 px na serwerze obciążonym (load 20–40), 8 wątków, tryb domyślny (wyjątek: kwadrat i łuk w trybie losowania):

| Obraz | starvector | vtracer `--kolory 4` |
|---|---|---|
| pełny niebieski kwadrat | 1 element, 157 B, SSIM 1,000, 26 s | 1 element, 340 B, SSIM 1,000 |
| łuk z kropką (czarny) | 2 elementy, 416 B, SSIM 0,991, 73 s | 3 elementy, 2225 B, SSIM 0,937 |
| znacznik wyboru w kole | 1 ścieżka, 591 B, SSIM 0,945, 129 s | 3 elementy, 2268 B, SSIM 0,983 |
| lista: kółko i trzy zaokrąglone belki | SVG zepsute w obu trybach (570 s) | 7 elementów, 4028 B, SSIM 0,965 |

| Zadanie | Wybór |
|---|---|
| prosta ikona z jednym lub dwoma kształtami na małe, czytelne SVG | **starvector** |
| logo w kolorze z PNG, wierność co do piksela | `vtracer` |
| znak jednokolorowy, najmniej węzłów | `potrace` |
| wektor z opisu tekstowego | `omnisvg` |
| prosty znak z obrazu, gdy jest 16 GB pamięci | `omnisvg` (SSIM 0,999 i 0,977 na łuku i znaczniku wyboru w 42–71 s); starvector wybierz przy 7 GB pamięci |
| zdjęcie | zostaw raster |

## Wywołanie

```bash
starvector -i znak.png -o znak.svg [--tokeny 1800] [--losowanie] [--ziarno 1]
```

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `-i`, `-o` | obraz i plik SVG; pary można powtarzać (model wczytuje się raz) | wymagane |
| `--tokeny` | limit długości SVG w tokenach | 1800 |
| `--losowanie` | losuje tokeny (temperatura 1, wiązka 2) zamiast wyboru najbardziej prawdopodobnego | wyłączone |
| `--ziarno` | ziarno losowania, działa z `--losowanie` | 1 |

Zmienna `STARVECTOR_WATKI` — liczba wątków (domyślnie 16; na współdzielonym serwerze ustaw 8). Kod 0 — zapisano SVG; 1 — model nie dokończył SVG w limicie tokenów (plik nie powstaje); 2 — błędne wywołanie albo brak wag.

## Granice

1. **Czas rośnie z liczbą tokenów, ok. 3–4 tokeny na sekundę:** prosta ikona to 26–130 s, złożony obraz do 10 minut przy limicie 1800 tokenów.
2. **Wielokształtowe obrazy bywają zepsute.** Lista z kółkiem i trzema belkami dała w obu trybach SVG z osadzonymi obrazami base64 zamiast kształtów i urwany znacznik. Zawsze obejrzyj render i policz SSIM skryptem `scripts/porownaj-z-wzorcem.py`; przy błędzie renderu użyj `vtracer`.
3. **Kolory model zgaduje:** niebieski `#1f599e` zamiast `#1d4ed8`; dokładne kolory marki ustaw po fakcie w SVG albo użyj `vtracer --paleta`.
4. **Skala:** model zakłada płótno 100 albo 128 jednostek i bywa przesunięty o kilka procent względem wzorca (SSIM 0,945 przy znaczniku wyboru); dopasuj `viewBox` w `inkscape`.
5. **Obraz 224 px:** drobne detale i napisy znikają; tekstu model nie czyta.
6. **Wagi:** `grafika/starvector/wagi/starvector-1b-im2svg` (5,1 GB) i `wagi/szkielet-gptbigcode` (2,3 GB: sama architektura bazowego StarCoder; wagi dekodera są w punkcie kontrolnym StarVector, a oryginalny punkt bazowy `bigcode/starcoderbase-1b` jest niedostępny dla konta serwera). Katalog `modele/` nie przyjął plików, dlatego leżą obok programu.

## Przepisy

### Przepis 1: ściągawka

```bash przepis
starvector --help > pomoc.txt
grep -c 'STARVECTOR_WATKI' pomoc.txt
# oczekiwane: 1
```

### Przepis 2: błędne wywołanie

```bash przepis
starvector -i brak.png -o wynik.svg 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=2
# oczekiwane: brak pliku brak.png
```

### Przepis 3: ikona na SVG

```bash przepis
# limit: 600
cp "$SKILL_DIR/assets/ikona-kwadrat.png" ikona.png
STARVECTOR_WATKI=8 nice -n 10 starvector -i ikona.png -o ikona.svg --tokeny 600 2> dziennik.txt
grep -c '<svg' ikona.svg
rsvg-convert -w 64 -b white ikona.svg -o ikona-render.png && echo render-ok
# oczekiwane: 1
# oczekiwane: render-ok
```

### Przepis 4: porównanie z wzorcem i z vtracer

```bash przepis
# limit: 800
cp "$SKILL_DIR/assets/ikona-luk.png" luk.png
STARVECTOR_WATKI=8 nice -n 10 starvector -i luk.png -o luk.svg --tokeny 900 2> dziennik.txt
vtracer -i luk.png -o luk-vtracer.svg --kolory 4 2> /dev/null
/danaco-nexus/danaco-programs/obraz/ocena/srodowisko/bin/python -I "$SKILL_DIR/scripts/porownaj-z-wzorcem.py" luk.png luk.svg luk-vtracer.svg > porownanie.tsv
cut -f1 porownanie.tsv | paste -sd' '
# oczekiwane: plik luk.svg luk-vtracer.svg
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/porownaj-z-wzorcem.py` | gdy oceniasz SVG względem obrazu wzorcowego: SSIM, różne piksele, liczba elementów i rozmiar |
| `assets/ikona-kwadrat.png` | obraz wejściowy przepisu 3 (pełny niebieski kwadrat) |
| `assets/ikona-luk.png` | obraz wejściowy przepisu 4 (łuk z kropką) |
| `references/pomiary-i-granice.md` | gdy chcesz zobaczyć wyniki na każdym obrazie, porównanie trybu domyślnego i losowania oraz vtracer i potrace |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `starvector` · danaco-id-1302 · plik `SKILL.md`
