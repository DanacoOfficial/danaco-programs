---
name: python-brand-yml
description: "Polecenie python-brand-yml to interpreter Pythona ze środowiska z biblioteką brand_yml 0.2.0 (standard Posit brand.yml), który wczytuje i waliduje jeden plik _brand.yml z identyfikacją marki: paletą, rolami kolorów, krojami i logo, i jest źródłem tokenów CSS oraz motywów. Sięgaj po ten skill, gdy pada: opisz markę klienta w jednym pliku, odczytaj kolory i kroje marki, zwaliduj plik _brand.yml, zrób tokeny CSS lub DTCG z pliku marki, rola primary zwraca nazwę zamiast koloru, błąd ValidationError w typography, potok z _brand.yml do style-dictionary. Nie służy do wyciągania tokenów z działającej strony (to dembrandt)."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Biblioteka brand_yml (Posit): licencja MIT; standard _brand.yml jest otwartą specyfikacją bez ograniczeń użycia"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0599
  program: python-brand-yml
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.2.0"
---

# python-brand-yml

Skill programu `python-brand-yml`: odczyt i walidacja pliku `_brand.yml`. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/`, `scripts/` i `assets/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `python-brand-yml`

`python-brand-yml` jest interpreterem Pythona ze środowiska, w którym zainstalowana jest biblioteka `brand_yml`
(wersja 0.2.0, projekt Posit). Biblioteka wczytuje plik `_brand.yml`, czyli jedno, ręcznie utrzymywane źródło
prawdy o marce: paletę, role kolorów, kroje i logo. Wczytanie waliduje cały plik (Pydantic), więc błąd w strukturze
kończy się czytelnym komunikatem, a nie cichym przyjęciem złych danych.

Typowe zlecenia:

- opis marki klienta w jednym pliku,
- kolory i kroje marki jako źródło tokenów CSS,
- walidacja pliku `_brand.yml` przed użyciem,
- tokeny W3C DTCG z pliku marki do `style-dictionary`, Penpota i innych narzędzi.

Czego `python-brand-yml` nie robi:

- nie ma własnego polecenia CLI: to interpreter, więc zawsze `python-brand-yml -c "kod"` albo skrypt `.py`,
- nie wyciąga tokenów z działającej strony (to `dembrandt`),
- nie generuje zmiennych CSS, Androida ani iOS z tokenów (to `style-dictionary`),
- nie waliduje pliku `tokens.json` w formacie DTCG (to `terrazzo`).

## 2. Kiedy `python-brand-yml`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| marka jest opisana w `_brand.yml`, trzeba ją odczytać | `python-brand-yml` |
| walidacja struktury pliku marki | `python-brand-yml` |
| tokeny DTCG z `_brand.yml` | `python-brand-yml` ze skryptem `scripts/brand-na-dtcg.py` |
| zmienne CSS, Android, iOS z tokenów | `style-dictionary` |
| walidacja `tokens.json` w DTCG | `terrazzo` |
| tokeny z istniejącej strony | `dembrandt` |
| przeliczanie i porównywanie kolorów | `pastel`, `python-kolor` |

