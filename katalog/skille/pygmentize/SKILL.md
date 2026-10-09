---
name: pygmentize
description: "pygmentize: Pygments 2.21.0 (środowisko narzedzia) koloruje składnię kodu w ponad 600 językach do HTML, LaTeX, RTF, SVG albo terminala; -S tworzy arkusz CSS stylu, -g zgaduje język, -N i -C rozpoznają język z nazwy pliku i z treści, -L wypisuje leksery, style i formatery. Wyjście PNG i JPG nie działa (brak Pillow). Sięgaj po ten skill przy zleceniach: pokoloruj kod do strony HTML, fragment kodu jako SVG do prezentacji, arkusz CSS stylu monokai, kod do dokumentu LaTeX, jaki język rozpoznał pygmentize, dlaczego kod nie ma kolorów, kod jako obraz PNG. Podgląd kodu w terminalu z numeracją daje bat."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program pygmentize (Pygments): BSD-2-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie pygmentize; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0828
  program: pygmentize
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.21.0 (Pygments)"
---

# pygmentize — kolorowanie składni kodu

Polecenie `pygmentize` koloruje kod źródłowy w ponad 600 językach i zapisuje wynik jako HTML, LaTeX, RTF, SVG albo
sekwencje kolorów dla terminala. Wynik trafia na standardowe wyjście albo do pliku wskazanego opcją `-o`. Kod czyta z
pliku podanego jako argument albo ze standardowego wejścia.

Najważniejsza wiedza: domyślny HTML to sam fragment `<div class="highlight">` bez stylów (pełną stronę daje
`-O full,style=...`, arkusz CSS `-S styl -f html`), dla kodu ze standardowego wejścia trzeba podać język opcją `-l`
albo `-g`, a formaty obrazów rastrowych (`-f png`, `-f jpg`) nie działają, bo w środowisku nie ma Pillow.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `pygmentize`, jak go uruchamiać, jakie są pułapki i gdzie szukać
szczegółów. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `pygmentize`

- Kolorowanie składni do strony HTML albo dokumentu LaTeX.
- Fragment kodu jako SVG do prezentacji.
- Arkusz CSS wybranego stylu kolorowania.
- Kolorowanie kodu w RTF i w terminalu.
- Ustalenie, jaki język rozpoznaje Pygments (`-N`, `-C`) i wypisanie dostępnych lekserów, stylów i formaterów (`-L`).

## 2. Kiedy inny program zamiast `pygmentize`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Podgląd kodu w terminalu z numeracją i informacją z gita | `bat` | `pygmentize` nie jest przeglądarką plików |
| Kolorowanie we własnym kodzie Pythona | biblioteka Pygments | patrz sekcja 11 |
| Obraz PNG lub JPG z kodem | SVG z `pygmentize` i konwersja | brak Pillow w środowisku |
| Skład całych dokumentów | `pandoc`, LaTeX | `pygmentize` koloruje tylko kod |

Wybierz `pygmentize`, gdy potrzebny jest kolorowany kod w formacie nadającym się do osadzenia.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `pygmentize`, plik `/danaco-nexus/danaco-programs/bin/pygmentize` |
| Wersja | Pygments 2.21.0 |
| Środowisko | `narzedzia` (`/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia`) |
| Dział | kod |
| Wywołanie | `pygmentize -l python -f html -O full,style=monokai -o przyklad.html przyklad.py` |
| Test działania | `echo 'x = 1' \| pygmentize -l python -f html >/dev/null 2>&1` |
| Powiązane | `bat`, `python-narzedzia` |
| Serwer | tylko danaco-nexus |

Wyniki zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a
`/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
printf 'x = 1\n' > przyklad.py
pygmentize -l python -f html przyklad.py
pygmentize -l python -f html -O full,style=monokai -o przyklad.html przyklad.py
```

Pierwsze polecenie tworzy plik próbny, drugie wypisuje fragment HTML, trzecie zapisuje pełną stronę ze stylem.

## 5. Opcje potwierdzone

