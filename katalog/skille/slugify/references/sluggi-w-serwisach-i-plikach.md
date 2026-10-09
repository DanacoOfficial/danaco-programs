---
skill: slugify
danaco-id: danaco-id-1106
program: slugify
plik: references/sluggi-w-serwisach-i-plikach.md
temat: "Slugi w praktyce: adresy artykułów w generatorach stron, nazwy plików, hurtowe generowanie z listy tytułów, kontrola unikalności"
---

# Slugi w serwisach i plikach

## Kiedy czytać ten plik

Czytaj go, gdy generujesz adresy dla wielu artykułów jednocześnie, gdy slug ma trafić do generatora stron
(`hugo`, `zola`), gdy z tytułów trzeba zrobić nazwy plików albo gdy sprawdzasz, czy w serwisie nie ma kolizji.

## Hurtowe generowanie z listy tytułów

Plik `tytuly.txt` (jeden tytuł w wierszu):

```bash
while IFS= read -r tytul; do
  printf '%s\t%s\n' "$(slugify --max-length 60 --word-boundary -- "$tytul")" "$tytul"
done < tytuly.txt > slugi.tsv
```

Wynik `slugi.tsv` ma dwie kolumny: slug i tytuł. Separator `--` chroni tytuły zaczynające się od myślnika.

## Kontrola unikalności

```bash
cut -f1 slugi.tsv | sort | uniq -d
```

Polecenie wypisuje slugi występujące więcej niż raz. Pusta lista oznacza brak kolizji. Dla każdej kolizji
rozstrzygnij odróżnik (patrz `references/opcje-i-zachowanie-slugify.md`).

## Generatory stron

`hugo` i `zola` mają własne mechanizmy tworzenia adresów z tytułów, ale pozwalają ustawić slug ręcznie w
nagłówku treści. Gdy adres ma być pod kontrolą, wygeneruj slug `slugify` i wpisz go w nagłówku treści (pole
`slug`). Slug raz opublikowany zmieniaj ostrożnie: zmiana adresu wymaga przekierowania ze starego.

## Nazwy plików

Slug nadaje się na nazwę pliku: małe litery ASCII, łączniki, brak spacji. Przykład: tytuł „Cennik usług 2026”
daje `cennik-uslug-2026`, a nazwa pliku `cennik-uslug-2026.md`. Przy nazwach plików obowiązuje standard
nazewnictwa serwera: po polsku bez polskich znaków, małe litery i myślniki, z nazwy ma wynikać rola pliku, bez
numerów wersji i przyrostków kopii.

## Długość i jakość sluga

| Cecha | Zalecenie |
|---|---|
| długość | do 60 znaków (`--max-length 60 --word-boundary`) |
| liczba słów | 3 do 6 |
| spójniki | pomiń (`--stopwords`) |
| daty | unikaj, bo się dezaktualizują |
| unikalność | sprawdź w całym serwisie |

## Przykłady

| Tytuł | Polecenie | Slug |
|---|---|---|
| `Zażółć gęślą jaźń` | `slugify 'Zażółć gęślą jaźń'` | `zazolc-gesla-jazn` |
| `Cennik usług 2026 – Kraków i okolice` | `slugify --max-length 60 --word-boundary 'Cennik usług 2026 – Kraków i okolice'` | `cennik-uslug-2026-krakow-i-okolice` |
| to samo ze stopwords | `slugify --max-length 40 --word-boundary --stopwords i w z na -- 'Cennik usług 2026 – Kraków i okolice'` | `cennik-uslug-2026-krakow-okolice` |

## Środowisko

Polecenie `slugify` pochodzi z `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/slugify` (zależność pośrednia
środowiska głosu). Może zniknąć albo zmienić wersję przy przebudowie tego środowiska. Dla stałych skryptów
rozważ własny skrypt z biblioteką `python-slugify` w środowisku projektu.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty slug dla tytułu z samych symboli | symbole usuwane | ręczny slug |
| dwa artykuły mają ten sam adres | kolizja sluga | odróżnik lub liczba |
| zmieniony adres opublikowanego artykułu | ponowne generowanie sluga | przekierowanie i zachowanie starego sluga |
| polskie litery w nazwie pliku | slug nie użyty | `slugify` na tytule |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `slugify` · danaco-id-1106 · plik `references/sluggi-w-serwisach-i-plikach.md`