Zasada wyboru: gdy marka jest już zapisana w pliku, użyj `python-brand-yml`; gdy marka istnieje tylko jako strona
WWW, najpierw `dembrandt`, potem uporządkowane wyniki zapisz w `_brand.yml`.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `python-brand-yml` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/python-brand-yml` |
| biblioteka | `brand_yml` 0.2.0 |
| dziedzina w rejestrze | grafika |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| powiązane programy | `style-dictionary`, `terrazzo`, `pastel`, `python-kolor` |

Gdzie działa:

- na `danaco-nexus` polecenie `python-brand-yml` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Pliki marki i wyniki zapisuj w katalogu projektu, a pliki tymczasowe w `$TMPDIR`, nigdy w `~`.

## 4. Użycie

| Wywołanie | Działanie |
|---|---|
| `python-brand-yml -c "kod"` | wykonuje kod Pythona z dostępną biblioteką `brand_yml` |
| `python-brand-yml skrypt.py arg ...` | uruchamia skrypt z argumentami |
| `python-brand-yml` bez argumentów | otwiera interaktywny interpreter, który czeka na wejście; w skryptach nie używaj |

Najczęściej używane elementy biblioteki:

| Element | Działanie |
|---|---|
| `Brand.from_yaml(plik)` | wczytuje i waliduje plik |
| `.meta` | dane opisowe marki, na przykład nazwa |
| `.color.palette` | paleta: nazwy kolorów i ich wartości |
| `.color.to_dict()` | role kolorów rozwiązane do wartości HEX |
| `.typography` | kroje i role tekstowe (`base`, `headings`, `monospace`) |

## 5. Jak czytać wynik

- Paleta jest słownikiem nazw i wartości HEX, na przykład `{'fiolet': '#7c5cff'}`.
- Rola (`primary`) wskazująca nazwę z palety zwraca z `to_dict()` już rozwiązaną wartość HEX.
- Surowy plik YAML zachowuje nazwę z palety; skrypt `scripts/brand-na-dtcg.py` czyta role z surowego YAML, żeby
  tokeny zachowały odwołania `{color.palette.nazwa}`.
- `ValidationError` wskazuje ścieżkę błędnego pola, na przykład `typography.fonts.0.file.files.0`.

Format pliku i walidacja: `references/format-brand-yml-i-walidacja.md`.

## 6. Zasady działania

1. Wartości HEX w YAML zapisuj w cudzysłowie, bo `#` zaczyna komentarz.
2. Dla krojów dostępnych w Google Fonts używaj `source: google` z samą nazwą rodziny.
3. `source: file` wymaga struktury obiektowej wokół ścieżki pliku; nie zgaduj jej, czytaj dokumentację standardu.
4. Nazwy palety pisz małymi literami bez polskich znaków i spacji, bo trafiają do nazw zmiennych CSS.
5. Przed użyciem pliku w potoku wczytaj go `Brand.from_yaml` i sprawdź, że nie ma błędów.
6. Wynik przekazuj dalej jako DTCG, nie jako ręcznie przepisane wartości.
7. Role definiuj odwołaniem do palety, a nie powtórzoną wartością.
8. Wyniki zapisuj w katalogu projektu.

## 7. Skala

| Pozycja | Wartość |
|---|---|
| biblioteka | `brand_yml` 0.2.0 |
| warstwy tokenów w pliku | prymitywy (paleta) i role |
| przykładowy plik | 4 kolory palety, 4 role, kroje `base` i `headings` |
| rola `primary` w próbie | rozwiązana z `fiolet` do `#7c5cff` |

## 8. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Plik marki
kopiowany jest z `assets/przyklad-brand.yml`. Każdy przepis jest samodzielny.

### Przepis 1: biblioteka jest dostępna

```bash przepis
python-brand-yml -c 'import brand_yml; print("brand_yml gotowa")'
# oczekiwane: brand_yml gotowa
```

### Przepis 2: paleta marki

```bash przepis
cp $SKILL_DIR/assets/przyklad-brand.yml _brand.yml
python-brand-yml -c "from brand_yml import Brand; print(Brand.from_yaml('_brand.yml').color.palette)"
# oczekiwane: 'fiolet': '#7c5cff'
```

### Przepis 3: rola kolorów rozwiązana do HEX

```bash przepis
cp $SKILL_DIR/assets/przyklad-brand.yml _brand.yml
python-brand-yml -c "from brand_yml import Brand; print(Brand.from_yaml('_brand.yml').color.to_dict().get('primary'))"
# oczekiwane: #7c5cff
```

### Przepis 4: nazwa marki

```bash przepis
cp $SKILL_DIR/assets/przyklad-brand.yml _brand.yml
python-brand-yml -c "from brand_yml import Brand; print(Brand.from_yaml('_brand.yml').meta.name)"
# oczekiwane: Danaco
```

### Przepis 5: typografia bazowa

```bash przepis
cp $SKILL_DIR/assets/przyklad-brand.yml _brand.yml
python-brand-yml -c "from brand_yml import Brand; print(Brand.from_yaml('_brand.yml').typography.base)"
# oczekiwane: Inter
```

### Przepis 6: tokeny DTCG z pliku marki

```bash przepis
cp $SKILL_DIR/assets/przyklad-brand.yml _brand.yml
python-brand-yml $SKILL_DIR/scripts/brand-na-dtcg.py _brand.yml tokeny.json
# oczekiwane: 4 kolorów palety, 4 ról
```

