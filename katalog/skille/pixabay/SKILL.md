---
name: pixabay
description: "pixabay (klient API Danaco): wyszukiwanie i pobieranie zdjęć, ilustracji, wektorów i filmów z serwisu Pixabay z metadanymi (autor, strona, tagi); wymaga darmowego klucza PIXABAY_API_KEY (zmienna, plik z PIXABAY_API_KEY_FILE albo /etc/danaco/klucze/pixabay). Sięgaj po pixabay przy „zdjęcie tła do makiety”, „film stockowy”, „wektor lub ilustracja bez opłat”, „gdy Openverse, Unsplash i Pexels nie mają ujęcia”. Pobrany plik ma 1280 px mimo filtra --min-szer, więc do druku i tła 4K pobierz oryginał ze strony; fraza może być po polsku (--jezyk pl); licencja Pixabay nie jest CC0 (zakaz sprzedaży niezmienionego pliku i użycia jako znak towarowy lub logo). Bez klucza użyj zdjecia-szukaj albo szukaj-zdjec, dzieła historyczne CC0 znajdzie muzea-cc0."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program pixabay: własny klient API Danaco; pobrane materiały podlegają licencji Pixabay"
compatibility: "danaco-nexus: uruchamianie po nazwie; wymaga sieci i klucza API"
metadata:
  danaco-id: danaco-id-0591
  program: pixabay
  dziedzina: grafika
  plik: SKILL.md
---

# pixabay — zdjęcia, ilustracje, wektory i filmy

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

`pixabay` wyszukuje i pobiera zasoby z serwisu Pixabay:

- zdjęcia, ilustracje i wektory (podkomenda `szukaj`);
- filmy (podkomenda `filmy`).

Wynik zawiera metadane: autora, adres strony i tagi.
Program jest cienkim klientem API w wersji Danaco.

Należy do rodziny wyszukiwania gotowych zasobów zamiast generowania nowych.
Pozostałe programy rodziny to `muzea-cc0` i `freesound`.

### Kiedy użyć `pixabay`

- zdjęcie tła albo film do makiety;
- ilustracja lub wektor z licencją pozwalającą na użycie komercyjne;
- gdy Openverse, Unsplash i Pexels nie mają odpowiedniego ujęcia;
- wyszukiwanie fraz po polsku (`--jezyk pl`);
- zasób z autorem i adresem strony do dokumentacji.

### Kiedy nie używać

- Brak klucza: `zdjecia-szukaj` (offline, Unsplash Lite) albo `szukaj-zdjec` (Openverse, Wikimedia).
- Dzieła historyczne CC0: `muzea-cc0`.
- Logo i znak towarowy: licencja Pixabay tego zabrania.
- Druk i tło 4K z pobranego pliku: plik ma 1280 px; pobierz oryginał ze strony.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| zdjęcia bez klucza, offline | `zdjecia-szukaj` | Unsplash Lite |
| zdjęcia z Openverse i Wikimedia | `szukaj-zdjec` | opcja `--duze` dla dużych plików |
| dzieła z domeny publicznej | `muzea-cc0` | Met, AIC, Smithsonian |
| audio, NASA, banki stock | `stock-szukaj` | wiele źródeł naraz |
| efekty dźwiękowe CC0 | `freesound` | wymaga klucza |
| skalowanie i kadrowanie pobranego obrazu | `magick` | po pobraniu |
| kompresja obrazu pod publikację | `caesiumclt` | po skalowaniu |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/pixabay` |
| Wersja | klient API |
| Klucz API | zmienna `PIXABAY_API_KEY`, plik z `PIXABAY_API_KEY_FILE` albo `/etc/danaco/klucze/pixabay` |
| Opis w rejestrze | `danaco-id-0591`, dział `grafika` |
| Rodzina | wyszukiwanie zasobów CC0 i stock |

### Gdzie działa

- Program działa na danaco-nexus i wymaga dostępu do sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-grafika`.
- Klucz czyta sam; nie wypisuj klucza na ekran.
- Wyniki pobieraj do katalogu projektu lub `$TMPDIR`, nie do katalogu domowego.

