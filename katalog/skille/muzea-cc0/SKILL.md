---
name: muzea-cc0
description: "muzea-cc0 (klient API Danaco): wyszukiwanie i pobieranie dzieł z domeny publicznej na licencji CC0 z The Met, Art Institute of Chicago i Smithsonian, z plikiem .json z tytułem, autorem, datą, adresem i licencją; Met i AIC działają bez klucza, Smithsonian bez własnego klucza ma niski limit DEMO_KEY. Sięgaj po muzea-cc0 przy „moodboard z dzieł CC0”, „ornament albo grafika archiwalna bez ryzyka licencyjnego”, „plakat art nouveau”, „ilustracja botaniczna”, „tekstura z domeny publicznej”. Zapytania pisz po angielsku, prefiks identyfikatora wpisuj dokładnie (met:, aic:, smithsonian:), a --szer nie gwarantuje zmniejszenia pliku. Współczesne zdjęcia znajdzie szukaj-zdjec albo zdjecia-szukaj, pliki audio i NASA stock-szukaj."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program muzea-cc0: własny klient API Danaco; pobrane dzieła są w domenie publicznej (CC0)"
compatibility: "danaco-nexus: uruchamianie po nazwie; wymaga sieci"
metadata:
  danaco-id: danaco-id-0583
  program: muzea-cc0
  dziedzina: grafika
  plik: SKILL.md
---

# muzea-cc0 — dzieła z domeny publicznej

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Opcje i wzorce wywołań
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`muzea-cc0` wyszukuje i pobiera dzieła z domeny publicznej, na licencji CC0, z trzech instytucji:

- The Metropolitan Museum of Art (Met);
- Art Institute of Chicago (AIC);
- Smithsonian.

Obok każdego obrazu zapisuje plik `.json` z metadanymi: tytuł, autor, data, adres obiektu, identyfikator i licencja.
Jest cienkim klientem API w wersji Danaco.

Program należy do rodziny wyszukiwania gotowych zasobów zamiast generowania nowych.
Pozostałe programy rodziny to `freesound` i `pixabay`.

### Kiedy użyć `muzea-cc0`

- moodboard z dzieł CC0;
- ornament, wzór albo tekstura bez ryzyka licencyjnego;
- grafika archiwalna, plakat retro, ilustracja botaniczna, mapa;
- dzieło konkretnego artysty lub epoki do celów ilustracyjnych;
- dokument pochodzenia i licencji dołączony do pliku.

### Kiedy nie używać

- Zdjęcia współczesne i fotografia stockowa: `zdjecia-szukaj` albo `szukaj-zdjec`.
- Materiały audio i NASA: `stock-szukaj`.
- Zdjęcia, ilustracje i filmy stockowe z kluczem: `pixabay`.
- Efekty dźwiękowe: `freesound`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| zdjęcia współczesne, bez klucza | `zdjecia-szukaj` | offline, Unsplash Lite |
| zdjęcia z Openverse i Wikimedia | `szukaj-zdjec` | licencje wolne |
| audio i materiały NASA | `stock-szukaj` | wiele źródeł naraz |
| zdjęcia, ilustracje, wektory, filmy | `pixabay` | wymaga klucza |
| efekty dźwiękowe CC0 | `freesound` | wymaga klucza |
| skalowanie i kadrowanie pobranego dzieła | `magick` | po pobraniu |
| wektoryzacja grafiki | `potrace` | z czarno-białego rastra |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/muzea-cc0` |
| Wersja | klient API |
| Klucz Met i AIC | niepotrzebny |
| Klucz Smithsonian | zmienna `SMITHSONIAN_API_KEY`; bez niej `DEMO_KEY` o niskim limicie |
| Opis w rejestrze | `danaco-id-0583`, dział `grafika` |
| Rodzina | wyszukiwanie zasobów CC0 i stock |

### Gdzie działa

- Program działa na danaco-nexus i wymaga dostępu do sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-grafika`.
- Met i AIC mają publiczne API; Smithsonian wymaga klucza `api.data.gov` do pracy bez limitu demonstracyjnego.
- Wyniki pobieraj do katalogu projektu lub `$TMPDIR`, nie do katalogu domowego.

## 4. Opcje i wzorce wywołań