### Przepis 7: odwołania w rolach tokenów

```bash przepis
cp $SKILL_DIR/assets/przyklad-brand.yml _brand.yml
python-brand-yml $SKILL_DIR/scripts/brand-na-dtcg.py _brand.yml tokeny.json
grep -c '{color.palette.fiolet}' tokeny.json
# oczekiwane: 1
```

### Przepis 8: poprawność pliku JSON

```bash przepis
cp $SKILL_DIR/assets/przyklad-brand.yml _brand.yml
python-brand-yml $SKILL_DIR/scripts/brand-na-dtcg.py _brand.yml tokeny.json
python-brand-yml -c "import json; json.load(open('tokeny.json')); print('json poprawny')"
# oczekiwane: json poprawny
```

### Przepis 9: zmienne CSS przez style-dictionary

```bash przepis
cp $SKILL_DIR/assets/przyklad-brand.yml _brand.yml
python-brand-yml $SKILL_DIR/scripts/brand-na-dtcg.py _brand.yml tokeny.json
cat > sd.config.json <<'KONIEC'
{"source": ["tokeny.json"],
 "platforms": {"css": {"transformGroup": "css", "buildPath": "build/",
   "files": [{"destination": "tokeny.css", "format": "css/variables",
              "options": {"outputReferences": true}}]}}}
KONIEC
style-dictionary build --config sd.config.json
grep 'color-role-primary' build/tokeny.css
# oczekiwane: var(--color-palette-fiolet)
```

### Przepis 10: błąd walidacji przy błędnej strukturze krojów

```bash przepis
cat > zly.yml <<'KONIEC'
meta:
  name: Test
typography:
  fonts:
    - family: Satoshi
      source: file
      files: [Satoshi-Regular.otf]
KONIEC
python-brand-yml -c "from brand_yml import Brand; Brand.from_yaml('zly.yml')" 2>&1 | grep -o 'ValidationError' | head -n 1
# oczekiwane: ValidationError
```

### Przepis 11: interaktywny interpreter (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: bez argumentów program otwiera interaktywny interpreter i czeka na wejście
python-brand-yml
```

### Przepis 12: wysłanie tokenów do Penpota (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: wymaga działającego serwera Penpot i narzędzia penpot-mcp poza zakresem przepisów
penpot-mcp
```

Plik `tokeny.json` w formacie DTCG przyjmie Penpot; sposób importu opisuje skill `penpot-mcp`.

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ValidationError` w `typography.fonts` | ścieżka pliku kroju jako ciąg znaków | obiekt zamiast ciągu albo `source: google` |
| rola zwraca HEX, a potrzebna jest nazwa | `to_dict()` rozwiązuje role | czytaj surowy YAML (skrypt `brand-na-dtcg.py`) |
| polecenie wisi | uruchomione bez `-c` i pliku | podaj `-c` albo skrypt |
| `#` w YAML ucięty | brak cudzysłowu | `"#7c5cff"` |
| role w CSS jako kopie wartości | brak `outputReferences` | włącz opcję w konfiguracji `style-dictionary` |
| polskie znaki w nazwach zmiennych | nazwy palety z ogonkami | nazwy bez polskich znaków |
| tokeny odrzucone przez narzędzie | błędna struktura DTCG | `terrazzo` do walidacji |
| nowa marka bez pliku | brak `_brand.yml` | zacznij od przykładu z `assets` |

## 10. Mapa: cel i polecenie

| Cel zlecenia | Polecenie |
|---|---|
| odczytać paletę | `python-brand-yml -c "from brand_yml import Brand; print(Brand.from_yaml('_brand.yml').color.palette)"` |
| odczytać rolę koloru | `... .color.to_dict().get('primary')` |
| odczytać nazwę marki | `... .meta.name` |
| odczytać typografię | `... .typography.base` |
| zwalidować plik | `Brand.from_yaml('_brand.yml')` bez błędu |
| tokeny DTCG | `python-brand-yml scripts/brand-na-dtcg.py _brand.yml tokeny.json` |
| zmienne CSS | `style-dictionary build --config sd.config.json` |
| walidacja DTCG | `terrazzo` |

## 11. Potok tokenów w skrócie

