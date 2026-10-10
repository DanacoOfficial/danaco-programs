---
name: muzea-cc0
description: "Wyszukuje i pobiera dzieła z domeny publicznej na licencji CC0 z The Met, Art Institute of Chicago i Smithsonian: plakaty, ornamenty, ryciny, grafiki japońskie, ilustracje botaniczne, fotografie dawne; obok obrazu zapisuje .json z tytułem, autorem, datą, adresem i licencją (klient API Danaco). Używaj zawsze, gdy projekt potrzebuje materiału historycznego lub artystycznego bez żadnego ryzyka licencyjnego, moodboardu z dawnych dzieł, tekstury, wzoru albo plakatu retro, także gdy użytkownik nie wymienia muzeów. Frazy wyłącznie po angielsku. Zbiory europejskie i polskie biblioteki cyfrowe: europeana; współczesne zdjęcia: zdjecia-szukaj, szukaj-zdjec, pixabay; audio i NASA: stock-szukaj; filmy i skany archive.org: ia."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga sieci (API Met, AIC, Smithsonian); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0583
  program: muzea-cc0
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "klient API Danaco (Met v1.1, AIC v1, Smithsonian Open Access v1.0)"
---

# muzea-cc0 — dzieła CC0 z trzech muzeów amerykańskich

`muzea-cc0` (`/danaco-nexus/danaco-programs/grafika/muzea-cc0/program/muzea.py`) pyta otwarte API
The Metropolitan Museum of Art, Art Institute of Chicago i Smithsonian Open Access. Przepuszcza tylko
obiekty oznaczone przez muzeum jako domena publiczna z obrazem, więc każdy wynik wolno użyć
komercyjnie, przerabiać i drukować bez podpisu. `pobierz` zapisuje `<muzeum>-<id>.jpg` i `.json`.

## Który program do czego

| Potrzeba | Pierwszy wybór | Dlaczego ten |
|---|---|---|
| zdjęcie na stronę (hero, tło, wpis): krajobraz, miasto, jedzenie; bez sieci, natychmiast | `zdjecia-szukaj` | lokalny indeks 25 000 zdjęć Unsplash Lite, plik 1920 px bez sieci |
| zdjęcie z licencją CC i gotowym podpisem, temat polski (miejsca), oryginał do druku | `szukaj-zdjec` | Openverse i Wikimedia Commons, pole `uznanie`, `--duze` |
| współczesne zdjęcie stockowe z ludźmi i biznesem, ilustracja, wektor, film | `pixabay` | wektory i filmy MP4; licencja bez obowiązku podpisu |
| dźwięk i efekt CC, materiał NASA, muzyka Jamendo | `stock-szukaj` | jedyny z audio i NASA; JSON z adresami |
| **dzieło sztuki, ornament, plakat, grafika dawna z pewnym CC0** | **`muzea-cc0`** | tylko CC0, oryginały Met do kilku tysięcy pikseli |
| dzieło z europejskich zbiorów: Rijksmuseum, polskie biblioteki cyfrowe, archiwalne widokówki | `europeana` | filtry kraju i instytucji; licencje otwarte, także CC BY i BY-SA |
| pozycja archive.org: film archiwalny, nagranie, skan książki | `ia` | pliki źródłowe pozycji z metadanymi licencji |

Różnica wobec `europeana`: tu licencja jest zawsze CC0 i nie trzeba jej sprawdzać obiekt po obiekcie;
Europeana ma więcej zbiorów europejskich i polskich, ale miesza CC0, „Public Domain Mark”, CC BY i BY-SA.

## Opcje

```
muzea-cc0 szukaj FRAZA [-z met|aic|smithsonian|wszystkie] [-n LICZBA]
muzea-cc0 pobierz met:ID aic:ID smithsonian:ID [-o KATALOG] [--szer PIKSELE]
```

| Opcja | Znaczenie i uwagi |
|---|---|
| `-z` | muzeum; domyślnie `wszystkie` (Met, AIC, Smithsonian po kolei) |
| `-n` | liczba wyników **na muzeum** (domyślnie 5) |
| `-o` | katalog zapisu (powstaje sam) |
| `--szer` | szerokość pliku — działa tylko dla AIC (serwer IIIF, domyślnie 3000); Met i Smithsonian dają oryginał |

Wynik `szukaj` (TSV): identyfikator z prefiksem, tytuł, autor (dla Smithsonian kod jednostki, np.
`NMNHBOTANY`), data. Klucz Smithsonian czytany jest z `SMITHSONIAN_API_KEY` albo
`/etc/danaco/klucze/smithsonian` — na serwerze plik jest, więc limit `DEMO_KEY` nie obowiązuje.

## Wybór muzeum

