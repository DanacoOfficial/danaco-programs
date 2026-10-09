---
skill: python-api-pl
danaco-id: danaco-id-0105
program: python-api-pl
plik: references/biblioteki-i-srodowisko.md
temat: "Środowisko api-pl: lista bibliotek, nazwy modułów i pakietów, wersje, tryb tylko do odczytu, dodatkowe pakiety przez uv"
---

# Środowisko api-pl i jego biblioteki

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz skrypt integracji w `python-api-pl` i musisz wiedzieć, jakie
biblioteki są dostępne, jak nazywają się moduły do zaimportowania, jakie są wersje, albo gdy
potrzebujesz pakietu, którego w środowisku nie ma.

## Spis treści

1. Czym jest środowisko
2. Biblioteki i ich zadania
3. Nazwy modułów a nazwy pakietów
4. Wersje sprawdzone na serwerze
5. Środowisko tylko do odczytu
6. Dodatkowe pakiety przez uv
7. Sprawdzenie środowiska skryptem
8. Typowe błędy

## 1. Czym jest środowisko

`python-api-pl` to interpreter Pythona ze środowiska `api-pl`, przeznaczonego do własnych
integracji z polskimi usługami: KSeF, GUS BIR, Przelewy24, podpis elektroniczny XML i publiczne
API. Plik polecenia: `/danaco-nexus/danaco-programs/bin/python-api-pl`. Jest to wspólne środowisko dla wielu
zadań, więc zmiany w nim są zabronione (sekcja 5).

## 2. Biblioteki i ich zadania

| Biblioteka | Zadanie |
|---|---|
| `ksef-client`, `ksef2` | klient Krajowego Systemu e-Faktur 2.0, faktury w schemacie FA(3) |
| `RegonAPI` | klient bazy REGON GUS (BIR) |
| `zeep` | klient SOAP, zależność GUS BIR (WSDL) |
| `przelewy24-python` | klient płatności Przelewy24 |
| `signxml`, `xmlsec` | podpis XML, w tym XAdES |
| `httpx` | ogólny klient HTTP, także asynchroniczny |
| `pydantic` | modele danych i walidacja |
| `xsdata` | generowanie klas Pythona ze schematów XSD |

## 3. Nazwy modułów a nazwy pakietów

Nazwa pakietu, który instalujesz, bywa inna niż nazwa modułu, który importujesz. Zawsze sprawdź
import, zanim napiszesz resztę kodu.

| Pakiet | Moduł do importu |
|---|---|
| `ksef-client` | `ksef_client` |
| `ksef2` | `ksef2` |
| `RegonAPI` | `RegonAPI` |
| `zeep` | `zeep` |
| `przelewy24-python` | `przelewy24` |
| `signxml` | `signxml` |
| `xmlsec` | `xmlsec` |

Sprawdzenie importu sześciu głównych bibliotek jednym poleceniem (z rejestru programów):

```
python-api-pl -c 'import ksef_client, ksef2, RegonAPI, zeep, httpx, przelewy24'
```

Polecenie kończy się kodem 0, gdy wszystkie moduły się ładują.

## 4. Wersje sprawdzone na serwerze

| Biblioteka | Wersja |
|---|---|
| `httpx` | 0.28.1 |
| `zeep` | 4.3.3 |
| `RegonAPI` | 1.1.1 (według rejestru programów; biblioteka nie udostępnia `__version__`) |

Wersje innych bibliotek odczytaj skryptem `$SKILL_DIR/scripts/sprawdz-biblioteki.py`, który
wypisuje wiersz `<moduł> OK <wersja>` dla każdego modułu. Wersje biblioteki SOAP bywają wrażliwe na
obsługę WSDL, więc zapisz je w dokumentacji projektu integracyjnego klienta.

## 5. Środowisko tylko do odczytu

Środowisko jest wspólne i zamknięte do zapisu. Nie instaluj w nim pakietów i nie zmieniaj jego
plików. Nie zapisuj wyników w `~` ani w `/danaco-nexus/danaco-programs`. Wyniki, pliki tymczasowe i klucze
trzymaj w katalogu projektu lub w `$TMPDIR`.

## 6. Dodatkowe pakiety przez uv

Gdy projekt potrzebuje pakietu spoza środowiska, utwórz osobne środowisko w katalogu projektu
programem `uv` i zainstaluj w nim pakiety, w tym te, które są w `api-pl`, jeśli chcesz mieć wszystko
w jednym miejscu:

```
uv venv .venv
uv pip install --python .venv/bin/python httpx
```

Instalacja pobiera pakiety z sieci i zakłada środowisko w katalogu projektu. Własne środowisko
odciąża wspólne i pozwala przypiąć wersje.

## 7. Sprawdzenie środowiska skryptem

```
python-api-pl $SKILL_DIR/scripts/sprawdz-biblioteki.py
python-api-pl $SKILL_DIR/scripts/sprawdz-biblioteki.py --wymagaj
```

Skrypt wypisuje dla każdego modułu `OK <wersja>` albo `BRAK` i na końcu wiersz
`brakujące: <liczba>`. Z opcją `--wymagaj` kończy się kodem 1, gdy brakuje któregokolwiek modułu.
Wersja `wersja nieznana` oznacza, że moduł się ładuje, ale nazwa pakietu w skrypcie nie pasuje do
metadanych instalacji; nie jest to błąd środowiska.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: przelewy24-python` | importowanie po nazwie pakietu | `import przelewy24` |
| `ModuleNotFoundError` dla pakietu spoza listy | pakietu nie ma w `api-pl` | osobne środowisko przez `uv` |
| Próba `pip install` kończy się odmową zapisu | środowisko tylko do odczytu | `uv venv` w projekcie |
| Różnice w zachowaniu SOAP po zmianie wersji | wrażliwość `zeep` na WSDL | zapisz i przypnij wersje |
| Sieć niedostępna | brak połączenia z usługą zewnętrzną | sprawdź pośrednika i domenę |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-api-pl` · danaco-id-0105 · plik `references/biblioteki-i-srodowisko.md`
