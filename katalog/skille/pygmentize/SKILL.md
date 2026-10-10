---
name: pygmentize
description: "Koloruje składnię kodu w ponad 600 językach (Pygments 2.21.0, środowisko narzedzia) do HTML, LaTeX, RTF, SVG albo terminala: pełna strona -O full,style=…, sam fragment z własną klasą cssclass, arkusz CSS stylu -S z prefiksem -a, numery wierszy linenos, rozpoznanie języka z nazwy pliku (-N) i z treści (-C, -g), lista lekserów, stylów i formaterów -L. Wyjście PNG i JPG nie działa (brak Pillow). Używaj zawsze, gdy trzeba pokolorować kod do strony HTML, dokumentu LaTeX albo prezentacji (SVG), przygotować arkusz CSS stylu kolorowania, ustalić, jaki język rozpozna Pygments, albo gdy kod na stronie nie ma kolorów, także gdy użytkownik nie wymienia pygmentize. Podgląd kodu w terminalu z numeracją i gitem daje bat."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0828
  program: pygmentize
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.21.0 (Pygments)"
---

# pygmentize

Interfejs wiersza poleceń biblioteki Pygments: czyta kod z pliku albo stdin i zapisuje go
pokolorowany w wybranym formacie na stdout albo do pliku `-o`. Pliku wejściowego nie zmienia.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pygmentize` — skrypt interpretera środowiska `narzedzia` |
| wersja | Pygments 2.21.0, 50 stylów |
| formaty | `html`, `latex`, `rtf`, `svg`, `terminal`, `terminal256`; `png`, `jpg`, `gif` nie działają (brak Pillow) |
| biblioteka | `import pygments` w `python3` (środowisko `narzedzia`) |

## Kiedy pygmentize, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kod do strony HTML, LaTeX, RTF albo SVG | `pygmentize` |
| podgląd pliku w terminalu z numeracją i zmianami z gita | `bat` |
| obraz PNG z kodem | `pygmentize -f svg`, potem konwersja SVG na PNG (np. `rsvg-convert`, `magick`) |
| cały dokument z blokami kodu | `pandoc`, `typst`, LaTeX (`minted` korzysta z Pygments) |
| kolorowanie wewnątrz własnego skryptu | biblioteka Pygments w `python3` |

## Zasady pracy

1. Domyślny HTML to sam fragment `<div class="highlight">` z klasami, bez kolorów. Kolory daje
   pełna strona (`-O full,style=monokai`) albo dołączony arkusz (`-S monokai -f html`).
2. Klasa fragmentu i prefiks arkusza muszą się zgadzać: `-O cssclass=kod` razem z `-a .kod`.
3. Język: bez `-l` zgadywany jest tylko z rozszerzenia pliku. Dla stdin podaj `-l`; `-g` zgaduje
   z treści i przy krótkich fragmentach się myli.
4. Na stronie z wieloma fragmentami dołącz jeden arkusz CSS, nie `full` przy każdym fragmencie.

## Przepisy

### Fragment HTML i własna klasa

```bash przepis
echo 'x = 1' | pygmentize -l python -f html
echo 'x = 1' | pygmentize -l python -f html -O cssclass=kod,linenos=inline | head -1
# oczekiwane: <div class="highlight">
# oczekiwane: <span class="mi">1</span>
# oczekiwane: <div class="kod">
```

### Pełna strona i arkusz CSS z prefiksem

```bash przepis
printf 'def brutto(n):\n    return n * 1.23\n' > przyklad.py
pygmentize -l python -f html -O full,style=monokai -o przyklad.html przyklad.py
grep -c '<style' przyklad.html
pygmentize -S monokai -f html -a .kod > styl.css
grep -m1 -o '^\.kod [^ ]*' styl.css
# oczekiwane: 1
# oczekiwane: .kod .hll
```

### SVG, LaTeX i RTF

```bash przepis
echo 'x = 1' | pygmentize -l python -f svg | grep -o '<svg' | head -1
echo 'x = 1' | pygmentize -l python -f latex | head -1
echo 'x = 1' | pygmentize -l python -f rtf | head -c 6; echo
# oczekiwane: <svg
# oczekiwane: \begin{Verbatim}
# oczekiwane: {\rtf1
```

LaTeX potrzebuje w preambule definicji stylu: `pygmentize -S default -f latex > styl.tex`
i `\usepackage{fancyvrb,color}`.

### Rozpoznanie języka i dostępne style

```bash przepis
printf 'x = 1\n' > przyklad.py
pygmentize -N przyklad.py
pygmentize -N skrypt
pygmentize -L styles | grep -c '^\*'
# oczekiwane: python
# oczekiwane: text
# oczekiwane: 50
```

### Strona i rozpoznanie języka skryptami paczki

```bash przepis
printf 'x = 1\n' > przyklad.py
bash "$SKILL_DIR/scripts/kod-do-strony.sh" przyklad.py przyklad.html monokai
bash "$SKILL_DIR/scripts/rozpoznaj-jezyk.sh" przyklad.py
# oczekiwane: zapisano przyklad.html
# oczekiwane: z nazwy: python
```

### Obraz rastrowy nie powstanie

```bash przepis-bez-uruchomienia
# powód: w środowisku narzedzia nie ma Pillow, polecenie kończy się błędem ImageFormatter
echo 'x = 1' | pygmentize -l python -f png -o przyklad.png
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd przy `-f png` albo `-f jpg` | brak Pillow | `-f svg` i konwersja |
| HTML bez kolorów | sam fragment bez stylu | `-O full,style=…` albo arkusz `-S` |
| kolory nie działają po dołączeniu arkusza | różna klasa i prefiks | `cssclass=kod` z `-a .kod` |
| brak kolorów dla kodu ze stdin | nie podano języka | `-l JĘZYK` |
| zły język przy `-g` | za mało treści | `-l JĘZYK` |
| `-N` zwraca `text` | plik bez rozszerzenia | `-l JĘZYK` |

## Pliki paczki

- `references/formaty-i-style.md` — czytaj, gdy wybierasz format wyjścia, styl albo opcje formatera
  (`full`, `style`, `cssclass`, `linenos`) i rozmiary wyników.
- `references/rozpoznawanie-jezyka.md` — czytaj, gdy kod nie ma kolorów, pochodzi ze stdin albo trzeba
  ustalić język pliku.
- `references/strony-i-osadzanie.md` — czytaj, gdy budujesz stronę albo dokument z wieloma
  fragmentami kodu.
- `scripts/kod-do-strony.sh PLIK WYJŚCIE.html [STYL]` — pełna strona HTML jednym poleceniem; język
  z rozszerzenia albo ze zmiennej `JEZYK`.
- `scripts/rozpoznaj-jezyk.sh PLIK` — język z nazwy i z treści, z ostrzeżeniem przy wyniku `text`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pygmentize` · danaco-id-0828 · plik `SKILL.md`