1. Napisz albo uzupełnij `_brand.yml`, zaczynając od `assets/przyklad-brand.yml`.
2. Zwaliduj plik i zamień na DTCG skryptem `scripts/brand-na-dtcg.py`.
3. Zbuduj zmienne CSS `style-dictionary` z `outputReferences`.
4. Sprawdź kontrast par tekst i tło.

Warstwy tokenów, konfiguracja `style-dictionary` i porządkowanie palety: `references/potok-tokenow-dtcg-i-css.md`.

## 12. Diagnoza: plik marki nie działa

### Błąd walidacji

1. Przeczytaj ścieżkę pola w komunikacie.
2. Sprawdź wcięcia i cudzysłowy w YAML.
3. Dla krojów spróbuj `source: google`.
4. Porównaj z `assets/przyklad-brand.yml`.

### Rola ma złą wartość

1. Sprawdź nazwę wskazywaną w roli: musi istnieć w palecie.
2. Sprawdź wielkość liter.
3. Zapisz rolę nazwą z palety, nie powtórzoną wartością.

### Tokeny są puste

1. Sprawdź, czy plik ma sekcję `color`.
2. Uruchom skrypt na przykładowym pliku i porównaj liczby.
3. Sprawdź uprawnienia zapisu w katalogu wyjściowym.

### Zmienne CSS nie mają odwołań

1. Dodaj `outputReferences` w konfiguracji `style-dictionary`.
2. Sprawdź, czy role w `tokeny.json` mają wartość w nawiasach klamrowych.

## 13. Wzorce wywołań

Wzorzec odczytu:

```
python-brand-yml -c "from brand_yml import Brand; print(Brand.from_yaml('_brand.yml').color.palette)"
```

Wzorzec konwersji:

```
python-brand-yml skrypt.py _brand.yml tokeny.json
```

Wzorzec ma zawsze część wczytania i część wyboru:

- wczytanie: `Brand.from_yaml(plik)` (walidacja),
- wybór: `.color.palette`, `.color.to_dict()`, `.meta`, `.typography`,
- potok: skrypt DTCG, potem `style-dictionary`.

## 14. Szablon notatki do zlecenia

Przy zleceniu na markę zapisz w notatce zadania (nie w repozytorium):

| Pole | Wartość |
|---|---|
| marka | nazwa klienta |
| plik źródłowy | ścieżka `_brand.yml` |
| paleta | nazwy i wartości |
| role | `primary`, `background`, `foreground`, `danger` i inne |
| kroje | rodzina i źródło |
| walidacja | wynik `Brand.from_yaml` |
| tokeny | ścieżki `tokeny.json` i `build/tokeny.css` |
| kontrast | wynik kontroli par tekst i tło |

## 15. Czego nie robić

- Nie odczytuj marki z pliku ręcznie, pomijając walidację.
- Nie zgaduj struktury `source: file`.
- Nie duplikuj wartości kolorów w rolach, gdy można odwołać się do palety.
- Nie wpisuj kolorów w nazwach palety (nazwa ma mieć znaczenie, nie wartość).
- Nie uruchamiaj `python-brand-yml` bez `-c` i pliku w skryptach.
- Nie zapisuj wyników w `~`.

## 16. Pytania do zleceniodawcy

Pytaj tylko wtedy, gdy odpowiedzi nie da się ustalić ze zlecenia:

1. Czy istnieje już plik `_brand.yml` albo strona, z której można wyciągnąć tokeny?
2. Jakie są kolory główne, tło i tekst marki?
3. Czy kroje są w Google Fonts, czy własne pliki?
4. Do jakich formatów mają trafić tokeny (CSS, Android, iOS, Penpot)?
5. Czy wymagany jest kontrast WCAG na poziomie AA?

## 17. Pomiary

| Operacja | Wynik |
|---|---|
| wczytanie pliku z paletą „fiolet” | `{'fiolet': '#7c5cff'}` i `primary` `#7c5cff` |
| konwersja przykładu do DTCG | 4 kolory palety, 4 role |
| build CSS | role jako `var(--color-palette-...)` |

## 18. Lista kontrolna przed oddaniem wyniku

