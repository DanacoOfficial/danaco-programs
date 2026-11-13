---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/common-agent-mistakes.md
temat: "Błędy typowe agenta przy Godot: co robi źle i jak naprawić"
---

# Błędy typowe agenta przy Godot

Kiedy czytać ten plik: po napisaniu pierwszej wersji gry, przed pierwszym zrzutem. Każdy wpis to błąd, który model
popełnia sam z siebie, z zapisem złym i dobrym. Część zweryfikowano na serwerze 10.10.2026 (zaznaczone).

## Spis treści

1. Wygląd i interfejs
2. Architektura i kod
3. Sceny i zasoby
4. Weryfikacja i eksport

## 1. Wygląd i interfejs

| # | Błąd | Dlaczego szkodzi | Naprawa |
|---|---|---|---|
| 1 | interfejs z domyślnym motywem (szary panel, biały tekst, domyślny krój) | brak hierarchii i charakteru; to pierwsze, co widać | `motyw.tres` z jednym krojem, akcentem, stylami przycisku i fokusu |
| 2 | kolor jako jedyny nośnik stanu | część graczy nie odróżni; zrzut czarno-biały nie pokaże | tekst (`x3`), kształt, ruch, puls |
| 3 | wszystko jednakowej wielkości | oko nie wie, gdzie patrzeć | trzy rozmiary w stosunku co najmniej 3 : 1 (52 / 22 / 15) |
| 4 | prostokąt na jednolitym tle jako „grafika” | płaski kadr bez idei | poświata (gradient radialny, blend addytywny), siatka o niskim kontraście, pierścień życia obiektu |
| 5 | obszar ruchu różny od narysowanej ramki (zweryfikowano: gracz wychodził poza arenę) | wygląda na błąd, łamie reguły | jedna stała `OBSZAR` w jednym miejscu, przekazywana graczowi |
| 6 | poświata zbyt słaba, by czytać obiekty w ciemności (zweryfikowano: alfa 0,55 dawała ledwo widoczną plamę) | światło nie jest postacią | alfa 0,8, skala 2,2, gradient z płaską górką w środku |
| 7 | emoji i zewnętrzne obrazki jako ikony | niespójna kreska, nieznane pochodzenie | kształty w `_draw()` albo SVG z `inkscape` |
| 8 | teksty po angielsku lub z identyfikatorami | użytkownik czyta „score_label” | naturalna polszczyzna, bez żargonu |

## 2. Architektura i kod

| # | Błąd | Dlaczego szkodzi | Naprawa |
|---|---|---|---|
| 9 | cała logika w skryptach węzłów | nietestowalna bez sceny i okna | `RefCounted` (`StanGry`) + testy; węzły tylko łączą |
| 10 | brak typów, `var x = 5` | błędy dopiero w trakcie gry | `untyped_declaration=2` w `project.godot` (zweryfikowano: łapie też lambdy bez `-> void`) |
| 11 | składnia Godot 3 (`export var`, `yield`, `connect("sygnał", self, ...)`) | błąd parsowania w 4.x | tabela w sekcji „Pułapki składni” pliku `typed-gdscript.md` |
| 12 | klawisze w kodzie (`KEY_W`) | brak przepinania, brak testu | akcje w `[input]`, `Input.get_vector` |
| 13 | `randf()` bez ziarna w logice | testy raz zielone, raz czerwone | `RandomNumberGenerator` z `seed` |
| 14 | ruch bez `delta` w `_process` | gra zależna od liczby klatek | `move_and_slide` w `_physics_process`, `delta` w reszcie |
| 15 | ścieżki z napisów (`$A/B/C/D`) | pękają przy każdej zmianie układu | nazwy unikalne `%Wynik` |
| 16 | liczby magiczne rozsiane w kodzie | nie da się stroić | `@export` i `const` na górze pliku |

## 3. Sceny i zasoby

| # | Błąd | Dlaczego szkodzi | Naprawa |
|---|---|---|---|
| 17 | scena `.tscn` pisana z pamięci, rodzic po dziecku albo zasób użyty przed definicją | `Parse Error ... _parse_node_tag` | kolejność z `tscn-scenes-as-text.md`, test wczytania wszystkich scen |
| 18 | współrzędne bezwzględne dla interfejsu | układ rozjeżdża się w innym oknie | kontenery i kotwice, `canvas_items` + `keep` |
| 19 | `class_name` bez `--import` (zweryfikowano) | `Identifier ... not declared` | `scripts/testy.sh` zaczyna od importu |
| 20 | font poza projektem (ścieżka bezwzględna) | eksport nie zabiera pliku | kopia kroju do `czcionki/` projektu |
| 21 | zrzuty i filmy w katalogu projektu bez wyłączenia z eksportu | puchnie `.pck` | `exclude_filter="testy/*, zrzuty/*, build/*, *.md"` |
| 22 | eksport do `build/` bez `.gdignore` (zweryfikowano) | silnik importuje wynik eksportu: pojawiają się pliki `.import` obok `index.png` | pusty plik `build/.gdignore` |

## 4. Weryfikacja i eksport

| # | Błąd | Dlaczego szkodzi | Naprawa |
|---|---|---|---|
| 23 | „działa”, bo kod wyjścia 0 | silnik może nie narysować nic | zrzuty obejrzane, pomiar |
| 24 | jeden zrzut zamiast stanów | nie widać końca rundy ani nagrody | plan sekwencji z `x30` |
| 25 | liczba klatek na sekundę z serwera jako wynik | renderer programowy, miara bez znaczenia | testy logiki, nie wydajności |
| 26 | eksport Web z wątkami bez nagłówków (zweryfikowano) | ekran z komunikatem `Cross-Origin Isolation ... missing` | `scripts/serwer-web.py`, `assets/Caddyfile.web` albo wariant bez wątków |
| 27 | eksport uznany za gotowy bez uruchomienia | `.exe` czy Web mogą się nie uruchomić | Linux `--quit-after`, Web `scripts/kontrola-web.sh`, Windows strefa |
| 28 | test dopasowany do błędnego kodu | test nie ma zębów | celowe zepsucie zasady daje kod 1 |
| 29 | skrypt bez `quit()` i bez `timeout` | wisi do końca limitu | `timeout -k 3 N` i jawne `quit(kod)` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/common-agent-mistakes.md`