### Klucz API

- Klucz jest darmowy.
- Bez klucza program kończy się komunikatem `Brak klucza API` i kodem 1.
- Z kluczem nieprawidłowym zwraca `Pixabay: blad HTTP 400` z `Invalid or missing API key`.
- Szczegóły: `references/licencja-klucz-i-wybor-zrodla.md`.

## 4. Opcje i wzorce wywołań

```
pixabay szukaj FRAZA [--typ photo|illustration|vector] [--min-szer PIKSELE] [-n LICZBA] [--pobierz KATALOG] [--jezyk JEZYK]
pixabay filmy FRAZA [-n LICZBA] [--pobierz KATALOG] [--jezyk JEZYK]
```

| Opcja | Znaczenie |
|---|---|
| `szukaj FRAZA` | wyszukuje zdjęcia, ilustracje i wektory |
| `filmy FRAZA` | wyszukuje filmy |
| `--typ photo\|illustration\|vector` | rodzaj zasobu (tylko w `szukaj`) |
| `--min-szer PIKSELE` | minimalna szerokość oryginału |
| `-n LICZBA` | liczba wyników |
| `--pobierz KATALOG` | pobiera pliki do katalogu |
| `--jezyk JEZYK` | język zapytania i tagów, np. `pl` |
| `--help` | skrót opcji |

Pomiary, rozdzielczość i język: `references/pomiary-rozdzielczosc-i-jezyk.md`.
Klucz, licencja i wybór źródła: `references/licencja-klucz-i-wybor-zrodla.md`.

### Wzorce wywołań

Zdjęcia dużych oryginałów:

```
pixabay szukaj "gory mgla" --min-szer 3000 --pobierz zdjecia/
```

Zdjęcia z filtrem typu:

```
pixabay szukaj "mountains fog" --typ photo --min-szer 3000 -n 5 --pobierz px
```

Fraza po polsku:

```
pixabay szukaj "prezent świąteczny" --jezyk pl -n 10
```

Filmy:

```
pixabay filmy "ocean" -n 5 --pobierz filmy
```

## 5. Zasady pracy

- **Pobrany plik ma 1280 px.** Filtr `--min-szer` dotyczy oryginału; do druku i tła 4K pobierz oryginał ze strony.
- **Licencja Pixabay to nie CC0.** Zakaz sprzedaży niezmienionego pliku, rejestracji jako znak towarowy i użycia w logo.
- **Zapisz źródło.** Autor, adres strony i data pobrania trafiają do dokumentacji projektu.
- **Frazy po polsku wolno.** Użyj `--jezyk pl` zamiast tłumaczenia.
- **Filmy osobną podkomendą.** `filmy`, nie `szukaj --typ`.
- **Zacznij od małego `-n`.** Przejrzyj wyniki, zanim pobierzesz dużo plików.
- **Nie wypisuj klucza.** Stan klucza oceniaj po komunikacie programu.
- **Wynik pobieraj do projektu.** Katalog domowy jest zamknięty do zapisu.

### Rozmiary

| Zastosowanie | Czy wystarcza 1280 px |
|---|---|
| strona WWW, makieta, miniatura | tak |
| tło ekranu 4K | nie |
| druk | nie |

### Jak działa program

1. Program składa zapytanie do API Pixabay z frazą, typem, minimalną szerokością i językiem.
2. Odpowiedź zawiera autora, adres strony, tagi i adresy plików.
3. Z opcją `--pobierz` program zapisuje pliki w wybranym katalogu.
4. Pobierany jest plik o szerokości 1280 px, niezależnie od rozmiaru oryginału.

### Różnice względem licencji CC0

| Cecha | CC0 | Licencja Pixabay |
|---|---|---|
| użycie komercyjne | tak | tak |
| atrybucja | niewymagana | niewymagana |
| sprzedaż niezmienionego pliku | dozwolona | zakazana |
| znak towarowy, logo | dozwolone | zakazane |

## 6. Przepisy

