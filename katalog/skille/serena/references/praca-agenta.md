# Jak specjalista pracuje w dużym repozytorium przez symbole

## Kolejność (oszczędność kontekstu i trafność)

1. **Mapa** – `scripts/mapa-projektu.py`: symbole wszystkich plików. Kopia projektu `bramka`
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
| zmiana nazwy JEDNEGO symbolu, gdy ta sama nazwa występuje w innych klasach/zakresach | ✔ zmienia tylko ten symbol | ✗ trafia wszystkie (sprawdzone: wzorzec `$X.suma($$$A)` – 5 trafień, z czego 1 to `Raport.suma`; Serena zmieniła 4 wywołania + definicję `Koszyk.suma`, `Raport.suma` nietknięte) |
| import, wywołanie w f-stringu, inny plik | ✔ (`brutto` → `cena_brutto`: 3 pliki, import, wywołanie w f-stringu) | trzeba osobnych wzorców |
| zmiana kształtu wywołań (kolejność/argumenty) w setkach miejsc | ✗ | ✔ codemod |
| zakaz wzorca w CI | ✗ | ✔ reguły |
| „kto używa tej funkcji” | ✔ dokładnie | ~ (składniowo, z fałszywymi trafieniami przy tych samych nazwach) |
| komentarze, napisy, dokumentacja | ✗ (nie zmienia – raportuj `rg -w`) | ✗ (ignoruje) – `rg` |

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
