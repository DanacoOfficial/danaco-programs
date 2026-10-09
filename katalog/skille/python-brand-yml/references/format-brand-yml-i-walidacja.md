---
skill: python-brand-yml
danaco-id: danaco-id-0599
program: python-brand-yml
plik: references/format-brand-yml-i-walidacja.md
temat: "Plik _brand.yml (Posit brand.yml): struktura, role kolorów, typografia, walidacja Pydantic i typowe błędy"
---

# Format _brand.yml i walidacja

## Kiedy czytać ten plik

Czytaj go, gdy trzeba napisać albo poprawić plik `_brand.yml` marki klienta, gdy `Brand.from_yaml` zgłasza
`ValidationError`, gdy rola koloru (`primary`) zwraca nie to, czego się spodziewasz albo gdy trzeba ustalić, które
pola marki odczytuje biblioteka `brand_yml` w wersji 0.2.0.

## Spis treści

1. Czym jest _brand.yml
2. Uruchamianie na serwerze
3. Sekcje pliku
4. Paleta i role kolorów
5. Typografia
6. Odczyt w kodzie
7. Błędy walidacji
8. Licencja

## 1. Czym jest _brand.yml

`_brand.yml` to otwarty standard firmy Posit (używany także w Quarto): jeden ręcznie utrzymywany plik z
identyfikacją marki, czyli paletą, rolami kolorów, krojami i logo. Biblioteka `brand_yml` czyta plik i waliduje
go w całości (Pydantic), więc literówka w strukturze daje precyzyjny błąd, a nie ciche przyjęcie złych danych.
Plik jest źródłem prawdy o marce: z niego wyprowadza się tokeny CSS, motywy dokumentów i aplikacji.

## 2. Uruchamianie na serwerze

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/python-brand-yml` |
| rodzaj | interpreter Pythona ze środowiska z pakietem `brand_yml`, bez własnego CLI |
| wersja biblioteki | 0.2.0 |
| użycie | `python-brand-yml -c "kod"` albo `python-brand-yml skrypt.py argumenty` |

Polecenie bez argumentów otwiera interaktywny interpreter, który czeka na standardowe wejście, więc w skryptach
zawsze podawaj `-c` albo plik `.py`.

## 3. Sekcje pliku

| Sekcja | Zawartość |
|---|---|
| `meta` | dane opisowe marki, w tym nazwa (`name`); odczyt: `Brand.meta.name` |
| `color` | `palette` (nazwane kolory) oraz role (`primary`, `background`, `foreground`, `danger` i inne) |
| `typography` | `fonts` (źródła krojów), role tekstowe `base`, `headings`, `monospace` |
| `logo` | ścieżki lub odnośniki do logo marki |

Przykładowy plik z wszystkimi używanymi tu sekcjami: `assets/przyklad-brand.yml`.

## 4. Paleta i role kolorów

`color.palette` nadaje nazwy kolorom (`fiolet: "#7c5cff"`). Role semantyczne wskazują kolor z palety po nazwie
(`primary: fiolet`) albo podają wartość wprost. Zasady:

- Role mogą wskazywać nazwę z palety; odczyt `Brand.color.to_dict()` zwraca rolę już rozwiązaną do wartości HEX
  (dla `primary: fiolet` wynik to `#7c5cff`).
- Surowy plik YAML zachowuje odwołanie do nazwy, a `model_dump` biblioteki rozwiązuje je od razu, dlatego skrypt
  `scripts/brand-na-dtcg.py` czyta role z surowego YAML, żeby w tokenach zostały odwołania.
- Wartości HEX ujmuj w cudzysłów, bo `#` zaczyna komentarz w YAML.
- Nazwy palety pisz małymi literami bez polskich znaków i bez spacji; nazwa z palety jest później częścią nazwy
  zmiennej CSS.

## 5. Typografia

Sekcja `typography.fonts` opisuje źródła krojów. Najprostszy, przetestowany wariant to `source: google` z samą
nazwą rodziny:

```yaml
typography:
  fonts:
    - family: Inter
      source: google
  base:
    family: Inter
    size: 16px
    line-height: 1.5
```

Źródło `source: file` z lokalnymi plikami wymaga struktury obiektowej wokół każdej ścieżki pliku (para klucz i
wartość), a nie samego ciągu znaków; dokładną specyfikację podaje dokumentacja standardu (brand.posit.co) i nie
da się jej bezpiecznie odgadnąć z przykładów kolorów. Gdy krój jest w Google Fonts, używaj `source: google`.

Role tekstowe `base`, `headings` i `monospace` przyjmują `family`, `size`, `weight` i `line-height`. Rozmiar podawaj
z jednostką (`16px`, `1rem`).

## 6. Odczyt w kodzie

```python
from brand_yml import Brand
marka = Brand.from_yaml("_brand.yml")
print(marka.meta.name, marka.color.palette, marka.color.to_dict().get("primary"), marka.typography.base)
```

Wynik dla pliku z paletą „fiolet” i „granat”: nazwa `full='Danaco'`, paleta
`{'fiolet': '#7c5cff', 'granat': '#0b0d14'}`, `primary` rozwiązane do `#7c5cff`, typografia bazowa
`family='Inter' size='1rem'`.

## 7. Błędy walidacji

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ValidationError` z `typography.fonts.0.file.files.0` i `Input should be a valid dictionary` | ścieżka pliku kroju podana jako goły ciąg znaków | obiekt zamiast ciągu albo `source: google` |
| błąd przy roli koloru | odwołanie do nieistniejącej nazwy palety | popraw nazwę w palecie albo w roli |
| `python-brand-yml` wisi | uruchomiony bez `-c` i pliku | podaj `-c` albo skrypt |

Błąd walidacji jest techniczny, ale dokładny: wskazuje ścieżkę pola. Walidacja przy wczytaniu wychwytuje literówki,
które inaczej wyszłyby dopiero w dalszym kodzie.

## 8. Licencja

Biblioteka `brand_yml` (projekt Posit) jest na licencji MIT, więc użycie komercyjne jest wolne. Sam standard
`_brand.yml` to otwarta specyfikacja bez ograniczeń użycia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-brand-yml` · danaco-id-0599 · plik `references/format-brand-yml-i-walidacja.md`