| Temat | Muzeum | Czas `szukaj -n 3` |
|---|---|---|
| grafika japońska, plakaty, fotografia dawna, rysunek | `aic` | 0,6 s |
| ornamenty, projekty mebli i wnętrz, rzemiosło, plakaty secesyjne | `met` | około 11 s (każdy obiekt pobierany osobno) |
| ilustracje botaniczne, przyroda, zbiory naukowe | `smithsonian` | 1,5 s |
| rozpoznanie tematu | `wszystkie` z `-n 2` | około 9 s |

## Przepisy

Przepisy pytają publiczne API muzeów (sieć).

### 1. Szybkie wyszukiwanie w AIC

```bash przepis
muzea-cc0 szukaj "japanese wave" -z aic -n 3 > aic.tsv
cut -f1 aic.tsv | grep -c '^aic:' | sed 's/^/trafień AIC: /'
head -1 aic.tsv | cut -f3
# oczekiwane: trafień AIC: 3
# oczekiwane: Hokusai
```

### 2. Pobranie z AIC w żądanej szerokości i metadane

`--szer` przycina obraz po stronie serwera IIIF — do sieci pobieraj od razu mniejszy plik.

```bash przepis
muzea-cc0 pobierz aic:27992 -o pobrane --szer 600 > /dev/null
file pobrane/aic-27992.jpg | grep -o '600x[0-9]*'
grep -E '"(licencja|strona)"' pobrane/aic-27992.json
# oczekiwane: 600x
# oczekiwane: "licencja": "CC0 (domena publiczna)"
```

### 3. Met zawsze daje oryginał

`--szer` nie działa dla Met: plik ma wymiary oryginału (tu 4000×3184, 8,3 MB). Zmniejsz go po pobraniu
(`vips thumbnail`, `magick -resize`), zanim trafi na stronę.

```bash przepis
muzea-cc0 pobierz met:436535 -o met --szer 800 > /dev/null
file met/met-436535.jpg | grep -o '4000x[0-9]*' | sed 's/^/wymiary: /'
grep '"autor"' met/met-436535.json
# oczekiwane: wymiary: 4000x
# oczekiwane: Vincent van Gogh
```

### 4. Smithsonian z kluczem serwera

```bash przepis
muzea-cc0 szukaj "botanical illustration" -z smithsonian -n 2 | cut -f1 | grep -c '^smithsonian:' | sed 's/^/trafień: /'
# oczekiwane: trafień: 2
```

### 5. Błędne -z daje ciszę, nie błąd

Nieznana nazwa muzeum nie jest walidowana: brak wyników i kod 0. Pusty wynik sprawdzaj zawsze
wraz z poprawnością `-z`.

```bash przepis
muzea-cc0 szukaj "poster" -z europa > puste.tsv; echo "kod: $?, wierszy: $(wc -l < puste.tsv)"
# oczekiwane: kod: 0, wierszy: 0
```

### Pobieranie ze Smithsonian

```bash przepis-bez-uruchomienia
# powód: serwer obrazów ids.si.edu ma od 09.10.2026 wygasły certyfikat TLS; wyszukiwanie działa, pobranie kończy się CERTIFICATE_VERIFY_FAILED
muzea-cc0 pobierz smithsonian:ld1-1643409295870-1643409362198-0 -o pobrane
```

## Pułapki

- Frazy tylko po angielsku: `muzea-cc0 szukaj plakat -z aic` zwraca przypadkowe obiekty.
- Prefiks małymi literami. Nieznany prefiks (np. `Met:`) program traktuje jak Smithsonian i zwraca
  mylące `Smithsonian: blad HTTP 404`.
- Nieistniejący numer: `Met: blad HTTP 404: ObjectID not found`, kod 1.
- Obiekt, który muzeum zdjęło z domeny publicznej, `pobierz` pomija komunikatem „pominieto” na stderr
  i kończy kodem 0 — przy wsadzie sprawdzaj, czy plik `.jpg` powstał.
- `-z wszystkie` z dużym `-n` trwa długo przez Met; najpierw zawęź muzeum.
- Smithsonian bywa pusty dla tematów spoza nauk przyrodniczych — filtr przepuszcza tylko media CC0.
- `autor` dla Smithsonian w `szukaj` to kod jednostki; w `.json` po pobraniu autora nie ma — opisz go
  ze strony (`strona`).
- CC0 dotyczy praw autorskich do dzieła; znaki towarowe i wizerunki na dawnych plakatach reklamowych
  (np. marka produktu) mogą nadal być chronione.

## Po pobraniu

- Zachowaj `.json` w dokumentacji projektu: to dowód źródła i licencji z dnia pobrania.
- Podpis nie jest wymagany, ale przyjęty: „Tytuł, autor, data — The Metropolitan Museum of Art, CC0”.
- Wektoryzacja ornamentu: próg do czarno-białego i `potrace`; stylizacja: `gmic`, `didder`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `muzea-cc0` · danaco-id-0583 · plik `SKILL.md`
