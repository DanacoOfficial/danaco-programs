---
name: tokei
description: "Liczy pliki, wiersze kodu, komentarzy i puste w podziale na języki programowania (tokei 15.0.0, ponad 150 języków, kod osadzony w Markdown liczony osobno), z tabelą, listą plików (--files), sortowaniem i wynikiem JSON. Używaj, gdy pada: ile linii kodu ma projekt, jakie języki są w repozytorium, rozmiar kodu według języka, porównanie z wynikiem tokei albo cloc, także gdy użytkownik nie wymienia tokei. Złożoność, koszt COCOMO i raporty z historii git daje scc, a błędy w kodzie linter języka."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/tokei), offline, bez okna i bez roota; pozostałe serwery: serwer MCP danaco-programs, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1310
  program: tokei
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "15.0.0"
---

# tokei — statystyki kodu według języka

tokei przechodzi katalogi równolegle, rozpoznaje język po rozszerzeniu, nazwie pliku i szebangu i zlicza w każdym
języku pliki, wiersze (`Lines`), wiersze kodu (`Code`), komentarze (`Comments`) i puste (`Blanks`). Uwzględnia
kod osadzony: blok ` ```python ` w pliku Markdown jest liczony jako Python, a nie jako tekst. Nie zapisuje niczego do
dysku i nie wykonuje liczonych plików.

| Element | Wartość (sprawdzone 12.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/tokei` → `kod/narzedzia/tokei/bin/tokei` |
| wersja | `tokei 15.0.0` z obsługą serializacji JSON (`-o json`) |
| ignorowanie | `.gitignore`, `.ignore`, `.tokeignore` — **tylko wewnątrz repozytorium git** (poza nim `.gitignore` jest pomijany) |

## Kiedy tokei, a kiedy inny program

| Pytanie | Wybór |
|---|---|
| ile wierszy kodu i w jakich językach (szybka tabela) | `tokei` albo `scc` |
| złożoność pliku, koszt COCOMO, hotspoty i autorzy z historii git | `scc` (tokei tego nie liczy) |
| błędy w kodzie | linter języka (`ruff`, `eslint`, `shellcheck`) |
| rozmiar repozytorium git | `git-sizer` |

Liczby tokei i scc różnią się w szczegółach: tokei liczy docstring Pythona jako kod (scc jako komentarz), a tekst
Markdown jako komentarz. Do porównań w czasie używaj jednego programu.

## Najczęstsze polecenia

```bash
tokei                              # bieżący katalog
tokei src tests                    # wybrane katalogi
tokei --files -t Python src        # plik po pliku, tylko Python
tokei -s code                      # sortowanie według wierszy kodu
tokei -e node_modules -e dist .    # wykluczenia
tokei -o json . > statystyki.json  # wynik maszynowy
tokei -C .                         # bez zestawień kodu osadzonego
tokei -l                           # lista obsługiwanych języków
```

Dodatkowe opcje: `--hidden` liczy pliki ukryte, `--no-ignore` wyłącza wszystkie pliki ignorowania, `-c SZEROKOŚĆ`
ustawia szerokość tabeli, `-n plain|commas|dots|underscores` format liczb, `-i plik.json` czyta poprzedni wynik JSON.

## Przepisy

### Wiersze według języka w JSON

```bash przepis
mkdir -p src
printf 'def f(x):\n    """Opis."""\n    # komentarz\n    if x:\n        return 1\n    return 0\n' > src/a.py
printf 'function g(a){ if(a){return 1} }\n' > src/b.js
tokei -o json src | python3 -c "
import json, sys
d = json.load(sys.stdin)
for jezyk in ('Python', 'JavaScript'):
    print(jezyk, d[jezyk]['code'], d[jezyk]['comments'], d[jezyk]['blanks'])"
# oczekiwane: Python 5 1 0
# oczekiwane: JavaScript 1 0 0
```

W JSON każdy język ma `code`, `comments`, `blanks` i listę `reports` (po jednym wpisie na plik). Docstring Pythona jest tu
policzony jako kod (5 wierszy), a tylko komentarz `#` jako komentarz.

### Wykluczenie katalogu zależności

```bash przepis
mkdir -p src node_modules/x
printf 'def f():\n    return 1\n' > src/a.py
printf 'function g(){ return 1 }\nfunction h(){ return 2 }\n' > node_modules/x/i.js
tokei -o json . | python3 -c "import json, sys; print('z node_modules', json.load(sys.stdin)['Total']['code'])"
tokei -e node_modules -o json . | python3 -c "import json, sys; print('bez node_modules', json.load(sys.stdin)['Total']['code'])"
# oczekiwane: z node_modules 4
# oczekiwane: bez node_modules 2
```

Poza repozytorium git tokei nie czyta `.gitignore`, więc katalogi `node_modules`, `dist`, `vendor`, `target` wykluczaj opcją `-e`.

### `.gitignore` działa tylko w repozytorium git

```bash przepis
mkdir -p node_modules/x
printf 'x = 1\n' > a.py
printf 'function g(){ return 1 }\n' > node_modules/x/i.js
printf 'node_modules\n' > .gitignore
tokei -o json . | python3 -c "import json, sys; print('przed git init', json.load(sys.stdin)['Total']['code'])"
git init -q .
tokei -o json . | python3 -c "import json, sys; print('po git init', json.load(sys.stdin)['Total']['code'])"
# oczekiwane: przed git init 2
# oczekiwane: po git init 1
```

### Plik po pliku z filtrem języka

```bash przepis
mkdir -p src
printf 'def f(x):\n    return x\n' > src/a.py
printf 'let a = 1;\n' > src/b.js
tokei --files -t Python src
# oczekiwane: src/a.py
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| w wyniku `node_modules`, `dist`, `target` | brak repozytorium git, więc `.gitignore` pominięty | `-e katalog` albo `.tokeignore` w korzeniu |
| plik Markdown ma 0 wierszy kodu | tekst Markdown tokei liczy jako komentarze | normalne; kod w blokach liczy się w osobnym wierszu `\|- Python` |
| inne liczby niż w scc | różne zasady (docstring, Markdown) | porównuj wyniki tego samego programu |
| nieznane rozszerzenie pominięte | brak definicji języka | `tokei -l` sprawdza listę; plik liczy się dopiero z rozszerzeniem lub szebangiem |
| tylko `-o json` zamiast `yaml` lub `cbor` | binarka zbudowana z obsługą samego JSON | używaj `-o json` |
| ukryte pliki (`.github`, `.config`) niewidoczne | domyślnie pomijane | `--hidden` |

W raporcie podawaj datę, wersję (`tokei 15.0.0`) i listę wykluczeń, bo bez nich liczby są nieporównywalne.

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tokei` · danaco-id-1310 · plik `SKILL.md`