| Opcja | Znaczenie |
|---|---|
| `-l JĘZYK` | wybór leksera, na przykład `python` |
| `-f FORMAT` | format wyjścia: `html`, `latex`, `rtf`, `svg`, `terminal` |
| `-O opcje` | opcje formatera po przecinku: `full`, `style=`, `cssclass=`, `linenos=inline` |
| `-o PLIK` | zapis do pliku zamiast na standardowe wyjście |
| `-S STYL` | wypisuje arkusz CSS stylu (z `-f html`) |
| `-a PREFIKS` | prefiks selektora w arkuszu CSS, na przykład `.kod` |
| `-g` | zgadywanie języka z treści |
| `-N NAZWA` | nazwa leksera dobranego z nazwy pliku |
| `-C` | nazwa leksera dobranego z treści |
| `-L` | lista lekserów, stylów albo formaterów |

Szczegóły formatów i stylów: `references/formaty-i-style.md`. Rozpoznawanie języka:
`references/rozpoznawanie-jezyka.md`.

## 6. Skąd polecenie bierze język

Bez opcji `-l` język jest zgadywany tylko z rozszerzenia pliku. Dla kodu ze standardowego wejścia podawaj `-l` albo
`-g`. Wynik `-g` dla krótkich fragmentów bywa nietrafiony, więc w ważnych przypadkach używaj `-l`.

## 7. Cztery pułapki

1. **Brak PNG i JPG.** Wyjście `-f png` i `-f jpg` nie działa; użyj `-f svg` i konwersji.
2. **Sam fragment.** Domyślny HTML nie ma stylów; pełną stronę daje `-O full,style=...`, a arkusz CSS `-S`.
3. **Język ze standardowego wejścia.** Bez `-l` albo `-g` nie ma rozszerzenia, z którego można zgadnąć język.
4. **Zgodność klasy i prefiksu.** Gdy fragment ma `cssclass=kod`, arkusz musi mieć prefiks `-a .kod`.

## 8. Zmierzone wyniki

| Działanie | Wynik |
|---|---|
| `echo 'x = 1' \| pygmentize -l python -f html` | fragment HTML ze znacznikami klas `n`, `o`, `mi` |
| strona z `-O full,style=monokai` | ok. 5712 bajtów |
| fragment z `cssclass=kod,linenos=inline` | 646 bajtów |
| arkusz CSS stylu `github-dark` | ok. 5 KB |
| liczba dostępnych stylów | 50 |
| `-N` dla pliku bez rozszerzenia | `text` |
| `-C` dla nietypowego tekstu | na przykład `scdoc` |
| `-f png`, `-f jpg` | nie działa (brak Pillow) |

## 9. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/kod-do-strony.sh` | `PLIK WYJŚCIE.html [STYL]` | pełna strona HTML ze stylem (domyślnie `monokai`); język z rozszerzenia albo ze zmiennej `JEZYK` |
| `scripts/rozpoznaj-jezyk.sh` | `PLIK` | wypisuje język z nazwy (`-N`) i z treści (`-C`) oraz ostrzega przy wyniku `text` |

## 10. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane próbne. Zmienna `SKILL_DIR` wskazuje katalog tej
paczki.

### Przepis 1: test działania

```bash przepis
echo 'x = 1' | pygmentize -l python -f html >/dev/null 2>&1 && echo pygmentize-dziala
# oczekiwane: pygmentize-dziala
```

### Przepis 2: fragment HTML

```bash przepis
echo 'x = 1' | pygmentize -l python -f html
# oczekiwane: <div class="highlight">
# oczekiwane: <span class="mi">1</span>
```

### Przepis 3: własna klasa

```bash przepis
echo 'x = 1' | pygmentize -l python -f html -O cssclass=kod
# oczekiwane: <div class="kod">
```

### Przepis 4: pełna strona ze stylem

```bash przepis
printf 'x = 1\n' > przyklad.py
pygmentize -l python -f html -O full,style=monokai -o przyklad.html przyklad.py
test -s przyklad.html && echo zapisano
grep -c 'highlight' przyklad.html | grep -qv '^0$' && echo klasa-jest
# oczekiwane: zapisano
# oczekiwane: klasa-jest
```

### Przepis 5: arkusz CSS z prefiksem

```bash przepis
pygmentize -S monokai -f html -a .kod > styl.css
grep -q '\.kod' styl.css && echo selektor-kod
# oczekiwane: selektor-kod
```

### Przepis 6: SVG

```bash przepis
echo 'x = 1' | pygmentize -l python -f svg
# oczekiwane: <svg
```

### Przepis 7: LaTeX

```bash przepis
echo 'x = 1' | pygmentize -l python -f latex
# oczekiwane: \begin{Verbatim}
```

### Przepis 8: RTF

