---
name: slugify
description: "Zamienia tytuł albo dowolny tekst na slug do adresu URL lub nazwy pliku (python-slugify 9.1 w środowisku python-web): małe litery ASCII, bez polskich znaków, słowa łączone łącznikiem, limit długości z cięciem na granicy słowa, pomijane słowa, własne zamiany typu C++ na cplusplus. Używaj zawsze, gdy zadanie brzmi: zrób adres strony z tytułu, nazwij plik bez polskich znaków i spacji, wygeneruj slugi dla listy artykułów, sprawdź kolizje adresów, slug do nagłówka treści w hugo, zola albo astro, także gdy użytkownik nie wymienia slugify."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1106
  program: slugify
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "python-slugify 9.1.2"
---

# slugify — slug z tytułu

`slugify` to polecenie biblioteki python-slugify 9.1.2 ze środowiska `python-web`
(`/danaco-nexus/danaco-programs/web/python-web/srodowisko/bin/slugify`). Transliteruje tekst do ASCII
(`Zażółć gęślą jaźń` → `zazolc-gesla-jazn`), zamienia wszystko poza literami i cyframi na łącznik
i zwraca jeden wiersz. Ta sama funkcja jest dostępna w Pythonie: `python-web -c "from slugify import slugify"`.

## Kiedy slugify, a kiedy inny program

- **slugify** — adres artykułu, kategorii albo produktu; nazwa pliku z tytułu; slug do pola `slug`
  we frontmatterze generatora stron.
- **python-web** ze skryptem `$SKILL_DIR/scripts/slugi-z-listy.py` — setki tytułów naraz z kontrolą
  kolizji (jedno uruchomienie interpretera zamiast setek procesów).
- **python-tekst-pl** — normalizacja i lematyzacja tekstu do analizy; slug nie zachowuje znaczenia słów.
- **typograf**, **typografia-pl** — poprawianie samego tytułu (cudzysłowy, półpauzy) przed publikacją.

## Zasady pracy

1. **Adresy zawsze z `--max-length 60 --word-boundary`.** Bez limitu slug ma długość tytułu, a sam
   `--max-length` tnie słowo w połowie.
2. **Tekst po `--`.** `--stopwords` przyjmuje wiele wartości i zjada następne słowa jako kolejne
   pomijane słowa — wynik jest pusty. Tekst zaczynający się od myślnika bez `--` daje błąd argparse
   (kod 2).
3. **Symbole znikają, więc różne tytuły dają ten sam slug.** `C++` i `C#` → `c`; emoji → pusty
   wynik. Gdy tytuły zawierają symbole, podaj własne zamiany `--replacements '++->plusplus' '#->sharp'`
   i zawsze sprawdzaj kolizje w całym serwisie.
4. **`--stdin` skleja wszystkie wiersze w jeden slug.** Listę tytułów przetwarzaj pętlą albo skryptem
   paczki, nie przez `--stdin`.
5. **Opublikowanego sluga nie generuj ponownie.** Zmiana tytułu nie może zmienić adresu; zapisz slug
   we frontmatterze, a przy koniecznej zmianie dodaj przekierowanie.

## Przepisy

Slug z polskiego tytułu z limitem i granicą słowa:

```bash przepis
slugify 'Zażółć gęślą jaźń'
slugify --max-length 30 --word-boundary 'Cennik usług 2026 – Kraków i okolice'
# oczekiwane: zazolc-gesla-jazn
# oczekiwane: cennik-uslug-2026-krakow-i
```

Pomijane słowa wymagają `--` przed tekstem, inaczej wynik jest pusty:

```bash przepis
echo "z separatorem: $(slugify --stopwords i w z na -- 'Kraków i okolice')"
echo "bez separatora: [$(slugify --stopwords i w 'Kraków i okolice')]"
# oczekiwane: z separatorem: krakow-okolice
# oczekiwane: bez separatora: []
```

Kolizja symboli i jej rozwiązanie własnymi zamianami:

