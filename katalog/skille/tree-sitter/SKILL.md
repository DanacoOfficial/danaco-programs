---
name: tree-sitter
description: "tree-sitter CLI 0.25 tworzy, testuje i odpytuje gramatyki składniowe (parsery przyrostowe): generate z grammar.js, parse do drzewa składni z kodem wyjścia przy błędzie, test korpusowy, query z zapytaniem .scm, highlight i tags po rejestracji w tree-sitter.json, build do biblioteki lub WASM. Na serwerze nie ma gotowych gramatyk dla CLI. Używaj zawsze, gdy trzeba zbudować parser własnego formatu (DSL, konfiguracja klienta, stary format danych), napisać lub zdebugować zapytanie .scm, sprawdzić drzewo składni, gdy pada „gramatyka tree-sitter”, „grammar.js”, „zapytanie .scm”, „węzeł ERROR”. Wyszukiwanie wzorców w kodzie popularnych języków to ast-grep, diff strukturalny difft."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0899
  program: tree-sitter
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.25.9"
---

# tree-sitter

CLI tree-sitter jest narzędziem do budowania gramatyk, nie gotowym parserem wielu języków: zaczyna
bez żadnej gramatyki, a Ty dostarczasz `grammar.js`. Gotowe gramatyki popularnych języków ma
`ast-grep` (wyszukiwanie i przepisywanie) oraz `difft` (diff), a z Pythona — pakiety
`tree-sitter-<język>` z PyPI (`references/gramatyka-i-zapytania.md`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tree-sitter` → pakiet systemowy, wersja 0.25.9 |
| gramatyki | brak zarejestrowanych (`dump-languages` pusty) |
| konfiguracja | `$XDG_CONFIG_HOME/tree-sitter/config.json` (`parser-directories`, motyw kolorów); w pracy ustaw `XDG_CONFIG_HOME` na katalog zadania |
| czasy | `generate` małej gramatyki 40 ms, parsowanie tysiące bajtów na milisekundę |
| `tree-sitter init` | kreator wymaga terminala („IO error: not a terminal”) — pliki gramatyki pisz sam |

Kiedy co innego: wzorce w kodzie Pythona, JS, Go, Rusta — `ast-grep`; różnice między wersjami
pliku — `difft`; JSON, YAML, XML, CSV — `jq`, `yq`, `xmllint`; symbole dużego repozytorium —
`serena` albo indeks SCIP.

## Przepisy

Przepisy budują gramatykę `kv` (format `klucz=wartość` z komentarzami `#`) skryptem
`scripts/gramatyka-kv.sh`: `grammar.js`, `tree-sitter.json` z polem `metadata`,
`queries/highlights.scm`, test korpusowy i `przyklad.kv`.

### Generowanie parsera i drzewo składni

```bash przepis
export XDG_CONFIG_HOME="$PWD/cfg"
bash "$SKILL_DIR/scripts/gramatyka-kv.sh" kv > /dev/null && cd kv
tree-sitter generate 2>/dev/null && ls src/parser.c
tree-sitter parse przyklad.kv 2>/dev/null | head -4
# oczekiwane: src/parser.c
# oczekiwane: (plik [0, 0] - [2, 0]
# oczekiwane: klucz: (klucz [0, 0] - [0, 13])
```

Drzewo pokazuje węzły nazwane i pola (`klucz:`); literały z `grammar.js` (`'='`, `'\n'`) są
węzłami anonimowymi i w wydruku nie występują. Ostrzeżenie „You have not configured any parser
directories” przy `parse` i `query` jest niegroźne.

### Testy korpusowe

```bash przepis
export XDG_CONFIG_HOME="$PWD/cfg"
bash "$SKILL_DIR/scripts/gramatyka-kv.sh" kv > /dev/null && cd kv && tree-sitter generate 2>/dev/null
tree-sitter test 2>/dev/null | grep -o -E 'Komentarz między wpisami|success percentage: 100.00%'
# oczekiwane: Komentarz między wpisami
# oczekiwane: success percentage: 100.00%
```

Plik `test/corpus/*.txt`: nagłówek między liniami `===`, kod, linia `---`, oczekiwane drzewo
w notacji S. Testuj też przypadki błędne, priorytety i pustą treść.

### Zapytanie .scm

```bash przepis
export XDG_CONFIG_HOME="$PWD/cfg"
bash "$SKILL_DIR/scripts/gramatyka-kv.sh" kv > /dev/null && cd kv && tree-sitter generate 2>/dev/null
printf '((klucz) @k (#eq? @k "port"))\n' > port.scm
tree-sitter query port.scm przyklad.kv 2>/dev/null | grep -o 'text: `port`'
tree-sitter query queries/highlights.scm przyklad.kv 2>/dev/null | grep -c 'capture:'
# oczekiwane: text: `port`
# oczekiwane: 4
```

`query` to najszybszy sposób debugowania zapytania, zanim trafi do `highlight`, `tags` albo
`ast-grep`. Ściągawka składni: `references/gramatyka-i-zapytania.md`.

### Błąd składni: węzeł ERROR i kod wyjścia

```bash przepis
export XDG_CONFIG_HOME="$PWD/cfg"
bash "$SKILL_DIR/scripts/gramatyka-kv.sh" kv > /dev/null && cd kv && tree-sitter generate 2>/dev/null
printf 'zly wiersz\n' > z.kv
tree-sitter parse z.kv > wynik.txt 2>/dev/null || echo "kod=$?"
tail -1 wynik.txt | grep -o '(ERROR \[0, 0\] - \[0, 10\])'
# oczekiwane: kod=1
# oczekiwane: (ERROR [0, 0] - [0, 10])
```

tree-sitter zawsze buduje drzewo — błędne fragmenty dostają węzeł `ERROR`, brakujące tokeny
`MISSING`. Kod wyjścia `parse` jest gotową kontrolą „plik poprawny według gramatyki”.

### Podświetlanie po rejestracji gramatyki

```bash przepis
export XDG_CONFIG_HOME="$PWD/cfg"
bash "$SKILL_DIR/scripts/gramatyka-kv.sh" tree-sitter-kv > /dev/null
tree-sitter init-config > /dev/null 2>&1
python3 -c "import json,sys; p='cfg/tree-sitter/config.json'; c=json.load(open(p)); c['parser-directories']=[sys.argv[1]]; json.dump(c, open(p,'w'))" "$PWD"
cd tree-sitter-kv && tree-sitter generate 2>/dev/null
tree-sitter dump-languages 2>/dev/null | grep -o 'scope: source.kv'
tree-sitter highlight przyklad.kv 2>/dev/null | head -1 | cat -v | grep -o '38;5;124mnazwa_klienta'
# oczekiwane: scope: source.kv
# oczekiwane: 38;5;124mnazwa_klienta
```

`parse` i `query` działają w katalogu gramatyki bez rejestracji, a `highlight` i `tags` szukają
języka po rozszerzeniu w gramatykach z `parser-directories` — bez tego kończą się „No language
found for path”. `tree-sitter.json` bez `"metadata": {"version": …}` daje przy `generate` błąd
„missing field 'metadata'”, a bez samego pliku — parser w starszym ABI 14 z ostrzeżeniem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `IO error: not a terminal` | `tree-sitter init` jest interaktywne | napisz `grammar.js` i `tree-sitter.json` sam (`scripts/gramatyka-kv.sh` jako wzór) |
| `No language found for path` przy `highlight` | gramatyka niezarejestrowana | `parser-directories` w `config.json` obejmuje katalog `tree-sitter-<nazwa>` |
| `missing field 'metadata'` | niepełny `tree-sitter.json` | `"metadata": {"version": "0.1.0"}` |
| `Unresolved conflict for symbol sequence` | reguła rekurencyjna bez priorytetu | `prec.left(N, …)`, `prec.right(N, …)` |
| słowo kluczowe zlewa się z identyfikatorem | brak `word` | `word: $ => $.identyfikator` |
| narzędzie przetwarza błędny plik jak poprawny | nie sprawdza `ERROR`/`MISSING` | kod wyjścia `parse` albo `has_error` w wiązaniach |
| konfiguracja miesza się między zadaniami | wspólny `~/.config` | `XDG_CONFIG_HOME` w katalogu zadania |

## Pliki paczki

- `scripts/gramatyka-kv.sh` — kompletna mała gramatyka (pola, `extras`, komentarze, manifest,
  zapytanie, test korpusowy); kopiuj jako wzór nowej gramatyki zamiast `tree-sitter init`.
- `references/gramatyka-i-zapytania.md` — czytaj przy projektowaniu reguł (priorytety, pola,
  `extras`, `word`), pisaniu zapytań `.scm` i analizie prawdziwego kodu Pythona przez
  py-tree-sitter.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tree-sitter` · danaco-id-0899 · plik `SKILL.md`
