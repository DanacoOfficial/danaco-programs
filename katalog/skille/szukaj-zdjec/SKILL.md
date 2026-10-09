---
name: szukaj-zdjec
description: "szukaj-zdjec (klient API Danaco): wyszukuje zdjęcia na wolnych licencjach w Openverse i Wikimedia Commons (bez klucza) oraz Pexels i Unsplash (z kluczem), zwraca ujednolicony JSON z licencją, autorem, adresami, wymiarami i gotowym tekstem uznania autorstwa (pole uznanie) i pobiera pliki z plikiem .json obok każdego obrazu. Sięgaj po szukaj-zdjec przy „zdjęcie do strony lub posta”, „ilustracja do artykułu z udokumentowaną licencją”, „duże zdjęcie do druku”, „zdjęcie na licencji komercyjnej”. Zapytania pisz po angielsku, dla zdjęć komercyjnych dodaj --komercyjne (SA i ND zostają), przy braku kluczy Pexels i Unsplash wymieniaj źródła jawnie (-z openverse,wikimedia), bo -z wszystkie przerywa się na pierwszym źródle bez klucza. Szybki wybór bez sieci da zdjecia-szukaj, ilustracje i wektory pixabay, dzieła historyczne muzea-cc0."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program szukaj-zdjec: własny klient API Danaco; licencje zdjęć są indywidualne i podane w wyniku"
compatibility: "danaco-nexus: uruchamianie po nazwie; wymaga sieci"
metadata:
  danaco-id: danaco-id-0614
  program: szukaj-zdjec
  dziedzina: grafika
  plik: SKILL.md
---

# szukaj-zdjec — zdjęcia na wolnych licencjach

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

`szukaj-zdjec` przeszukuje jednym zapytaniem serwisy ze zdjęciami na wolnych licencjach:

- Openverse i Wikimedia Commons, bez klucza;
- Pexels i Unsplash, z darmowym kluczem.

Wynik to ujednolicony JSON z pełnym kompletem informacji potrzebnych do legalnego użycia:

- autor, licencja i adres tekstu licencji;
- wymiary oraz adresy obrazu i strony źródłowej;
- gotowy tekst uznania autorstwa w polu `uznanie`.

Program pobiera też wybrane pliki i zapisuje obok każdego obrazu plik `.json` z metadanymi.
Jest cienkim klientem API w wersji Danaco.

### Kiedy użyć `szukaj-zdjec`

- zdjęcie do strony lub posta;
- ilustracja do artykułu z udokumentowaną licencją;
- duże zdjęcie do druku lub tła pełnoekranowego (`--duze`);
- zdjęcie z licencją dopuszczającą użycie komercyjne (`--komercyjne`);
- zdjęcie o określonej orientacji (pozioma, pionowa, kwadrat).

### Kiedy nie używać

- Szybki wybór zdjęcia na stronę bez sieci: `zdjecia-szukaj`.
- Ilustracje i wektory: `pixabay`.
- Dzieła historyczne: `muzea-cc0`.
- Generowanie nowej grafiki z opisu: `comfyui` lub `sd-cpp`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| zdjęcie bez sieci | `zdjecia-szukaj` | offline, Unsplash Lite |
| ilustracje, wektory, filmy | `pixabay` | wymaga klucza |
| dzieła z domeny publicznej | `muzea-cc0` | Met, AIC, Smithsonian |
| audio, NASA, banki stock | `stock-szukaj` | także podpis TASL po polsku |
| generowanie nowej grafiki | `comfyui`, `sd-cpp` | lokalne modele obrazu |
| korekta i kompresja pobranego zdjęcia | `magick`, `rawtherapee`, `rimage`, `cjxl` | po pobraniu |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/szukaj-zdjec` |
| Wersja | klient API |
| Klucz Pexels | `PEXELS_API_KEY`, plik z `PEXELS_API_KEY_FILE` albo `/etc/danaco/klucze/pexels` |
| Klucz Unsplash | `UNSPLASH_ACCESS_KEY`, plik z `UNSPLASH_ACCESS_KEY_FILE` albo `/etc/danaco/klucze/unsplash` |
| Opis w rejestrze | `danaco-id-0614`, dział `grafika` |

### Gdzie działa

- Program działa na danaco-nexus i wymaga dostępu do sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-grafika`.
- Domyślnie przeszukuje tylko Openverse i Wikimedia.
- Nie odczytuj ani nie wypisuj zawartości plików z kluczami.
- Wyniki pobieraj do katalogu projektu lub `$TMPDIR`, nie do katalogu domowego.