Przepisy sprawdzają opcje programu i obróbkę pobranego obrazu na obrazie utworzonym przez `magick`.
Wyszukiwanie i pobieranie wymaga klucza i sieci, więc jest opisane jako przepis bez uruchomienia.

### 6.1. Próba działania z rejestru

```bash przepis
pixabay --help > /dev/null 2>&1 && echo pixabay-dziala
# oczekiwane: pixabay-dziala
```

### 6.2. Pomoc opisuje wyszukiwanie obrazów i filmów

```bash przepis
pixabay --help 2>&1 | awk '/szukaj/ {a = 1} /filmy/ {b = 1} END {print (a && b) ? "szukaj-i-filmy" : "brak"}'
# oczekiwane: szukaj-i-filmy
```

### 6.3. Pomoc wyszukiwania opisuje szerokość i język

```bash przepis
pixabay szukaj --help 2>&1 | awk '/min-szer/ {a = 1} /jezyk/ {b = 1} END {print (a && b) ? "opcje-opisane" : "brak"}'
# oczekiwane: opcje-opisane
```

### 6.4. Klucz nieprawidłowy kończy się odmową

```bash przepis
echo "klucz-probny" > klucz.txt
PIXABAY_API_KEY_FILE=klucz.txt pixabay szukaj test > /dev/null 2>&1 || echo odmowa-oczekiwana
# oczekiwane: odmowa-oczekiwana
```

### 6.5. Zmniejszenie obrazu do 1280 px

```bash przepis
magick -size 3000x2000 xc:gray tlo.png
magick tlo.png -resize 1280x tlo_web.png
magick identify -format '%w' tlo_web.png
# oczekiwane: 1280
```

### 6.6. Kadr kwadratowy do mediów społecznościowych

```bash przepis
magick -size 1280x720 xc:gray zdjecie.png
magick zdjecie.png -resize 1080x1080^ -gravity center -extent 1080x1080 kwadrat.png
magick identify -format '%wx%h' kwadrat.png
# oczekiwane: 1080x1080
```

### 6.7. Wynik w katalogu projektu

```bash przepis
mkdir -p zdjecia
magick -size 100x100 xc:gray zdjecia/probka.png
ls zdjecia | awk 'END {print "plikow: " NR}'
# oczekiwane: plikow: 1
```

### 6.8. Wyszukiwanie zdjęć

```bash przepis-bez-uruchomienia
# powód: wymaga klucza API i dostępu do sieci
pixabay szukaj "gory mgla" --min-szer 3000 --pobierz zdjecia/
```

### 6.9. Wyszukiwanie filmów

```bash przepis-bez-uruchomienia
# powód: wymaga klucza API i dostępu do sieci
pixabay filmy "ocean" -n 5 --pobierz filmy
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Brak klucza API`, kod 1 | brak klucza | `PIXABAY_API_KEY_FILE` albo prośba o klucz do właściciela |
| `blad HTTP 400`, `Invalid or missing API key` | klucz nieprawidłowy | poprawny klucz |
| pobrany plik ma 1280 px | API udostępnia wersję `largeImageURL` | oryginał ze strony albo `szukaj-zdjec --duze` |
| `--min-szer` nie zmienia rozmiaru pobrania | filtr dotyczy oryginału | skontroluj `magick identify` |
| obraz w logo klienta | licencja zabrania znaku towarowego | inny obraz lub własna grafika |
| odsprzedaż pobranego pliku | licencja zabrania sprzedaży niezmienionego pliku | zmień materiał lub użyj jako element projektu |
| filmy nie pojawiają się w `szukaj` | filmy mają osobną podkomendę | `pixabay filmy` |
| `Permission denied` przy zapisie | zapis w katalogu domowym | `--pobierz` w katalogu projektu |

## 8. Weryfikacja wyniku

- Pobrane pliki leżą w katalogu projektu.
- Rzeczywisty rozmiar pliku sprawdzono (`magick identify`).
- Rozmiar wystarcza do przeznaczenia.
- Autor i adres strony zapisano w dokumentacji.
- Obraz nie trafia do logo ani znaku towarowego.
- Materiał nie jest sprzedawany w niezmienionej postaci.
- Obraz przeznaczony do sieci zmniejszono i skompresowano.
- Klucz nie pojawił się w żadnym pliku ani logu.

