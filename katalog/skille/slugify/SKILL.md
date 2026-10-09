---
name: slugify
description: "slugify (python-slugify 9.1, środowisko dzwiek/glos) zamienia tekst na slug: małe litery ASCII bez polskich znaków, słowa połączone łącznikiem (Zażółć gęślą jaźń daje zazolc-gesla-jazn); opcje: limit długości z przycięciem na granicy słowa, lista pomijanych słów, własny separator. Sięgaj po ten skill przy zleceniach: adres URL (slug) z tytułu artykułu, nazwa pliku bez polskich znaków i spacji, hurtowe generowanie sluggów z listy tytułów, kontrola kolizji adresów, slug dla hugo albo zola. Normalizacja i lematyzacja polskiego tekstu do analizy to python-tekst-pl. Polecenie może zniknąć przy przebudowie środowiska głosu."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program slugify (python-slugify): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1106
  program: slugify
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "python-slugify 9.1"
---

# slugify

Skill programu `slugify`: slug z tekstu do adresów i nazw plików. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `slugify`

`slugify` (python-slugify 9.1) zamienia dowolny tekst na slug: małe litery ASCII, bez polskich znaków, słowa
połączone łącznikiem. Slug nadaje się do adresu URL strony i do nazwy pliku.

Co robi `slugify`:

- usuwa polskie znaki diakrytyczne (`Zażółć gęślą jaźń` daje `zazolc-gesla-jazn`),
- zamienia spacje i znaki interpunkcyjne na łączniki,
- ogranicza długość (`--max-length`) z przycięciem na granicy słowa (`--word-boundary`),
- pomija wskazane słowa (`--stopwords`),
- używa własnego separatora (`--separator`).

Czego `slugify` nie robi:

- nie sprawdza unikalności sluga w serwisie (to zadanie wywołującego),
- nie normalizuje ani nie lematyzuje tekstu do analizy (to `python-tekst-pl`),
- nie zachowuje znaków spoza ASCII (usuwa emoji i symbole waluty).

## 2. Kiedy użyć `slugify`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| adres URL (slug) z tytułu artykułu | `slugify` |
| nazwa pliku bez polskich znaków i spacji | `slugify` |
| hurtowe generowanie sluggów z listy tytułów | pętla z `slugify` |
| normalizacja i lematyzacja tekstu do analizy | `python-tekst-pl` |
| adresy w generatorze stron | `hugo`, `zola` (ręczny slug w nagłówku) |
| pisownia i typografia tekstu | `hunspell`, `typograf` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `slugify` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/slugify` |
| źródło | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/slugify` (zależność pośrednia środowiska głosu) |
| wersja | python-slugify 9.1 |
| dziedzina w rejestrze | web |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `slugify 'Zażółć gęślą jaźń'` zwraca `zazolc-gesla-jazn` |
| powiązane programy | `python-tekst-pl`, `hugo`, `zola` |

Gdzie działa:

- na `danaco-nexus` polecenie `slugify` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Uwaga katalogowa: polecenie nie ma własnej nakładki w `bin/` i zniknie przy przebudowie środowiska głosu.

## 4. Składnia

```bash
slugify [opcje] 'TEKST'
slugify --max-length 60 --word-boundary 'Cennik usług 2026 – Kraków i okolice'
```

### Opcje

| Opcja | Znaczenie |
|---|---|
| `--max-length N` | maksymalna długość sluga |
| `--word-boundary` | przycinanie na granicy słowa |
| `--stopwords SŁOWA...` | pomijane słowa; po liście dodaj `--` przed tekstem |
| `--separator ZNAK` | własny separator zamiast łącznika |
| `--help` | pomoc |

Opcje, zachowanie i kolizje: `references/opcje-i-zachowanie-slugify.md`. Praktyka w serwisach i plikach:
`references/sluggi-w-serwisach-i-plikach.md`.

## 5. Zasady działania

1. Domyślnie `slugify` nie przycina. Dla adresów podawaj `--max-length 60 --word-boundary`.
2. Lista `--stopwords` przyjmuje wiele słów, więc przed tekstem dodaj `--`; bez niego lista zjada tekst, a wynik
   jest pusty.
