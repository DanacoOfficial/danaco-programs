---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/strony-laczenie-dzielenie.md
temat: "Strony: usuwanie, wstawianie, kolejność, obrót, przycięcie, łączenie, dzielenie, obrazy"
---

# Strony, łączenie i dzielenie

Kiedy czytać ten plik: gdy zmieniasz skład dokumentu: usuwasz lub dodajesz strony, przestawiasz kolejność, obracasz,
przycinasz, łączysz pliki albo dzielisz duży PDF na części.

## 1. Zakres stron (`-p`)

`-p 3`, `-p 2-5`, `-p 2-`, `-p -3` (do trzeciej), `-p odd`, `-p even`, `-p "1,3,7-9"`. Numerację zaczyna się od 1.
Pełna definicja składni: `pdfcpu selectedpages`.

## 2. Polecenia

| Cel | Polecenie | Uwaga |
|---|---|---|
| usuń strony | `pages remove -p 2,4 we.pdf wy.pdf` | usunięcie wszystkich stron jest błędem |
| wstaw pustą stronę | `pages insert -p 2 -m before we.pdf wy.pdf` (`-m after`) | puste strony pod broszurę i druk dwustronny |
| nowa kolejność i powtórzenia | `collect -p "3,1,1" we.pdf wy.pdf` | dowolna sekwencja, strony mogą się powtarzać |
| obrót | `rotate -p 2 we.pdf 90 wy.pdf` | kąt: wielokrotność 90; ustawia obrót strony (`pdfinfo` pokazuje `rot`) |
| przytnij | `crop -u mm "10" we.pdf wy.pdf` | ustawia CropBox o 10 mm do środka; treść zostaje w pliku, tylko poza widokiem |
| przeskaluj | `resize "scale:0.5" we.pdf wy.pdf` | |
| wyciągnij strony do nowego pliku | `extract -m page -p 2-3 we.pdf katalog` | katalog musi istnieć |
| wyciągnij obrazy | `extract -m image we.pdf katalog` | oryginalne obrazy, bez przerysowania |
| obrazy do PDF | `import "form:A4" wy.pdf a.jpg b.jpg` | szybkie „obrazy do PDF” bez ImageMagick |
| podgląd miniatur | `grid` | arkusz miniatur do przeglądu |

`crop` nie usuwa treści z pliku. Do usunięcia danych (redakcji) służy `mutool`; samo przycięcie zostawia je do odczytania.

## 3. Łączenie

```bash
pdfcpu merge -b razem.pdf oferta.pdf cennik.pdf regulamin.pdf
```

- Kolejność plików w poleceniu to kolejność w wyniku; `-s` sortuje po nazwie pliku.
- `-b` tworzy zakładki z nazw plików (w tej wersji zakładki powstają także bez flagi), `--bookmark-mode preserve` zachowuje
  zakładki źródeł.
- `-d` wstawia pustą stronę między dokumentami (przydatne przy druku dwustronnym).
- `-m append` dokleja do istniejącego pliku, `-m zip` przeplata strony dwóch dokumentów.
- Formularze: pola o tych samych nazwach w łączonych plikach mogą kolidować; przy łączeniu wzorców formularza zmień nazwy
  albo użyj `form multifill -m merge`.
- Pliki o różnych rozmiarach stron zostają w swoich rozmiarach; ujednolicenie robi `resize` albo `nup form:A4`.

Gdy zakładki źródeł mają przetrwać, a struktura pliku zostać bez zmian: `qpdf --empty --pages a.pdf b.pdf -- razem.pdf`.

## 4. Dzielenie

```bash
mkdir -p czesci
pdfcpu split razem.pdf czesci            # po 1 stronie
pdfcpu split -m span razem.pdf czesci 10 # po 10 stron
pdfcpu split -m bookmark razem.pdf czesci
```

Nazwy wyników zawierają nazwę pliku i numer strony. Po dzieleniu policz pliki i sprawdź, że suma stron zgadza się z
oryginałem (`kontrola-pdf.py --stron`).

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| strony wyniku w złej kolejności | kolejność argumentów `merge` | wymień jawnie, bez globów w nieznanej kolejności |
| `no such file or directory` przy `split` | brak katalogu docelowego | `mkdir -p` |
| usunięta strona nadal w tekście | tylko `crop` | `pages remove` albo redakcja `mutool` |
| numeracja po łączeniu nie pasuje | numeracja dodana przed łączeniem | numeruj po ostatniej zmianie liczby stron |
| `merge` gubi zakładki źródeł | domyślny tryb | `--bookmark-mode preserve` albo `qpdf` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/strony-laczenie-dzielenie.md`
