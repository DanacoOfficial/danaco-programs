---
skill: glom
danaco-id: danaco-id-0137
program: glom
plik: references/skladnia-specyfikacji.md
temat: "Pełna składnia specyfikacji glom: ścieżki, krotki, listy, słowniki, T, Coalesce, SKIP, Iter, Flatten, Merge, Sum, Match, Check, Assign, Delete"
---

# Składnia specyfikacji

## Kiedy czytać ten plik

Gdy podstawowe ścieżki i `[…]` nie wystarczają: potrzebujesz filtra, wartości domyślnej, spłaszczenia,
walidacji kształtu albo zmiany danych. Wszystkie przykłady uruchomiono na tym samym `d.json`
(`zamowienie` z `id`, `klient{nazwa,nip}` i `pozycje[{sku,ilosc,cena,tagi?}]`, trzecia pozycja bez `tagi`)
z `--spec-format python-full`.

## Cztery formy podstawowe

| Specyfikacja | Znaczenie | Wynik na przykładzie |
|---|---|---|
| `"zamowienie.klient.nip"` | ścieżka z kropkami; liczba to indeks listy, `-1` ostatni element | `"123"` |
| `("zamowienie.pozycje", "sku")` | krotka: kolejne kroki, wynik poprzedniego jest wejściem następnego | błąd — `pozycje` to lista, `sku` nie ma w niej sensu |
| `("zamowienie.pozycje", ["sku"])` | lista w środku krotki: ten krok wykonaj dla każdego elementu | `["A1","B2","C3"]` |
| `{"s": "sku", "n": "ilosc"}` | słownik: nowy obiekt, wartości to podspecyfikacje | `{"s":"A1","n":2}` |

Krok może być też funkcją (`len`, `str.lower`, `lambda p: …`) — dostaje bieżącą wartość:
`("zamowienie.pozycje", [("sku", str.lower)])` → `["a1","b2","c3"]`.

## T — wyrażenia na bieżącej wartości

`T["sku"]`, `T.lower()`, `T[0]["sku"]` budują wyrażenie bez lambdy.
`("zamowienie.pozycje", [T["sku"].lower()])` → `["a1","b2","c3"]`.
`{T["sku"]: T["ilosc"]}` w `[…]` z `Merge()` składa słownik sku → ilość:
`("zamowienie.pozycje", [{T["sku"]: T["ilosc"]}], Merge())` → `{"A1":2,"B2":0,"C3":5}`.

Nie używaj `T` w wyrażeniu iteracyjnym Pythona (`{… for p in T}`) — obiekt jest nieskończenie iterowalny
i polecenie wisi bez końca.

## Braki: Coalesce i SKIP

| Cel | Zapis | Wynik |
|---|---|---|
| pole opcjonalne z domyślną | `[Coalesce("tagi", default=[])]` | `[["x","y"],[],[]]` |
| pole opcjonalne, pominąć element | `[Coalesce("tagi", default=SKIP)]` | `[["x","y"],[]]` (brak elementu trzeciego) |
| traktuj pustą listę jak brak | `[Coalesce("tagi", skip=[], default=None)]` | `[["x","y"],null,null]` |
| zagnieżdżony krok z domyślną | `[Coalesce(("tagi", len), default=0)]` | `[2,0,0]` |
| pierwsza dostępna ścieżka | `Coalesce("zamowienie.nic", "zamowienie.id")` | `7` |

`("tagi", len)` bez `Coalesce` zawiedzie na elemencie bez `tagi` — `KeyError('tagi')` w komunikacie.

## Filtr elementów

`lambda p: p["ilosc"] > 0 or SKIP` **nie filtruje** — zwraca `True` zamiast elementu i dalszy krok dostaje
`bool`. Poprawnie funkcja zwraca element albo `SKIP`:

```
("zamowienie.pozycje", [lambda p: p if p["ilosc"] > 0 else SKIP], [{"s": "sku"}])
→ [{"s":"A1"},{"s":"C3"}]
```

Alternatywa strumieniowa: `Iter().filter(lambda p: p["ilosc"] > 0).map("sku").all()` → `["A1","C3"]`.
`Iter("sku").all()` to lista pól bez budowania listy w nawiasach.

## Agregacje i spłaszczanie

| Zapis | Wynik |
|---|---|
| `("zamowienie.pozycje", ["ilosc"], sum)` | `7` |
| `("zamowienie.pozycje", ["ilosc"], Sum())` | `7` (też działa na iteratorze) |
| `("zamowienie.pozycje", [Coalesce("tagi", default=[])], Flatten())` | `["x","y"]` |
| `("zamowienie.pozycje", Fold(T, init=int, op=lambda a, b: a + b["ilosc"]))` | `7` |
| `("zamowienie", {"k": "klient.nazwa", "n": ("pozycje", len)})` | `{"k":"Łódzka","n":3}` |
| `{"id": "zamowienie.id", "razem": ("zamowienie.pozycje", [lambda p: p["ilosc"] * p["cena"]], sum)}` | `{"id":7,"razem":26.0}` |

## Stałe i odniesienia

`Literal(5)` i `Val(1)` wstawiają stałą (zwykła liczba w słowniku byłaby ścieżką).
`Spec("zamowienie.id")` jawnie oznacza ścieżkę. `Path("zamowienie","pozycje",0,"sku")` zbiera kroki
bez parsowania kropek — użyj, gdy klucz zawiera kropkę.
`Let(q="ilosc")` zapamiętuje wartość w zmiennej `S["q"]`, ale zasięg zmiennej obejmuje tylko
krok, w którym ją ustawiono; wyświetlenie `S` kończy się błędem serializacji (`ChainMap`).

## Walidacja kształtu

`Match` opisuje oczekiwany kształt, `Optional` klucz niewymagany, `Check` sprawdza warunek na wycinku.

```
("zamowienie.pozycje.2", Match({"sku": str, "ilosc": int, "cena": float, Optional("tagi"): list}))
→ {"cena":1.0,"ilosc":5,"sku":"C3"}
```

Ten sam `Match` bez `Optional` kończy się `MatchError: target missing expected keys: 'tagi'`.
`Check("ilosc", validate=lambda x: x > 0)` zwraca wartość albo `CheckError … failed check` — wskazuje
ścieżkę elementu, np. `['zamowienie.pozycje.1']`. `Or(Check(…), "id")` daje wartość zapasową.

## Zmiana danych

`Assign("zamowienie.id", 99)` i `Delete("zamowienie.klient.nip")` zmieniają obiekt w pamięci i zwracają go;
polecenie CLI nie zapisuje zmian do pliku. Do edycji pliku użyj `jq` albo skryptu Pythona.

## Nieznane nazwy

W `--spec-format python-full` dostępne są nazwy biblioteki glom: `A`, `And`, `Assign`, `Auto`, `Call`,
`Check`, `Coalesce`, `Delete`, `Fill`, `Flatten`, `Fold`, `Inspect`, `Invoke`, `Iter`, `Let`, `Literal`,
`M`, `Match`, `Merge`, `Not`, `Optional`, `Or`, `Path`, `Pipe`, `Ref`, `Regex`, `Required`, `S`, `SKIP`,
`Spec`, `Sum`, `Switch`, `T`, `Val`. `Group` nie istnieje w tej wersji (`NameError`). Błąd składni
w specyfikacji kończy się śladem Pythona — czytaj ostatni wiersz.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glom` · danaco-id-0137 · plik `references/skladnia-specyfikacji.md`
