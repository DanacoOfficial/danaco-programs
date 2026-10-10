---
skill: dokumentacja-offline
danaco-id: danaco-id-1264
program: dokumentacja-offline
plik: references/dodawanie-zrodel.md
temat: "Dodawanie i odświeżanie źródeł: DevDocs, RFC, własne pliki Markdown"
---

## Kiedy czytać ten plik

Gdy `szukaj` nie znajduje dokumentacji potrzebnej biblioteki albo gdy trzeba odświeżyć wydanie.

## Źródła i polecenia

| Potrzeba | Polecenie (jako root, bo indeks jest tylko do odczytu dla kont) |
|---|---|
| lista dostępnych dokumentacji DevDocs | `dokumentacja-offline dostepne react` |
| dodanie dokumentacji DevDocs | `sudo /danaco-nexus/danaco-programs/bin/dokumentacja-offline pobierz laravel~11 symfony~4.1` |
| odświeżenie zainstalowanych, których wydanie DevDocs jest nowsze | `sudo …/dokumentacja-offline aktualizuj` |
| RFC z rfc-editor.org | `sudo …/dokumentacja-offline rfc 9051 8620` (kotwice `section-6.3.2`, `appendix-A`) |
| dokumentacja z repozytorium w Markdown lub MDX | `sudo …/dokumentacja-offline dodaj-markdown <slug> "<Nazwa>" <katalog> --wydanie 2` |

`dodaj-markdown` indeksuje każdy plik `.md`, `.mdx` i `.markdown` w katalogu: tytuł z frontmatter, sekcje z nagłówków `##` i `###`, kotwice
w stylu GitHub. Przed indeksowaniem wybierz katalog z jednym językiem i bez wpisów blogu, bo tłumaczenia mnożą wyniki.

## Zasady

- Dane leżą w `/danaco-nexus/danaco-programs/zasoby/dokumentacja-offline/` (zmienna `DOKUMENTACJA_OFFLINE_DANE` zmienia katalog; własny indeks
  w `$TMPDIR` zakładasz bez roota, ustawiając ją i uruchamiając `pobierz`).
- Ponowne `pobierz` tego samego sluga zastępuje jego strony i hasła.
- Pobieranie ma ponowienia i nie przerywa serii przy błędzie jednego sluga; kod wyjścia 1 oznacza, że któryś się nie udał (wiersz BŁĄD na stderr).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dokumentacja-offline` · danaco-id-1264 · plik `references/dodawanie-zrodel.md`
