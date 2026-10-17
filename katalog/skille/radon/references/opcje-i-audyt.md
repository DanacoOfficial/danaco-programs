---
skill: radon
danaco-id: danaco-id-0844
program: radon
plik: references/opcje-i-audyt.md
temat: "Opcje cc, mi, raw i hal, formaty wyniku, blokada pogorszeń, opis wyniku w audycie, wydajność"
---

# Opcje radon i praca audytowa

## Kiedy czytać ten plik

Sięgnij tu, gdy potrzebujesz opcji spoza przepisów `SKILL.md`, raportu w Markdown, XML lub Code
Climate, blokady pogorszeń na starym kodzie, analizy tylko zmienionych plików albo wzoru opisu wyniku
w audycie jakości.

## Opcje `radon cc`

| Opcja | Znaczenie |
|---|---|
| `-n, --min R` / `-x, --max R` | tylko rangi od R / do R |
| `-s, --show-complexity` | liczba obok rangi (`E (34)`) |
| `-a, --average` / `--total-average` | średnia z wyświetlonych / ze wszystkich bloków |
| `-o, --order SCORE\|LINES\|ALPHA` | kolejność bloków |
| `-e, --exclude GLOB` / `-i, --ignore GLOB` | pomijanie plików / katalogów (po przecinku) |
| `--no-assert`, `--show-closures` | bez kary za `assert` / funkcje zagnieżdżone |
| `-j`, `--md`, `--xml` (CCM), `--codeclimate` | formaty |
| `-O, --output-file PLIK` | zapis do pliku |
| `--include-ipynb`, `--ipynb-cells` | notatniki (wymagają `nbformat`, którego środowisko radon nie ma) |

Litery bloków: `F` funkcja, `M` metoda, `C` klasa (ranga klasy z jej metod). JSON:
`{plik: [{type, rank, complexity, name, lineno, endline, col_offset, closures, …}]}`, dla pliku
z błędem `{plik: {"error": "…"}}`.

## Pozostałe polecenia

- `radon mi` — `-n/-x` (A–C), `-s` (wartość), `-m` (napisy wielowierszowe nie są komentarzami),
  `--sort`, `-j`.
- `radon raw` — `-s` (podsumowanie), `-j`; pola `LOC`, `LLOC`, `SLOC`, `Comments`, `Multi`, `Blank`,
  odsetki `C % L`, `C % S`.
- `radon hal` — `-f` (osobno funkcje najwyższego poziomu), `-j`; pola `vocabulary`, `length`,
  `volume`, `difficulty`, `effort`, `time`, `bugs`. Przydatne do porównań w obrębie projektu.

Format Code Climate zgłasza tylko bloki z rangą powyżej A.

## Blokada pogorszeń zamiast twardego progu

```bash
radon cc -j src/ | python3 -c "import json,sys; [print(f\"{b['name']}\t{b['complexity']}\") for v in json.load(sys.stdin).values() if isinstance(v, list) for b in v]" | sort > "$TMPDIR/cc-baza.tsv"
# po zmianach to samo do cc-teraz.tsv, potem:
join -t $'\t' "$TMPDIR/cc-baza.tsv" "$TMPDIR/cc-teraz.tsv" | awk -F'\t' '$3 > $2 {print "wzrost:", $1, $2, "->", $3}'
```

## Tylko zmienione pliki

```bash
git diff --name-only --diff-filter=AM origin/main -- '*.py' | xargs -r radon cc -s -n C
git diff --name-only --diff-filter=AM origin/main -- '*.py' | xargs -r radon mi -s
```

## Wydajność (pomiary z 29.09.2026)

| Zakres | `cc` | `mi` |
|---|---|---|
| moduł `danaco-quality-check` (2717 wierszy) | 0,06 s | — |
| biblioteka standardowa (1037 plików) | 2,2–3,3 s | 1 min 54 s |

## Wzór opisu wyniku w audycie (moduł `danaco-quality-check`)

| Obserwacja | Liczba z radon | Znaczenie |
|---|---|---|
| średnia złożoność | B (7,74) ze 146 bloków | zdrowy poziom dla narzędzia CLI |
| bloki E/F | 5 (`analizuj` 57, `Python.uruchom` 48, `JS.uruchom` 40) | kandydaci do rozbicia na kroki |
| pliki MI rangi C | 1 (`jezyk_python.py`, 8,26) | zmiany tylko z testami |
| komentarze | 3% wierszy | warto opisać reguły w złożonych funkcjach |

Podawaj narzędzie i skalę („radon cc, ranga E = 31–40”), 3–5 najgorszych miejsc z plikiem i wierszem
oraz pokrycie testami tych miejsc: złożona funkcja bez testów to ryzyko, dobrze przetestowana — dług
do zaplanowania.

Techniki obniżania złożoności: słownik zamiast łańcucha `elif`, wczesny `return` zamiast zagnieżdżeń,
wydzielenie warunku do funkcji nazwanej regułą biznesową, jedno rozgałęzienie zamiast powtórzonych
warunków.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `radon` · danaco-id-0844 · plik `references/opcje-i-audyt.md`