```bash przepis
echo 'x = 1' | pygmentize -l python -f rtf
# oczekiwane: {\rtf1
```

### Przepis 9: język z nazwy pliku

```bash przepis
pygmentize -N przyklad.py
pygmentize -N skrypt
# oczekiwane: python
# oczekiwane: text
```

### Przepis 10: dostępne style

```bash przepis
pygmentize -L styles | grep -q monokai && echo jest-monokai
# oczekiwane: jest-monokai
```

### Przepis 11: skrypt strony

```bash przepis
printf 'x = 1\n' > przyklad.py
bash $SKILL_DIR/scripts/kod-do-strony.sh przyklad.py przyklad.html monokai
# oczekiwane: zapisano przyklad.html
```

### Przepis 12: skrypt rozpoznania języka

```bash przepis
printf 'x = 1\n' > przyklad.py
bash $SKILL_DIR/scripts/rozpoznaj-jezyk.sh przyklad.py
# oczekiwane: z nazwy: python
```

### Przepis 13: wyjście PNG nie działa

```bash przepis-bez-uruchomienia
# powód: w środowisku narzedzia nie ma Pillow, więc polecenie kończy się błędem
echo 'x = 1' | pygmentize -l python -f png -o przyklad.png
```

### Przepis 14: zgadywanie języka z krótkiego tekstu

```bash przepis-bez-uruchomienia
# powód: wynik zgadywania z treści dla krótkiego fragmentu jest przypadkowy i nie nadaje się do sprawdzenia
echo 'x = 1' | pygmentize -g -f html
```

## 11. Biblioteka w Pythonie

Biblioteka Pygments jest w środowisku `narzedzia`. Interpreter:
`/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python`. Polecenie `pygmentize` jest jej interfejsem wiersza
poleceń; w skryptach Pythona można użyć biblioteki bezpośrednio, ale w tej paczce przepisy opierają się wyłącznie na
poleceniu.

## 12. Wzorce użycia

| Chcę | Zapis |
|---|---|
| pełna strona HTML | `pygmentize -l python -f html -O full,style=monokai -o strona.html plik.py` |
| sam fragment HTML | `pygmentize -l python -f html plik.py` |
| arkusz CSS | `pygmentize -S monokai -f html -a .kod > styl.css` |
| fragment z własną klasą | `pygmentize -l python -f html -O cssclass=kod plik.py` |
| numery wierszy | `-O linenos=inline` |
| kod jako SVG | `pygmentize -l python -f svg -o kod.svg plik.py` |
| kod w LaTeX | `pygmentize -l python -f latex plik.py` |
| język z nazwy pliku | `pygmentize -N plik` |
| lista stylów | `pygmentize -L styles` |
| strona jednym skryptem | `bash $SKILL_DIR/scripts/kod-do-strony.sh plik.py strona.html` |

## 13. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Błąd przy `-f png` | brak Pillow | `-f svg` i konwersja |
| HTML bez kolorów | sam fragment | `-O full,style=...` albo arkusz CSS `-S` |
| Brak kolorów dla kodu ze stdin | brak `-l` | `-l JĘZYK` |
| Zły język przy `-g` | za mało treści | `-l JĘZYK` |
| `-N` zwraca `text` | plik bez rozszerzenia | `-l JĘZYK` |
| Kolory nie działają na stronie | klasa i prefiks się różnią | `cssclass=kod` i `-a .kod` |
| `ModuleNotFoundError: pygments` | zły interpreter | interpreter środowiska `narzedzia` |
| Zapis do `~` odrzucony | katalog domowy zamknięty | katalog projektu lub `$TMPDIR` |

## 14. Weryfikacja wyniku

1. Wynik nie jest pusty i ma oczekiwany format.
2. Strona pełna zawiera styl, a fragment ma wskazaną klasę.
3. Arkusz CSS i klasa fragmentu zgadzają się.
4. Język został rozpoznany prawidłowo (`rozpoznaj-jezyk.sh`).
5. Wynik zapisano w katalogu projektu lub `$TMPDIR`.

## 15. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Pokoloruj ten plik do strony HTML” | `kod-do-strony.sh plik strona.html` |
| „Potrzebny arkusz CSS stylu monokai” | `pygmentize -S monokai -f html > styl.css` |
| „Wstaw kod do dokumentu LaTeX” | `-f latex` |
| „Kod jako obraz do prezentacji” | `-f svg`, ewentualnie konwersja |
| „Dlaczego kod nie ma kolorów?” | brak `-l` lub fragment bez stylu |
| „Jaki to język?” | `rozpoznaj-jezyk.sh plik` |
| „Chcę PNG” | SVG i konwersja, bo `-f png` nie działa |
| „Podgląd w terminalu z numeracją” | `bat` |