## 4. Opcje i wzorce wywołań

```
szukaj-zdjec ZAPYTANIE [-z ŹRÓDŁA] [-n LICZBA] [--komercyjne] [--orientacja pozioma|pionowa|kwadrat] [--duze] [--pobierz KATALOG]
```

| Opcja | Znaczenie |
|---|---|
| `ZAPYTANIE` | fraza po angielsku, w cudzysłowie, jeśli ma kilka słów |
| `-z`, `--zrodlo` | źródła: lista (`openverse,wikimedia,pexels,unsplash`) albo `wszystkie`; domyślnie `openverse,wikimedia` |
| `-n`, `--ile` | liczba wyników z każdego źródła osobno, najwyżej 50 |
| `--komercyjne` | wyklucza licencje NC |
| `--orientacja` | `pozioma`, `pionowa` lub `kwadrat` |
| `--duze` | tylko duże obrazy; działa dla Openverse i Pexels |
| `--pobierz KATALOG` | zapisuje obrazy i pliki `.json` z metadanymi |
| `--help` | skrót opcji |

Pomiary, rozmiary i licencje: `references/pomiary-rozmiary-i-licencje.md`.
Klucze, błędy i weryfikacja: `references/klucze-bledy-i-weryfikacja.md`.

### Wzorce wywołań

Wyszukiwanie podstawowe:

```
szukaj-zdjec "coffee cup" -n 3
```

Zdjęcia komercyjne z pobraniem:

```
szukaj-zdjec "coffee cup" --komercyjne -n 2 --pobierz zdjecia/
```

Jedno źródło:

```
szukaj-zdjec "mountain" -z wikimedia -n 2
```

Trzy filtry naraz:

```
szukaj-zdjec "laptop" --komercyjne --orientacja pozioma --duze -n 2
```

### Pola wyniku

| Pole | Treść |
|---|---|
| `tytul`, `autor` | nazwa zdjęcia i autor |
| `licencja`, `url_licencji` | licencja i adres jej tekstu |
| `url_obrazu`, `url_strony` | adres obrazu i strony źródłowej |
| `url_podgladu` | podgląd (np. 3840 px w Wikimedia) |
| `szerokosc`, `wysokosc` | wymiary w pikselach |
| `uznanie` | gotowy tekst uznania autorstwa |
| `zrodlo` | serwis, z którego pochodzi wynik |

## 5. Zasady pracy

- **Zapytania po angielsku.** Polskie dają nietrafione wyniki.
- **`--komercyjne` do materiałów komercyjnych.** Bez tego wynik obejmuje także licencje NC i ND.
- **SA i ND zostają po `--komercyjne`.** Sprawdź pole `licencja` i `uznanie`.
- **Jawne źródła bez kluczy.** `-z openverse,wikimedia`, nigdy `wszystkie`.
- **Zachowaj plik `.json`.** To trwały ślad licencji z dnia pobrania.
- **`--duze` do druku.** Bez niego Openverse zwraca także zdjęcia 500 px.
- **Ostrożnie z ludźmi i markami.** Licencja zdjęcia nie daje zgody na wizerunek ani znak towarowy.
- **Wynik pobieraj do projektu.** Katalog domowy jest zamknięty do zapisu.

### Jak działa program

1. Program odpytuje wybrane źródła o zapytanie z zadanymi filtrami.
2. Ujednolica odpowiedzi do wspólnego JSON.
3. Wypisuje wynik na standardowe wyjście.
4. Z `--pobierz` zapisuje obrazy i pliki `.json` w podanym katalogu.
5. Kończy się kodem 0, a przy błędzie (np. brak klucza) kodem 1.

### Kolejność preferencji licencji

| Miejsce | Licencja |
|---|---|
| 1 | CC0 i domena publiczna |
| 2 | CC BY (wymaga autora) |
| 3 | CC BY-SA (wymusza licencję na przeróbce) |
| nigdy | ND i NC |

## 6. Przepisy

Przepisy używają Openverse i Wikimedia, które działają bez klucza.
Przepisy ze źródłami wymagającymi klucza są opisane jako przepisy bez uruchomienia.

