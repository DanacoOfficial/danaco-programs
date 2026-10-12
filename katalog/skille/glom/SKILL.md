---
name: glom
description: "Wyciąga i przebudowuje zagnieżdżony JSON jedną deklaratywną specyfikacją (glom 25.12.0, CLI biblioteki Pythona): ścieżki z kropkami i indeksami list, mapowanie list, nowy słownik wynikowy, wartości domyślne (Coalesce), filtr (SKIP) i agregacja (sum, len) w trybie --spec-format python-full, --scalar do skryptów. Sięgaj po ten skill, gdy trzeba przemapować odpowiedź API na płaski słownik, zebrać pole z listy zagnieżdżonych obiektów, odczytać jedną głęboką wartość z dokładnym komunikatem o brakującym poziomie albo zapisać mapowanie API na model jako jedną specyfikację. Proste filtry i CSV to jq, szukanie ścieżki w nieznanym JSON to gron, YAML to yq."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0137
  program: glom
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "25.12.0"
---

# glom

Polecenie `glom` to CLI biblioteki glom 25.12.0 ze środowiska Pythona Semgrepa
(`/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python`). Specyfikacja opisuje
kształt wyniku: napis to ścieżka, krotka to kolejne kroki, lista to „dla każdego elementu”, słownik
to nowy obiekt.

## Kiedy glom, a kiedy inny program

| Zadanie | Program |
|---|---|
| mapowanie zagnieżdżonego JSON na nowy słownik, jedna specyfikacja jako dokumentacja mapowania | `glom` |
| filtr, selekcja, suma, eksport do CSV w potoku powłoki | `jq` |
| „gdzie w tym JSON jest pole X” | `gron` |
| YAML (glom nie ma tu PyYAML) i edycja konfiguracji | `yq` |
| logika z więcej niż trzema lambdami | zwykły skrypt Pythona |

## Składnia i tryby specyfikacji

```bash
glom [--target-file PLIK] [--spec-format python|python-full|json] [--indent N] [--scalar] SPEC
```

- Dane: stdin albo `--target-file`. Drugi argument pozycyjny to **tekst danych**, nie nazwa pliku —
  `glom spec plik.json` kończy się `JSONDecodeError`.
- Flagi przed specyfikacją; po niej CLI zgłasza `too many arguments`.
- `--spec-format python` (domyślny) przyjmuje tylko literały: napisy, krotki, listy, słowniki.
- `--spec-format python-full` wykonuje wyrażenie Pythona z dostępem do `Coalesce`, `SKIP`, `T`,
  `sum`, `len`, `lambda` — tu robisz wartości domyślne, filtry i agregacje.
- Wyjście JSON ma znaki spoza ASCII jako `Ł` (`Łódź` → `"Łódź"`); do czytania
  przepuść przez `jq .` albo użyj `--scalar` dla pojedynczej wartości.
- `--scalar` wypisuje gołą wartość **bez końca wiersza** — w pętli dopisz `; echo`.
- Brak klucza: `PathAccessError: could not access 'telefon', part 1 of Path('klient', 'telefon')`,
  kod 1; komunikat wskazuje poziom ścieżki, który zawiódł.

## Przepisy

### Pole z każdego elementu listy

```bash przepis
cat > d.json <<'JSON'
{"pozycje":[{"produkt":{"nazwa":"Krzesło"},"ilosc":2},{"produkt":{"nazwa":"Stół"},"ilosc":3}]}
JSON
glom --indent 0 --target-file d.json '("pozycje", ["produkt.nazwa"])' | jq -c .
# oczekiwane: ["Krzesło","Stół"]
```

### Nowy słownik z odpowiedzi API

```bash przepis
cat > api.json <<'JSON'
{"klient":{"nazwa":"Łódzka Sp. z o.o.","adresy":[{"miasto":"Łódź","kod":"90-001"},{"miasto":"Kraków"}]}}
JSON
glom --indent 0 --target-file api.json '{"firma": "klient.nazwa", "miasta": ("klient.adresy", ["miasto"])}' | jq -c .
# oczekiwane: {"firma":"Łódzka Sp. z o.o.","miasta":["Łódź","Kraków"]}
```

### Wartość domyślna, filtr i suma (python-full)

```bash przepis
cat > d.json <<'JSON'
{"klient":{"adresy":[{"kod":"90-001"},{}]},"pozycje":[{"n":"A","ilosc":2},{"n":"B","ilosc":3}]}
JSON
glom --spec-format python-full --indent 0 --target-file d.json '("klient.adresy", [Coalesce("kod", default=None)])'
glom --spec-format python-full --scalar --target-file d.json '("pozycje", ["ilosc"], sum)'; echo
glom --spec-format python-full --indent 0 --target-file d.json '("pozycje", [lambda p: p if p["ilosc"] > 2 else SKIP], ["n"])'
# oczekiwane: ["90-001", null]
# oczekiwane: 5
# oczekiwane: ["B"]
```

### Pojedyncza wartość w skrypcie i brakujący klucz

