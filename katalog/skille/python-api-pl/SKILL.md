---
name: python-api-pl
description: "python-api-pl: Python środowiska api-pl do własnych integracji z polskimi usługami: ksef-client i ksef2 (KSeF 2.0, faktury FA(3)), RegonAPI i zeep (GUS BIR), przelewy24-python, signxml i xmlsec (podpis XAdES), httpx, pydantic, xsdata. Sięgaj po ten skill przy zleceniach: skrypt integracji z KSeF w projekcie klienta, prototyp klienta GUS REGON albo Przelewy24 w Pythonie, podpis XAdES dokumentu XML, pobranie kursu NBP w programie, kurs do faktury walutowej, kontrola kontrahenta w kodzie, ModuleNotFoundError przy importach bibliotek API. Gotowe zapytania bez pisania kodu to api-pl, gus-regon, biala-lista-vat, nbp-kursy, ksef."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program python-api-pl: biblioteki środowiska mają własne licencje (RegonAPI: MIT, zeep: MIT, httpx: BSD-3-Clause; ksef-client, ksef2, przelewy24-python: sprawdź licencję pakietu)"
compatibility: "danaco-nexus: uruchamianie po nazwie python-api-pl; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0105
  program: python-api-pl
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "nie podano w rejestrze"
---

# python-api-pl — Python do integracji z polskimi usługami

Polecenie `python-api-pl` uruchamia interpreter Pythona ze środowiska `api-pl`. Środowisko jest
przygotowane do własnych integracji z polskimi usługami: Krajowym Systemem e-Faktur (KSeF 2.0,
faktury FA(3)), bazą REGON GUS (BIR), płatnościami Przelewy24, podpisem XML (XAdES) i publicznymi
API. Obok bibliotek specjalistycznych są `httpx`, `pydantic` i `xsdata`.

Używasz go, gdy integracja ma być kodem w projekcie klienta. Gdy wystarczy jedno zapytanie, jest
gotowe polecenie (sekcja 2) i nie trzeba pisać programu.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `python-api-pl`, jakie biblioteki są dostępne,
jak działają skrypty paczki, jakie są pułapki i gdzie szukać szczegółów. Pliki tematyczne i skrypty
są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `python-api-pl`

- Skrypt integracji z KSeF w projekcie klienta.
- Prototyp klienta GUS REGON albo Przelewy24 w Pythonie.
- Podpis XAdES dokumentu XML w Pythonie.
- Kurs NBP i kurs do faktury walutowej jako część większego programu.
- Kontrola kontrahenta (status VAT, rachunek, dane rejestrowe) w kodzie.
- Generowanie klas Pythona ze schematów XSD (`xsdata`) i walidacja danych (`pydantic`).

## 2. Kiedy gotowe polecenie zamiast `python-api-pl`

| Zadanie | Polecenie | Dlaczego |
|---|---|---|
| Zapytanie do rejestrów bez pisania kodu | `api-pl` | gotowe |
| Dane firmy po NIP, REGON, KRS | `gus-regon` | gotowe zapytanie |
| Status VAT i rachunki kontrahenta | `biala-lista-vat` | gotowe zapytanie |
| Kursy walut i złota | `nbp-kursy` | gotowe zapytanie |
| Faktury ustrukturyzowane z wiersza poleceń | `ksef` | gotowe narzędzie |
| Dodatkowe pakiety poza środowiskiem | `uv` | osobne środowisko projektu |

Wybierz `python-api-pl`, gdy integracja jest programem, który łączy kilka kroków, a gotowe
polecenie pokrywa tylko jeden.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `python-api-pl`, plik `/danaco-nexus/danaco-programs/bin/python-api-pl` |
| Środowisko | `api-pl` (wspólne, tylko do odczytu) |
| Dział | danaco |
| Wywołanie | `python-api-pl skrypt.py` albo `python-api-pl -c "..."` |
| Sprawdzenie działania | `python-api-pl -c 'import ksef_client, ksef2, RegonAPI, zeep, httpx, przelewy24'` |
| Powiązane | `api-pl`, `ksef`, `gus-regon`, `nbp-kursy`, `uv` |
| Serwer | tylko danaco-nexus |