3. Wszystkie znaki spoza ASCII są usuwane, także emoji i symbole waluty. `C++` i `C#` dają ten sam slug.
4. Sprawdzaj kolizje sluggów w całym serwisie przed publikacją.
5. Opublikowanego sluga nie zmieniaj bez przekierowania.
6. Nazwy plików sprawdź też z standardem nazewnictwa serwera (małe litery, myślniki, rola pliku).

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu.

### Przepis 1: slug z polskiego zdania

```bash przepis
slugify 'Zażółć gęślą jaźń'
# oczekiwane: zazolc-gesla-jazn
```

### Przepis 2: limit długości z granicą słowa

```bash przepis
slugify --max-length 60 --word-boundary 'Cennik usług 2026 – Kraków i okolice'
# oczekiwane: cennik-uslug-2026-krakow-i-okolice
```

### Przepis 3: pomijanie spójników

```bash przepis
slugify --max-length 40 --word-boundary --stopwords i w z na -- 'Cennik usług 2026 – Kraków i okolice'
# oczekiwane: cennik-uslug-2026-krakow-okolice
```

### Przepis 4: własny separator

```bash przepis
slugify --separator _ 'Zażółć gęślą jaźń'
# oczekiwane: zazolc_gesla_jazn
```

### Przepis 5: kolizja sluggów

```bash przepis
a=$(slugify 'C++')
b=$(slugify 'C#')
test "$a" = "$b" && echo kolizja-c-plus-c-hash
# oczekiwane: kolizja-c-plus-c-hash
```

### Przepis 6: lista tytułów i kontrola unikalności

```bash przepis
printf '%s\n' 'Zażółć gęślą jaźń' 'Cennik usług 2026' 'Kraków i okolice' > tytuly.txt
while IFS= read -r tytul; do
  printf '%s\t%s\n' "$(slugify --max-length 60 --word-boundary -- "$tytul")" "$tytul"
done < tytuly.txt > slugi.tsv
echo kolizji=$(cut -f1 slugi.tsv | sort | uniq -d | wc -l)
cut -f1 slugi.tsv
# oczekiwane: kolizji=0
# oczekiwane: cennik-uslug-2026
# oczekiwane: krakow-i-okolice
```

### Przepis 7: lista stopwords bez separatora zjada tekst

```bash przepis
echo wynik=[$(slugify --stopwords i w 'Kraków i okolice' 2>/dev/null)]
# oczekiwane: wynik=[]
```

### Przepis 8: opcje w pomocy

```bash przepis
slugify --help 2>&1 | grep -q max-length && echo opcja-max-length
# oczekiwane: opcja-max-length
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| slug ucięty w połowie słowa | brak `--word-boundary` | `--max-length N --word-boundary` |
| wynik pusty przy `--stopwords` | lista zjadła tekst | `--` przed tekstem |
| `C++` i `C#` dają ten sam slug | usuwanie znaków spoza ASCII | odróżnik w tytule, kontrola kolizji |
| slug za długi | brak limitu | `--max-length 60` |
| zmieniony adres opublikowanego artykułu | ponowne generowanie | stary slug i przekierowanie |
| polecenie zniknęło | przebudowa środowiska głosu | własny skrypt z biblioteką `python-slugify` |
| pusty slug dla tytułu z symboli | symbole usunięte | ręczny slug |
| cudzysłowy lub myślniki w wyniku | tytuł z `-` na początku bez `--` | `slugify -- 'tytuł'` |

## 8. Weryfikacja wyniku

1. Wynik składa się z małych liter ASCII, cyfr i łączników (separatorów).
2. Długość nie przekracza limitu, nie ma uciętych słów.
3. Brak kolizji w liście: `cut -f1 slugi.tsv | sort | uniq -d` puste.
4. Slug czytelny dla człowieka (3 do 6 słów).
5. Dla nazwy pliku: zgodność ze standardem nazewnictwa serwera.

## 9. Scenariusze zleceń