```bash przepis
echo '{"klient":{"adresy":[{"miasto":"Łódź"}]}}' > k.json
miasto=$(glom --scalar --target-file k.json 'klient.adresy.0.miasto'); echo "miasto=$miasto"
glom --target-file k.json 'klient.telefon' 2> blad.txt || echo "kod=$?"
tail -1 blad.txt
echo '{"a":{"b":1}}' | glom --scalar a.b; echo
# oczekiwane: miasto=Łódź
# oczekiwane: kod=1
# oczekiwane: could not access 'telefon', part 1 of Path('klient', 'telefon')
# oczekiwane: 1
```

### Mapowanie z pliku i filtr elementów

```bash przepis
cat > d.json <<'JSON'
{"zamowienie":{"id":7,"pozycje":[{"sku":"A1","ilosc":2},{"sku":"B2","ilosc":0},{"sku":"C3","ilosc":5}]}}
JSON
cat > mapowanie.py <<'PY'
{"id": "zamowienie.id", "telefon": Coalesce("zamowienie.telefon", default=None),
 "aktywne": ("zamowienie.pozycje", [lambda p: p if p["ilosc"] > 0 else SKIP], ["sku"])}
PY
glom --spec-format python-full --spec-file mapowanie.py --target-file d.json --indent 0 | jq -c .
# oczekiwane: {"aktywne":["A1","C3"],"id":7,"telefon":null}
```

### Wszystkie błędne pola naraz

```bash przepis
echo '{"zamowienie":{"id":7,"klient":{"nazwa":"Alfa"}}}' > k.json
echo '{"id": "zamowienie.id", "tel": "zamowienie.klient.telefon", "nazwa": "zamowienie.klient.nazwa", "nip": "zamowienie.klient.nip"}' > s.py
/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python $SKILL_DIR/scripts/pola-bledow.py s.py k.json || echo "kod=$?"
# oczekiwane: OK     id = 7
# oczekiwane: BŁĄD   tel
# oczekiwane: BŁĄD   nip
# oczekiwane: kod=1
```

## Pliki paczki

- `references/skladnia-specyfikacji.md` — pełna składnia: `T`, `Coalesce`, `SKIP`, `Iter`, `Flatten`, `Merge`, `Match`, `Check`, `Assign`; sięgnij, gdy ścieżki i `[…]` nie wystarczają.
- `references/mapowanie-api-i-diagnoza.md` — mapowanie API jako plik specyfikacji, odczyt komunikatów błędów, granice glom; sięgnij przy długim mapowaniu albo błędzie ścieżki.
- `references/diagnostyka-i-formaty.md` — `--debug`, `--inspect` (debugger), `--target-format python`, indeksy w specyfikacji, lista na wejściu, błędy wejścia; sięgnij, gdy ścieżka z indeksem lub wejście nie działa.
- `scripts/pola-bledow.py` — sprawdza każde pole specyfikacji osobno i wypisuje wszystkie błędne naraz (glom zatrzymuje się na pierwszym).

- `scripts/ndjson-glom.py` — to samo mapowanie dla każdego wiersza pliku JSON Lines, z numerem błędnego wiersza i kodem wyjścia.
### Mapowanie dla każdego wiersza JSON Lines

```bash przepis
printf '{"k":{"n":"Łódź"}}\n{"k":{}}\n{"k":{"n":"Gdańsk"}}\n' > z.jsonl
/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python -I "$SKILL_DIR/scripts/ndjson-glom.py" '{"miasto":"k.n"}' z.jsonl --pomijaj-bledy 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: {"miasto": "Łódź"}
# oczekiwane: {"miasto": "Gdańsk"}
# oczekiwane: kod=1
# oczekiwane: wiersz 2
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `JSONDecodeError` przy `glom spec plik.json` | drugi argument to tekst danych | `--target-file plik.json` albo stdin |
| `too many arguments` | flaga po specyfikacji | flagi przed specyfikacją |
| `PathAccessError … 'Coalesce(…)'` | domyślny `--spec-format python` traktuje wyrażenie jak ścieżkę | `--spec-format python-full` |
| `Ł` zamiast `Ł` | wyjście JSON w ASCII | `\| jq .` albo `--scalar` |
| wartości sklejone w jednym wierszu | `--scalar` bez końca wiersza | `; echo` po wywołaniu |
| wynik filtra to `true` zamiast elementu | `lambda p: warunek or SKIP` zwraca `bool` | `lambda p: p if warunek else SKIP` |
| `No YAML package found` | brak PyYAML w środowisku | najpierw `yq -o json` |

Pola obowiązkowe zostaw bez `default`, żeby brak dał błąd z dokładną ścieżką; `Coalesce(…, default=None)`
tylko dla pól naprawdę opcjonalnych — inaczej braki w danych przechodzą po cichu jako `null`.
`--spec-format python-full` wykonuje dowolny kod Pythona: specyfikacja nigdy nie może pochodzić
z danych od klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glom` · danaco-id-0137 · plik `SKILL.md`