### 6.1. Próba działania z rejestru

```bash przepis
szukaj-zdjec --help > /dev/null 2>&1 && echo szukaj-dziala
# oczekiwane: szukaj-dziala
```

### 6.2. Wynik zawiera gotowy tekst uznania

```bash przepis
szukaj-zdjec coffee --komercyjne -n 1 2>&1 | awk '/uznanie/ {n++} END {print (n > 0) ? "jest-uznanie" : "brak"}'
# oczekiwane: jest-uznanie
```

### 6.3. Dwa wyniki z Wikimedia

```bash przepis
szukaj-zdjec "mountain" -z wikimedia -n 2 2>&1 | awk '{n += gsub(/"zrodlo"/, "&")} END {print "wynikow: " n}'
# oczekiwane: wynikow: 2
```

### 6.4. Pięć wyników z Openverse

```bash przepis
szukaj-zdjec "business meeting" -n 5 -z openverse --komercyjne 2>&1 | awk '{n += gsub(/"zrodlo"/, "&")} END {print "wynikow: " n}'
# oczekiwane: wynikow: 5
```

### 6.5. Pobranie obrazu z plikiem metadanych

```bash przepis
mkdir -p zdjecia
szukaj-zdjec "coffee cup" --komercyjne -n 1 -z openverse --pobierz zdjecia/ > /dev/null 2>&1
ls zdjecia | awk '/\.json$/ {j++} /\.jpg$/ {g++} END {print (j == g && g > 0) ? "pary-plikow" : "niepelne"}'
# oczekiwane: pary-plikow
```

### 6.6. Wynik w orientacji kwadratowej

```bash przepis
szukaj-zdjec "logo" --orientacja kwadrat -n 1 -z openverse > /dev/null 2>&1 && echo kwadrat-zwrocony
# oczekiwane: kwadrat-zwrocony
```

### 6.7. Duże obrazy

```bash przepis
szukaj-zdjec "office desk" --duze -n 2 > /dev/null 2>&1 && echo duze-zwrocone
# oczekiwane: duze-zwrocone
```

### 6.8. Trzy filtry naraz

```bash przepis
szukaj-zdjec "laptop" --komercyjne --orientacja pozioma --duze -n 2 > /dev/null 2>&1 && echo filtry-zadzialaly
# oczekiwane: filtry-zadzialaly
```

### 6.9. Pexels bez klucza

```bash przepis-bez-uruchomienia
# powód: zachowanie zależy od obecności klucza Pexels na serwerze
szukaj-zdjec "coffee cup" -z pexels -n 1
```

### 6.10. Wszystkie źródła

