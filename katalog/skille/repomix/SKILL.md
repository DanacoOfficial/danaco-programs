---
name: repomix
description: "Pakuje repozytorium albo katalog kodu do jednego pliku (XML, Markdown, JSON albo tekst) gotowego jako kontekst dla modelu językowego (repomix 1.18.1): respektuje .gitignore, pomija node_modules i binaria, liczy tokeny, ma kontrolę --token-budget, zawężanie --include i --ignore, kompresję do sygnatur i podział wyniku na części. Używaj zawsze, gdy model albo inny agent ma dostać cały projekt lub jego moduł naraz (przegląd, refaktoryzacja, pytanie o architekturę, audyt), gdy trzeba przygotować jeden plik z kodem do przekazania dalej albo sprawdzić, czy projekt zmieści się w oknie kontekstu — zamiast ręcznego find i cat."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/repomix, Node.js), offline dla katalogów lokalnych, sieć tylko dla --remote; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0847
  program: repomix
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.18.1"
---

# repomix — repozytorium w jednym pliku dla modelu

repomix przechodzi drzewo, stosuje `.gitignore` (także poza repozytorium git) i własne domyślne
wykluczenia (`node_modules`, `.git`, pliki binarne, katalogi budowania), a potem składa wszystko
w jeden dokument: nagłówek z instrukcją dla modelu, drzewo katalogów i treść każdego pliku.
Wypisuje podsumowanie: liczba plików, tokenów, znaków i największe pliki.

## Kiedy sięgać, a kiedy po inny program

- Cały projekt albo moduł jako jeden kontekst dla modelu lub innego agenta — `repomix`.
- Same liczby (wiersze, języki, złożoność) — `scc`, bez generowania dużego pliku.
- Dwa–trzy pliki do jednego pytania — zwykłe czytanie plików.
- Wyszukiwanie w kodzie bez pakowania — `rg`, dla ogromnych zbiorów `zoekt`.
- Graf zależności modułów — `madge`, `depcruise`, `pydeps`.
- Sekrety przed wysłaniem wyniku na zewnątrz — `gitleaks` albo `trufflehog` (wbudowany skaner
  repomix ich nie wyłapuje, niżej).

## Zasada pierwsza: wynik poza projektem

Bez `-o` repomix zapisuje `repomix-output.xml` w **bieżącym katalogu**, nie w pakowanym — łatwo
zaśmiecić projekt, a kolejny przebieg spakuje poprzedni wynik. Pisz `-o "$TMPDIR/nazwa.xml"` albo
`--stdout`. `--quiet` wycisza pasek postępu i podsumowanie (pełne emoji i kolorów).

```bash przepis
mkdir -p p/src p/node_modules/x
printf 'def dodaj(a, b):\n    return a + b\n' > p/src/util.py
printf 'from util import dodaj\nprint(dodaj(1, 2))\n' > p/src/main.py
printf 'x\n' > p/node_modules/x/i.js && printf '*.log\n' > p/.gitignore && printf 'log\n' > p/debug.log
repomix -o "$PWD/wynik.xml" p | grep -E 'Total (Files|Tokens)'
grep -o '<file path="[^"]*"' wynik.xml | sort
# oczekiwane: Total Files: 3 files
# oczekiwane: <file path="src/util.py"
# oczekiwane: <file path=".gitignore"
```

Weryfikuj zawartość po znacznikach `<file path="…">`, nie po słowach: `.gitignore` sam trafia do
wyniku, więc `grep debug.log` znajdzie tę nazwę, choć pliku nie spakowano. Styl `xml` nie jest
poprawnym XML (tekst przed pierwszym znacznikiem) — nie sprawdzaj go `xmllint`.

### Zawężanie i formaty

```bash przepis
mkdir -p p/src p/docs
printf 'class Kalkulator:\n    def dodaj(self, a, b):\n        return a + b\n' > p/src/k.py
printf '# Opis projektu\n' > p/docs/a.md
repomix --quiet --stdout --include 'src/**' p | grep -c '<file path'
repomix --quiet --stdout --style json -i 'docs/**' p | python3 -c 'import json, sys; print(sorted(json.load(sys.stdin)["files"]))'
repomix --quiet --stdout --output-show-line-numbers p | grep -m1 'def dodaj'
# oczekiwane: 1
# oczekiwane: ['src/k.py']
# oczekiwane: 2:     def dodaj(self, a, b):
```