### Scenariusz A: adres artykułu

1. `slugify --max-length 60 --word-boundary -- 'TYTUŁ'`.
2. Pomiń spójniki: `--stopwords i w z na --`.
3. Sprawdź unikalność w serwisie.

### Scenariusz B: nazwa pliku z tytułu

1. `slugify -- 'TYTUŁ'` daje podstawę nazwy.
2. Dodaj rozszerzenie.
3. Sprawdź standard nazewnictwa serwera.

### Scenariusz C: hurtowo z listy

1. Plik `tytuly.txt`, pętla z `slugify` (przepis 6).
2. `uniq -d` wskazuje kolizje.
3. Rozstrzygnij kolizje odróżnikiem.

### Scenariusz D: generator stron

1. Wygeneruj slug.
2. Wpisz go w nagłówku treści (`slug`).
3. Zachowaj slug po publikacji.

## 10. Lista kontrolna

- [ ] `--max-length` i `--word-boundary` dla adresów,
- [ ] `--` przed tekstem przy `--stopwords`,
- [ ] kolizje sprawdzone,
- [ ] slug opublikowany nie zmieniany bez przekierowania,
- [ ] nazwa pliku zgodna ze standardem nazewnictwa.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| slug | część adresu lub nazwa pliku z małych liter ASCII i łączników |
| stopwords | słowa pomijane przy budowie sluga |
| separator | znak łączący słowa sluga |
| granica słowa | miejsce przycięcia sluga bez ucinania słowa |
| kolizja | ten sam slug dla dwóch tytułów |
| ASCII | podstawowy zestaw znaków bez znaków diakrytycznych |

## 12. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| prosty slug | `slugify 'tekst'` |
| slug do adresu | `slugify --max-length 60 --word-boundary 'tekst'` |
| bez spójników | `slugify --stopwords i w z na -- 'tekst'` |
| inny separator | `slugify --separator _ 'tekst'` |
| lista tytułów | pętla `while read` z `slugify -- "$tytul"` |
| kolizje | `cut -f1 slugi.tsv \| sort \| uniq -d` |

## 13. Wzorce wywołań

Slug do adresu artykułu:

```bash
slugify --max-length 60 --word-boundary -- 'Cennik usług 2026 – Kraków i okolice'
```

Nazwa pliku z tytułu:

```bash
echo "$(slugify -- 'Raport kwartalny Q3 2026').md"
```

Lista tytułów do pliku tabelarycznego:

```bash
while IFS= read -r tytul; do
  printf '%s\t%s\n' "$(slugify --max-length 60 --word-boundary -- "$tytul")" "$tytul"
done < tytuly.txt > slugi.tsv
```

Kolizje:

```bash
cut -f1 slugi.tsv | sort | uniq -d
```

Tytuły i nazwy plików zastąp wartościami ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Wynik pusty.** Sprawdź `--stopwords` bez `--` oraz tytuł złożony wyłącznie z symboli.
2. **Slug ucięty.** Dodaj `--word-boundary`.
3. **Kolizja sluggów.** Dodaj odróżnik do tytułu albo liczbę na końcu.
4. **Polecenie nie istnieje.** Środowisko głosu przebudowane; użyj biblioteki `python-slugify` w skrypcie.
5. **Zła nazwa pliku.** Sprawdź standard nazewnictwa serwera.

## 15. Szablon notatki z generowania adresów

1. Źródło tytułów i ich liczba.
2. Polecenie `slugify` z opcjami.
3. Wynik kontroli kolizji.
4. Sposób rozstrzygnięcia kolizji.
5. Miejsce zapisu mapy slug na tytuł.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| tytuł długi | limit 60 i granica słowa |
| tytuł ze spójnikami | `--stopwords` z separatorem `--` |
| kolizja | odróżnik w tytule |
| adres opublikowany | nie zmieniaj, dodaj przekierowanie |
| nazwa pliku | slug i standard nazewnictwa serwera |
| analiza tekstu | `python-tekst-pl`, nie `slugify` |

## 17. Czego nie robić