```bash przepis-bez-uruchomienia
# powód: przerywa się na pierwszym źródle bez klucza; wynik zależy od kluczy na serwerze
szukaj-zdjec "coffee cup" -z wszystkie -n 1
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `-z wszystkie` kończy się błędem klucza, bez wyników | przerywa się na pierwszym źródle bez klucza | `-z openverse,wikimedia` |
| `brak klucza Pexels` lub `brak klucza Unsplash`, kod 1 | brak klucza | podaj klucz albo użyj źródeł bez klucza |
| nietrafione wyniki | zapytanie po polsku | zapytanie po angielsku |
| w wyniku licencja NC lub ND | brak `--komercyjne` | dodaj `--komercyjne` |
| w wyniku licencja SA | `--komercyjne` zostawia SA | sprawdź `licencja` i `uznanie` |
| mały obraz (500 px) | brak `--duze` | dodaj `--duze` (Openverse, Pexels) |
| `JSONDecodeError` | chwilowa odpowiedź Openverse nie jest poprawnym JSON | powtórz polecenie, w skrypcie pętla ponawiania |
| duży plik z Wikimedia mimo braku `--duze` | `--duze` nie dotyczy Wikimedia | akceptuj rozmiar lub użyj Openverse |

## 8. Weryfikacja wyniku

- Pole `licencja` odpowiada wymogowi projektu.
- Pole `uznanie` trafiło do materiału, jeśli licencja tego wymaga.
- Obraz jest poprawny i ma deklarowane wymiary (`magick identify`).
- Liczba plików `.jpg` równa się liczbie plików `.json`.
- Kod wyjścia wynosi 0.
- Zdjęcia z ludźmi i markami zweryfikowano osobno.
- Rozmiar zdjęcia wystarcza do przeznaczenia.
- Plik `.json` zachowano razem z gotowym materiałem.

## 9. Licencja programu

`szukaj-zdjec` jest klientem API napisanym w Danaco.
Nie nakłada ograniczeń na użycie.

Licencje zdjęć są indywidualne dla każdego wyniku:

- CC0 i domena publiczna;
- CC BY, CC BY-SA;
- CC BY-NC, CC BY-NC-ND, CC BY-NC-SA i inne warianty.

Program raportuje licencję, ale dobór filtra i dopełnienie obowiązku uznania autorstwa należą do osoby korzystającej z wyniku.
Sama obecność zdjęcia w wyniku nie oznacza, że nadaje się ono do każdego zastosowania.

## 10. Procedury krok po kroku

### 10.1. Zdjęcie do artykułu lub strony

1. Sformułuj zapytanie po angielsku.
2. Uruchom `szukaj-zdjec ZAPYTANIE --komercyjne -n 5`.
3. Przejrzyj wyniki: licencja, autor, wymiary.
4. Pobierz wybrane zdjęcie z `--pobierz`.
5. Zachowaj plik `.json` razem z materiałem.

### 10.2. Zdjęcie do druku lub tła

1. Dodaj `--duze` do zapytania (Openverse).
2. Sprawdź wymiary pobranego pliku.
3. Dla Wikimedia pobierz oryginał z `url_obrazu`, jeśli podgląd jest za mały.
4. Zapisz licencję i autora.

### 10.3. Zdjęcie o określonej orientacji

1. Dodaj `--orientacja pozioma`, `pionowa` lub `kwadrat`.
2. Połącz z `--komercyjne` i `--duze`, jeśli potrzebne.
3. Dostosuj wymiary do kontenera na stronie (`magick -resize`).

### 10.4. Zdjęcie na licencji komercyjnej

1. Dodaj `--komercyjne`.
2. Wybierz CC0, domenę publiczną lub CC BY.
3. Unikaj SA, jeśli przeróbka nie może mieć tej samej licencji.
4. Odrzuć ND.
5. Dołącz uznanie autorstwa, jeśli licencja tego wymaga.

### 10.5. Brak kluczy Pexels i Unsplash

1. Wymień źródła jawnie: `-z openverse,wikimedia`.
2. Jeśli potrzebne są Pexels lub Unsplash, poproś właściciela o klucze.
3. Do czasu otrzymania kluczy użyj `zdjecia-szukaj` lub `pixabay`.

### 10.6. Skrypt wsadowy z ponawianiem

1. Wywołaj program w pętli po zapytaniach.
2. Przy kodzie wyjścia różnym od 0 powtórz do trzech razy z krótką przerwą.
3. Zapisuj wyniki w osobnych katalogach.
4. Zwracaj uwagę na liczbę plików przy dużym `-n`.

### 10.7. Podpis po polsku

1. Przekaż wynik programu do `stock-szukaj/references/atrybucja.py`.
2. Wybierz opcję `--uzycie` zgodną ze sposobem użycia zdjęcia.
3. Wstaw otrzymany podpis w stopce materiału.

### 10.8. Obróbka pobranego zdjęcia

1. Skoryguj kolor (`rawtherapee`, `magick`).
2. Zmniejsz do potrzebnych wymiarów.
3. Skompresuj (`rimage`, `cjxl`).
4. Zachowaj plik `.json` w archiwum projektu.

### 10.9. Kontrola przed oddaniem

1. Sprawdź licencję i uznanie.
2. Sprawdź wymiary i jakość.
3. Sprawdź prawa do wizerunku i znaków towarowych.
4. Zapisz parametry w raporcie dostawy.

### 10.10. Sprzątanie

1. Usuń pobrania próbne poleceniem `rm`.
2. Zostaw wybrane zdjęcia z plikami `.json` w katalogu projektu.

### 10.11. Dobór zapytania

1. Opisz motyw jednym lub dwoma słowami po angielsku.
2. Zacznij od frazy ogólnej, np. `office`, i zawężaj ją, np. `office desk`.
3. Fraza kilkuwyrazowa musi być w cudzysłowie.
4. Dla tematów polskich spróbuj zapytania polskiego, które trafia głównie w Wikimedia.
5. Zmień frazę na bliskoznaczną, gdy wyniki nie pasują.

### 10.12. Awatar lub ikona

1. Dodaj `--orientacja kwadrat`.
2. Wybierz źródło Openverse (`-z openverse`).
3. Sprawdź, czy szerokość równa się wysokości.
4. Skaluj do potrzebnego rozmiaru.

### 10.13. Zdjęcie do materiału klienta

1. Uruchom wyszukiwanie z `--komercyjne`.
2. Wybierz licencję CC0, domenę publiczną lub CC BY.
3. Sprawdź, czy w kadrze nie ma rozpoznawalnych osób ani znaków towarowych.
4. Dołącz uznanie autorstwa, jeśli wymaga tego licencja.
5. Zachowaj plik `.json` w dokumentacji projektu.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| Openverse | wyszukiwarka treści na wolnych licencjach |
| Wikimedia Commons | repozytorium plików na wolnych licencjach |
| Pexels, Unsplash | serwisy ze zdjęciami, wymagają klucza w tym programie |
| CC0 | zrzeczenie się praw autorskich |
| CC BY | licencja wymagająca podania autora |
| SA (ShareAlike) | przeróbka musi mieć tę samą licencję |
| ND (NoDerivatives) | zakaz przeróbek |
| NC (NonCommercial) | zakaz użycia komercyjnego |
| uznanie | gotowy tekst uznania autorstwa |
| `url_podgladu` | adres podglądu obrazu w Wikimedia |

## 12. Najczęstsze pytania

**Czy program wymaga klucza?**
Nie dla Openverse i Wikimedia. Pexels i Unsplash wymagają kluczy.

**W jakim języku pisać zapytania?**
Po angielsku.

**Co robi `--komercyjne`?**
Wyklucza licencje NC. Licencje SA i ND zostają.

**Jak uzyskać duże zdjęcie?**
`--duze` (Openverse, Pexels) albo oryginał z `url_obrazu` w Wikimedia.

**Dlaczego `-z wszystkie` kończy się błędem?**
Przerywa się na pierwszym źródle bez klucza. Wymień źródła jawnie.

**Co zawiera plik `.json` obok zdjęcia?**
Te same metadane co wynik: autor, licencję, adresy, wymiary i uznanie.

**Czy `-n` dotyczy wszystkich źródeł razem?**
Nie. Liczba dotyczy każdego źródła osobno.

**Czy mogę użyć zdjęcia z ludźmi w reklamie?**
Licencja zdjęcia nie daje zgody na wizerunek. Wymagana jest osobna weryfikacja.

**Co zrobić przy błędzie `JSONDecodeError`?**
Powtórzyć polecenie; w skrypcie użyć pętli ponawiania.

**Gdzie zapisać pobranie?**
W katalogu projektu, nie w katalogu domowym.

**Jak zachować dowód licencji?**
Zachowaj plik `.json` razem z gotowym materiałem.

**Czy program generuje obrazy?**
Nie. Wyszukuje istniejące. Do generowania służy `comfyui` lub `sd-cpp`.

## 13. Lista kontrolna przed oddaniem

- [ ] Zapytanie jest po angielsku.
- [ ] Źródła podano jawnie, jeśli brakuje kluczy.
- [ ] Użyto `--komercyjne` przy zastosowaniu komercyjnym.
- [ ] Licencja zdjęcia odpowiada przeznaczeniu.
- [ ] Uznanie autorstwa dołączono, jeśli wymagane.
- [ ] Rozmiar zdjęcia wystarcza.
- [ ] Plik `.json` zachowano razem ze zdjęciem.
- [ ] Prawa do wizerunku i znaków towarowych sprawdzono.
- [ ] Parametry zapisano w raporcie dostawy.
- [ ] Pobrania próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/pomiary-rozmiary-i-licencje.md](references/pomiary-rozmiary-i-licencje.md) | gdy wybierasz zdjęcie do konkretnego użycia, oceniasz czas i rozmiar albo licencje po filtrze |
| [references/klucze-bledy-i-weryfikacja.md](references/klucze-bledy-i-weryfikacja.md) | gdy program zgłasza brak klucza, wyniki są nietrafione albo weryfikujesz zdjęcie przed użyciem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `szukaj-zdjec` · danaco-id-0614 · plik `SKILL.md`
