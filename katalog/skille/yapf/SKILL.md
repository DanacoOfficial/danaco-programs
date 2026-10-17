---
name: yapf
description: "YAPF 0.43.0 (Google) formatuje kod Pythona według stylów pep8, google, facebook i yapf lub własnej konfiguracji z .style.yapf, setup.cfg albo sekcji tool.yapf w pyproject.toml; pokazuje różnicę (-d), zapisuje zmiany (-i), działa rekurencyjnie (-r), na zakresie wierszy (-l) i zwraca kod 1, gdy plik wymaga formatowania (-q). Sięgaj po ten skill przy zleceniach: sformatuj kod Pythona w projekcie z yapf, sprawdź czy kod jest sformatowany, dopasuj styl do konfiguracji repozytorium klienta, pokaż różnicę formatowania bez zmiany pliku, sformatuj tylko zmieniony fragment. W nowych projektach i tam, gdzie nie ma konfiguracji yapf, użyj ruff format. Polecenie pochodzi ze środowiska twarze (Python 3.13), więc nowsza składnia może się nie sparsować."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0921
  program: yapf
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.43.0"
---

# yapf — formater kodu Pythona

YAPF przepisuje kod Pythona tak, jak zrobiłby to formater zespołu: sam układa łamanie wierszy, wcięcia i odstępy według
wybranego stylu, a nie tylko poprawia pojedyncze reguły. Jest sensowny w repozytoriach, które już mają jego konfigurację.
W nowych projektach i tam, gdzie nie ma śladu yapf, formatuj `ruff format` (szybszy, bez wyboru stylu).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `yapf` → `/danaco-nexus/danaco-programs/bin/yapf`, YAPF 0.43.0 |
| środowisko | `twarze` (Python 3.13); składnia nowsza niż 3.13 może się nie sparsować |
| style wbudowane | `pep8` (domyślny), `google`, `facebook`, `yapf` |
| konfiguracja | `.style.yapf`, `setup.cfg` lub `[tool.yapf]` w `pyproject.toml` w katalogu pliku albo wyżej |
| kody wyjścia | `-d` i `-q`: 1, gdy plik wymaga zmian; 0, gdy jest sformatowany; 2 przy błędzie wywołania |

## Zasady pracy

1. **Najpierw `-d`, potem `-i`.** Bez `-i` yapf tylko wypisuje wynik, `-d` pokazuje różnicę w formacie `diff -u`, a `-i` nadpisuje
   plik. Na cudzym kodzie pokaż różnicę przed zapisem, żeby zmiana formatowania nie zasłoniła zmian merytorycznych.
2. **Styl bierz z repozytorium.** Bez `--style` yapf szuka `.style.yapf`, `setup.cfg` lub `pyproject.toml` w górę drzewa; dopiero
   gdy ich nie ma, używa `pep8`. `--no-local-style` wyłącza to szukanie. Sprawdź `find . -name .style.yapf` przed założeniem,
   że działa domyślny styl.
3. **Do kontroli użyj kodu wyjścia.** `yapf -q plik` zwraca 1, gdy plik wymagałby formatowania, i nic nie wypisuje (opcje `-q` i `-d`
   wykluczają się); skrypt `sprawdz-format.sh` wypisuje listę plików do poprawy dla całego katalogu.
4. **Zakres wierszy `-l START-END`** formatuje tylko wskazany fragment, ale normalizuje też odstępy wokół niego (np. dodaje
   pustą linię przed funkcją).
5. **Różnice stylów widać dopiero na długim kodzie.** Na krótkim fragmencie `pep8` i `google` dają ten sam wynik, a `facebook`
   łamie listy argumentów inaczej (przepis 4).
6. **Wykluczenia:** `-e WZORZEC` (można powtarzać) pomija pliki, `-p` formatuje równolegle, `-m` wypisuje zmienione pliki.
7. **Nie mieszaj formaterów** w jednym repozytorium (`ruff format` i `yapf` sprzeczne ze sobą).