- Nie zmieniaj opublikowanego sluga bez przekierowania.
- Nie zakładaj unikalności sluga bez kontroli.
- Nie używaj `--stopwords` bez separatora `--` przed tekstem.
- Nie licz na zachowanie emoji i symboli w slugu.
- Nie używaj `slugify` do normalizacji tekstu pod analizę.

## 18. Pomiary

Sprawdzone 01.10.2026:

| Wywołanie | Wynik |
|---|---|
| `slugify 'Zażółć gęślą jaźń'` | `zazolc-gesla-jazn` |
| `slugify --max-length 60 --word-boundary 'Cennik usług 2026 – Kraków i okolice'` | `cennik-uslug-2026-krakow-i-okolice` |
| `slugify --max-length 40 --word-boundary --stopwords i w z na -- 'Cennik usług 2026 – Kraków i okolice'` | `cennik-uslug-2026-krakow-okolice` |

## 19. Łączenie z innymi programami

- `python-tekst-pl`: normalizacja i lematyzacja tekstu.
- `hugo`, `zola`: generatory stron (slug w nagłówku treści).
- `typograf`, `hunspell`: typografia i pisownia tytułu przed sluggiem.
- `sort`, `cut`, `uniq`: kontrola kolizji.

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Zrób adres z tytułu artykułu” | `slugify --max-length 60 --word-boundary -- 'tytuł'` |
| „Nazwa pliku bez polskich znaków” | `slugify -- 'tytuł'` plus rozszerzenie |
| „Slugi dla stu artykułów” | pętla i kontrola `uniq -d` |
| „Dwa artykuły mają ten sam adres” | odróżnik w tytule |
| „Pomiń spójniki w adresie” | `--stopwords i w z na --` |

Po każdym zleceniu zapisz w raporcie: polecenie, liczbę sluggów i wynik kontroli kolizji.

## 21. Kolejność pracy od początku

1. Zbierz tytuły.
2. Wygeneruj slugi z limitem i granicą słowa.
3. Sprawdź kolizje.
4. Zapisz mapę slug na tytuł.

## 21a. Jak powstaje slug

| Krok | Przykład |
|---|---|
| tekst wejściowy | `Cennik usług 2026 – Kraków i okolice` |
| usunięcie polskich znaków | `Cennik uslug 2026 – Krakow i okolice` |
| usunięcie znaków spoza ASCII | półpauza `–` znika |
| małe litery | `cennik uslug 2026 krakow i okolice` |
| łączniki zamiast spacji | `cennik-uslug-2026-krakow-i-okolice` |
| limit i granica słowa | przycięcie, jeśli tekst dłuższy niż `--max-length` |
| stopwords | pominięcie podanych słów, na przykład „i” |

Kolejność kroków wynika z działania biblioteki; wynik końcowy dla przykładów potwierdza tabela pomiarów.

## 21b. Przykłady do porównania

| Tytuł | Slug |
|---|---|
| `Zażółć gęślą jaźń` | `zazolc-gesla-jazn` |
| `Cennik usług 2026 – Kraków i okolice` | `cennik-uslug-2026-krakow-i-okolice` |
| to samo z `--stopwords i w z na` | `cennik-uslug-2026-krakow-okolice` |
| `Zażółć gęślą jaźń` z `--separator _` | `zazolc_gesla_jazn` |
| `C++` | taki sam jak dla `C#` |

## 21c. Reguły dobrego adresu

1. Zawartość mówi, o czym jest strona.
2. Brak dat, które się zdezaktualizują.
3. Brak znaków specjalnych i dużych liter.
4. Stała po publikacji.
5. Unikalna w całym serwisie.
6. Krótka: 3 do 6 słów, do 60 znaków.

## 21d. Kolizje: sposoby rozstrzygania

| Sposób | Kiedy |
|---|---|
| dodaj odróżnik do tytułu | tytuły naprawdę różne, a slug ten sam |
| dodaj liczbę na końcu sluga | automatyczne rozstrzyganie w serwisie |
| ręczny slug | tytuł złożony z symboli lub emoji |
| zmiana tytułu | gdy kolizja pokazuje, że tytuły są zbyt podobne |