Środowisko jest wspólne i zamknięte do zapisu. Dodatkowe pakiety instaluj w środowisku projektu
(`uv`), nie w tym. Wyniki, klucze i pliki tymczasowe trzymaj w katalogu projektu albo w `$TMPDIR`.
Katalog domowy konta jest zamknięty do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
python-api-pl -c 'import ksef_client, ksef2, RegonAPI, zeep, httpx, przelewy24' && echo importy-ok
python-api-pl $SKILL_DIR/scripts/sprawdz-biblioteki.py
python-api-pl $SKILL_DIR/scripts/kurs-nbp.py eur
```

Pierwszy wiersz sprawdza import sześciu głównych bibliotek. Drugi wypisuje stan wszystkich
bibliotek i ich wersje. Trzeci pobiera bieżący kurs EUR z NBP przez `httpx`.

## 5. Biblioteki środowiska

| Biblioteka (pakiet) | Moduł do importu | Zadanie |
|---|---|---|
| `ksef-client` | `ksef_client` | klient KSeF 2.0 |
| `ksef2` | `ksef2` | drugi klient KSeF 2.0, faktury FA(3) |
| `RegonAPI` | `RegonAPI` | klient GUS BIR |
| `zeep` | `zeep` | klient SOAP (zależność GUS BIR) |
| `przelewy24-python` | `przelewy24` | klient Przelewy24 |
| `signxml` | `signxml` | podpis XML |
| `xmlsec` | `xmlsec` | podpis XML, kryptografia XML |
| `httpx` | `httpx` | klient HTTP |
| `pydantic` | `pydantic` | modele i walidacja danych |
| `xsdata` | `xsdata` | klasy z XSD |

Nazwy modułów różnią się od nazw pakietów (`ksef_client`, `RegonAPI`, `przelewy24`). Sprawdzaj import
przed pisaniem kodu. Wersje zmierzone: `httpx` 0.28.1, `zeep` 4.3.3, `RegonAPI` 1.1.1 (według
rejestru). Szczegóły środowiska, wersje i dodatkowe pakiety: `references/biblioteki-i-srodowisko.md`.

## 6. Skrypty paczki

### 6.1. `scripts/sprawdz-biblioteki.py`

Sprawdza, które moduły się ładują, i podaje wersje.

| Opcja | Znaczenie |
|---|---|
| `--wymagaj` | kod wyjścia 1, gdy brakuje któregokolwiek modułu |

Wyjście: wiersz `<moduł> OK <wersja>` albo `<moduł> BRAK` dla każdej biblioteki oraz
`brakujące: <liczba>`.

### 6.2. `scripts/kurs-nbp.py`

Pobiera kurs średni NBP (tabela A) przez `httpx`.

| Argument | Znaczenie |
|---|---|
| `waluta` | kod waluty, np. `eur` |
| `--data` | data notowania `RRRR-MM-DD`; bez niej kurs bieżący |

Wyjście: `waluta:`, `tabela:`, `data:`, `kurs:`. Dla dnia bez tabeli skrypt kończy się komunikatem
`BŁĄD: NBP nie ma notowania ...`.

### 6.3. `scripts/kurs-do-faktury.py`

Wyznacza kurs z ostatniego dnia roboczego poprzedzającego podaną datę.

| Argument | Znaczenie |
|---|---|
| `waluta` | kod waluty |
| `data` | dzień powstania obowiązku podatkowego `RRRR-MM-DD` |

Wyjście: `tabela:`, `data_tabeli:`, `kurs:`, `podstawa:`. Zasady i przykłady:
`references/kursy-nbp-i-faktury-walutowe.md`.

### 6.4. `scripts/sprawdz-sekrety.py`

Sprawdza, czy zmienne środowiska są ustawione, bez wypisywania wartości.

```bash
GUS_BIR_KLUCZ=x python-api-pl $SKILL_DIR/scripts/sprawdz-sekrety.py GUS_BIR_KLUCZ GUS_BIR_KLUCZ_PLIK
```

Wyjście: `NAZWA: ustawiona` albo `NAZWA: brak`. Zasady kluczy: `references/kontrahent-i-sekrety.md`.

### 6.5. `scripts/walidacja-identyfikatorow.py`

Sprawdza sumy kontrolne numerów, zanim wyślesz je do usługi.

| Argument | Znaczenie |
|---|---|
| `nip` albo `nrb` | rodzaj numeru |
| wartość | numer; spacje i myślniki są pomijane |

Wyjście: `NIP 5261040828: poprawny` albo `...: niepoprawny` (kod wyjścia 1). NIP ma 10 cyfr, z
ostatnią jako sumą kontrolną wg wag 6, 5, 7, 2, 3, 4, 5, 6, 7 modulo 11. NRB ma 26 cyfr;
numer jest poprawny, gdy po przestawieniu (cyfry od trzeciej, kod kraju PL jako 2521, dwie
pierwsze cyfry) liczba daje resztę 1 z dzielenia przez 97. Skrypt sprawdza tylko format i sumę, a
nie istnienie podmiotu ani rachunku.

## 7. Zasady pisania integracji

1. Zacznij od sprawdzenia importów i wersji bibliotek (sekcja 4).
2. Dla każdej usługi ustal środowisko: testowe czy produkcyjne, i zapisz je w raporcie.
3. W `httpx` zawsze podawaj `timeout`; bez niego zapytanie może wisieć bez końca.
4. Obsługuj osobno błąd sieci (`httpx.ConnectError`) i błąd usługi (kod HTTP, kod błędu w JSON).
5. Waliduj dane wejściowe `pydantic` zanim wyślesz je do usługi.
6. Klucze czytaj ze zmiennych środowiska albo z plików 0600; nigdy z kodu.
7. Nie odpytuj usług cyklicznie w krótkich odstępach; zapisuj wynik i używaj go ponownie.
8. Zapisuj dowody kontroli (numer tabeli, `requestId`, środowisko) razem z wynikiem.

Wzorzec zapytania z limitem czasu i obsługą błędu:

```python
import sys
import httpx

