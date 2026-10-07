# Dodatkowe polecenia npm szablonu Evidence — potwierdzone odczytem `package.json`

Uzupełnienie do `raporty-danych-statyczne/SKILL.md`. Pełna zawartość `package.json` wygenerowanego
przez `evidence-nowy` (SKILL.md, przepis 1):

```json
{
  "name": "evidence-szablon-danaco",
  "scripts": {
    "build": "evidence build",
    "build:strict": "evidence build:strict",
    "dev": "evidence dev --open /",
    "test": "evidence build",
    "sources": "evidence sources",
    "sources:strict": "evidence sources --strict",
    "preview": "evidence preview"
  },
  "dependencies": {
    "@evidence-dev/core-components": "^5.4.2",
    "@evidence-dev/csv": "^1.0.16",
    "@evidence-dev/duckdb": "^2.0.1",
    "@evidence-dev/evidence": "^40.1.8",
    "@evidence-dev/postgres": "^1.0.10",
    "@evidence-dev/sqlite": "^2.0.9"
  }
}
```

## `sources:strict` — wariant strict dla etapu przetwarzania źródeł

Analogicznie do `build:strict` (SKILL.md, przepisy 3 i 9), istnieje też `npm run sources:strict`
(`evidence sources --strict`) — **nie testowany osobno w tej partii**, ale skoro `build:strict` na
tym szablonie nie zaostrzał kontroli błędów zapytań SQL (przepis 9, potwierdzone), rozsądnie jest
**nie zakładać** automatycznie, że `sources:strict` zachowa się inaczej wobec analogicznej klasy
błędów — zweryfikuj bezpośrednio na docelowym projekcie przed poleganiem na nim jako bramce CI.

## `npm run dev` — alternatywna nazwa dla trybu podglądu na żywo

`"dev": "evidence dev --open /"` w `package.json` — inna nazwa niż `preview` (SKILL.md, sekcja 6),
ale **ten sam** mechanizm co `observable preview` (SKILL.md, przepis 7) dla drugiego narzędzia:
serwer podglądu z automatycznym przeładowaniem przy zmianie plików źródłowych/stron. Flaga
`--open /` (wbudowana w skrypt npm domyślnego szablonu) automatycznie otworzyłaby przeglądarkę na
stronie głównej — na serwerze bezokiennym bez przeglądarki ta flaga jest nieszkodliwa (próba
otwarcia po prostu nie znajdzie przeglądarki do uruchomienia), sam serwer HTTP nadal wystartuje
poprawnie.

## Wersje pakietów potwierdzone w tym środowisku

Rdzeń Evidence: `@evidence-dev/evidence` `^40.1.8`; cztery konektory źródeł danych (SKILL.md,
przepis 11) w wersjach `csv@^1.0.16`, `duckdb@^2.0.1`, `postgres@^1.0.10`, `sqlite@^2.0.9` — wszystkie
zainstalowane automatycznie przy scaffoldingu (SKILL.md, przepis 1, „added 942 packages"), gotowe
do użycia bez dodatkowej instalacji dla tych czterech najpopularniejszych typów źródeł.

## README.md szablonu: alternatywna ścieżka startowa przez VS Code

Wygenerowany `README.md` opisuje też **alternatywną** ścieżkę pracy — rozszerzenie VS Code
(`Evidence.evidence-vscode`) z paletą poleceń (`Evidence: New Evidence Project`) i przyciskiem
„Start Evidence" w pasku stanu edytora. Ta ścieżka **wymaga graficznego edytora VS Code**, poza
zakresem pracy bezokiennej agenta Nexusa na tym serwerze — CLI (`evidence-nowy` + `npm run
sources`/`build`, SKILL.md przepisy 1-3) pozostaje jedyną, w pełni zweryfikowaną ścieżką w tym
środowisku.
