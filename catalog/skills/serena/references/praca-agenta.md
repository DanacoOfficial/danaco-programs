---
skill: serena
danaco-id: danaco-id-0876
program: serena
plik: references/praca-agenta.md
temat: "Kolejność pracy przez symbole, Serena kontra ast-grep, sprawdzone przykłady"
---

# Jak specjalista pracuje w dużym repozytorium przez symbole

Kiedy czytać ten plik: przed pracą w dużym nieznanym repozytorium i przed zmianą nazwy, gdy trzeba zdecydować, czy wystarczy wzorzec składniowy (ast-grep), czy potrzebny jest serwer języka.

## Kolejność (oszczędność kontekstu i trafność)

1. **Mapa** – `scripts/mapa-projektu.py`: symbole wszystkich plików. Kopia projektu `danaco-quality-check`
   (13 plików, 2797 wierszy, 126 199 B źródeł) → mapa 4656 znaków, 181 symboli w 2,5 s – ~27× mniej
   tekstu niż przeczytanie plików.
2. **Lokalizacja** – `find_symbol` (`name_path_pattern`: `main`, `Klasa/metoda`, `include_body:
   false`) – 0,11 s po rozgrzaniu; potem ciało TYLKO potrzebnego symbolu (`include_body: true`).
3. **Zasięg zmiany** – `find_referencing_symbols` (kto woła, z fragmentem kodu wokół) zanim cokolwiek
   zmienisz; to jest lista plików do testów.
4. **Edycja symboliczna** – `rename_symbol`, `replace_symbol_body`, `insert_after_symbol`,
   `safe_delete_symbol` (odmawia, gdy symbol jest używany) zamiast edycji wierszy.
5. **Kontrola** – `get_diagnostics_for_file` zmienionych plików, `git diff`, testy
   (`scripts/zmien-nazwe.sh` robi to w jednym kroku).

## LSP (Serena) a wzorzec składniowy (ast-grep) – kiedy co

| Zadanie | Serena (semantyka) | ast-grep (składnia) |
|---|---|---|
| zmiana nazwy JEDNEGO symbolu, gdy ta sama nazwa występuje w innych klasach/zakresach | tak: zmienia tylko ten symbol | nie trafia wszystkie (sprawdzone: wzorzec `$X.suma($$$A)` – 5 trafień, z czego 1 to `Raport.suma`; Serena zmieniła 4 wywołania + definicję `Koszyk.suma`, `Raport.suma` nietknięte) |
| import, wywołanie w f-stringu, inny plik | tak: (`brutto` → `cena_brutto`: 3 pliki, import, wywołanie w f-stringu) | trzeba osobnych wzorców |
| zmiana kształtu wywołań (kolejność/argumenty) w setkach miejsc | nie | tak: codemod |
| zakaz wzorca w CI | nie | tak: reguły |
| „kto używa tej funkcji” | tak: dokładnie | ~ (składniowo, z fałszywymi trafieniami przy tych samych nazwach) |
| komentarze, napisy, dokumentacja | nie (nie zmienia – raportuj `rg -w`) | nie (ignoruje) – `rg` |

## Dobre praktyki

- Repozytorium git, czyste drzewo; jedna operacja symboliczna = jeden commit.
- `serena project create --language … --index … < /dev/null` w skryptach (bez terminala pytanie
  o języki kończy się `Aborted!`).
- Schemat argumentów z `--schemat` (`scripts/serena-cli.py`) – nazwy różnią się między narzędziami
  (`name_path` vs `name_path_pattern`).
- Wiele zapytań → jedna sesja (`serena-cli.py` z kilkoma parami albo `--wsad`); start serwera ~1 s,
  pierwsze zapytanie rozgrzewa serwer języka (Pyright ~2 s).
- `.serena/project.yml` i `memories/` – wersjonuj; `cache/` – nie.
- Po zmianie nazwy przejrzyj wystąpienia tekstowe – to albo komentarze/dokumentacja do ręcznej
  poprawy, albo INNE symbole o tej samej nazwie (te mają zostać).

## Sprawdzone przykłady (02.10.2026)

### Przykład 1: zmiana nazwy funkcji w całym projekcie Python (z kontrolą)

Projekt `sklep` (5 plików: `ceny.py`, `koszyk.py`, `faktura.py`, testy; git, 2 testy zielone).
```bash
serena project create --language python --index --log-level WARNING . < /dev/null    # 1,86 s, python=5
bash $SKILL_DIR/scripts/zmien-nazwe.sh . sklep/ceny.py brutto cena_brutto "python3 -m pytest -q -p no:cacheprovider"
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

### Przykład 2: zmiana nazwy METODY, gdy inna klasa ma metodę o tej samej nazwie

`Koszyk.suma(kod_rabatowy)` → `Koszyk.wartosc(...)`; w tym samym projekcie `Raport.suma()` ma zostać.

Wzorzec składniowy: `ast-grep run -l py -p '$X.suma($$$A)'` → **5 trafień** (4 × `Koszyk`, 1 × `r.suma()`
na obiekcie `Raport`) – codemod składniowy zepsułby `Raport`.

Serena:
```bash
bash $SKILL_DIR/scripts/zmien-nazwe.sh . sklep/koszyk.py Koszyk/suma wartosc "python3 -m pytest -q -p no:cacheprovider"
```
`Successfully renamed 'Koszyk/suma' to 'wartosc' (3 changes applied)` – 3 pliki: definicja,
`k.suma()`/`k.suma("LATO10")` w `podsumowanie()`, dwa wywołania w teście; `Raport.suma` i `r.suma()`
nietknięte (skrypt wypisał je jako „inne symbole o tej samej nazwie”), diagnostyka czysta, 3 testy OK.

**Wniosek:** gdy nazwa nie jest unikalna, zmiana nazwy to zadanie dla serwera języka (typy), nie dla
wzorca. ast-grep zostaje do zmian kształtu wywołań i reguł.

### Przykład 3: orientacja w nieznanym repozytorium – mapa symboli

Kopia projektu `danaco-quality-check` (narzędzie kontroli jakości, 13 plików Pythona, 2797 wierszy, 126 199 B):
```bash
serena project create --language python --index --log-level WARNING . < /dev/null      # 2,63 s
python3 $SKILL_DIR/scripts/mapa-projektu.py . -o mapa.md
python3 $SKILL_DIR/scripts/serena-cli.py . --czas find_symbol '{"name_path_pattern": "main", "include_body": false}'
```
Mapa: 181 symboli w 2,5 s, 4656 znaków (np. `kontrola/jezyk_go.py`: `wykryj`, klasa `Go` z metodami
`_pakiety`, `uruchom`, `_profil`, `_jakosc`, `_mutacje`, `_wydmuszki`). `find_symbol main` – 0,11 s
po starcie serwera (1,5 s): `kontrola/glowny.py`, wiersze 68–136.

**Wartość:** agent wie, gdzie co jest, po przeczytaniu ~4% objętości kodu, i czyta potem tylko ciało
`main` (68 wierszy) zamiast całego `glowny.py`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `serena` · danaco-id-0876 · plik `references/praca-agenta.md`
