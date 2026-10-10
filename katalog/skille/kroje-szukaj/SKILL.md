---
name: kroje-szukaj
description: "Wyszukuje krój pisma w lokalnej bibliotece 2448 rodzin serwera (Google Fonts, Fontshare, Velvetyne, Fontsource, GUST) po nazwie, kategorii, komplecie polskich znaków, osiach zmiennych i źródle, a z opcją --pliki podaje ścieżki plików do hb-view, fonttools, pyftsubset, Inkscape i Typst. Pierwszy wybór przy doborze kroju do logo, logotypu słownego i identyfikacji wizualnej oraz przy rozpoznawaniu kroju z logo klienta (kandydaci do porównania) — zamiast zgadywania kroju z pamięci albo rysowania liter ręcznie w kodzie SVG. Używaj zawsze, gdy pada: dobierz krój z ąćęłńóśźż, jaki font do logo lub strony, krój zmienny, mono do kodu, ścieżka do pliku kroju, także gdy użytkownik nie wymienia kroje-szukaj."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0578
  program: kroje-szukaj
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.1"
---

# kroje-szukaj — wybór kroju z biblioteki serwera

`kroje-szukaj` czyta indeks `/danaco-nexus/danaco-programs/zasoby/kroje/indeks-rodzin.tsv` (2448 rodzin,
5928 plików) i zwraca rodziny albo pliki spełniające filtry. Nic nie zapisuje i odpowiada natychmiast.

## Miejsce w ścieżce logo

Krok 4 (logotyp słowny), pierwszy etap. Wejście: charakter marki (np. „geometryczny bezszeryfowy,
techniczny”) albo — przy rozpoznawaniu kroju — opis liter z modelu wizyjnego (`llama-mtmd-cli` z Qwen3-VL)
lub kandydaci z `rozpoznaj-kroj`. Wyjście: 3–6 ścieżek plików (`--pliki`) z kompletem polskich znaków,
które idą do `hb-view` (plansza porównania) i do `fonttools` (napis w krzywych).
Rysowanie liter ręcznie w kodzie SVG albo krój „z pamięci” nie zastępuje tego kroku — krój musi istnieć
jako plik, bo z niego powstaje logotyp i z niego klient złoży materiały.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| kandydaci na krój marki: kategoria, polskie znaki, osie | **kroje-szukaj** |
| ścieżka pliku kroju do innego programu | **kroje-szukaj NAZWA --pliki** |
| porównanie kandydatów obok siebie, próbka | `hb-view` |
| napis logo w krzywych z wybranego pliku | `fonttools` |
| który krój jest na obrazie | `rozpoznaj-kroj`, model wizyjny, potem **kroje-szukaj** |
| zamiennik znanego kroju (Helvetica, Futura) | `kroj-zastepczy` |
| pokrycie znaków w konkretnym pliku | `hb-shape`, `fonttools` |
| webfont WOFF2 z polskim podzbiorem | `scripts/podzbior-polski-woff2.sh` albo `fonttools subset` |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `nazwa` (argument) | fragment nazwy, bez rozróżniania wielkości liter: `inter` łapie Inter Tight i Interlope |
| `--kategoria K` | `sans`, `serif`, `display`, `handwriting`, `mono`, `nieokreslona` |
| `--pl` | tylko rodziny z kompletem 18 polskich liter |
| `--zmienny` | tylko kroje zmienne (osie `wght`, `wdth`, `opsz`) |
| `--zrodlo Z` | fragment źródła (`GUST`, `Fontshare`, `Fontsource`) |
| `--pliki` | pliki ze ścieżkami zamiast rodzin (styl, waga, ścieżka) |
| `--json` | wynik dla skryptów (`katalog` dla rodzin, `sciezka` dla plików) |
| `-n N` | limit wyników (domyślnie 40); pierwszy wiersz zawsze podaje liczbę wszystkich trafień |

Kolejność wyników nie jest rankingiem jakości — to kolejność indeksu. Zawężaj filtrami, a wybór rób
na planszy w `hb-view`.

## Przepisy

### 1. Kandydaci do logotypu: bezszeryfowe zmienne z polskimi znakami

```bash przepis
kroje-szukaj --kategoria sans --pl --zmienny -n 5 | tee kandydaci.txt | head -1
# oczekiwane: 277 wynikow (pokazano 5)
```

Kroje zmienne dają w logo dowolną grubość (np. 650) z jednego pliku; 277 trafień to za dużo do
oglądania — zawęź nazwą stylu, którą znasz (`grotesk`, `mono`, `serif`), albo źródłem (`--zrodlo Fontshare`
ma kroje nagłówkowe o wyraźnym charakterze).

### 2. Ścieżki plików dla hb-view i fonttools