- [ ] Plik `_brand.yml` wczytuje się bez błędu.
- [ ] Role wskazują nazwy z palety.
- [ ] `tokeny.json` jest poprawnym JSON.
- [ ] CSS zachowuje odwołania do palety.
- [ ] Kontrast tekstu i tła spełnia WCAG 4,5.
- [ ] Kroje mają źródło `google` lub poprawną strukturę `file`.
- [ ] Wyniki w katalogu projektu; nic w `~`.

## 19. Scenariusze zleceń

### Nowa marka klienta

1. Skopiuj `assets/przyklad-brand.yml` do projektu jako `_brand.yml`.
2. Wpisz paletę, role i kroje marki.
3. Zwaliduj i zbuduj tokeny.

### Marka z istniejącej strony

1. Wyciągnij tokeny programem `dembrandt`.
2. Uporządkuj paletę (scal podobne, ułóż skale, usuń szum).
3. Zapisz wynik w `_brand.yml` i zwaliduj.

### Zmiana koloru głównego

1. Zmień wartość w palecie albo wskaż inną nazwę w roli.
2. Zbuduj tokeny ponownie.
3. Sprawdź kontrast.

### Przekazanie tokenów do Figmy lub Penpota

1. Wygeneruj `tokeny.json` w formacie DTCG.
2. Zwaliduj plik `terrazzo`.
3. Zaimportuj w narzędziu zgodnym z W3C DTCG.

## 20. Pojęcia

| Pojęcie | Znaczenie |
|---|---|
| `_brand.yml` | plik z identyfikacją marki w standardzie Posit |
| paleta | nazwane kolory marki |
| rola | znaczenie koloru (główny, tło, tekst, błąd) wskazujące kolor z palety |
| DTCG | format tokenów projektowych W3C Design Tokens |
| prymityw | surowa wartość tokenu bez znaczenia |
| `outputReferences` | opcja `style-dictionary` zachowująca odwołania w wyniku |
| Pydantic | biblioteka walidująca strukturę pliku |
| ΔE2000 | miara różnicy między barwami |

## 21. Decyzje, które podejmujesz sam

| Sytuacja | Decyzja |
|---|---|
| krój dostępny w Google Fonts | `source: google` |
| rola z kolorem z palety | odwołanie do nazwy, nie wartość |
| brak nazwy dla koloru | nadaj nazwę opisową po polsku bez ogonków |
| tokeny dla wielu platform | DTCG jako format pośredni |
| kontrast poniżej WCAG 4,5 | zgłoś i zaproponuj inny odcień |
| plik nieprzechodzący walidacji | popraw strukturę, nie omijaj walidacji |

## 22. Co zapisać po zakończeniu pracy

- polecenie `python-brand-yml` i skrypt z użytymi argumentami, żeby wynik dało się powtórzyć,
- ścieżkę pliku `_brand.yml` i wynik jego walidacji,
- listę kolorów palety i ról,
- ścieżki `tokeny.json` i `build/tokeny.css`,
- wynik kontroli kontrastu,
- decyzje dotyczące krojów i ich źródeł.

## 23. Ograniczenia biblioteki

- Biblioteka ma wersję 0.2.0: nie zakładaj pól spoza dokumentacji standardu.
- Struktura pliku jest ściśle typowana, więc dodatkowe pola własne mogą zostać odrzucone.
- Odczyt ról rozwiązuje je do wartości, więc odwołania odczytuje się z surowego YAML.
- Biblioteka nie renderuje próbek ani nie sprawdza kontrastu; do tego służą `pastel` i `python-kolor`.
- Narzędzie jest interpreterem, więc nie ma własnej pomocy `--help`.

## 24. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/format-brand-yml-i-walidacja.md` | gdy trzeba napisać lub poprawić `_brand.yml`, zrozumieć role kolorów albo błąd walidacji |
| `references/potok-tokenow-dtcg-i-css.md` | gdy z pliku marki trzeba zrobić tokeny DTCG i CSS albo uporządkować paletę z `dembrandt` |
| `scripts/brand-na-dtcg.py` | gdy trzeba zamienić `_brand.yml` na tokeny DTCG z odwołaniami (przepisy 6 do 9) |
| `assets/przyklad-brand.yml` | gdy potrzebny jest wzorcowy plik marki do przepisów i jako szablon (przepisy 2 do 9) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-brand-yml` · danaco-id-0599 · plik `SKILL.md`