```
muzea-cc0 szukaj FRAZA [-z met|aic|smithsonian|wszystkie] [-n LICZBA]
muzea-cc0 pobierz met:ID aic:ID smithsonian:ID [-o KATALOG] [--szer PIKSELE]
```

| Opcja | Znaczenie |
|---|---|
| `szukaj FRAZA` | wyszukuje obiekty po frazie |
| `-z MUZEUM` | muzeum: `met`, `aic`, `smithsonian` lub `wszystkie` (domyślnie) |
| `-n LICZBA` | liczba wyników na muzeum |
| `pobierz ID …` | pobiera obiekty o podanych identyfikatorach z prefiksem |
| `-o KATALOG` | katalog zapisu |
| `--szer PIKSELE` | szerokość żądana od API; nie gwarantuje zmniejszenia pliku |
| `--help` | skrót opcji |

Pomiary i dobór muzeum: `references/pomiary-i-wyniki-muzeow.md`.
Prefiksy, metadane i pułapki: `references/prefiksy-metadane-i-pulapki.md`.

### Wzorce wywołań

Wyszukiwanie w jednym muzeum:

```
muzea-cc0 szukaj "art nouveau poster" -z met -n 5
```

Wyszukiwanie we wszystkich muzeach:

```
muzea-cc0 szukaj "ornament" -z wszystkie -n 2
```

Pobranie obiektów z różnych muzeów:

```
muzea-cc0 pobierz met:200854 aic:840 -o materialy
```

Pobranie z żądaną szerokością:

```
muzea-cc0 pobierz aic:182672 -o materialy/ --szer 3000
```

## 5. Zasady pracy

- **Prefiks dokładnie.** `met:`, `aic:`, `smithsonian:` małymi literami; literówka daje mylący błąd limitu.
- **Zapytania po angielsku i opisowo.** Motyw, technika, epoka: `botanical illustration`, `japanese woodblock wave`.
- **Zawężaj muzeum, gdy liczy się czas.** `-z wszystkie` pyta trzy muzea po kolei.
- **Zachowaj plik `.json`.** To dowód pochodzenia i licencji; dołącz go do dokumentacji projektu.
- **Rozmiar sprawdzaj po pobraniu.** `--szer` nie zawsze zmniejsza plik.
- **Do sieci zmniejsz oryginał.** Pobrane obrazy mają kilka megabajtów.
- **Smithsonian z kluczem.** Przy częstych zapytaniach ustaw `SMITHSONIAN_API_KEY`.
- **Wynik pobieraj do projektu.** Katalog domowy jest zamknięty do zapisu.

### Co dostajesz po pobraniu

| Plik | Zawartość |
|---|---|
| `met-ID.jpg`, `aic-ID.jpg` itd. | obraz w rozmiarze oryginału lub żądanym |
| plik `.json` o tej samej nazwie | tytuł, autor, data, strona, źródło, licencja, adres pliku źródłowego |

### Jak działa program

1. `szukaj` pyta API wybranych muzeów o frazę i wypisuje identyfikatory z prefiksami, tytuły, autorów i lata.
2. `pobierz` rozpoznaje muzeum po prefiksie identyfikatora.
3. Program pobiera obraz i zapisuje obok plik `.json` z metadanymi.
4. Błędy API muzeum są przekazywane wprost, z kodem wyjścia 1.

### Wybór muzeum

| Potrzeba | Muzeum |
|---|---|
| ornamenty, wzory, projekty mebli | `met` |
| odbitki japońskie, plakaty, grafika | `aic` |
| zbiory różnorodne, z kluczem | `smithsonian` |
| pierwsze rozpoznanie tematu | `wszystkie` z małym `-n` |

## 6. Przepisy

Przepisy używają publicznych API Met i AIC bez klucza.
Opis pobierania z częstym ruchem albo Smithsonian jest oznaczony jako przepis bez uruchomienia.

### 6.1. Próba działania z rejestru

```bash przepis
muzea-cc0 --help > /dev/null 2>&1 && echo muzea-dziala
# oczekiwane: muzea-dziala
```

### 6.2. Pomoc opisuje wyszukiwanie i pobieranie