odpowiedz = httpx.get("https://api.nbp.pl/api/exchangerates/rates/a/eur/", params={"format": "json"}, timeout=30)
if odpowiedz.status_code == 404:
    sys.exit("BŁĄD: brak notowania")
odpowiedz.raise_for_status()
print(odpowiedz.json()["rates"][0]["mid"])
```

## 8. Sieć

Większość zadań tej paczki wymaga sieci. W środowisku produkcyjnym agenta ruch HTTP(S) idzie
przez pośrednika; publiczne adresy HTTPS usług rządowych (`api.nbp.pl`, `wl-api.mf.gov.pl`,
`wyszukiwarkaregon.stat.gov.pl`) są zgodne z regułami piaskownicy. Gdy zapytanie nie przechodzi,
pierwszym krokiem diagnostycznym jest sprawdzenie, czy pośrednik przepuszcza ruch do danej
domeny. Zapytania do usług rządowych zamykają się zwykle w ułamku sekundy do ok. sekundy.

## 9. Przepisy

Przepisy używają sieci (publiczne API NBP, bez konta i klucza). Wszystkie działają w pustym
katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: import głównych bibliotek

```bash przepis
python-api-pl -c 'import ksef_client, ksef2, RegonAPI, zeep, httpx, przelewy24' && echo importy-ok
# oczekiwane: importy-ok
```

### Przepis 2: lista bibliotek i wersje

Wersje zmierzone na serwerze: `httpx` 0.28.1, `zeep` 4.3.3.

```bash przepis
python-api-pl $SKILL_DIR/scripts/sprawdz-biblioteki.py
# oczekiwane: httpx OK 0.28.1
# oczekiwane: zeep OK 4.3.3
# oczekiwane: brakujące:
```

### Przepis 3: kurs bieżący z NBP przez httpx

Przykład z rejestru programów. Skrypt wypisuje cztery wiersze.

```bash przepis
python-api-pl $SKILL_DIR/scripts/kurs-nbp.py eur
# oczekiwane: waluta: EUR
# oczekiwane: tabela:
# oczekiwane: kurs:
```

### Przepis 4: kurs z konkretnego dnia

Dla EUR z 2026-09-25 NBP opublikował tabelę 187/A/NBP/2026 z kursem 4.375.

```bash przepis
python-api-pl $SKILL_DIR/scripts/kurs-nbp.py eur --data 2026-09-25
# oczekiwane: tabela: 187/A/NBP/2026
# oczekiwane: kurs: 4.375
```

### Przepis 5: kurs do faktury z soboty

2026-09-26 to sobota. Kurs pochodzi z piątku 2026-09-25, ostatniego dnia roboczego z tabelą.

```bash przepis
python-api-pl $SKILL_DIR/scripts/kurs-do-faktury.py eur 2026-09-26
# oczekiwane: data_tabeli: 2026-09-25
# oczekiwane: kurs: 4.375
# oczekiwane: podstawa: ostatni dzień roboczy przed 2026-09-26
```

### Przepis 6: kurs do faktury z dnia roboczego

Dla faktury z 2026-10-01 obowiązuje tabela 190/A/NBP/2026 z 2026-09-30.

```bash przepis
python-api-pl $SKILL_DIR/scripts/kurs-do-faktury.py eur 2026-10-01
# oczekiwane: tabela: 190/A/NBP/2026
# oczekiwane: data_tabeli: 2026-09-30
# oczekiwane: kurs: 4.3672
```

### Przepis 7: sprawdzenie obecności kluczy bez ich ujawniania

Skrypt wypisuje tylko informację, czy zmienna jest ustawiona. Wartość `x` nigdy nie pojawia się
w wyjściu.

```bash przepis
env -u GUS_BIR_KLUCZ_PLIK GUS_BIR_KLUCZ=x python-api-pl $SKILL_DIR/scripts/sprawdz-sekrety.py GUS_BIR_KLUCZ GUS_BIR_KLUCZ_PLIK
# oczekiwane: GUS_BIR_KLUCZ: ustawiona
# oczekiwane: GUS_BIR_KLUCZ_PLIK: brak
```

### Przepis 8: jednowierszowe wywołanie z rejestru

Pobranie kursu średniego EUR jednym poleceniem; przepis sprawdza, że kurs jest dodatni.

```bash przepis
python-api-pl -c "import httpx; m = httpx.get('https://api.nbp.pl/api/exchangerates/rates/a/eur/?format=json', timeout=30).json()['rates'][0]['mid']; print('kurs-dodatni' if m > 0 else 'blad-kursu')"
# oczekiwane: kurs-dodatni
```

### Przepis 9: suma kontrolna NIP

NIP 5261040828 (podmiot publiczny użyty w próbach) ma poprawną sumę kontrolną, a zmiana ostatniej
cyfry ją psuje.

```bash przepis
python-api-pl $SKILL_DIR/scripts/walidacja-identyfikatorow.py nip 526-104-08-28
python-api-pl $SKILL_DIR/scripts/walidacja-identyfikatorow.py nip 5261040829 || true
# oczekiwane: NIP 5261040828: poprawny
# oczekiwane: NIP 5261040829: niepoprawny
```

### Przepis 10: suma kontrolna numeru rachunku

Numer 07101010100024791339300000 ma poprawną sumę kontrolną NRB; zmiana ostatniej cyfry ją psuje.
Numer, który nie przechodzi sumy kontrolnej, odrzuciłaby też usługa białej listy (błąd `WL-111`).

```bash przepis
python-api-pl $SKILL_DIR/scripts/walidacja-identyfikatorow.py nrb "07 1010 1010 0024 7913 3930 0000"
python-api-pl $SKILL_DIR/scripts/walidacja-identyfikatorow.py nrb 07101010100024791339300001 || true
# oczekiwane: NRB 07101010100024791339300000: poprawny
# oczekiwane: NRB 07101010100024791339300001: niepoprawny
```

### Przepis 11: własne środowisko projektu z dodatkowymi pakietami

```bash przepis-bez-uruchomienia
# powód: instalacja pobiera pakiety z sieci i zakłada środowisko w katalogu projektu
uv venv .venv
uv pip install --python .venv/bin/python httpx pydantic
```

## 10. KSeF, GUS BIR, Przelewy24 i podpis XML

Szczegóły nie są w tym pliku, bo sygnatury bibliotek zmieniają się między wersjami i trzeba je
weryfikować w zainstalowanej wersji. Kolejność pracy:

1. Sprawdź import modułu i jego wersję (przepis 2).
2. Przeczytaj dokumentację zainstalowanej wersji biblioteki.
3. Ustal środowisko usługi (testowe, produkcyjne) i sposób uwierzytelniania.
4. Napisz klienta na środowisku testowym; obsłuż odpowiedzi poprawne i błędne.
5. Klucze i certyfikaty podawaj bezpiecznie (sekcja 11).

Zakres bibliotek, granice paczki i zasady pracy z podpisem: `references/ksef-przelewy24-i-podpis-xml.md`.
Procedury dla samego KSeF opisuje skill `ksef`.

## 11. Klucze i sekrety

- Klucze GUS, KSeF i Przelewy24 czytaj ze zmiennych środowiska albo z plików sekretów, nigdy z
  kodu ani z wiersza poleceń.
- Pliki sekretów miej z prawami 0600 i poza repozytorium.
- Nie wypisuj kluczy na ekran, w logach ani w wynikach.
- Obecność kluczy sprawdzaj skryptem `sprawdz-sekrety.py`.
- Agent nie szuka kluczy po dysku; klucz dostarcza zlecenie.

## 12. Kontrahent: biała lista VAT i GUS REGON

Kontrola kontrahenta przed przelewem B2B powyżej 15 000 zł brutto ma skutki podatkowe, więc
integracja powinna zapisać dowód kontroli (`requestId` białej listy, data, NIP, skrót rachunku).
GUS BIR bez klucza działa na środowisku testowym z danymi testowymi, a bez zastrzeżenia w
raporcie może zostać pomylony z produkcją. Zasady prawne (stan do zweryfikowania przy zmianach
przepisów), kolejność zapytań i obsługa środowisk: `references/kontrahent-i-sekrety.md`.

## 13. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError` dla `przelewy24-python` | nazwa pakietu zamiast modułu | `import przelewy24` |
| Odmowa zapisu przy `pip install` | wspólne środowisko tylko do odczytu | `uv venv` w projekcie |
| `ModuleNotFoundError` dla pakietu spoza środowiska | pakietu nie ma w `api-pl` | osobne środowisko przez `uv` |
| Zapytanie wisi | brak `timeout` w `httpx` | zawsze `timeout=30` |
| `BŁĄD: NBP nie ma notowania` | dzień bez tabeli albo zły kod waluty | `kurs-do-faktury.py` albo inna data |
| Dane GUS wyglądają prawidłowo, ale adres jest dziwny | środowisko testowe GUS | sprawdź komunikat o środowisku; klucz produkcyjny |
| `raport` GUS zwraca błąd | podano NIP zamiast REGON | najpierw wyszukaj po NIP, odczytaj REGON |
| Błąd `WL-111` białej listy | nieprawidłowy numer rachunku | numer z faktury, z poprawną sumą kontrolną |
| Klucz w kodzie albo w logu | zła obsługa sekretów | zmienne środowiska, pliki 0600 |
| Odmowa połączenia z usługą | pośrednik nie przepuszcza domeny | sprawdź regułę dla domeny |
| Różnice zachowania SOAP po zmianie wersji | wrażliwość `zeep` na WSDL | zapisz i przypnij wersje |