`--include` i `-i/--ignore` przyjmują globy oddzielone przecinkami. Styl dobieraj pod odbiorcę:
`xml` (domyślny, dobrze czytany przez modele), `markdown` (człowiek), `json` (skrypty — pole
`files` to słownik ścieżka → treść), `plain` (najmniej znaczników). Numery wierszy
(`--output-show-line-numbers`) pozwalają modelowi odwoływać się do `plik:wiersz`.

### Budżet tokenów

```bash przepis
mkdir p && for i in 1 2 3; do head -c 3000 /dev/zero | tr '\0' 'a' | fold -w 60 > p/f$i.txt; done
repomix --quiet --token-budget 50 -o "$PWD/b.xml" p || echo "budzet przekroczony, kod $?"
ls b.xml
# oczekiwane: budzet przekroczony, kod 1
# oczekiwane: b.xml
```

`--token-budget N` kończy się kodem 1 po przekroczeniu limitu, ale plik i tak powstaje — decyduj po
kodzie wyjścia, nie po istnieniu pliku. Za duży wynik: najpierw `--include`/`--ignore` na potrzebny
podzbiór, potem `--compress` (struktura zamiast pełnej treści), na końcu `--split-output 150kb`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-o PLIK`, `--stdout` | plik wynikowy / standardowe wyjście |
| `--style xml\|markdown\|json\|plain` | format |
| `--include`, `-i/--ignore` | tylko te globy / dodatkowe wykluczenia |
| `--no-gitignore`, `--no-default-patterns` | wyłącza `.gitignore` / wbudowane wykluczenia |
| `--compress` | struktura kodu przez Tree-sitter |
| `--remove-comments`, `--remove-empty-lines` | redukcja treści |
| `--token-budget N`, `--token-count-encoding` | kontrola i tokenizer (`o200k_base`, `cl100k_base`) |
| `--top-files-len N`, `--token-count-tree [PRÓG]` | co zajmuje najwięcej tokenów |
| `--split-output ROZMIAR` | wynik w ponumerowanych częściach (`w.1.xml`, `w.2.xml`) |
| `--no-files` | sam nagłówek i drzewo, bez treści plików |
| `--include-diffs`, `--include-logs` | bieżące zmiany i historia commitów |
| `--remote URL`, `--remote-branch` | klon i pakowanie zdalnego repozytorium (sieć) |
| `-c PLIK` | plik konfiguracji zamiast `repomix.config.json` |

## Pułapki

- **Skaner sekretów nie jest kontrolą.** W próbie na 1.18.1 nie zgłosił ani klucza RSA w `klucz.pem`,
  ani tokenu `ghp_…`, ani przykładowego klucza AWS — wszystkie trafiły do wyniku z komunikatem „No suspicious files
  detected”. Przed wysłaniem wyniku poza zaufany krąg przeskanuj katalog programem `gitleaks` albo
  `trufflehog` i wyklucz pliki przez `--ignore '**/*.pem,**/.env*'`.
- `.gitignore` trafia do wyniku jako zwykły plik — gdy zdradza nazwy wrażliwych plików, dodaj
  `--ignore .gitignore`.
- Plik konfiguracji `repomix.config.json` w pakowanym katalogu też jest pakowany.
- Wyniki bywają duże (setki KB–MB): zapisuj do `$TMPDIR` i usuwaj po użyciu (`rm` przenosi do
  kosza); `~` jest zamknięty do zapisu.
- Komunikat o wersji przeglądarkowej na końcu podsumowania to reklama programu, nie błąd.

## Pliki paczki

- `references/style-json-i-wzorce.md` — czytaj, gdy wynik ma być przetwarzany skryptem (struktura
  stylu `json`), gdy pilnujesz okna kontekstu kontrolą tokenów, dzielisz duże repozytorium albo
  wybierasz redukcję treści.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `repomix` · danaco-id-0847 · plik `SKILL.md`
