---
skill: gopls
danaco-id: danaco-id-0724
program: gopls
plik: references/zaawansowane.md
temat: "Pełna lista poleceń gopls, refaktoryzacja codeaction, codelens, tagi budowania, go.work, serwer MCP i wydajność"
---

# gopls — polecenia zaawansowane

## Kiedy czytać ten plik

Gdy potrzebujesz refaktoryzacji innej niż zmiana nazwy (wydzielenie funkcji, wypełnienie struktury,
usunięcie parametru), pracujesz w projekcie z tagami budowania albo kilkoma modułami, albo podłączasz
gopls do agenta przez MCP.

## Polecenia

| Polecenie | Działanie |
|---|---|
| `check [-severity=hint\|info\|warning\|error] plik` | diagnostyka (domyślnie od `warning`); z `hint` podpowiedzi modernizacji, np. `interface{} can be replaced by any` |
| `definition poz` | deklaracja i komentarz dokumentacyjny |
| `references poz` | użycia w module, z testami |
| `implementation poz` | typy implementujące interfejs albo interfejsy typu |
| `call_hierarchy poz` | kto wywołuje (`caller[i]`) i kogo wywołuje (`callee[i]`) |
| `highlight poz`, `prepare_rename poz` | wystąpienia w pliku; czy zmiana nazwy jest możliwa |
| `signature poz` | sygnatura; pozycja na nazwie albo nawiasie |
| `symbols plik`, `workspace_symbol ZAPYTANIE` | spis pliku; dopasowanie przybliżone w module |
| `rename [-l\|-d\|-w\|-preserve] poz NOWA` | zmiana nazwy we wszystkich plikach |
| `format`, `imports [-l\|-d\|-w]` | gofmt i porządek importów |
| `codeaction [-kind=…] [-title=…] [-exec] [-d\|-w] plik[:zakres]` | lista i wykonanie akcji |
| `codelens [-exec] plik[:wiersz] ["run test"]` | soczewki, np. uruchomienie testu |
| `stats [-anon]` | JSON ze statystykami workspace'u (zapełnia też pamięć) |
| `mcp [-mcp.listen=adres]` | serwer MCP na stdin albo pod adresem |
| `serve`, `-listen=…`, `-remote=…` | serwer LSP |

## Refaktoryzacja codeaction

```bash
gopls codeaction b.go                                           # lista akcji: quickfix, source.organizeImports…
gopls codeaction -kind=refactor.extract suma.go:5:2-7:3         # co można wydzielić z zakresu
gopls codeaction -kind=refactor.extract.function -exec -diff suma.go:5:2-7:3
```

Wydzielenie pętli sumującej utworzyło `newFunction(a []int, s int) int` i wywołanie `s = newFunction(a, s)`;
potem nadaj nazwę przez `gopls rename`. Inne rodzaje: `refactor.extract.variable`, `refactor.extract.constant`,
`refactor.inline.call`, `refactor.rewrite.fillStruct`, `refactor.rewrite.invertIf`,
`refactor.rewrite.removeUnusedParam`.

## Uruchomienie testu przez codelens

```bash
gopls codelens main_test.go                        # main_test.go:5: "run test" [gopls.run_tests]
gopls codelens -exec main_test.go:5 "run test"     # Info: all tests passed
```

W CI zostań przy `go test`.

## Tagi budowania i kilka modułów

- Plik z `//go:build integracja` jest niewidoczny, dopóki tag nie trafi do `GOFLAGS`:
  `GOFLAGS=-tags=integracja gopls references main.go:8:6`. Przed `rename -w` w projekcie z tagami sprawdź
  `rename -d` z każdym zestawem tagów.
- Moduły zależne lokalnie łączy `go work init ./lib ./app`; bez `go.work` `references` z `lib` nie widzi
  użyć w `app`. Workspace to katalog z najbliższym `go.work` albo `go.mod`.

## Pozycja bez ręcznego liczenia kolumn

```bash
poz=$(gopls workspace_symbol Powitanie | awk '$2=="Powitanie" && $3=="Function" {sub(/-[0-9]+$/,"",$1); print $1; exit}')
gopls references "$poz"
off=$(grep -bo 'func Powitanie' main.go | cut -d: -f1)
gopls references "main.go:#$((off+5))"
```

Przesunięcie w bajtach jest odporne na tabulatory i znaki wielobajtowe.

## Serwer MCP

`gopls mcp` w katalogu modułu udostępnia narzędzia:

| Narzędzie | Argumenty |
|---|---|
| `go_workspace` | brak |
| `go_search` | `query` |
| `go_file_context` | `file` |
| `go_package_api` | `packagePaths` |
| `go_symbol_references` | `file`, `symbol` |
| `go_rename_symbol` | `file`, `symbol`, `new_name` |
| `go_diagnostics` | `files` (opcjonalnie) |
| `go_vulncheck` | `dir`, `pattern` (opcjonalnie) |

MCP podaje wiersze od 0 (definicja z wiersza 8 to „line 7”), CLI od 1.

## Wydajność

- Mały moduł: `symbols`, `references`, `implementation` 0,1 s; `check`, `definition`, `call_hierarchy` około 1 s
  (pierwsze wywołanie po zimnym starcie kilka sekund).
- Biblioteka standardowa: `references` dla `fmt.Sprintf` 1357 pozycji w około 5 s i 330–430 MB RAM.
- Demon `-listen`/`-remote` nie przyspiesza CLI; przy wielu zapytaniach użyj `gopls mcp` albo `gopls serve`.
- `gopls stats -anon` na start zapełnia pamięć podręczną i daje dane do zgłoszenia błędu bez ścieżek.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gopls` · danaco-id-0724 · plik `references/zaawansowane.md`
