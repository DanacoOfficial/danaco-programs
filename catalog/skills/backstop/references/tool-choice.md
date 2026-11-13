---
skill: backstop
danaco-id: danaco-id-1004
program: backstop
plik: references/tool-choice.md
temat: "Kiedy backstop, a kiedy playwright z odiff, toHaveScreenshot, python-ocena i danaco-quality-check"
---

# Wybór narzędzia regresji wizualnej

## Kiedy czytać ten plik

Przed założeniem jakiejkolwiek kontroli wyglądu: ten plik rozstrzyga, czy sięgnąć po `backstop`, czy po `playwright` z `odiff`. Dwa narzędzia robią podobną rzecz inaczej; złe pierwsze wybranie kosztuje godzinę konfiguracji.

## Drzewo decyzji

| Pytanie | Odpowiedź | Narzędzie |
|---|---|---|
| Mam dwa gotowe pliki PNG albo dwa katalogi zrzutów? | tak | `odiff` (sam, bez przeglądarki) |
| Pilnuję jednej strony w pętli „zbuduj, zrzut, oceń, popraw” przy pracy agenta? | tak | `playwright`, skrypt `ocena-wizualna.mjs --wzorzec` (zrzut w 3 szerokościach, odiff, pomiary kontrastu i przepełnień) |
| Asercja przy konkretnym komponencie w istniejącym teście E2E? | tak | `playwright`, `toHaveScreenshot` |
| Liczę zmienione piksele i ramkę zmiany dwóch zrzutów, werdykt drobna/wyraźna/układ? | tak | `python-ocena`, `regresja-wizualna.py` |
| Wiele stron (od 5 w górę), wiele szerokości, stałe scenariusze w repozytorium? | tak | **backstop** |
| Człowiek ma przejrzeć różnice i zatwierdzić je w raporcie? | tak | **backstop** (raport HTML, `approve`) |
| Kontrola w CI z raportem JUnit przed wdrożeniem szablonu klienta? | tak | **backstop** (`xunit.xml`) |
| Porównanie produkcji ze stagingiem bez zapisanych wzorców? | tak | **backstop** (`referenceUrl`) |
| Stany wymagające logiki (logowanie, wieloetapowy formularz, dane z mocka)? | tak | `playwright` (kod), backstop tylko jako hak `onReady` |

## Czym backstop różni się w praktyce

- Konfiguracja jest danymi (`backstop.json`), nie kodem testu: nowa strona to wiersz w liście, nie plik testu. Przy 30 scenariuszach to przewaga, przy jednym ekranie to ciężar.
- Jeden kontrakt nazw: wzorzec ma nazwę `id_etykieta_indeks_selektor_indeks_szerokość.png`, więc przegląd w repozytorium jest jednoznaczny.
- Zrzut sekcji (`selectors`) i całej strony w jednym przebiegu, z progiem osobnym dla każdego scenariusza.
- `reference`, `test`, `approve` to trzy odrębne kroki z odrębnym kodem wyjścia: zmiana wyglądu nie przechodzi bez decyzji.
- Koszt: uruchomienie Chrome na zrzut. Na obciążonym serwerze 6 zrzutów to 20–40 s; przy `asyncCaptureLimit: 2` 60 zrzutów to kilka minut. Pętla pracy agenta przy edycji CSS jest szybsza w `playwright` (jedna strona, kilka sekund).

## Dwa narzędzia razem

Typowy układ projektu: w pętli pracy agent używa `ocena-wizualna.mjs` (szybko, jedna strona, z pomiarami), a przed scaleniem pełny przebieg `backstop` na wszystkich stronach i komponentach. Wzorce obu narzędzi są osobne; nie mieszaj ich katalogów. Gdy backstop zgłasza różnicę, a zrzut obejrzany ręcznie wygląda tak samo, sprawdź stabilność (`references/stabilization-and-thresholds.md`), nie zwiększaj progu.

## Zazębienie z kontrolą

`danaco-quality-check` (dziedzina `kod`) odpowiada na pytanie „czy kod działa”: testy, lint, typy, mutanty. Nie widzi wyglądu. Przed scaleniem zmiany CSS lub szablonu kolejność jest taka: `danaco-quality-check` (kod), potem `backstop` (wygląd), potem raport z dwiema liczbami: wynik kontroli i `zrzuty=N zgodne=M różne=K`. Obie kontrole muszą mieć kod 0; zielona jedna nie zastępuje drugiej.

## Zazębienie z python-ocena

`python-ocena` (`regresja-wizualna.py`) daje to, czego backstop nie daje: ramkę zmiany i werdykt w klasach drobna/wyraźna/układ dla pary plików. Gdy backstop zgłosił różnicę i potrzebujesz wiedzieć, gdzie i jak duża, wywołaj `regresja-wizualna.py wzorzec.png nowy.png --mapa roznice.png` na plikach z `wzorce/` i `wyniki/bitmaps_test/`. Odwrotnie: nie licz w `python-ocena` setek par ręcznie, od tego jest backstop.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `backstop` · danaco-id-1004 · plik `references/tool-choice.md`
