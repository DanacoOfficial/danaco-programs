# Przykład 2: zmiana nazwy METODY, gdy inna klasa ma metodę o tej samej nazwie

`Koszyk.suma(kod_rabatowy)` → `Koszyk.wartosc(...)`; w tym samym projekcie `Raport.suma()` ma zostać.

Wzorzec składniowy: `ast-grep run -l py -p '$X.suma($$$A)'` → **5 trafień** (4 × `Koszyk`, 1 × `r.suma()`
na obiekcie `Raport`) – codemod składniowy zepsułby `Raport`.

Serena:
```bash
bash scripts/zmien-nazwe.sh . sklep/koszyk.py Koszyk/suma wartosc "python3 -m pytest -q -p no:cacheprovider"
```
`Successfully renamed 'Koszyk/suma' to 'wartosc' (3 changes applied)` – 3 pliki: definicja,
`k.suma()`/`k.suma("LATO10")` w `podsumowanie()`, dwa wywołania w teście; `Raport.suma` i `r.suma()`
nietknięte (skrypt wypisał je jako „inne symbole o tej samej nazwie”), diagnostyka czysta, 3 testy OK.

**Wniosek:** gdy nazwa nie jest unikalna, zmiana nazwy to zadanie dla serwera języka (typy), nie dla
wzorca. ast-grep zostaje do zmian kształtu wywołań i reguł.
