---
skill: depcruise-fmt
danaco-id: danaco-id-0686
program: depcruise-fmt
plik: references/formaty-i-filtry.md
temat: "depcruise-fmt: formaty wyjścia err err-html dot mermaid archi d2, filtry --focus --collapse --exclude, zapis do pliku -f, kod wyjścia z opcją -e, ograniczanie dużych grafów"
---

# Formaty i filtry depcruise-fmt

**Kiedy czytać ten plik.** Sięgnij po niego, gdy dobierasz format raportu lub grafu, ograniczasz graf do czytelnego rozmiaru albo ustalasz, kiedy program zwraca kod błędu. Fakty z rejestru (depcruise-fmt z dependency-cruiser 18.3.1, zweryfikowano 2026-10-01).

## Do czego służy

- `depcruise-fmt` przerabia zapisany wynik JSON (`depcruise -T json`) na raport albo graf.
- Nie analizuje kodu ponownie, więc można z jednego pliku wyniku zrobić wiele widoków.
- Wejściem jest wyłącznie JSON z `depcruise -T json`; inny format kończy się błędem parsowania.

## Formaty wyjścia (-T)

| Format | Wynik |
|---|---|
| `err` | naruszenia w tekście |
| `err-html` | raport HTML z naruszeniami |
| `dot` | graf dla Graphviz |
| `mermaid` | graf w języku Mermaid (próba: `flowchart LR` z podgrafem `src`) |
| `archi` | graf zwinięty do katalogów (warstw) |
| `d2` | graf w języku D2 |

Obraz z grafu `dot` tworzy Graphviz (`dot -T svg`); `depcruise-fmt` nie rysuje obrazów.

## Filtry

| Opcja | Efekt |
|---|---|
| `--focus WZORZEC` | pokazuje wskazane moduły wraz z ich sąsiadami |
| `--collapse WZORZEC` lub liczba | zwija moduły do katalogów, np. `--collapse 2` |
| `--exclude WZORZEC` | pomija pasujące moduły |

Przy dużych grafach dodaj `--collapse` albo `--focus`; bez nich graf mermaid i dot jest nieczytelny.

## Zapis do pliku

- Bez opcji `-f PLIK` wynik trafia na standardowe wyjście.
- Przykład: `depcruise-fmt wynik.json -T mermaid --collapse 2 -f zaleznosci.mmd`.
- Plik zapisuj w katalogu projektu lub w `$TMPDIR`, nie w katalogu domowym.

## Kod wyjścia

- Bez opcji `-e` program zawsze kończy się kodem 0, nawet gdy wynik zawiera naruszenia.
- Opcja `-e` daje kod błędu przy naruszeniach, więc nadaje się do bramki CI z gotowego pliku wyników.

## Przykłady zestawów opcji

| Cel | Polecenie |
|---|---|
| raport HTML do przeglądu | `depcruise-fmt wynik.json -T err-html -f raport.html` |
| graf do dokumentacji | `depcruise-fmt wynik.json -T mermaid --collapse 2 -f zaleznosci.mmd` |
| widok jednej warstwy | `depcruise-fmt wynik.json -T mermaid --focus '^src/ui' -f ui.mmd` |
| graf bez wybranego modułu | `depcruise-fmt wynik.json -T mermaid --exclude '^src/sierota' -f graf.mmd` |
| graf warstw | `depcruise-fmt wynik.json -T archi -f warstwy.dot` |
| bramka CI | `depcruise-fmt wynik.json -T err -e` |

Wzorce `--focus` i `--exclude` są wyrażeniami regularnymi dopasowywanymi do ścieżek modułów zapisanych w pliku JSON.

## Kiedy użyć depcruise-fmt, a kiedy depcruise

- Potrzebny jeden format: podaj od razu `-T` w `depcruise`.
- Potrzebnych kilka widoków z jednej analizy, duży projekt albo gotowy plik wyniku z CI: zapisz JSON i przetwarzaj `depcruise-fmt`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise-fmt` · danaco-id-0686 · plik `references/formaty-i-filtry.md`
