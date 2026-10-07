# Przykład 1: zmiana nazwy funkcji w całym projekcie Python (z kontrolą)

Projekt `sklep` (5 plików: `ceny.py`, `koszyk.py`, `faktura.py`, testy; git, 2 testy zielone).
```bash
serena project create --language python --index --log-level WARNING . < /dev/null    # 1,86 s, python=5
bash scripts/zmien-nazwe.sh . sklep/ceny.py brutto cena_brutto "python3 -m pytest -q -p no:cacheprovider"
```
Wynik (02.10.2026, 10,2 s łącznie):
```
serena: Successfully renamed 'brutto' to 'cena_brutto' (3 changes applied)
zmienione pliki: sklep/ceny.py sklep/faktura.py sklep/koszyk.py   3 files changed, 5 insertions(+), 5 deletions(-)
diagnostyka: bez błędów
  tekst: ./sklep/faktura.py:6:    # brutto() liczy z domyślną stawką; opis w napisie: "funkcja brutto"
  tekst: ./sklep/ceny.py:6:    """Cena brutto z netto."""
pozostałe wystąpienia tekstowe „brutto”: 2
TESTY OK
```
Zmieniono: definicję, dwa importy, wywołanie w `sum(...)` i wywołanie wewnątrz f-stringu.
Komentarz z `brutto()` wymaga ręcznej poprawki (LSP nie zmienia komentarzy); docstring „Cena
brutto” – słowo, nie symbol, zostaje.
