---
skill: opentelemetry-bootstrap
danaco-id: danaco-id-0314
program: opentelemetry-bootstrap
plik: references/pulapki-i-weryfikacja.md
temat: "Objaw, przyczyna, naprawa dla opentelemetry-bootstrap oraz lista kontrolna weryfikacji wyniku"
---

# Pułapki i weryfikacja

**Kiedy czytać ten plik.** Sięgnij po niego, gdy lista pakietów jest pusta lub nie pasuje do aplikacji, gdy instalacja kończy się błędem uprawnień albo gdy chcesz sprawdzić wynik realnymi poleceniami przed oddaniem.

## Objaw, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| lista nie zawiera biblioteki aplikacji | polecenie z `PATH` widzi tylko pakiety środowiska `semgrep` | uruchom polecenie z venv projektu |
| lista zawiera pakiety, których aplikacja nie używa | biblioteki pochodzą ze środowiska `semgrep` | uruchom polecenie z venv projektu |
| błąd uprawnień przy `-a install` | środowisko `semgrep` należy do root | uruchom z venv projektu, nie z `PATH` |
| po instalacji nadal brak spanów | aplikacja uruchomiona innym interpreterem niż ten, do którego zainstalowano pakiety | uruchom aplikację poleceniem z tego samego venv |
| polecenie nie istnieje | to zależność środowiska `semgrep`, mogła zniknąć przy jego przebudowie | zainstaluj `opentelemetry-distro` w venv projektu |
| wynik nie trafia do pliku wymagań | brak przekierowania wyjścia | `opentelemetry-bootstrap -a requirements > wymagania-otel.txt` |
| nie wiadomo, czy lista jest kompletna | polecenie wypisuje tylko biblioteki z gotową instrumentacją | biblioteka bez instrumentacji nie pojawi się na liście |

## Cztery pułapki z objaśnieniem

### 1. Lista z `PATH` opisuje cudze środowisko

Wynik `opentelemetry-bootstrap -a requirements` z `PATH` wygląda przekonująco: zawiera wiele pakietów `opentelemetry-instrumentation-*`, w tym na przykład `opentelemetry-instrumentation-asyncio==0.58b0`. Opisuje jednak wyłącznie środowisko `semgrep`. Nie traktuj go jako listy dla aplikacji.

### 2. `-a install` z `PATH` nie zadziała

Próba instalacji do środowiska należącego do root kończy się błędem uprawnień. Nie jest to usterka programu, tylko skutek umieszczenia środowiska w obszarze tylko do odczytu dla zwykłego konta. Rozwiązaniem jest venv projektu.

### 3. Zainstalowane pakiety nie wystarczą bez uruchomienia pod instrumentacją

Pakiety `opentelemetry-instrumentation-*` dodają spany dopiero wtedy, gdy aplikację uruchomi `opentelemetry-instrument` interpreterem, w którym są zainstalowane. Sama instalacja nie włącza śledzenia.

### 4. Polecenie jest zależnością, nie programem

`opentelemetry-bootstrap` przyszło do katalogu programów razem ze środowiskiem `semgrep`. Jego dostępność zależy od tego środowiska. W trwałych rozwiązaniach opieraj się na pakiecie zainstalowanym w venv projektu.

## Weryfikacja wyniku

Wynik uznaj za sprawdzony, gdy zachodzą wszystkie warunki:

1. Polecenie zakończyło się kodem 0.
2. Wynik zawiera co najmniej jeden wiersz zaczynający się od `opentelemetry-instrumentation-`.
3. Przy zapisie do pliku plik istnieje i nie jest pusty (`test -s`).
4. Lista pochodzi z właściwego środowiska: z `PATH` dla środowiska `semgrep`, z venv projektu dla aplikacji.
5. Po instalacji w venv projektu aplikacja uruchomiona pod `opentelemetry-instrument` daje spany dla swoich bibliotek.

Polecenia kontrolne:

```
opentelemetry-bootstrap -a requirements | grep -q opentelemetry-instrumentation- && echo lista-pakietow
opentelemetry-bootstrap -a requirements > wymagania-otel.txt; test -s wymagania-otel.txt && echo plik-utworzony
```

## Lista kontrolna przed oddaniem

- [ ] Wiadomo, z jakiego środowiska pochodzi lista.
- [ ] Do aplikacji użyto polecenia z jej venv.
- [ ] Tryb `-a install` uruchomiono tylko z venv projektu.
- [ ] Wynik zapisano do pliku, jeśli ma trafić do wymagań.
- [ ] Aplikację uruchomiono pod `opentelemetry-instrument` tym samym interpreterem.
- [ ] Pliki próbne usunięto poleceniem `rm`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opentelemetry-bootstrap` · danaco-id-0314 · plik `references/pulapki-i-weryfikacja.md`