```bash przepis
muzea-cc0 --help 2>&1 | awk '/szukaj/ {a = 1} /pobierz/ {b = 1} END {print (a && b) ? "szukaj-i-pobierz" : "brak"}'
# oczekiwane: szukaj-i-pobierz
```

### 6.3. Wyszukiwanie w Met

```bash przepis
muzea-cc0 szukaj "art nouveau poster" -z met -n 3 2>&1 | awk '/met:/ {n++} END {print (n > 0) ? "trafienia-met" : "brak"}'
# oczekiwane: trafienia-met
```

### 6.4. Wyszukiwanie w Art Institute of Chicago

```bash przepis
muzea-cc0 szukaj "japanese wave" -z aic -n 3 2>&1 | awk '/aic:/ {n++} END {print (n > 0) ? "trafienia-aic" : "brak"}'
# oczekiwane: trafienia-aic
```

### 6.5. Pobranie obrazu z plikiem metadanych

```bash przepis
muzea-cc0 pobierz met:436535 -o pobrane > /dev/null 2>&1
test -s pobrane/met-436535.json && echo json-jest
# oczekiwane: json-jest
```

### 6.6. Licencja w metadanych

```bash przepis
muzea-cc0 pobierz met:436535 -o pobrane > /dev/null 2>&1
awk '/CC0/ {n++} END {print (n > 0) ? "licencja-cc0" : "brak"}' pobrane/met-436535.json
# oczekiwane: licencja-cc0
```

### 6.7. Nieistniejący numer obiektu kończy się błędem

```bash przepis
muzea-cc0 pobierz met:99999999999 -o pobrane > /dev/null 2>&1 || echo blad-oczekiwany
# oczekiwane: blad-oczekiwany
```

### 6.8. Pobranie obiektów z dwóch muzeów jednym poleceniem

```bash przepis
muzea-cc0 pobierz met:200854 aic:840 -o pobrane_wiele > /dev/null 2>&1
ls pobrane_wiele | awk '/json$/ {n++} END {print "plikow-json: " n}'
# oczekiwane: plikow-json: 2
```

### 6.9. Wyszukiwanie w Smithsonian

```bash przepis-bez-uruchomienia
# powód: bez własnego klucza obowiązuje niski limit DEMO_KEY, a wynik bywa pusty
muzea-cc0 szukaj "poster" -z smithsonian -n 2
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Smithsonian: blad HTTP 429`, `OVER_RATE_LIMIT` przy nieznanym prefiksie | literówka w prefiksie traktowana jak Smithsonian | pisownia: `met`, `aic`, `smithsonian` |
| `Met: blad HTTP 404`, `ObjectID not found` | nieistniejący numer obiektu | sprawdź identyfikator w wynikach `szukaj` |
| puste wyniki Smithsonian | filtr CC0 i niski limit `DEMO_KEY` | klucz `SMITHSONIAN_API_KEY`, szukaj po angielsku |
| `--szer` nie zmniejszył pliku | parametr żądania, nie gwarancja | `magick -resize` po pobraniu |
| bardzo wolne wyszukiwanie | `-z wszystkie`, Met pobiera obiekty pojedynczo | `-z aic` lub `-z met` |
| wielomegabajtowy plik na stronie | oryginał z archiwum | skaluj i kompresuj przed publikacją |
| brak wyników dla polskiej frazy | API muzeów oczekują angielskiego | fraza po angielsku |
| `Permission denied` przy zapisie | zapis w katalogu domowym | `-o` w katalogu projektu |

## 8. Weryfikacja wyniku

- Obok każdego obrazu leży plik `.json`.
- Pole `licencja` wynosi `CC0 (domena publiczna)`.
- Rozmiar obrazu zgadza się z potrzebą (`identify` lub `magick identify`).
- Autor i tytuł w `.json` zgadzają się z dziełem.
- Znaki spoza alfabetu łacińskiego w metadanych są nieuszkodzone.
- Obraz przeznaczony do sieci został zmniejszony i skompresowany.
- Treść `.json` trafiła do dokumentacji projektu.
- W katalogu nie zostały niepotrzebne pobrania próbne.

## 9. Licencja programu

`muzea-cc0` jest klientem API napisanym w Danaco.
Nie zawiera modeli ani danych z osobną licencją.

Pobrane dzieła są w domenie publicznej i mają licencję CC0:

- zero ograniczeń użycia, także komercyjnego;
- atrybucja niewymagana;
- zalecane zachowanie pliku `.json` jako dowodu źródła.

Regulaminy API muzeów mogą się zmieniać niezależnie od programu.
Zapis `.json` z dnia pobrania dokumentuje warunki, na jakich dzieło trafiło do projektu.

## 10. Procedury krok po kroku

### 10.1. Moodboard z dzieł CC0

1. Sformułuj kilka fraz angielskich, np. `art nouveau poster`.
2. Uruchom `muzea-cc0 szukaj FRAZA -z wszystkie -n 3` dla każdej frazy.
3. Wybierz identyfikatory.
4. Pobierz je jednym poleceniem `pobierz`.
5. Zmniejsz obrazy do podglądu i zbierz w jednym pliku.

### 10.2. Ornament do projektu

1. Wyszukaj `ornament` w Met (`-z met`).
2. Pobierz kilka obiektów.
3. Wektoryzuj wybrany ornament (`potrace`) po zamianie na czarno-biały raster.
4. Zachowaj `.json` w dokumentacji projektu.

### 10.3. Post na media społecznościowe

1. `muzea-cc0 szukaj "art nouveau poster" -z met -n 5` przegląda kandydatów.
2. `muzea-cc0 pobierz met:ID -o zrodlo` pobiera wybrany obiekt.
3. `magick zrodlo/met-ID.jpg -resize 1080x1080^ -gravity center -extent 1080x1080 kwadrat.jpg` kadruje kwadrat.
4. `caesiumclt` kompresuje wynik.
5. Zachowaj `met-ID.json` jako dowód źródła.

### 10.4. Dzieło konkretnego artysty

1. Wpisz nazwisko artysty lub tytuł dzieła po angielsku.
2. Wyszukaj w `met` i `aic` osobno.
3. Pobierz odbitki i porównaj ich rozmiar.
4. Wybierz największy plik wysokiej jakości.

### 10.5. Smithsonian z kluczem

1. Zdobądź klucz `api.data.gov` (darmowy).
2. Ustaw `SMITHSONIAN_API_KEY`.
3. Wyszukaj po angielsku z `-z smithsonian`.
4. Przy pustym wyniku zmień frazę albo przejdź na Met i AIC.

### 10.6. Błąd przy pobieraniu

1. Odczytaj komunikat i kod wyjścia.
2. Przy `HTTP 429` sprawdź pisownię prefiksu.
3. Przy `HTTP 404` sprawdź numer obiektu.
4. Powtórz pobranie z poprawnym identyfikatorem.

### 10.7. Przygotowanie grafiki do sieci

1. Sprawdź rozmiar pobranego pliku.
2. Zmniejsz go do potrzebnej szerokości (`magick -resize`).
3. Skompresuj wynik (`caesiumclt`).
4. Usuń zbędne metadane (`mat2`).
5. Zachowaj `.json` w dokumentacji.

### 10.8. Stylizacja materiału archiwalnego

1. Pobierz obraz i zachowaj `.json`.
2. Zastosuj `didder` lub `gmic` do stylizacji.
3. Zapisz parametry stylizacji w raporcie dostawy.
4. Sprawdź wynik wizualnie.

### 10.9. Kontrola przed oddaniem

1. Sprawdź licencję w każdym `.json`.
2. Sprawdź rozmiar i jakość obrazów.
3. Upewnij się, że pochodzenie jest udokumentowane.
4. Zapisz parametry w raporcie dostawy.

### 10.10. Sprzątanie

1. Usuń pobrania próbne poleceniem `rm`.
2. Zostaw wybrane obrazy z plikami `.json` w katalogu projektu.

### 10.11. Dobór frazy wyszukiwania

1. Opisz motyw, technikę lub epokę po angielsku.
2. Zacznij od frazy ogólnej, np. `poster`.
3. Zawęź ją, np. `art nouveau poster`.
4. Zmień frazę na bliskoznaczną, gdy wyniki nie pasują.
5. Zwiększ `-n`, gdy wyników jest za mało do wyboru.

### 10.12. Plakat retro do materiałów klienta