## 9. Licencja programu

`pixabay` jest klientem API napisanym w Danaco.
Nie zawiera modeli ani danych z osobną licencją.

Pobrane materiały podlegają licencji Pixabay:

- użycie komercyjne bez atrybucji jest dozwolone;
- sprzedaż niezmienionego pliku jest zakazana;
- rejestracja obrazu jako znaku towarowego jest zakazana;
- licencja jest własnym regulaminem serwisu, nie CC0.

Regulamin serwisu może się zmieniać niezależnie od programu.
Zapis autora, adresu strony i daty pobrania dokumentuje warunki, na jakich materiał trafił do projektu.

## 10. Procedury krok po kroku

### 10.1. Zdjęcie tła do makiety

1. Sformułuj frazę, po polsku (`--jezyk pl`) albo po angielsku.
2. Uruchom `pixabay szukaj FRAZA --typ photo -n 10`.
3. Wybierz kandydata i pobierz go z `--pobierz`.
4. Sprawdź rozmiar pobranego pliku.
5. Zapisz autora i adres strony w dokumentacji.

### 10.2. Tło do druku lub ekranu 4K

1. Wyszukaj zdjęcie z `--min-szer 3000`.
2. Z wyniku odczytaj adres strony obrazu.
3. Pobierz oryginał ręcznie ze strony.
4. Alternatywnie użyj `szukaj-zdjec --duze` albo `muzea-cc0`.
5. Zapisz źródło w dokumentacji.

### 10.3. Film stockowy

1. Uruchom `pixabay filmy FRAZA -n 5`.
2. Przejrzyj wyniki i wybierz film.
3. Pobierz go z `--pobierz filmy`.
4. Sprawdź czas trwania i rozdzielczość (`ffprobe`).
5. Zapisz autora i adres strony.

### 10.4. Ilustracja lub wektor

1. Uruchom `pixabay szukaj FRAZA --typ vector -n 10`.
2. Pobierz wybrany wektor.
3. Dostosuj kolory i kompozycję w projekcie.
4. Zapisz źródło w dokumentacji.

### 10.5. Brak klucza API

1. Odczytaj komunikat `Brak klucza API`.
2. Sprawdź, czy ustawiono `PIXABAY_API_KEY_FILE`.
3. Jeśli klucza nie ma, poproś właściciela o klucz i podaj, że jest darmowy.
4. Do czasu otrzymania klucza użyj `zdjecia-szukaj` albo `szukaj-zdjec`.

### 10.6. Obraz do mediów społecznościowych

1. Pobierz zdjęcie.
2. Skadruj: `magick wejscie.jpg -resize 1080x1080^ -gravity center -extent 1080x1080 kwadrat.jpg`.
3. Skompresuj wynik (`caesiumclt`).
4. Zapisz źródło w dokumentacji.

### 10.7. Obraz do strony WWW

1. Pobierz zdjęcie (1280 px wystarcza).
2. Zmniejsz do szerokości układu strony.
3. Skompresuj i przygotuj warianty formatów.
4. Dodaj tekst alternatywny na stronie.

### 10.8. Dokumentacja pochodzenia

1. Z wyniku wyszukiwania zapisz autora, adres strony i tagi.
2. Dodaj datę pobrania.
3. Zapisz informację, że obowiązuje licencja Pixabay.
4. Dołącz zapis do dokumentacji projektu.

### 10.9. Kontrola przed oddaniem

1. Sprawdź rozmiar pobranych plików.
2. Upewnij się, że żaden obraz nie trafia do logo.
3. Sprawdź, czy źródła są udokumentowane.
4. Zapisz parametry w raporcie dostawy.

### 10.10. Sprzątanie

1. Usuń pobrania próbne poleceniem `rm`.
2. Zostaw wybrane pliki w katalogu projektu.
3. Usuń plik z kluczem próbnym, jeśli powstał.

### 10.11. Dobór frazy wyszukiwania