```bash przepis
echo "domyślnie: $(slugify 'C++') $(slugify 'C#')"
echo "z zamianami: $(slugify --replacements '++->plusplus' '#->sharp' -- 'C++') $(slugify --replacements '++->plusplus' '#->sharp' -- 'C#')"
# oczekiwane: domyślnie: c c
# oczekiwane: z zamianami: cplusplus csharp
```

Lista tytułów do mapy slug → tytuł z rozstrzygnięciem kolizji i wykryciem pustych slugów (kod 1):

```bash przepis
printf '%s\n' 'Kraków i okolice' 'Kraków i okolice' 'Oferta 2026' > tytuly.txt
python-web "$SKILL_DIR/scripts/slugi-z-listy.py" tytuly.txt > slugi.tsv
cut -f1 slugi.tsv
printf '\xf0\x9f\x9a\x80\n' | python-web "$SKILL_DIR/scripts/slugi-z-listy.py" - 2>&1 || echo "kod $?"
# oczekiwane: krakow-i-okolice-2
# oczekiwane: oferta-2026
# oczekiwane: kod 1
```

Nazwa pliku z podkreślnikiem i zachowaniem kropki rozszerzenia:

```bash przepis
echo "$(slugify --separator _ 'Raport kwartalny Q3 2026').pdf"
slugify --stdin <<< $'Pierwszy wiersz\nDrugi wiersz'
# oczekiwane: raport_kwartalny_q3_2026.pdf
# oczekiwane: pierwszy-wiersz-drugi-wiersz
```

## Opcje używane na co dzień

| Opcja | Działanie |
|---|---|
| `--max-length N` | limit znaków (0 = bez limitu) |
| `--word-boundary` | cięcie na granicy słowa przy limicie |
| `--stopwords S...` | słowa pomijane; tekst po `--` |
| `--separator ZNAK` | separator zamiast łącznika (`_` do nazw plików) |
| `--replacements 'A->B'...` | własne zamiany przed czyszczeniem (`'&->i'`, `'%->procent'`) |
| `--no-lowercase` | zachowanie wielkości liter |
| `--allow-unicode` | zachowanie liter spoza ASCII (`zażółć-gęślą-jaźń`) |
| `--no-entities` | encje HTML bez zamiany (`&amp;` → `amp`) |

Pełny opis opcji, transliteracji i zachowania z symbolami: `references/options-and-transliteration.md`.

## Pułapki

- Waluty i litery obce są transliterowane, nie usuwane: `€5` → `eur5`, `ß` → `ss`, `ł` → `l`;
  chińskie znaki dają sylaby (`bei-jing`). Wynik dla nietypowych tytułów zawsze przeczytaj.
- `--save-order` z limitem zwraca tylko początkowe słowa, które mieszczą się w limicie, często
  krótszy slug niż bez tej opcji.
- Pełny slug zależy od wersji biblioteki (`--algorithm legacy` jest domyślny); w kodzie aplikacji
  przypnij wersję python-slugify, żeby adresy nie zmieniły się po aktualizacji.

## Weryfikacja wyniku

Każdy slug pasuje do wzorca `^[a-z0-9]+(-[a-z0-9]+)*$` (albo z wybranym separatorem), mieści się
w limicie, `cut -f1 slugi.tsv | sort | uniq -d` jest puste, a pusty slug został nadany ręcznie.

## Pliki paczki

- `scripts/slugi-z-listy.py` — mapa slug → tytuł z listy tytułów (`python-web`), kolizje
  rozstrzygane przyrostkiem `-2`, opcja `--zajete` z już opublikowanymi slugami; użyj przy każdej
  liście dłuższej niż kilka tytułów.
- `references/options-and-transliteration.md` — czytaj, gdy dobierasz opcje spoza tabeli, tytuły mają
  symbole, waluty albo alfabety inne niż łaciński, albo wołasz funkcję z kodu Pythona.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `slugify` · danaco-id-1106 · plik `SKILL.md`