## 14. Weryfikacja wyniku

1. Importy bibliotek przechodzą (przepis 1), wersje zapisane w dokumentacji projektu.
2. Każde zapytanie do usługi ma `timeout` i obsługę błędu sieci oraz błędu usługi.
3. Kursy i dane z usług zawierają dowód pochodzenia: numer tabeli, `requestId`, środowisko.
4. Klucze nie występują w kodzie, w logach ani w wynikach.
5. Integracja przetestowana na środowisku testowym usługi, z danymi poprawnymi i błędnymi.
6. W raporcie jest informacja, które środowisko (testowe, produkcyjne) zostało użyte.
7. Nic nie zapisano w `~`, w `/danaco-nexus/danaco-programs` ani we wspólnym środowisku `api-pl`.

## 15. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Pobierz kurs EUR w skrypcie” | `kurs-nbp.py` jako wzór, `httpx` z `timeout` |
| „Przelicz fakturę walutową na PLN” | `kurs-do-faktury.py`, zapis numeru tabeli i daty |
| „Sprawdź kontrahenta w kodzie” | gotowe polecenia dla jednego zapytania; własny kod z `httpx` dla większego programu |
| „Napisz klienta KSeF” | `ksef_client` lub `ksef2`, środowisko testowe, skill `ksef` |
| „Podpisz XML” | `signxml`, `xmlsec`; klucz 0600; weryfikacja podpisu |
| „Wygeneruj klasy z schematu XSD” | `xsdata`, wynik w katalogu projektu |
| „Brakuje pakietu” | osobne środowisko `uv` w projekcie |
| „Prototyp płatności Przelewy24” | `przelewy24`, środowisko testowe, klucze ze zmiennych |