```bash przepis
kroje-szukaj "Space Grotesk" --pliki --json > plik.json
python3 -c "import json; print(json.load(open('plik.json'))[0]['sciezka'])" | tee sciezka.txt
test -r "$(cat sciezka.txt)" && echo "plik czytelny"
# oczekiwane: SpaceGrotesk[wght].ttf
# oczekiwane: plik czytelny
```

Ścieżkę z nawiasami (`[wght]`) przekazuj zawsze w cudzysłowie. Plików nie kopiuj do `~`; do projektu
kopiuj tylko wybrane pliki.

### 3. Lista plików kilku kandydatów naraz

```bash przepis
for rodzina in "Space Grotesk" "Inter Tight" "Manrope"; do
  kroje-szukaj "$rodzina" --pl --pliki --json > wynik.json
  python3 -c "import json; print(next(p['sciezka'] for p in json.load(open('wynik.json')) if p['styl'] == 'normal'))"
done | tee pliki.txt
echo "plików: $(wc -l < pliki.txt)"
# oczekiwane: plików: 3
```

`pliki.txt` to gotowa lista argumentów planszy porównania w `hb-view` (`xargs -d '\n'`).

### 4. Nagłówkowe z polskimi znakami (charakter marki)

```bash przepis
kroje-szukaj --kategoria display --pl -n 3 | head -1
kroje-szukaj --zrodlo GUST -n 3 | head -1
# oczekiwane: 341 wynikow
```

Kategoria `display` to kroje nagłówkowe: mocny charakter, zwykle tylko do logo i tytułów. GUST to polskie
kroje klasyczne (Antykwa Półtawskiego, Antykwa Toruńska, Kurier, Iwona) — dobre do marki z tradycją.

### 5. Nieznana kategoria nie jest błędem

```bash przepis
kroje-szukaj --kategoria grotesk | head -1
# oczekiwane: 0 wynikow
```

Program zwraca „0 wynikow” z kodem 0 — przy pustej liście sprawdź pisownię kategorii i luzuj filtry
po jednym.

### 6. Webfont WOFF2 z polskim podzbiorem

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
sh "$SKILL_DIR/scripts/podzbior-polski-woff2.sh" "$F" webfonty "Space Grotesk"
ls webfonty
# oczekiwane: space-grotesk-pl.woff2
```

Skrypt tworzy też plik CSS z `@font-face` i `unicode-range`. Kroje Fontshare mają też oficjalne
pliki WOFF2 w `web/kroje/fontshare`.

### 7. Odbudowa indeksu

```bash przepis-bez-uruchomienia
# powód: zapisuje indeks w /danaco-nexus/danaco-programs/zasoby, szafce programów tylko do odczytu
/danaco-nexus/danaco-programs/zasoby/kroje/program/zbuduj_indeks_krojow.py
```

Odbudowę wykonuje właściciel po dodaniu krojów do biblioteki.

## Jak dobrać krój do logo

1. Opisz charakter marki trzema przymiotnikami i dobierz kategorię: technologia i usługi — `sans`
   (geometryczny, grotesk); prawo, wydawnictwo, tradycja — `serif`; marka produktowa z charakterem —
   `display`; techniczna, deweloperska — `mono`.
2. `kroje-szukaj` z kategorią, `--pl`, zwykle `--zmienny`; wybierz 4–6 rodzin o różnym
   charakterze, nie sześć prawie identycznych grotesków.
3. `--pliki` — ścieżki; plansza w `hb-view` z nazwą marki, w docelowej grubości.
4. Odrzuć kroje bez 18/18 polskich liter w `cmap` (tabela liczb w `hb-view`), z zerowym kerningiem par
   AV, To, LT i te, których litery w nazwie marki tworzą dziury lub zlepy.
5. Zapisz wybór: rodzina, plik, osie, polecenie `kroje-szukaj`.

## Pułapki

- „pl:tak” pochodzi z indeksu rodziny; pojedyncza waga albo kursywa może mieć braki — potwierdź na pliku.
- Nazwa działa jak fragment: „Inter” zwraca też Inter Tight — zawężaj `-n` i kategorią.

## Pliki paczki

- `scripts/podzbior-polski-woff2.sh` — WOFF2 z polskim podzbiorem i plik CSS (przepis 6); sięgnij, gdy
  wybrany krój ma trafić na stronę marki.
- `references/biblioteka-krojow.md` — źródła, kolumny indeksu, kategorie i polskie znaki; czytaj,
  gdy pytanie dotyczy pochodzenia kroju albo budowy indeksu.
- `references/dobor-kroju-i-webfonty.md` — pełna procedura doboru, pary krojów, konfiguracja CSS; czytaj
  przy doborze kroju do strony lub systemu projektowego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kroje-szukaj` · danaco-id-0578 · plik `SKILL.md`