## 16. Pytania i odpowiedzi

### Czy `pygmentize` zrobi obraz PNG?

Nie. W środowisku nie ma Pillow, więc `-f png` i `-f jpg` nie działają. Wygeneruj SVG i zamień go na PNG osobnym
narzędziem.

### Dlaczego HTML nie ma kolorów?

Domyślny wynik to sam fragment ze znacznikami klas. Kolory dają style: dołącz arkusz CSS (`-S`) albo użyj `-O full`.

### Jak wskazać język dla kodu ze standardowego wejścia?

Opcją `-l`, na przykład `-l python`. Opcja `-g` zgaduje z treści, ale dla krótkich fragmentów bywa nietrafna.

### Jak zmienić nazwę klasy otaczającej?

Opcją formatera `-O cssclass=kod`. Arkusz CSS musi mieć zgodny prefiks (`-a .kod`).

### Ile stylów jest dostępnych?

Na serwerze 50. Listę daje `pygmentize -L styles`.

### Czy `pygmentize` modyfikuje plik wejściowy?

Nie. Wynik trafia na standardowe wyjście albo do pliku wskazanego przez `-o`.

### Czy mogę wypisać listę języków?

Tak: `pygmentize -L lexers`. Do znalezienia jednego języka połącz z `grep`.

### Jak dodać numery wierszy?

Opcją formatera `-O linenos=inline`.

## 17. Słownik pojęć

| Pojęcie | Znaczenie w tej paczce |
|---|---|
| lekser | moduł rozpoznający składnię danego języka |
| formater | moduł zapisujący wynik w wybranym formacie |
| styl | zestaw kolorów kolorowania, na przykład `monokai` |
| fragment | sam kod HTML kolorowania, bez stylów i bez dokumentu |
| strona pełna | dokument HTML ze stylem, wynik `-O full` |
| arkusz CSS | reguły stylu wygenerowane opcją `-S` |
| `cssclass` | klasa otaczająca fragment HTML |
| środowisko `narzedzia` | środowisko Pythona z biblioteką Pygments |

## 18. Czego nie robić

1. Nie obiecuj wyjścia PNG ani JPG: nie działa.
2. Nie zakładaj, że domyślny HTML ma kolory.
3. Nie używaj `-g` tam, gdzie język jest znany: podaj `-l`.
4. Nie zapisuj wyników w katalogu domowym ani w `/danaco-nexus/danaco-programs`.
5. Nie wymyślaj opcji polecenia: potwierdzone są te z sekcji 5.
6. Nie uruchamiaj skryptu Pythona zwykłym `python3`, tylko interpreterem środowiska `narzedzia`.
7. Nie mieszaj klasy fragmentu z innym prefiksem arkusza.
8. Nie powielaj arkusza CSS przy każdym fragmencie na jednej stronie.
9. Nie twórz kopii wyników z sufiksami typu `_new` lub `_old`; nadpisuj plik docelowy.
10. Nie zastępuj `bat` w podglądzie plików w terminalu.

## 19. Lista kontrolna przed oddaniem wyniku

| Krok | Pytanie | Odpowiedź |
|---|---|---|
| 1 | Czy podano język? | `-l` dla stdin i plików bez rozszerzenia |
| 2 | Czy wynik ma mieć kolory na stronie? | `full` albo arkusz CSS |
| 3 | Czy klasa i prefiks się zgadzają? | `cssclass` i `-a` |
| 4 | Czy potrzebny jest obraz rastrowy? | SVG i konwersja |
| 5 | Czy wynik zapisano w katalogu projektu lub `$TMPDIR`? | bez zapisu w `~` |
| 6 | Czy raport wymienia format i styl? | tak |

## 20. Rozwiązywanie problemów krok po kroku

### Wynik nie ma kolorów

1. Sprawdź, czy format to `html` z `full` albo czy dołączono arkusz CSS.
2. Sprawdź, czy podano `-l` dla kodu ze standardowego wejścia.
3. Sprawdź, czy klasa i prefiks arkusza się zgadzają.

### Polecenie zgłasza błąd dla PNG lub JPG