## 16. Lista kontrolna przed oddaniem integracji

1. Importy i wersje bibliotek sprawdzone i zapisane.
2. Środowisko usługi (testowe, produkcyjne) wskazane jawnie.
3. `timeout`, obsługa błędów sieci i usługi, walidacja danych wejściowych.
4. Sekrety poza kodem i logami; obecność sprawdzona bez ujawniania wartości.
5. Dowody kontroli zapisane razem z wynikiem.
6. Zapytania nie są wykonywane cyklicznie w krótkich odstępach.
7. Dodatkowe pakiety w środowisku projektu, nie we wspólnym.
8. Raport opisuje zakres, wyniki testów, zastrzeżenia i następny krok.

## 17. Przykładowy przebieg zlecenia: faktura w euro

Zlecenie: „przelicz fakturę 1 000 EUR z dnia 2026-09-26 na złote i zapisz podstawę kursu”.

1. Sprawdź środowisko: przepis 1.
2. Wyznacz kurs: `kurs-do-faktury.py eur 2026-09-26` daje tabelę `187/A/NBP/2026`, datę 2026-09-25
   i kurs 4.375, bo 2026-09-26 to sobota.
3. Przelicz: 1 000 EUR × 4.375 = 4 375,00 zł. Zaokrąglenia wykonuj w programie jawnie, do groszy.
4. Zapisz razem z wynikiem: numer tabeli, datę tabeli, kurs, regułę (`podstawa`).
5. W raporcie wskaż źródło (NBP, tabela A) i zastrzeżenie, że stan prawny dotyczący kursu do
   faktury trzeba zweryfikować przy zmianie przepisów.

