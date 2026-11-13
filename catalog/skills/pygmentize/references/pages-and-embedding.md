---
skill: pygmentize
danaco-id: danaco-id-0828
program: pygmentize
plik: references/pages-and-embedding.md
temat: "Osadzanie kolorowanego kodu w stronach i dokumentach: pełna strona, fragment z arkuszem CSS, LaTeX, SVG, wybór między pygmentize a bat"
---

# Strony i osadzanie kolorowanego kodu

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy budujesz stronę z kodem, osadzasz fragment w istniejącym szablonie, wstawiasz kod do
dokumentu LaTeX albo prezentacji, albo wybierasz między `pygmentize` a `bat`.

## Spis treści

1. Pełna strona z jednego pliku
2. Fragment i osobny arkusz CSS
3. Wiele fragmentów na jednej stronie
4. LaTeX i SVG
5. Wybór narzędzia
6. Kontrola wyniku
7. Typowe błędy

## 1. Pełna strona z jednego pliku

```
pygmentize -l python -f html -O full,style=monokai -o przyklad.html przyklad.py
```

Skrypt paczki robi to samo i dodatkowo sprawdza, że wynik nie jest pusty, oraz wypisuje rozmiar:

```
bash $SKILL_DIR/scripts/kod-do-strony.sh przyklad.py przyklad.html monokai
```

Dla pliku bez rozszerzenia podaj język zmienną `JEZYK`, na przykład `JEZYK=python bash ... kod-do-strony.sh ...`.

## 2. Fragment i osobny arkusz CSS

Gdy fragment ma trafić do istniejącej strony, użyj fragmentu z własną klasą oraz arkusza z prefiksem:

```
pygmentize -l python -f html -O cssclass=kod przyklad.py > fragment.html
pygmentize -S monokai -f html -a .kod > styl.css
```

Klasa `kod` we fragmencie i prefiks `.kod` w arkuszu muszą się zgadzać, inaczej kolory nie zadziałają.

## 3. Wiele fragmentów na jednej stronie

Jeden arkusz CSS wystarcza dla wszystkich fragmentów o tej samej klasie. Generuj arkusz raz, a fragmenty bez
`full`. Zmniejsza to rozmiar strony, bo styl nie powtarza się przy każdym fragmencie.

## 4. LaTeX i SVG

| Potrzeba | Zapis |
|---|---|
| kod w dokumencie LaTeX | `pygmentize -l python -f latex przyklad.py` |
| kod jako obraz wektorowy do prezentacji | `pygmentize -l python -f svg -o przyklad.svg przyklad.py` |
| kod w dokumencie RTF | `pygmentize -l python -f rtf -o przyklad.rtf przyklad.py` |

Obraz rastrowy (PNG, JPG) nie jest wspierany; użyj SVG i konwersji.

## 5. Wybór narzędzia

| Potrzeba | Narzędzie |
|---|---|
| kolorowanie do HTML, LaTeX, RTF, SVG | `pygmentize` |
| podgląd kodu w terminalu z numeracją i informacją z gita | `bat` |
| kolorowanie w skryptach Pythona | biblioteka Pygments w środowisku `narzedzia` |

## 6. Kontrola wyniku

1. Wynik nie jest pusty i ma oczekiwany format.
2. Strona pełna zawiera style, a fragment ma wskazaną klasę.
3. Kolory wynikają ze stylu: arkusz CSS i klasa zgadzają się.
4. Język został rozpoznany prawidłowo (zob. plik o rozpoznawaniu języka).
5. Wynik zapisano w katalogu projektu lub w `$TMPDIR`.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| strona bez kolorów | fragment bez arkusza | dołącz arkusz CSS lub `full` |
| kolory tylko częściowo | zła klasa lub prefiks | `cssclass=kod` i `-a .kod` |
| pusty plik wynikowy | zły język lub błąd wejścia | sprawdź `-l` i plik wejściowy |
| duży rozmiar strony | `full` przy każdym fragmencie | jeden arkusz i fragmenty bez `full` |
| obraz PNG niemożliwy | brak Pillow | SVG i konwersja |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pygmentize` · danaco-id-0828 · plik `references/pages-and-embedding.md`
