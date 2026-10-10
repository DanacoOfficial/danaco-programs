---
name: europeana
description: "Wyszukuje i pobiera z Europeany dzieła europejskich muzeów, bibliotek i archiwów na otwartych licencjach (domena publiczna, CC0, CC BY, CC BY-SA): Rijksmuseum, polskie biblioteki cyfrowe, archiwalne widokówki i fotografie miast, plakaty, grafiki, malarstwo; obok obrazu zapisuje .json z instytucją, licencją i adresem (klient API Danaco, publiczny klucz demonstracyjny). Używaj zawsze, gdy projekt potrzebuje materiału historycznego o Polsce lub Europie, dawnego widoku miasta, ilustracji z holenderskiego malarstwa albo dzieła z konkretnej instytucji europejskiej, także gdy użytkownik nie wymienia Europeany. Dzieła z pewnym CC0 bez sprawdzania licencji: muzea-cc0; współczesne zdjęcia: zdjecia-szukaj, szukaj-zdjec, pixabay; filmy i nagrania archiwalne: ia."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga sieci (api.europeana.eu i serwery instytucji); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0549
  program: europeana
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "klient API Danaco (Europeana Search i Record API v2)"
---

# europeana — dzieła z europejskich zbiorów kultury

`europeana` (`/danaco-nexus/danaco-programs/grafika/europeana/program/europeana.py`) przeszukuje
Europeanę — wspólny katalog kilku tysięcy europejskich instytucji. Domyślnie zwraca tylko obiekty
z obrazem i licencją otwartą (`reusability=open`). `pobierz` ściąga obraz **z serwera instytucji**
i zapisuje obok `.json` z tytułem, autorem, instytucją, adresem licencji i stroną obiektu.

## Który program do czego

| Potrzeba | Pierwszy wybór | Dlaczego ten |
|---|---|---|
| zdjęcie na stronę (hero, tło, wpis): krajobraz, miasto, jedzenie; bez sieci, natychmiast | `zdjecia-szukaj` | lokalny indeks 25 000 zdjęć Unsplash Lite, plik 1920 px bez sieci |
| zdjęcie z licencją CC i gotowym podpisem, temat polski (miejsca), oryginał do druku | `szukaj-zdjec` | Openverse i Wikimedia Commons, pole `uznanie`, `--duze` |
| współczesne zdjęcie stockowe z ludźmi i biznesem, ilustracja, wektor, film | `pixabay` | wektory i filmy MP4; licencja bez obowiązku podpisu |
| dźwięk i efekt CC, materiał NASA, muzyka Jamendo | `stock-szukaj` | jedyny z audio i NASA; JSON z adresami |
| dzieło sztuki, ornament, plakat, grafika dawna z pewnym CC0 | `muzea-cc0` | Met, AIC, Smithsonian; tylko CC0 |
| **dzieło z europejskich zbiorów: Rijksmuseum, polskie biblioteki cyfrowe, archiwalne widokówki** | **`europeana`** | filtry kraju i instytucji; licencje otwarte, także CC BY i BY-SA |
| pozycja archive.org: film archiwalny, nagranie, skan książki | `ia` | pliki źródłowe pozycji z metadanymi licencji |

Europeana wygrywa przy tematach polskich i europejskich (widok Krakowa z 1900 r., plakat
skandynawski, martwa natura holenderska). Gdy wystarczy dowolne dzieło dawne, a licencji nie chcesz
sprawdzać obiekt po obiekcie, wybierz `muzea-cc0` — tam każdy wynik jest CC0.

## Opcje

```
europeana szukaj "ZAPYTANIE" [-n N] [--rijks] [--dostawca "NAZWA"] [--kraj KRAJ] [--wszystkie-licencje] [--json]
europeana pobierz ID [ID ...] -o KATALOG
```

| Opcja | Znaczenie i uwagi |
|---|---|
| `-n` | liczba wyników (domyślnie 10) |
| `--rijks` | skrót dla `--dostawca "Rijksmuseum"` |
| `--dostawca` | dokładna nazwa instytucji jak w kolumnie 3 wyniku |
| `--kraj` | kraj instytucji po angielsku: `Poland`, `Netherlands`, `Germany` |
| `--wszystkie-licencje` | zdejmuje filtr licencji otwartych (pojawiają się `by-nc-nd`, `rr-f`) |
| `--json` | pełne rekordy: autor, rok, adres licencji, adres obrazu i podglądu |

Wynik tekstowy (TSV): identyfikator, tytuł (70 znaków), instytucja, skrót licencji (`zero` = CC0,
`mark` = Public Domain Mark, `by`, `by-sa`). Liczba wszystkich trafień trafia na stderr
(`znaleziono N, pokazano M`). Klucz: `EUROPEANA_API_KEY` albo `/etc/danaco/klucze/europeana`;
na serwerze nie ma żadnego, więc działa publiczny klucz `api2demo` — wystarcza do pracy
interaktywnej, przy wsadach setek zapytań załóż własny darmowy klucz.

