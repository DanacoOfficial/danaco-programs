---
skill: glom
danaco-id: danaco-id-0137
program: glom
plik: references/mapowanie-api-i-diagnoza.md
temat: "Mapowanie odpowiedzi API na model jednym plikiem specyfikacji, diagnoza błędów ścieżek, wszystkie pola naraz"
---

# Mapowanie API i diagnoza

## Kiedy czytać ten plik

Gdy specyfikacja ma więcej niż kilka pól, zawodzi na danych z braków, albo trzeba ją utrzymywać jako
dokumentację mapowania w repozytorium.

## Specyfikacja jako plik

`--spec-file` czyta specyfikację z pliku, więc mapowanie jest wersjonowane razem z projektem
i nie trzeba cytować w powłoce:

```bash
glom --spec-file mapowanie.py --target-file odpowiedz.json --indent 0
```

Plik zawiera jedno wyrażenie. Z `--spec-format python-full` dostępne są `Coalesce`, `SKIP`, `T`.
Wzór mapowania zamówienia (pola obowiązkowe bez `default`, opcjonalne z nim):

```python
{
    "id": "zamowienie.id",
    "firma": "zamowienie.klient.nazwa",
    "telefon": Coalesce("zamowienie.klient.telefon", default=None),
    "pozycje": ("zamowienie.pozycje", [{"sku": "sku", "ilosc": "ilosc", "tagi": Coalesce("tagi", default=[])}]),
    "razem": ("zamowienie.pozycje", [lambda p: p["ilosc"] * p["cena"]], sum),
}
```

## Diagnoza: które pola zawodzą

glom zatrzymuje się na pierwszym błędzie, więc przy 30 polach poprawiasz je po jednym. Skrypt
`scripts/pola-bledow.py` sprawdza każde pole słownika osobno i wypisuje komplet. Uruchamiaj go Pythonem
środowiska glom (`/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python`), bo
systemowy `python3` nie ma biblioteki:

```
OK     id = 7
BŁĄD   tel: glom.core.PathAccessError: could not access 'telefon', part 2 of Path('zamowienie', 'klient', 'telefon'), got error: KeyError('telefon')
```

Kod wyjścia 1 oznacza, że co najmniej jedno pole zawiodło.

## Czytanie komunikatów

| Komunikat | Znaczenie |
|---|---|
| `could not access 'x', part N of Path(…)` | brak klucza na poziomie N (liczonym od 0 w `Path`) |
| `got error: KeyError('x')` | w słowniku nie ma klucza `x` |
| `got error: AttributeError("'bool' object has no attribute …")` | poprzedni krok zwrócił nie to, co sądzisz — zwykle filtr z `or SKIP` |
| `got error: ValueError("invalid literal for int()…")` | ścieżka dotarła do listy, a następny element ścieżki to nazwa zamiast indeksu |
| `MatchError: target missing expected keys` | `Match` bez `Optional` dla pola opcjonalnego |
| `CheckError … failed check` | warunek `Check` nie przeszedł; ścieżka wskazuje element listy |
| `NameError: name 'X' is not defined` | nazwa spoza biblioteki albo brak `--spec-format python-full` |

## Granice

glom nie sortuje, nie grupuje i nie łączy dwóch dokumentów — tam `jq` (`group_by`, `sort_by`) albo
`duckdb` na JSON. `--debug` i `--inspect` uruchamiają sesję interaktywną i w zadaniu bez terminala
wiszą do limitu czasu; nie używaj ich w automatyzacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glom` · danaco-id-0137 · plik `references/mapowanie-api-i-diagnoza.md`