Zapisz mapę slug na tytuł w pliku i sprawdzaj unikalność przy każdej publikacji.

## 21e. Pytania do zleceniodawcy

1. Dokąd trafia slug: adres strony czy nazwa pliku?
2. Czy w serwisie są już adresy, z którymi nie wolno kolidować?
3. Czy tytuły mogą zawierać symbole lub emoji?
4. Jak długi może być adres?
5. Czy adresy mają mieć daty? (Zalecenie: nie.)

Odpowiedzi przesądzają o limicie, stopwords i sposobie kontroli kolizji.

## 21f. Typowe skutki pomyłek

| Pomyłka | Skutek |
|---|---|
| zmiana opublikowanego sluga | uszkodzone linki i utrata pozycji w wyszukiwarkach |
| brak kontroli kolizji | dwa artykuły pod jednym adresem |
| `--stopwords` bez separatora | pusty wynik |
| slug przycięty w środku słowa | nieczytelny adres |
| nazwa pliku z polskimi znakami | problemy w narzędziach i na innych systemach |

## 21g. Procedura awaryjna

1. Wynik pusty: sprawdź, czy lista `--stopwords` kończy się separatorem `--`.
2. Dziwny wynik: uruchom `slugify 'tekst'` bez opcji i porównaj.
3. Brak polecenia: środowisko głosu przebudowane; sprawdź `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/slugify`.
4. Kolizje: lista `uniq -d` i odróżniki.
5. Potrzeba analizy tekstu: użyj `python-tekst-pl`.

## 21h. Kontrola jakości listy sluggów

1. Liczba sluggów równa liczbie tytułów.
2. Brak pustych sluggów (`awk 'length($1)==0' slugi.tsv` pusty).
3. Brak kolizji (`uniq -d` puste).
4. Długość każdego sluga w limicie.
5. Przegląd losowych 5 pozycji pod kątem czytelności.
6. Zapis mapy w katalogu projektu razem z datą generowania.

## 21i. Granice zastosowania

- `slugify` zamienia tekst na bezpieczny adres, ale nie ocenia, czy adres jest dobry dla wyszukiwarek.
- Slug nie zastępuje identyfikatora w bazie danych.
- Przy bardzo dużych listach (tysiące tytułów) pętla powłoki uruchamia program dla każdego tytułu; wydajniej
  jest użyć biblioteki `python-slugify` w jednym skrypcie Pythona.
- Dane tytułów mogą zawierać dane osobowe; nie zapisuj ich w miejscach współdzielonych bez potrzeby.

## 21j. Krótka ściągawka

| Potrzeba | Odpowiedź |
|---|---|
| prosty slug | `slugify 'tekst'` |
| adres do 60 znaków | `--max-length 60 --word-boundary` |
| pominięcie spójników | `--stopwords i w z na --` przed tekstem |
| inny separator | `--separator _` |
| kolizje | `uniq -d` na kolumnie sluggów |
| zmiana opublikowanego sluga | nie, tylko z przekierowaniem |

## 21k. Przykład pełnego przebiegu

1. Plik `tytuly.txt` z trzema tytułami.
2. Pętla generuje `slugi.tsv` z sluggiem i tytułem.
3. `cut -f1 slugi.tsv | sort | uniq -d` nie zwraca nic: brak kolizji.
4. Slugi trafiają do nagłówków treści w generatorze stron.
5. Mapa `slugi.tsv` zostaje w repozytorium projektu.

## 22. Licencja programu

`slugify` (python-slugify): MIT, bez ograniczeń użycia komercyjnego.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/opcje-i-zachowanie-slugify.md` | gdy dobierasz opcje, lista `--stopwords` zjada tekst albo slugi się powtarzają |
| `references/sluggi-w-serwisach-i-plikach.md` | gdy generujesz slugi hurtowo, wpisujesz je w generatorze stron albo robisz z nich nazwy plików |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `slugify` · danaco-id-1106 · plik `SKILL.md`
