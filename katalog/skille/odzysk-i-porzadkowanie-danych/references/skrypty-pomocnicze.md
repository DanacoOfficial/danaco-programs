# Skrypty pomocnicze i dodatkowe wzorce

## Bezpieczne usuwanie duplikatów z listy czkawka_cli (zachowaj jeden egzemplarz)

`czkawka_cli dup` w formacie JSON zwartym (`-C wynik.json`) daje strukturę **potwierdzoną
bezpośrednią inspekcją** rzeczywistego wyniku na tym serwerze: słownik, gdzie **klucz to rozmiar
pliku w bajtach** (jako tekst), a wartość to lista grup duplikatów tego rozmiaru, każda grupa to
lista obiektów z polami `path`/`modified_date`/`size`/`hash`:

```json
{
  "5000": [
    [
      {"path": "/.../pliki/a.txt", "modified_date": 1790599513, "size": 5000, "hash": "e31542..."},
      {"path": "/.../pliki/b.txt", "modified_date": 1790599513, "size": 5000, "hash": "e31542..."}
    ]
  ]
}
```

Skrypt do usunięcia wszystkich kopii **poza pierwszą** w każdej grupie (zgodny z tą **rzeczywistą**,
nie zgadywaną, strukturą):

```python
import json, os

dane = json.load(open("wynik.json"))
for rozmiar, grupy in dane.items():
    for grupa in grupy:
        pliki = [wpis["path"] for wpis in grupa]
        for do_usuniecia in pliki[1:]:          # zachowaj pliki[0], usuń resztę
            print("USUWAM:", do_usuniecia)
            # os.remove(do_usuniecia)           # odkomentuj dopiero po przejrzeniu listy
```

**Zawsze uruchom najpierw z samym `print`, bez `os.remove`**, i pokaż listę do zatwierdzenia —
`os.remove` kasuje od razu, z pominięciem kosza /danaco-nexus/danaco-trash — zamiast tego używaj
`plan_usuniecia.py` (plan z `rm --`, czyli przez kosz; patrz SKILL.md, sekcja 2).

## Zamiennik czkawka_cli big w jednej linii (POSIX, zawsze działa)

```
find katalog -type f -printf '%s\t%p\n' | sort -rn | head -20 | numfmt --field=1 --to=iec
```

Trzy niezależne, zawsze dostępne narzędzia systemowe (`find`, `sort`, `numfmt`) dają dokładnie ten
sam wynik, co `czkawka_cli big -d D -f wynik.txt -W` (działa — wyniki tylko do pliku; wcześniejsza teza o
awarii była błędna) na tym
serwerze — `numfmt --to=iec` na końcu tylko formatuje surowe bajty do czytelnej postaci (KiB/MiB/
GiB) w pierwszej kolumnie.

## Porównanie dwóch drzew katalogów pod kątem duplikatów między nimi (nie wewnątrz jednego)

Nazwa flagi z `czkawka_cli dup --help` to **`--reference-directories`** (nie `--reference-folders`
— literówka łatwa do popełnienia po angielskiej dokumentacji projektu). **Potwierdzone testem: w
wersji 10.0.0 na tym serwerze ta flaga też kończy się cichym kodem wyjścia 11**, tak samo jak
`big`/`empty-files`/`-x` (patrz główny plik SKILL.md, przepis 11) — nie polegaj na niej. Zamiennik
w pełni przetestowany i działający:

```
find katalog_stary -type f -exec sha256sum {} \; | cut -d' ' -f1 | sort > sumy_stare.txt
find katalog_nowy  -type f -exec sha256sum {} \; | sort > sumy_nowe_pelne.txt
comm -12 sumy_stare.txt <(cut -d' ' -f1 sumy_nowe_pelne.txt | sort) > wspolne_sumy.txt
grep -Ff wspolne_sumy.txt sumy_nowe_pelne.txt
```

Dwuetapowe porównanie przez `sha256sum`+`comm` daje dokładnie ten sam wynik funkcjonalny, jaki
daje flaga `-r`/`--reference-directories` (działa — patrz SKILL.md): listę plików w
`katalog_nowy`, których zawartość już istnieje gdzieś w `katalog_stary`.

## readpst: eksport samych kontaktów do vCard

```
mkdir -p kontakty-eksport
readpst -c v -o kontakty-eksport archiwum.pst
ls kontakty-eksport/*.vcf | wc -l
```

Tryb `-c v` (vCard) eksportuje **wyłącznie** książkę adresową z archiwum PST, pomijając pocztę —
szybszy niż pełne rozpakowanie, gdy klient potrzebuje tylko listy kontaktów (np. do zaimportowania
do `khard`, patrz skill `kalendarz-i-kontakty-caldav`).

## Weryfikacja integralności dużego archiwum przed transferem

```
sha256sum archiwum-klienta.pst > suma-oryginalna.txt
# ... transfer pliku do katalogu roboczego zadania ...
sha256sum -c suma-oryginalna.txt
```

Przy plikach wielogigabajtowych transferowanych przez sieć/pośrednika zawsze warto potwierdzić
sumę kontrolną **przed** długotrwałym rozpakowywaniem `readpst` — błąd „Error opening File”
(przepis 6 głównego pliku) może w rzeczywistości oznaczać uszkodzony podczas transferu plik, nie
problem z samym narzędziem; suma kontrolna od razu rozstrzyga, która to sytuacja.

## Łączenie z parallel przy wielu małych archiwach PST naraz

```
ls *.pst | parallel -j2 'mkdir -p wyniki-{.} && readpst -S -o wyniki-{.} {}'
```

Gdy klient przekazuje osobne archiwum PST na każdego pracownika (typowy scenariusz przy migracji
całej firmy), `parallel` (skill `shell-potoki-rownolegle`) rozdziela rozpakowywanie wielu
niezależnych plików PST na dostępne rdzenie — `-j2` (a nie wszystkie rdzenie) jest tu rozsądnym
kompromisem, bo `readpst` samo w sobie już potrafi używać kilku wątków przez własną flagę `-j`,
więc zagnieżdżanie dwóch poziomów równoległości wymaga świadomego podziału budżetu CPU między nie.

## czkawka_cli: różnica między trybem tekstowym a JSON przy dużych wynikach

Dla partii z tysiącami znalezionych duplikatów format tekstowy (`-f wynik.txt`) jest czytelny dla
człowieka, ale trudny do dalszego przetworzenia programowego (wymaga parsowania wcięć i nagłówków
grup). Format JSON zwarty (`-C wynik.json`) daje strukturę gotową do wczytania `json.load()` bez
żadnego własnego parsera — przy każdym zadaniu, gdzie agent ma **dalej przetwarzać** wynik (nie
tylko pokazać go użytkownikowi), wybieraj `-C`/`-p` zamiast `-f` od razu, zamiast pisać potem
kruchy parser formatu tekstowego.
