---
skill: manim
danaco-id: danaco-id-1143
program: manim
plik: references/latex-formulas.md
temat: "Wzory MathTex i Tex: szablony LaTeX-a, polskie znaki, pakiety z CTAN w texmf programu, diagnoza błędów"
---

# Wzory LaTeX w Manim na tym serwerze

## Kiedy czytać ten plik

Czytaj, gdy scena ma `MathTex` albo `Tex`: przy polskich znakach w tekście LaTeX-a, przy własnym
szablonie (inne pakiety, krój), przy kolorowaniu i przekształcaniu części wzoru oraz gdy render
kończy się `latex error converting to dvi`. Stan sprawdzony 10.10.2026 (manim 0.21.0, TeX Live
2025/Debian, LaTeX2e 2025-11-01).

## Jak Manim składa wzór

1. Tekst wzoru trafia do szablonu (`TexTemplate`) i do pliku `media/Tex/<hash>.tex`.
2. `latex` tworzy DVI, `dvisvgm` zamienia go na SVG, Manim wczytuje ścieżki SVG jako obiekty.
3. Wynik jest zapamiętany po hashu treści — ten sam wzór w kolejnym renderze nie woła LaTeX-a.

Domyślny szablon:

```latex
\documentclass[preview]{standalone}
\usepackage[english]{babel}
\usepackage{amsmath}
\usepackage{amssymb}
```

`MathTex` otacza treść środowiskiem `align*`, `Tex` wstawia ją jako zwykły tekst (matematyka w `$…$`).

## Pakiety w `texmf` programu

Systemowy TeX Live (`texlive-base`, `texlive-latex-base`) nie zawiera klas `standalone` i `preview`.
Pobrano je z CTAN 10.10.2026, z plików `.dtx` wygenerowano `.sty`/`.cls` (docstrip i `ydocstrip`
z pakietu ydoc) i zainstalowano w `/danaco-nexus/danaco-programs/video/manim/texmf/tex/latex/`:

| Pakiet | Wersja | Po co |
|---|---|---|
| standalone | 1.5a (2025/02/22) | klasa dokumentu szablonu |
| preview | 14.0.6 (2024/06/30) | opcja `preview` klasy standalone |
| xkeyval, currfile, adjustbox, collectbox, gincltex, filemod | z CTAN 10.10.2026 | twarde zależności standalone |
| varwidth | z CTAN 10.10.2026 | opcja `varwidth` standalone |

Nakładki `manim`, `manimce` i `python-animacja` ustawiają `TEXMFHOME` na ten katalog. Własny
`TEXMFHOME` zostaje nadpisany — dodatkowe pakiety podaj przez `TEXINPUTS` albo katalog obok sceny.

## Polskie znaki

| Wariant | Wynik |
|---|---|
| `Text("Zażółć gęślą jaźń")` (Pango, bez LaTeX-a) | działa zawsze |
| `Tex("parabolą")` z domyślnym szablonem | błąd `Command \k unavailable in encoding OT1` |
| `Tex(…)` z `\usepackage[T1]{fontenc}\usepackage{lmodern}` | działa, kroje Latin Modern |
| `babel` z opcją `polish`, pakiet `polski` | brak w TeX Live systemu |

Szablon w kodzie:

```python
POLSKI = TexTemplate()
POLSKI.add_to_preamble(r"\usepackage[T1]{fontenc}\usepackage{lmodern}")
opis = Tex(r"Pole pod parabolą", tex_template=POLSKI)
```

Dla całego renderu: `config.tex_template = POLSKI` przed tworzeniem obiektów albo plik szablonu
z wierszem `YourTextHere` w miejscu treści i `manim render --tex_template szablon.tex …`
(sprawdzone: `Tex(r"Łódź $\sum_{k=1}^n k$")` renderuje się poprawnie). Dzielenie wyrazów po
polsku nie działa (brak wzorców), więc dłuższe akapity łam ręcznie albo użyj `Text`.

## Części wzoru

```python
a = MathTex("a^2", "+", "b^2", "=", "c^2")       # każdy argument to osobna część
a.set_color_by_tex("c^2", YELLOW)
b = MathTex("c^2", "=", "a^2", "+", "b^2")
self.play(TransformMatchingTex(a, b))             # części o tej samej treści przelatują na nowe miejsca
```

Podział na części działa tylko wtedy, gdy każda część jest poprawnym fragmentem LaTeX-a (nie dziel
wewnątrz `\frac{…}{…}`). `substrings_to_isolate=["x"]` wydziela powtarzające się symbole bez
ręcznego dzielenia.

## Diagnoza błędów

1. Log: `media/Tex/<hash>.log`, interesują wiersze od `!`:
   `grep -h -A3 '^!' media/Tex/*.log`.
2. Brak pliku `*.sty`/`*.cls`: `kpsewhich nazwa.sty` z ustawionym `TEXMFHOME` — pusty wynik
   oznacza brak pakietu. Nie instaluj pakietów apt (straż pakietów); pakiet z CTAN dodaje
   administrator do `texmf` programu tak samo jak standalone.
3. `--no_latex_cleanup` zostawia pliki `.aux`, `.dvi`, `.log` do analizy.
4. Wzór poza możliwościami LaTeX-a systemu: złóż go w `typst` do SVG i wstaw `SVGMobject("wzor.svg")`.

## Czasy

Pierwszy wzór w renderze: 1–3 s (start `latex` i `dvisvgm`), każdy następny nowy wzór ok. 0,3 s,
wzór z pamięci `media/Tex` — bez kosztu. Przy wielu wariantach z tymi samymi wzorami używaj
wspólnego `media_dir`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `manim` · danaco-id-1143 · plik `references/latex-formulas.md`