## Procedura

1. Ustal styl repozytorium (`.style.yapf`, `setup.cfg`, `pyproject.toml`); bez konfiguracji zapytaj, czy nie użyć `ruff format`.
2. Sprawdź stan: `bash $SKILL_DIR/scripts/sprawdz-format.sh katalog`.
3. Obejrzyj różnicę: `yapf -d -r katalog`.
4. Zapisz: `yapf -i -r katalog` (opcjonalnie `-m` dla listy zmienionych plików).
5. Powtórz sprawdzenie i uruchom testy; kod wyjścia 0 ze skryptu oznacza, że wszystko jest sformatowane.

## Przepisy

Pliki próbne w `assets/`: `zly.py` (nieczytelny krótki kod), `dlugi.py` (długie wywołania), `style.yapf` (własny styl z limitem 60 znaków).

### Przepis 1: wersja i opcje

```bash przepis
yapf --version
yapf --help > pomoc.txt 2>&1
for o in --diff --in-place --recursive --lines --style --exclude --parallel; do grep -q -e "$o" pomoc.txt && echo "opcja $o"; done
# oczekiwane: yapf 0.43.0
# oczekiwane: opcja --diff
# oczekiwane: opcja --lines
```

### Przepis 2: różnica i kod wyjścia

```bash przepis
grep -v '^#' "$SKILL_DIR/assets/zly.py" > zly.py
yapf -d zly.py > roznica.txt || echo "kod=$?"
grep -m1 -o '^+def f(a, b, c=1):' roznica.txt
yapf -q zly.py || echo "kod -q=$?"
# oczekiwane: kod=1
# oczekiwane: +def f(a, b, c=1):
# oczekiwane: kod -q=1
```

### Przepis 3: zapis w miejscu i stan „sformatowany”

```bash przepis
grep -v '^#' "$SKILL_DIR/assets/zly.py" > zly.py
yapf -i zly.py
head -n 2 zly.py
yapf -d zly.py && echo "kod po formatowaniu=0"
# oczekiwane: def f(a, b, c=1):
# oczekiwane: return a + b + c
# oczekiwane: kod po formatowaniu=0
```

### Przepis 4: style pep8, google i facebook na długim kodzie

```bash przepis
grep -v '^#' "$SKILL_DIR/assets/dlugi.py" > dlugi.py
yapf --style pep8 dlugi.py > pep8.txt
yapf --style google dlugi.py > google.txt
yapf --style facebook dlugi.py > facebook.txt
cmp -s pep8.txt google.txt && echo "pep8 i google jednakowe"
head -n 2 facebook.txt
# oczekiwane: pep8 i google jednakowe
# oczekiwane: def funkcja(
# oczekiwane: argument_pierwszy, argument_drugi, argument_trzeci, argument_czwarty
```

### Przepis 5: plik .style.yapf zmienia wynik bez --style

```bash przepis
grep -v '^#' "$SKILL_DIR/assets/dlugi.py" > dlugi.py
yapf dlugi.py | sed -n '1,3p' > bez.txt
cp "$SKILL_DIR/assets/style.yapf" .style.yapf
yapf dlugi.py | sed -n '1,3p' > z.txt
yapf --no-local-style dlugi.py | sed -n '1,3p' > pominiety.txt
head -n 1 bez.txt
sed -n '3p' z.txt
cmp -s bez.txt pominiety.txt && echo "--no-local-style pomija plik"
# oczekiwane: def funkcja(argument_pierwszy, argument_drugi, argument_trzeci,
# oczekiwane: return argument_pierwszy
# oczekiwane: --no-local-style pomija plik
```

### Przepis 6: konfiguracja w pyproject.toml

```bash przepis
grep -v '^#' "$SKILL_DIR/assets/zly.py" > zly.py
printf '[tool.yapf]\nbased_on_style = "pep8"\nindent_width = 2\n' > pyproject.toml
yapf zly.py | sed -n '2p'
# oczekiwane:   return a + b + c
```

