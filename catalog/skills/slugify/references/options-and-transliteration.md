---
skill: slugify
danaco-id: danaco-id-1106
program: slugify
plik: references/options-and-transliteration.md
temat: "Wszystkie opcje slugify 9.1, transliteracja symboli i alfabetów, wywołanie z Pythona"
---

# Opcje i transliteracja slugify

Kiedy czytać ten plik: gdy tabela opcji w `SKILL.md` nie wystarcza, gdy tytuły zawierają symbole,
waluty, encje HTML albo alfabety inne niż łaciński, albo gdy slug ma powstawać w kodzie Pythona.

## Pełna lista opcji (python-slugify 9.1.2)

| Opcja | Działanie |
|---|---|
| `input_string ...` | tekst; kilka argumentów jest łączonych spacją |
| `--stdin` | tekst ze standardowego wejścia — wszystkie wiersze w jeden slug |
| `--max-length N` | limit długości, 0 = bez limitu |
| `--word-boundary` | przy limicie tnie na granicy słowa |
| `--save-order` | przy limicie zachowuje tylko kolejne słowa od początku |
| `--separator ZNAK` | separator słów, domyślnie `-` |
| `--stopwords S...` | słowa pomijane (porównanie po zamianie na małe litery) |
| `--regex-pattern WZORZEC` | wyrażenie znaków niedozwolonych (zastępowanych separatorem) |
| `--no-lowercase` | bez zamiany na małe litery |
| `--replacements 'A->B'...` | własne zamiany |
| `--replacement-stage both\|pre\|post` | zamiany przed czyszczeniem, po nim albo oba razy |
| `--allow-unicode` | zachowuje litery Unicode zamiast transliteracji |
| `--algorithm legacy\|modern` | algorytm; `legacy` jest domyślny i daje wyniki zgodne z 8.x |
| `--backend auto\|text-unidecode\|unidecode\|anyascii` | biblioteka transliteracji |
| `--no-entities`, `--no-decimal`, `--no-hexadecimal` | bez zamiany encji HTML (`&amp;`, `&#38;`, `&#x26;`) |

## Zachowanie dla trudnych tytułów (sprawdzone 2026-10-10)

| Wejście | Wynik | Uwaga |
|---|---|---|
| `Cena 10% – €5 & więcej` | `cena-10-eur5-wiecej` | `%` i `&` znikają, `€` → `eur` |
| `Ü ß æ ø ł Ł` | `u-ss-ae-o-l-l` | litery łacińskie spoza polskiego |
| `北京` | `bei-jing` (`--backend anyascii`: `beijing`) | inny backend, inny slug |
| `Tom &amp; Jerry` | `tom-jerry` | z `--no-entities`: `tom-amp-jerry` |
| emoji i słowo `Start` | `start` | emoji znika; samo emoji → pusty slug |
| `Kraków Nowa Huta` z `--no-lowercase` | `Krakow-Nowa-Huta` | wielkie litery zostają |
| `plik nazwa.pdf` z `--regex-pattern '[^-a-z0-9_]+' --separator _` | `plik_nazwa_pdf` | kropka też jest niedozwolona |

Wniosek: zmiana backendu albo algorytmu zmienia adresy już opublikowanych stron. W projekcie ustal
je raz i zapisz w kodzie.

## Wywołanie z Pythona

```python
from slugify import slugify
slugify("Cennik usług 2026 – Kraków i okolice", max_length=60, word_boundary=True,
        stopwords=["i", "w"], replacements=[["++", "plusplus"], ["#", "sharp"]])
# 'cennik-uslug-2026-krakow-okolice'
```

Uruchamiaj przez `python-web`; projekt klienta z własnym środowiskiem dostaje `python-slugify`
w swoich zależnościach (`uv add python-slugify`), z przypiętą wersją.

## Slug w generatorach stron

- **zola**: pole `slug = "…"` we frontmatterze TOML ma pierwszeństwo przed nazwą pliku.
- **hugo**: `slug: …` w YAML; adres zależy też od `permalinks` w konfiguracji.
- **astro**: identyfikator wpisu kolekcji pochodzi z nazwy pliku — nazwij plik slugiem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `slugify` · danaco-id-1106 · plik `references/options-and-transliteration.md`