## Przepisy

Przepisy pytają API Europeany i serwer Rijksmuseum (sieć).

### 1. Instytucja: Rijksmuseum

```bash przepis
europeana szukaj "tulip" --rijks -n 3 2> licznik.txt > tulipany.tsv
cut -f3 tulipany.tsv | sort -u
grep -o 'znaleziono [0-9]*' licznik.txt | sed 's/[0-9]*$/N/'
# oczekiwane: Rijksmuseum
# oczekiwane: znaleziono N
```

### 2. Temat polski i licencje w wyniku

„Otwarta” nie znaczy „bez warunków”: dla zapytania „Warszawa” 10 z 40 wyników miało CC BY (podpis
obowiązkowy), 1 CC BY-SA. Do materiałów klienta bez podpisu wybieraj `zero` i `mark`.

```bash przepis
europeana szukaj "Kraków" --kraj Poland -n 20 2> /dev/null > krakow.tsv
awk -F'\t' '{ print $4 }' krakow.tsv | sort | uniq -c | awk '{ print $2 }' | tr '\n' ' '; echo
awk -F'\t' '$4 == "zero" || $4 == "mark"' krakow.tsv | wc -l | awk '{ print ($1 > 0) ? "bez podpisu: są" : "bez podpisu: brak" }'
# oczekiwane: mark
# oczekiwane: bez podpisu: są
```

### 3. Pobranie z metadanymi licencji

`pobierz` czeka na serwer instytucji bez własnego limitu krótszego niż 300 s — zawsze owijaj go
w `timeout`. Rijksmuseum odpowiada w około 1 s; biblioteki cyfrowe potrafią milczeć minutami.

```bash przepis
timeout 90 europeana pobierz /90402/SK_A_1522 -o pobrane > /dev/null
file pobrane/90402_SK_A_1522.jpg | grep -o '1853x2520'
grep -E '"(instytucja|licencja)"' pobrane/90402_SK_A_1522.json
# oczekiwane: 1853x2520
# oczekiwane: publicdomain/mark/1.0
```

### 4. Pełne rekordy JSON do selekcji

```bash przepis
europeana szukaj "poster" -n 5 --json 2> /dev/null > plakaty.json
grep -c '"podglad"' plakaty.json | sed 's/^/rekordów: /'
grep -o '"licencja": "[^"]*"' plakaty.json | grep -vc -- '-nc' | sed 's/^/bez NC: /'
# oczekiwane: rekordów: 5
# oczekiwane: bez NC: 5
```

### 5. Błędny identyfikator

```bash przepis
kod=0; europeana pobierz /0/nieistnieje -o x 2> blad.txt || kod=$?
grep -o 'Invalid record identifier' blad.txt; echo "kod: $kod"
# oczekiwane: Invalid record identifier
# oczekiwane: kod: 1
```

### Wsad z wielu instytucji

```bash przepis-bez-uruchomienia
# powód: czas zależy od serwerów kilku instytucji (zdarzają się zawieszenia ponad 90 s); wzorzec do pracy w projekcie
europeana szukaj "plakat" --kraj Poland -n 20 2> /dev/null | cut -f1 > identyfikatory.txt
while read -r id; do timeout 60 europeana pobierz "$id" -o "$PROJEKT/materialy" || echo "pominięto $id" >&2; done < identyfikatory.txt
```

## Licencje i podpis

| Skrót | Licencja | Co wolno | Podpis |
|---|---|---|---|
| `zero` | CC0 | wszystko | zalecany |
| `mark` | Public Domain Mark | wszystko (brak znanych praw) | zalecany |
| `by` | CC BY | wszystko | **obowiązkowy**: autor, tytuł, instytucja, licencja |
| `by-sa` | CC BY-SA | przeróbka tylko na tej samej licencji | obowiązkowy; zwykle nie do reklamy klienta |

Licencję sprawdzaj w `.json` konkretnego obiektu, nie zakładaj jej dla całej instytucji.

## Pułapki

- `autor` w `.json` bywa pusty (Rijksmuseum) — autora weź ze strony obiektu (`strona`, `zrodlo`).
- Identyfikator podawaj dokładnie z kolumny 1, z ukośnikiem na początku.
- `--dostawca` z tematem spoza zbioru instytucji daje `znaleziono 0` — to nie awaria, poszerz zapytanie.
- Rozdzielczość zależy od instytucji (Rijksmuseum około 2000–5000 px, biblioteki cyfrowe często
  poniżej 1500 px); sprawdź plik przed obietnicą druku.
- Zapytania po polsku działają dla polskich zbiorów; dzieła zagraniczne szukaj po angielsku
  lub w języku instytucji.
- Pobieraj do katalogu projektu albo `$TMPDIR`; katalog domowy jest zamknięty do zapisu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `europeana` · danaco-id-0549 · plik `SKILL.md`