### Przepis 7: tylko wskazany zakres wierszy

```bash przepis
printf 'def a( x ):\n    return x\ndef b( y ):\n    return y\ndef c( z ):\n    return z\n' > wiele.py
yapf -l 3-3 wiele.py > wynik.txt
grep -c 'def a( x ):' wynik.txt
grep -c 'def b(y):' wynik.txt
grep -c 'def c( z ):' wynik.txt
# oczekiwane: 1
# oczekiwane: 1
# oczekiwane: 1
```

### Przepis 8: rekurencja, wykluczenie i lista zmienionych

```bash przepis
mkdir -p pakiet/pod
grep -v '^#' "$SKILL_DIR/assets/zly.py" > pakiet/a.py
grep -v '^#' "$SKILL_DIR/assets/zly.py" > pakiet/pod/b.py
grep -v '^#' "$SKILL_DIR/assets/zly.py" > pakiet/pod/pomin_c.py
yapf -r -i -m -e '*pomin*' pakiet | sort
head -n 1 pakiet/pod/pomin_c.py
# oczekiwane: Formatted pakiet/a.py
# oczekiwane: Formatted pakiet/pod/b.py
# oczekiwane: def  f(a,b ,c=1):
```

### Przepis 9: skrypt paczki

```bash przepis
mkdir kod
grep -v '^#' "$SKILL_DIR/assets/zly.py" > kod/zly.py
printf 'x = 1\n' > kod/ok.py
bash "$SKILL_DIR/scripts/sprawdz-format.sh" kod > raport.txt || echo "kod=$?"
cat raport.txt
yapf -i kod/zly.py
bash "$SKILL_DIR/scripts/sprawdz-format.sh" kod | tail -n 1
# oczekiwane: kod=1
# oczekiwane: do przeformatowania: kod/zly.py
# oczekiwane: plików: 2, do przeformatowania: 0
```

### Przepis 10: błędne użycie skryptu

```bash przepis
bash "$SKILL_DIR/scripts/sprawdz-format.sh" /nie/ma/takiego/katalogu > /dev/null 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=2
# oczekiwane: użycie: sprawdz-format.sh KATALOG [STYL]
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik nie zmienia się po `yapf plik` | bez `-i` yapf tylko wypisuje wynik | `yapf -i plik` |
| styl inny niż oczekiwany | w drzewie jest `.style.yapf`, `setup.cfg` lub `pyproject.toml` | sprawdź konfigurację albo `--no-local-style` |
| `-d` i `-q` razem kończą się błędem | opcje się wykluczają | `-d` do różnicy, `-q` do kodu wyjścia |
| nowa składnia się nie parsuje | Python 3.13 w środowisku twarze | `ruff format` |
| `-l` doda pustą linię | normalizacja odstępów wokół zakresu | oczekiwane zachowanie |
| `pep8` i `google` dają to samo | różnice tylko na długim kodzie | porównaj na reprezentatywnym fragmencie |
| konflikt z innym formaterem | dwa formatery w repozytorium | zostaw jeden |

Pełna lista parametrów stylu i opcje: `references/style-i-opcje.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/style-i-opcje.md](references/style-i-opcje.md) | gdy dobierasz styl, piszesz własną konfigurację albo szukasz opcji spoza podstawowych |
| [scripts/sprawdz-format.sh](scripts/sprawdz-format.sh) | gdy chcesz listę plików wymagających formatowania w katalogu, bez zmieniania czegokolwiek |
| [assets/zly.py](assets/zly.py) | gdy ćwiczysz formatowanie krótkiego, nieczytelnego kodu |
| [assets/dlugi.py](assets/dlugi.py) | gdy porównujesz style na długich wywołaniach |
| [assets/style.yapf](assets/style.yapf) | gdy potrzebujesz wzoru własnego pliku stylu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `yapf` · danaco-id-0921 · plik `SKILL.md`
