---
skill: find
danaco-id: danaco-id-0269
program: find
plik: references/kryteria-i-wyrazenia.md
temat: "Kryteria find: nazwa, typ, czas, rozmiar, regex; operatory, kolejność wyrażeń, -prune, -exec, -printf"
---

# Kryteria i wyrażenia `find`

## Kiedy czytać ten plik

Czytaj go, gdy budujesz złożone wyrażenie `find` (kilka kryteriów, wykluczenie katalogów), gdy `find -name`
niczego nie znajduje, gdy znak `+` albo `-` przy czasie lub rozmiarze daje nieoczekiwany wynik albo gdy
wybierasz między `-exec ... \;` i `-exec ... +`.

## Budowa polecenia

```text
find [punkt_startu...] [wyrażenie]
```

Wyrażenie składa się z testów (kryteria), akcji (co zrobić z trafieniem) i operatorów. Gdy nie ma żadnej
akcji, `find` wypisuje trafienia (`-print`). Testy zawsze stawiaj przed akcją.

## Opcje i testy

| Opcja | Do czego |
|---|---|
| `-name wzorzec`, `-iname` | nazwa (glob, nie regex); `-iname` bez rozróżniania wielkości liter |
| `-type f`, `-type d`, `-type l` | plik, katalog, dowiązanie symboliczne |
| `-maxdepth N`, `-mindepth N` | granice głębokości; `-maxdepth 1` to tylko bezpośrednia zawartość |
| `-mtime ±N`, `-mmin ±N` | czas modyfikacji w dniach i minutach |
| `-newer plik` | zmodyfikowane później niż wskazany plik |
| `-newermt 'data'` | zmodyfikowane później niż podana data |
| `-size ±N[ckMG]` | rozmiar; `c` bajty, `k` KiB, `M` MiB, `G` GiB |
| `-empty` | puste pliki i katalogi |
| `-regex`, `-iregex` | dopasowanie całej ścieżki wyrażeniem regularnym |
| `-regextype posix-extended` | składnia ERE dla `-regex` |
| `! test`, `-not test` | negacja |
| `-o` | alternatywa (lub); wymaga nawiasów `\( ... \)` |

## Znaki plus i minus

Przy `-mtime`, `-mmin` i `-size` znak ma znaczenie:

| Zapis | Znaczenie |
|---|---|
| `-mtime +5` | zmodyfikowane wcześniej niż 5 dni temu (starsze) |
| `-mtime -5` | zmodyfikowane w ciągu ostatnich 5 dni (młodsze) |
| `-mmin -90` | w ciągu ostatnich 90 minut |
| `-size +50k` | większe niż 50 KiB |
| `-size -100c` | mniejsze niż 100 bajtów |

Zawsze sprawdź zapis na przykładzie. Bez sufiksu rozmiar liczony jest w blokach 512-bajtowych, co rzadko jest
zamiarem; podawaj jednostkę jawnie. Dla jednostki `k` rozmiar zaokrągla się w górę do pełnych KiB, więc
`-size -1k` oznacza tylko pliki puste. Do małych plików użyj bajtów (`-size -100c`).

## Wielkość liter

`-name` rozróżnia wielkość liter. `find drzewo -name "*.TXT"` nie znajdzie plików `.txt`. To pierwsza rzecz do
sprawdzenia, gdy `find -name` niczego nie zwraca, mimo że pliki istnieją. Użyj `-iname`.

## Pomijanie katalogów: -prune

```bash
find drzewo \( -name .git -o -name node_modules \) -prune -o -type f -print
```

`-prune` odcina całe poddrzewo z przeszukiwania: `find` w ogóle nie schodzi do `.git` i `node_modules`.
Kolejność jest ważna: warunek wykluczenia w nawiasach, potem `-prune`, potem `-o`, potem właściwy test i
`-print`. Odwrotna kolejność (najpierw `-print`) wypisze pliki, a dopiero potem odetnie poddrzewo, czyli
nie odetnie nic sensownego. Na dużym drzewie różnica względem filtrowania po fakcie
(`-not -path '*/.git/*'`, które nadal schodzi w `.git`) bywa rzędu wielkości w czasie.

## Łączenie warunków

Warunki obok siebie łączą się domyślnie przez AND. Alternatywa (`-o`) wymaga nawiasów, żeby pierwszeństwo
było jednoznaczne:

```bash
find drzewo -type f ! -name "*.txt"
find drzewo/a -type f -name "*.txt" -size +0c
```

## Akcje

| Akcja | Działanie |
|---|---|
| `-print` | wypisz ścieżkę (domyślna) |
| `-print0` | wypisz ścieżki oddzielone znakiem NUL |
| `-printf format` | własny format: `%s` rozmiar, `%p` ścieżka, `%T@` czas |
| `-exec program {} \;` | uruchom program osobno dla każdego pliku |
| `-exec program {} +` | uruchom program raz dla grupy plików |
| `-delete` | usuń trafienia, trwale |

`-exec ... {} +` grupuje argumenty jak `xargs`, więc uruchamia mniej procesów. Test na czterech plikach: forma
`\;` uruchomiła program 4 razy, forma `+` jeden raz z czterema argumentami. Ograniczenie formy `+`: program musi
przyjmować wiele plików w jednym wywołaniu; jeśli musi dostać jeden plik, zostań przy `\;`.

## Własny format wyjścia

```bash
find drzewo -type f -printf '%s\t%p\n' | sort -rn | head -5
```

Wynik to pięć największych plików: rozmiar, tabulator i ścieżka. Tabulator ułatwia dalsze cięcie narzędziami
`awk` i `cut`.

## Regex

`-regex` dopasowuje całą ścieżkę (od punktu startu), nie samą nazwę:

```bash
find drzewo -regextype posix-extended -regex '.*/(plik1|duzy)\.txt'
```

Ustawiaj `-regextype posix-extended`, gdy wzorzec ma być zrozumiały dla osoby znającej `grep -E`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `find` · danaco-id-0269 · plik `references/kryteria-i-wyrazenia.md`