1. Opisz motyw jednym lub dwoma słowami.
2. Wybierz język frazy: polski z `--jezyk pl` albo angielski.
3. Zacznij od frazy ogólnej i zawężaj ją.
4. Zmień frazę na bliskoznaczną, gdy wyniki nie pasują.
5. Zwiększ `-n`, gdy wyników jest za mało do wyboru.

### 10.12. Seria zdjęć o spójnym stylu

1. Wyszukaj kilka motywów tą samą frazą bazową.
2. Pobierz po kilku kandydatów dla każdego.
3. Wybierz zdjęcia o podobnej tonacji.
4. Zmniejsz je do tego samego rozmiaru i skompresuj tak samo.
5. Zapisz źródła wszystkich zdjęć w dokumentacji.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| Pixabay | serwis z darmowymi zdjęciami, ilustracjami, wektorami i filmami |
| licencja Pixabay | własny regulamin serwisu, nie CC0 |
| CC0 | zrzeczenie się praw autorskich, brak ograniczeń |
| wektor | grafika skalowalna bez utraty jakości |
| `largeImageURL` | wersja obrazu 1280 px udostępniana przez API |
| `--min-szer` | filtr minimalnej szerokości oryginału |
| `--jezyk` | język zapytania i tagów |
| znak towarowy | oznaczenie firmy chronione prawem |
| tło 4K | obraz o szerokości około 3840 px |

## 12. Najczęstsze pytania

**Czy program wymaga klucza?**
Tak. Klucz jest darmowy.

**Gdzie podać klucz?**
W zmiennej `PIXABAY_API_KEY`, w pliku wskazanym przez `PIXABAY_API_KEY_FILE` albo w `/etc/danaco/klucze/pixabay`.

**Jaki rozmiar ma pobrany plik?**
1280 px, mimo filtra `--min-szer`.

**Jak uzyskać większy plik?**
Pobierz oryginał ręcznie ze strony obrazu albo użyj `szukaj-zdjec --duze`.

**Czy mogę używać obrazów komercyjnie?**
Tak, z ograniczeniami licencji Pixabay.

**Czy muszę podać autora?**
Nie, ale zapisz go w dokumentacji projektu.

**Czy mogę użyć obrazu w logo?**
Nie. Licencja zabrania użycia jako znaku towarowego.

**Czy mogę wyszukiwać po polsku?**
Tak, z opcją `--jezyk pl`.

**Jak znaleźć film?**
Podkomendą `filmy`.

**Czy Pixabay to to samo co CC0?**
Nie. Licencja Pixabay ma zakazy, których CC0 nie ma.

**Gdzie zapisać pobranie?**
W katalogu projektu, nie w katalogu domowym.

**Co zrobić bez klucza?**
Poproś właściciela o klucz albo użyj `zdjecia-szukaj` lub `szukaj-zdjec`.

**Czy program działa bez sieci?**
Nie. Wymaga dostępu do API Pixabay.

## 13. Lista kontrolna przed oddaniem

- [ ] Klucz nie został ujawniony w żadnym pliku ani logu.
- [ ] Rozmiar pobranych plików sprawdzono.
- [ ] Rozmiar wystarcza do przeznaczenia.
- [ ] Do druku i tła 4K użyto oryginału.
- [ ] Obraz nie trafia do logo ani znaku towarowego.
- [ ] Autor i adres strony zapisano w dokumentacji.
- [ ] Obrazy do sieci zmniejszono i skompresowano.
- [ ] Wyniki zapisano w katalogu projektu.
- [ ] Parametry zapisano w raporcie dostawy.
- [ ] Pobrania próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/pomiary-rozdzielczosc-i-jezyk.md](references/pomiary-rozdzielczosc-i-jezyk.md) | gdy oceniasz rozmiar pobranych plików, szukasz po polsku albo potrzebujesz filmu |
| [references/licencja-klucz-i-wybor-zrodla.md](references/licencja-klucz-i-wybor-zrodla.md) | gdy program zgłasza błąd klucza, dokumentujesz źródło lub wybierasz wyszukiwarkę |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pixabay` · danaco-id-0591 · plik `SKILL.md`