1. Wyszukaj `vintage poster` w Met i AIC.
2. Pobierz kilku kandydatów z plikami `.json`.
3. Wybierz plakat o największej rozdzielczości.
4. Skadruj do formatu publikacji i skompresuj.
5. Dołącz treść `.json` do dokumentacji projektu.

### 10.13. Ilustracja botaniczna

1. Uruchom `muzea-cc0 szukaj "botanical illustration" -z wszystkie -n 4`.
2. Wybierz trzy obiekty z różnych muzeów.
3. Pobierz je jednym poleceniem `pobierz`.
4. Porównaj rozmiary i wybierz najostrzejszy.
5. Zachowaj `.json` jako dowód źródła.

### 10.14. Tekstura lub tło

1. Wyszukaj motyw wzoru, np. `textile pattern`.
2. Pobierz obiekt w największym dostępnym rozmiarze.
3. Wytnij fragment bez napisów i krawędzi.
4. Sprawdź powtarzalność wzoru przy układaniu kafelków.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| domena publiczna | dzieła bez ograniczeń praw autorskich |
| CC0 | zrzeczenie się praw autorskich, brak ograniczeń |
| Met | The Metropolitan Museum of Art |
| AIC | Art Institute of Chicago |
| Smithsonian | zbiory instytucji Smithsonian |
| prefiks | część identyfikatora wskazująca muzeum: `met:`, `aic:`, `smithsonian:` |
| `DEMO_KEY` | klucz demonstracyjny o niskim limicie |
| plik `.json` | metadane pobrania: tytuł, autor, data, licencja |
| moodboard | zestaw obrazów wyznaczający styl projektu |

## 12. Najczęstsze pytania

**Czy program wymaga klucza?**
Nie dla Met i AIC. Smithsonian bez klucza ma niski limit.

**Jaką licencję mają wyniki?**
CC0 (domena publiczna).

**Czy muszę podać autora?**
Nie. Dobra praktyka każe jednak zachować plik `.json`.

**Jak wskazać muzeum?**
Opcją `-z`: `met`, `aic`, `smithsonian` lub `wszystkie`.

**Dlaczego pobranie kończy się błędem 429?**
Najczęściej prefiks identyfikatora ma literówkę. Sprawdź jego pisownię.

**Dlaczego `--szer` nie zmniejszyło pliku?**
To parametr zapytania do API. Zmniejsz plik osobnym krokiem.

**Czy mogę pobrać kilka obiektów naraz?**
Tak, także z różnych muzeów: `pobierz met:200854 aic:840`.

**W jakim języku pisać frazy?**
Po angielsku i opisowo.

**Dlaczego Smithsonian zwraca puste wyniki?**
Filtr przepuszcza tylko media CC0, a bez klucza obowiązuje niski limit.

**Jak szybko przejrzeć temat?**
`-z wszystkie` z małym `-n`.

**Gdzie zapisać pobranie?**
W katalogu projektu, nie w katalogu domowym.

**Czy mogę użyć dzieła w materiale komercyjnym?**
Tak. Licencja CC0 nie ogranicza użycia.

**Czy znaki spoza alfabetu łacińskiego w metadanych są bezpieczne?**
Tak. Zapis `.json` zachowuje je poprawnie.

## 13. Lista kontrolna przed oddaniem

- [ ] Prefiksy identyfikatorów wpisano poprawnie.
- [ ] Obok każdego obrazu jest plik `.json`.
- [ ] Licencja w `.json` to CC0.
- [ ] Rozmiar obrazu zgodny z potrzebą.
- [ ] Obrazy do sieci zmniejszono i skompresowano.
- [ ] Pochodzenie udokumentowano.
- [ ] Wyniki zapisano w katalogu projektu.
- [ ] Parametry zapisano w raporcie dostawy.
- [ ] Pobrania próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/pomiary-i-wyniki-muzeow.md](references/pomiary-i-wyniki-muzeow.md) | gdy oceniasz czas i wielkość wyniku albo dobierasz muzeum i frazę |
| [references/prefiksy-metadane-i-pulapki.md](references/prefiksy-metadane-i-pulapki.md) | gdy pobranie kończy się błędem, potrzebujesz podpisu z `.json` albo Smithsonian milczy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `muzea-cc0` · danaco-id-0583 · plik `SKILL.md`