1. To oczekiwane: brak Pillow.
2. Wygeneruj SVG (`-f svg`).
3. Zamień SVG na PNG osobnym narzędziem.

### Język jest rozpoznany błędnie

1. Uruchom `rozpoznaj-jezyk.sh PLIK`.
2. Podaj język jawnie opcją `-l`.

### Nieznany styl lub format

1. Sprawdź listę: `pygmentize -L styles` lub `pygmentize -L formatters`.
2. Popraw nazwę.

### Błąd importu biblioteki

1. Sprawdź interpreter.
2. Użyj interpretera środowiska `narzedzia`.

## 21. Dane i miejsca zapisu

| Rzecz | Miejsce | Uwagi |
|---|---|---|
| kod wejściowy | katalog projektu | polecenie go nie zmienia |
| wynik | katalog projektu lub `$TMPDIR` | tworzy go `-o` lub przekierowanie |
| polecenie | `/danaco-nexus/danaco-programs/bin/pygmentize` | tylko do odczytu |
| środowisko biblioteki | `/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia` | tylko do odczytu |

Polecenie nie tworzy plików konfiguracyjnych ani pamięci podręcznej, więc po pracy nie ma czego sprzątać poza
własnymi wynikami.

## 22. Zakres wiedzy potwierdzonej

W tej paczce występują wyłącznie informacje potwierdzone pomiarem lub wpisem rejestru.

1. Wersja biblioteki to Pygments 2.21.0, środowisko `narzedzia`.
2. Formaty wyjścia: HTML, LaTeX, RTF, SVG i terminal; PNG i JPG nie działają (brak Pillow).
3. Domyślny HTML to fragment `<div class="highlight">` bez stylów.
4. `-S STYL -f html` wypisuje arkusz CSS; `-a PREFIKS` dodaje prefiks selektora.
5. Bez `-l` język jest zgadywany z rozszerzenia pliku; dla stdin podawaj `-l` albo `-g`.
6. `-N` zwraca nazwę leksera z nazwy pliku (`text` dla pliku bez rozszerzenia), `-C` z treści.
7. Dostępnych jest 50 stylów, a `-L` wypisuje leksery, style i formatery.

Czego paczka nie twierdzi: nie podaje innych opcji polecenia, bo nie zostały potwierdzone źródłem. Gdy zlecenie
wymaga takiej opcji, sprawdź pomoc programu w katalogu programów, zamiast ją zakładać.

## 23. Wskazówki dla agenta

1. Zacznij od ustalenia formatu docelowego: strona, fragment, LaTeX, SVG.
2. Język podawaj jawnie, jeśli kod nie pochodzi z pliku z rozszerzeniem.
3. Dla stron wybierz jeden styl i jeden arkusz CSS, aby wygląd był spójny.
4. Gdy ktoś prosi o PNG, od razu zaproponuj SVG z konwersją.
5. Po wygenerowaniu sprawdź, czy wynik nie jest pusty.
6. Do ustalenia języka użyj skryptu paczki zamiast zgadywać.

## 24. Raport z użycia

Raport dla właściciela zawiera: polecenie, pliki wejściowe i wyjściowe, format i styl, rozpoznany język, informację,
czy wynik to fragment czy strona, rozbieżności względem oczekiwań (na przykład brak PNG) i rekomendowany następny
krok.

## 25. Licencja programu

- Pygments (polecenie `pygmentize`): licencja BSD-2-Clause.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 26. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/formaty-i-style.md](references/formaty-i-style.md) | gdy wybierasz format wyjścia, styl albo arkusz CSS, lub ktoś prosi o PNG |
| [references/rozpoznawanie-jezyka.md](references/rozpoznawanie-jezyka.md) | gdy kod nie ma kolorów, pochodzi ze standardowego wejścia albo trzeba ustalić język |
| [references/strony-i-osadzanie.md](references/strony-i-osadzanie.md) | gdy budujesz stronę z kodem, osadzasz fragment albo wybierasz między `pygmentize` a `bat` |
| [scripts/kod-do-strony.sh](scripts/kod-do-strony.sh) | gdy potrzebujesz pełnej strony HTML z kodem jednym poleceniem |
| [scripts/rozpoznaj-jezyk.sh](scripts/rozpoznaj-jezyk.sh) | gdy chcesz ustalić język z nazwy i z treści |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pygmentize` · danaco-id-0828 · plik `SKILL.md`