## 18. Raport z integracji

Raport dla właściciela zawiera:

1. cel integracji i usługi, z którymi się łączy;
2. środowisko każdej usługi (testowe, produkcyjne);
3. biblioteki i ich wersje (wynik `sprawdz-biblioteki.py`);
4. sprawdzone ścieżki: dane poprawne, błędne, błąd sieci;
5. sposób obsługi kluczy bez ujawniania ich wartości;
6. dowody kontroli zapisywane przez program;
7. zastrzeżenia: dane testowe, limity usług, zmiany przepisów;
8. następny krok.

## 19. Pytania i odpowiedzi

**Czy mogę instalować pakiety w `python-api-pl`?** Nie. Środowisko jest wspólne i tylko do odczytu;
użyj `uv` w katalogu projektu.

**Czy skrypty paczki wymagają klucza?** Nie. Kursy NBP są publiczne i bezpłatne; klucze dotyczą
GUS (produkcja), KSeF i Przelewy24.

**Dlaczego `kurs-nbp.py` kończy się błędem dla soboty?** NBP nie publikuje tabeli w dni wolne;
użyj `kurs-do-faktury.py`, który cofa się do ostatniego dnia roboczego.

**Czy suma kontrolna NIP dowodzi, że firma istnieje?** Nie. Wskazuje tylko poprawny format.
Istnienie i status podmiotu sprawdza biała lista VAT albo GUS.

