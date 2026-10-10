---
name: latex2mathml
description: "latex2mathml 3.81.1 (czysty Python, bez sieci) zamienia wzór LaTeX na MathML do stron WWW i e-booków EPUB: wzór w tekście albo blokowy (-b), z argumentu -t, pliku -f albo stdin -s; obsługuje ułamki, pierwiastki, sumy, macierze, cases, align*, \\text i własne makra przez \\newcommand w samym wzorze. Przeglądarki renderują MathML natywnie, a czytniki ekranu go czytają — w przeciwieństwie do obrazka wzoru. Używaj, gdy pada: wzór matematyczny na stronę, MathML zamiast MathJax, wzory w EPUB lub HTML bez JavaScriptu, dostępny wzór. Cały dokument LaTeX do HTML to pandoc --mathml, wzór jako tekst latex2text, wzór w PDF typst."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0411
  program: latex2mathml
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.81.1"
---

# latex2mathml

MathML Core renderują natywnie Firefox, Safari i Chrome/Edge od wersji 109, a czytniki ekranu czytają
go jako wzór. Wzór jako MathML zamiast obrazka PNG albo skryptu MathJax jest więc lżejszy i dostępny.
Najważniejsza cecha programu: błędy wejścia **nie zmieniają kodu wyjścia** — nieznane makro trafia
do wyniku jako `<mi>\makro</mi>`, dlatego każdy wynik trzeba sprawdzić.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `latex2mathml` w środowisku `dokumenty/python-dokumenty/srodowisko` |
| wersja | 3.81.1 (`-V`) |
| kody wyjścia | 0 także przy nieznanych makrach; 1 tylko przy awarii (np. pusty plik — `NoAvailableTokensError`) |

Kiedy co innego: cały dokument LaTeX albo Markdown ze wzorami do HTML lub EPUB — `pandoc --mathml`;
wzór do zwykłego tekstu — `latex2text`; wzór w PDF z numeracją — `typst`, `tectonic`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-t 'WZÓR'` | wzór z argumentu — zawsze w pojedynczych cudzysłowach, inaczej powłoka zje ukośniki |
| `-f PLIK`, `-s` | wzór z pliku, ze stdin |
| `-b` | wzór blokowy (`display="block"`); domyślnie w tekście (`display="inline"`) |

## Co działa, a co trzeba poprawić w źródle

| Konstrukcja | Wynik |
|---|---|
| `\frac`, `\sqrt`, `\sum_{}^{}`, `\mathbb{R}`, `\operatorname`, `\text{…}` | poprawny |
| `pmatrix`, `cases`, `array{rl}`, `align*` | poprawny `<mtable>` |
| `aligned` | zły: `&` jako `<mi>&</mi>` — zamień na `align*` albo `array{rl}` |
| nieznane makro (`\SI`, `\R` z preambuły) | zły: `<mi>\SI</mi>` — zdefiniuj `\newcommand` w samym wzorze albo rozwiń ręcznie |
| `3{,}14` | `<mn>3</mn><mo>,</mo><mn>14</mn>` — przeglądarka doda odstęp jak po przecinku; scal skryptem paczki |

## Przepisy

### Wzór w tekście i blokowy

```bash przepis
latex2mathml -t '\frac{a}{b}' | grep -o 'display="inline"><mrow><mfrac>'
latex2mathml -b -t '\sum_{i=1}^{n} i^2' | grep -o 'display="block"'
echo '\alpha+\beta' | latex2mathml -s | grep -o '&#x003B1;'
# oczekiwane: display="inline"><mrow><mfrac>
# oczekiwane: display="block"
# oczekiwane: &#x003B1;
```

### Nieznane makro: kod 0, a wynik zły — i naprawa przez \newcommand

```bash przepis
latex2mathml -t '\SI{5}{m}' | grep -o '<mi>\\SI</mi>' && echo "kod wyjścia mimo to 0"
latex2mathml -t '\newcommand{\SI}[2]{#1\,\mathrm{#2}} \SI{5}{m}' | grep -c '<mi>\\SI' || true
latex2mathml -t '\newcommand{\R}{\mathbb{R}} x \in \R' | grep -o '&#x0211D;'
# oczekiwane: <mi>\SI</mi>
# oczekiwane: kod wyjścia mimo to 0
# oczekiwane: 0
# oczekiwane: &#x0211D;
```

Makra z preambuły dokumentu (`\R`, `\N`, `\SI`) przenieś na początek wzoru jako `\newcommand`.

### Kontrola i polski przecinek skryptem paczki

```bash przepis
"$SKILL_DIR/scripts/wzor.py" '\pi \approx 3{,}14' | grep -o '<mn>3,14</mn>'
"$SKILL_DIR/scripts/wzor.py" '\begin{aligned} a&=1 \end{aligned}' 2>&1 >/dev/null || echo "kod=$?"
# oczekiwane: <mn>3,14</mn>
# oczekiwane: UWAGA: do poprawy w źródle: &
# oczekiwane: kod=2
```

`scripts/wzor.py` scala liczby z przecinkiem dziesiętnym w jedno `<mn>` i kończy się kodem 2, gdy
w wyniku zostało nieznane makro albo `&` — tak wzory można sprawdzać wsadowo przed publikacją.

## Wstawienie do strony

Wynik wklejasz wprost do HTML5 (`<p>Pole koła: <math …>…</math></p>`); w XHTML (EPUB) przestrzeń
nazw `http://www.w3.org/1998/Math/MathML` jest już w elemencie `<math>`. Przy dziesiątkach wzorów
obejrzyj stronę w przeglądarce (`shot-scraper`, `playwright`) — zrzut jest jedyną pewną kontrolą
wyglądu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `<mi>\foo</mi>` w wyniku, kod 0 | nieznane makro | `\newcommand` we wzorze albo rozwinięcie |
| `<mi>&</mi>` | środowisko `aligned` | `align*`, `array{rl}` |
| `frac` zamiast ułamka | podwójne cudzysłowy w powłoce | `-t '…'` |
| odstęp w `3, 14` | przecinek jako operator | `scripts/wzor.py` |
| niedomknięty nawias „naprawiony” po cichu | parser domyka grupę | sprawdź źródło wzoru |
| `NoAvailableTokensError`, kod 1 | pusty wzór lub plik | sprawdź wejście |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/wzor.py` | przy wzorach z liczbami po polsku i przy wsadowej kontroli wielu wzorów (kod 2 przy podejrzanym wyniku) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `latex2mathml` · danaco-id-0411 · plik `SKILL.md`