**Czy mogę podpisać dokument produkcyjny kluczem testowym?** Nie. Klucze testowe i produkcyjne
trzymaj osobno.

## 20. Licencja programu

- `python-api-pl` jest interpreterem ze środowiska `api-pl`; biblioteki mają własne licencje:
  RegonAPI (MIT), zeep (MIT), httpx (BSD-3-Clause).
- `ksef-client`, `ksef2`, `przelewy24-python`: sprawdź licencję konkretnego pakietu przed
  komercyjną redystrybucją kodu opartego na nim. Samo użycie do integracji projektu klienta jest
  typowym zastosowaniem.
- Korzystanie z API NBP, MF i GUS podlega regulaminom tych instytucji; użycie typowe jest
  bezpłatne.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 21. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/biblioteki-i-srodowisko.md](references/biblioteki-i-srodowisko.md) | gdy potrzebujesz listy bibliotek, nazw modułów, wersji albo dodatkowych pakietów |
| [references/kursy-nbp-i-faktury-walutowe.md](references/kursy-nbp-i-faktury-walutowe.md) | gdy pobierasz kursy NBP albo przeliczasz fakturę w walucie |
| [references/kontrahent-i-sekrety.md](references/kontrahent-i-sekrety.md) | gdy sprawdzasz kontrahenta (biała lista, GUS) albo obsługujesz klucze |
| [references/ksef-przelewy24-i-podpis-xml.md](references/ksef-przelewy24-i-podpis-xml.md) | gdy piszesz integrację z KSeF, Przelewy24 albo podpisujesz XML |
| [scripts/sprawdz-biblioteki.py](scripts/sprawdz-biblioteki.py) | gdy chcesz sprawdzić moduły środowiska i ich wersje |
| [scripts/kurs-nbp.py](scripts/kurs-nbp.py) | gdy chcesz pobrać kurs NBP w skrypcie albo użyć go jako wzoru |
| [scripts/kurs-do-faktury.py](scripts/kurs-do-faktury.py) | gdy przeliczasz fakturę w walucie obcej |
| [scripts/sprawdz-sekrety.py](scripts/sprawdz-sekrety.py) | gdy sprawdzasz obecność kluczy bez ujawniania wartości |
| [scripts/walidacja-identyfikatorow.py](scripts/walidacja-identyfikatorow.py) | gdy chcesz sprawdzić sumę kontrolną NIP albo NRB przed zapytaniem do usługi |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-api-pl` · danaco-id-0105 · plik `SKILL.md`
