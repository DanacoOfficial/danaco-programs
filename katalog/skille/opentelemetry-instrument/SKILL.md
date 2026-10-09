---
name: opentelemetry-instrument
description: "Uruchamia program Pythona z automatycznym śledzeniem OpenTelemetry (opentelemetry-instrument 0.58b0 ze środowiska semgrep): ślady trafiają przez OTLP do kolektora albo na konsolę, bez zmian w kodzie aplikacji. Sięgaj po opentelemetry-instrument przy „ślady OpenTelemetry aplikacji Pythona”, „tracing bez zmian w kodzie”, „wysyłka śladów do Jaegera przez OTLP”, „ile kosztuje instrumentacja”, „dlaczego w Jaegerze jest unknown_service”. Działa tylko z interpreterem środowiska semgrep; aplikacja w innym Pythonie wymaga opentelemetry-distro w swoim venv."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program opentelemetry-instrument: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0315
  program: opentelemetry-instrument
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.58b0"
---

# opentelemetry-instrument — automatyczne śledzenie aplikacji Pythona

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Składnia i konfiguracja
5. Interpretacja wyniku
6. Przepisy
7. Narzut instrumentacji i pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

Polecenie `opentelemetry-instrument` uruchamia inne polecenie, najczęściej `python aplikacja.py`, z włączoną automatyczną instrumentacją OpenTelemetry.

Jak to działa:

- pakiet `opentelemetry-distro` 0.58b0 konfiguruje SDK;
- pakiety `opentelemetry-instrumentation-<biblioteka>` dodają spany do wywołań znanych bibliotek;
- kod aplikacji pozostaje bez zmian;
- ślady trafiają przez OTLP do kolektora (na przykład Jaegera) albo na konsolę (`console`).

To polecenie jest skryptem z zależności środowiska `semgrep` (pakiet `opentelemetry-instrumentation`), a nie celowo zainstalowanym programem.
Może więc zniknąć przy przebudowie tego środowiska.

### Kiedy użyć `opentelemetry-instrument`

- chcesz zobaczyć ślady (tracing) aplikacji Pythona bez zmian w kodzie;
- wysyłasz ślady aplikacji do Jaegera przez OTLP;
- mierzysz, ile kosztuje instrumentacja (rozdział 7 i `references/narzut-i-pomiary.md`);
- diagnozujesz, dlaczego ślady są pod nazwą `unknown_service` albo nie ma ich wcale.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| Lista pakietów instrumentacji pasujących do bibliotek | `opentelemetry-bootstrap` | `opentelemetry-bootstrap -a requirements`; widzi tylko pakiety swojego środowiska |
| Podgląd i przeszukiwanie śladów | `jaeger` | odbiorca OTLP |
| Aplikacja w venv projektu | `opentelemetry-instrument` z tego venv | wersja z `PATH` działa tylko z interpreterem środowiska `semgrep` |
| Zarządzanie venv i zależnościami projektu | `uv` | `uv add opentelemetry-distro opentelemetry-exporter-otlp` |
| Serwer ASGI obsługujący aplikację | `uvicorn` | osobny skill |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/opentelemetry-instrument` |
| Środowisko | `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko` (distro 0.58b0, instrumentacja `requests` i `threading`) |
| Interpreter środowiska | `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python` |
| Wersja | 0.58b0 |
| Opis w rejestrze | `danaco-id-0315`, dział `devops` |

### Który Python jest śledzony

- Wersja z `PATH` działa tylko z interpreterem środowiska `semgrep`.
- Uruchomienie z innym Pythonem (na przykład systemowym `python3`) zwykle uruchomi sam skrypt, ale bez instrumentacji.
- Pakietów OpenTelemetry w takim Pythonie nie ma.
- Python spoza środowiska zgłosi `No module named opentelemetry`, gdy skrypt je importuje.
- W projekcie zainstaluj distro w jego własnym venv (`references/konfiguracja-i-eksport.md`).

### Gdzie działa

Program działa wyłącznie na danaco-nexus.
Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-devops`.

## 4. Składnia i konfiguracja

```
opentelemetry-instrument [opcje] POLECENIE [argumenty polecenia]
OTEL_SERVICE_NAME=sklep OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318 opentelemetry-instrument python aplikacja.py
```

Konfigurację podajesz zmiennymi środowiskowymi `OTEL_*` albo odpowiadającymi im opcjami wiersza poleceń:

| Ustawienie | Zmienna | Opcja | Znaczenie |
|---|---|---|---|
| nazwa usługi | `OTEL_SERVICE_NAME` | | nazwa, pod którą ślady pojawiają się w odbiorcy; bez niej `unknown_service` |
| eksporter śladów | `OTEL_TRACES_EXPORTER` | `--traces_exporter` | `otlp`, `console` albo `none` |
| eksporter metryk | `OTEL_METRICS_EXPORTER` | `--metrics_exporter` | `none` wyłącza metryki |
| eksporter logów | `OTEL_LOGS_EXPORTER` | `--logs_exporter` | `none` wyłącza logi |
| adres odbiorcy OTLP | `OTEL_EXPORTER_OTLP_ENDPOINT` | | domyślnie `127.0.0.1:4317`; przykład z rejestru używa `http://127.0.0.1:4318` |
| próbkowanie | `OTEL_TRACES_SAMPLER` | | produkcyjnie `parentbased_traceidratio` |
| argument próbkowania | `OTEL_TRACES_SAMPLER_ARG` | | na przykład `0.1` (jedna dziesiąta śladów) |

### Ważne domyślne zachowanie

- Bez `OTEL_TRACES_EXPORTER` (ani opcji `--traces_exporter`) polecenie wysyła OTLP na `127.0.0.1:4317`.
- Przy braku odbiorcy zapycha to log błędami połączenia.
- Ustawiaj więc eksporter jawnie.

Pełny opis konfiguracji, praca z Jaegerem i z venv projektu: `references/konfiguracja-i-eksport.md`.

### Trzy typowe konfiguracje

#### 1. Lokalna próba bez odbiorcy

Cel: sprawdzić, że instrumentacja działa, i obejrzeć spany.

```
OTEL_SERVICE_NAME=klient-test OTEL_TRACES_EXPORTER=console OTEL_METRICS_EXPORTER=none OTEL_LOGS_EXPORTER=none opentelemetry-instrument python aplikacja.py
```

- Śladów szukasz w standardowym wyjściu procesu.
- Każdy span to blok JSON z polem `"trace_id"`.
- Metryki i logi wyłączasz, żeby nie mieszały się z blokami śladów.

#### 2. Wysyłka do Jaegera przez OTLP

Cel: oglądać ślady w interfejsie odbiorcy.

```
OTEL_SERVICE_NAME=sklep OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318 opentelemetry-instrument python aplikacja.py
```

- Przykład z rejestru używa adresu `http://127.0.0.1:4318`.
- Odbiorca musi nasłuchiwać pod tym adresem, inaczej log zapełni się błędami połączenia.
- Ślady pojawią się w odbiorcy pod nazwą z `OTEL_SERVICE_NAME`.

#### 3. Śledzenie włączone, eksport wyłączony

Cel: sprawdzić koszt samej instrumentacji bez kosztu eksportu.

```
OTEL_TRACES_EXPORTER=none OTEL_METRICS_EXPORTER=none OTEL_LOGS_EXPORTER=none opentelemetry-instrument python aplikacja.py
```

- Śledzenie działa, ale nic nie jest wypisywane ani wysyłane.
- Liczba bloków `"trace_id"` w wyjściu wynosi 0.

## 5. Interpretacja wyniku

Eksporter `console` drukuje każdy span jako blok JSON na standardowe wyjście, razem z wyjściem polecenia.

W bloku znajdziesz między innymi:

- `"trace_id"`;
- atrybuty zasobu (`service.name`);
- atrybuty HTTP (`http.method`, `http.url`, `http.status_code`) dla żądań `requests`.

Jeden span przypada na jedno żądanie.
Liczbę spanów policzysz przez `grep -c '"trace_id"'`.

Brak pakietu `opentelemetry-instrumentation-<biblioteka>` oznacza brak spanów dla tej biblioteki, i to bez żadnego ostrzeżenia.
Listę brakujących pokaże `opentelemetry-bootstrap -a requirements` (tylko odczyt).

## 6. Przepisy

Przepisy używają interpretera środowiska `semgrep` (`$S`), serwera `uvicorn` ze skryptu `minimalna.py` i klienta `klient-http.py`.
Wszystkie pliki robocze powstają w bieżącym katalogu.

### 6.1. Instrumentacja skryptu: konsola i próba dostawcy

```bash przepis
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
cp "$SKILL_DIR/scripts/skrypt-probny.py" .
opentelemetry-instrument --traces_exporter console --metrics_exporter none --logs_exporter none $S/python skrypt-probny.py
# oczekiwane: hej
# oczekiwane: TracerProvider
```

Skrypt wypisuje `hej` i nazwę klasy dostawcy śladów.
Pod `opentelemetry-instrument` jest to `TracerProvider`; ta sama kontrola jest próbą działania zapisaną w rejestrze.

### 6.2. Jeden span na żądanie i nazwa usługi

```bash przepis
# limit: 180
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
cp "$SKILL_DIR/scripts/minimalna.py" "$SKILL_DIR/scripts/klient-http.py" .
uvicorn minimalna:app --host 127.0.0.1 --port 20826 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20826 /
OTEL_SERVICE_NAME=klient-test OTEL_TRACES_EXPORTER=console OTEL_METRICS_EXPORTER=none OTEL_LOGS_EXPORTER=none \
  opentelemetry-instrument $S/python klient-http.py 20 20826 / > otel.out
echo "spany: $(grep -c '"trace_id"' otel.out)"
grep -o 'klient-test' otel.out | sort -u
kill $P; wait $P 2>/dev/null
# oczekiwane: spany: 20
# oczekiwane: klient-test
```

Dwadzieścia żądań `requests` daje dwadzieścia spanów, każdy z nazwą usługi z `OTEL_SERVICE_NAME`.

### 6.3. Brak nazwy usługi

```bash przepis
# limit: 180
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
cp "$SKILL_DIR/scripts/minimalna.py" "$SKILL_DIR/scripts/klient-http.py" .
uvicorn minimalna:app --host 127.0.0.1 --port 20827 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20827 /
OTEL_TRACES_EXPORTER=console OTEL_METRICS_EXPORTER=none OTEL_LOGS_EXPORTER=none \
  opentelemetry-instrument $S/python klient-http.py 1 20827 / > otel.out
grep -o 'unknown_service' otel.out | sort -u
kill $P; wait $P 2>/dev/null
# oczekiwane: unknown_service
```

Bez `OTEL_SERVICE_NAME` ślady trafiają pod nazwę `unknown_service` (w Jaegerze też).

### 6.4. Wyłączony eksporter

```bash przepis
# limit: 180
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
cp "$SKILL_DIR/scripts/minimalna.py" "$SKILL_DIR/scripts/klient-http.py" .
uvicorn minimalna:app --host 127.0.0.1 --port 20828 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20828 /
OTEL_SERVICE_NAME=klient-test OTEL_TRACES_EXPORTER=none OTEL_METRICS_EXPORTER=none OTEL_LOGS_EXPORTER=none \
  opentelemetry-instrument $S/python klient-http.py 5 20828 / > otel.out
echo "spany: $(grep -c '"trace_id"' otel.out || true)"
kill $P; wait $P 2>/dev/null
# oczekiwane: spany: 0
```

Ustawienie `OTEL_TRACES_EXPORTER=none` wyłącza eksport: śledzenie działa, ale nic nie jest wypisywane ani wysyłane.

### 6.5. Pomiar kosztu instrumentacji

Przepis z pomiarem czasu na żądanie bez instrumentacji i z nią leży w `references/narzut-i-pomiary.md`.

### 6.6. Wysyłka do Jaegera przez OTLP

```bash przepis-bez-uruchomienia
# powód: wymaga działającego odbiorcy OTLP (Jaeger) nasłuchującego na 127.0.0.1:4318
OTEL_SERVICE_NAME=sklep OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318 opentelemetry-instrument python aplikacja.py
```

### 6.7. Śledzenie aplikacji projektu w jego venv

```bash przepis-bez-uruchomienia
# powód: pobiera pakiety z sieci i zmienia venv projektu
uv add opentelemetry-distro opentelemetry-exporter-otlp
opentelemetry-bootstrap -a install
OTEL_SERVICE_NAME=sklep opentelemetry-instrument python aplikacja.py
```

Trzy polecenia wykonuj z katalogu projektu, tak by `opentelemetry-bootstrap` i `opentelemetry-instrument` pochodziły z jego venv, a nie z `PATH`.

## 7. Narzut instrumentacji i pułapki

Pomiar 500 żądań `requests` do lokalnego `uvicorn`:

- bez instrumentacji: 0,256 ms na żądanie;
- z instrumentacją i eksporterem `none`: 0,289 ms (+13 %);
- z instrumentacją i eksporterem `console`: 0,333 ms (+30 %).

Narzut jest stały na wywołanie (około 0,03–0,08 ms).
Jest pomijalny przy żądaniach trwających milisekundy, ale istotny w ciasnych pętlach.
Szczegóły w `references/narzut-i-pomiary.md`.

### Najczęstsze pułapki

Pełna tabela jest w `references/pulapki-i-weryfikacja.md`.

- Aplikacja uruchomiona innym Pythonem niż środowiska `semgrep` nie dostanie śladów.
- Brak `OTEL_SERVICE_NAME` daje `unknown_service`.
- Bez `OTEL_TRACES_EXPORTER` polecenie próbuje wysyłać OTLP na `127.0.0.1:4317` i zapycha log błędami połączenia.
- Brak pakietu instrumentacji danej biblioteki to brak spanów bez ostrzeżenia.

### Pięć pułapek z objaśnieniem

#### 1. Śledzony jest tylko interpreter środowiska `semgrep`

- Wersja z `PATH` działa z interpreterem tego środowiska.
- Gdy podasz systemowy `python3`, skrypt się wykona i wypisze swoje wyniki, więc łatwo uznać, że wszystko działa.
- Różnicę widać dopiero w braku śladów.
- Pierwsza kontrola: skrypt `skrypt-probny.py` pod instrumentacją drukuje nazwę klasy dostawcy śladów.
- Wynik `TracerProvider` potwierdza aktywną instrumentację.

#### 2. Brak nazwy usługi nie jest błędem

- Program nie ostrzega o braku `OTEL_SERVICE_NAME`.
- Ślady powstają i docierają do odbiorcy, ale pod nazwą `unknown_service`, przez co trudno je znaleźć.
- Ustawiaj nazwę zawsze, także w próbach.

#### 3. Domyślny eksport jest sieciowy

- Bez jawnego eksportera polecenie próbuje wysłać OTLP na `127.0.0.1:4317`.
- W próbie lokalnej, bez odbiorcy, zapełnia to log błędami.
- Ustaw `OTEL_TRACES_EXPORTER=console` albo `none`.

#### 4. Brak pakietu instrumentacji nie daje ostrzeżenia

- Jeżeli aplikacja używa biblioteki bez pakietu `opentelemetry-instrumentation-<biblioteka>`, ślady nie obejmują jej wywołań.
- Program niczego o tym nie mówi.
- Listę brakujących pakietów pokaże `opentelemetry-bootstrap -a requirements`.
- Zainstalować je trzeba w venv projektu.

#### 5. Polecenie jest zależnością innego środowiska

- `opentelemetry-instrument` przyszło do katalogu programów jako zależność środowiska `semgrep`, a nie jako celowa instalacja.
- Może zniknąć przy przebudowie tego środowiska.
- Dla trwałych rozwiązań instaluj distro w venv projektu.

### Szybka tabela objawów

| Objaw | Pierwsza rzecz do sprawdzenia |
|---|---|
| `unknown_service` w odbiorcy | ustawiono `OTEL_SERVICE_NAME`? |
| log pełen błędów połączenia | ustawiono `OTEL_TRACES_EXPORTER`? |
| brak śladów | interpreter ze środowiska `semgrep`? |
| `No module named opentelemetry` | distro zainstalowane w venv projektu? |
| brak spanów jednej biblioteki | pakiet `opentelemetry-instrumentation-<biblioteka>`? |
| zero bloków `"trace_id"` | eksporter `none`? |

## 8. Weryfikacja wyniku

Instrumentację uznaj za działającą, gdy:

- dostawca śladów ma klasę `TracerProvider` (próba z przepisu 6.1);
- liczba spanów równa się liczbie operacji;
- spany mają oczekiwaną nazwę usługi;
- atrybuty HTTP są obecne.

Przy wysyłce OTLP sprawdź ślady w odbiorcy pod właściwą nazwą usługi.
Polecenia i lista kontrolna: `references/pulapki-i-weryfikacja.md`.

## 9. Licencja programu

`opentelemetry-instrument` i pakiety OpenTelemetry (distro, instrumentacje) są udostępniane na licencji Apache 2.0.

Licencja zezwala na:

- dowolne użycie, w tym komercyjne;
- modyfikację;
- redystrybucję.

Warunki: zachowanie noty licencyjnej i informacji o zmianach.
Licencja dotyczy programu, nie śladów, które generujesz.

## 10. Procedury krok po kroku

### 10.1. Pierwsza próba śledzenia skryptu

1. Skopiuj `scripts/skrypt-probny.py` do bieżącego katalogu.
2. Uruchom go pod `opentelemetry-instrument` z eksporterem `console`, wyłączonymi metrykami i logami.
3. Sprawdź, że wypisał `hej` oraz `TracerProvider`.
4. Jeśli widzisz `brak opentelemetry`, uruchomiłeś niewłaściwy interpreter.

### 10.2. Podgląd spanów aplikacji

1. Ustaw `OTEL_SERVICE_NAME` na nazwę aplikacji.
2. Ustaw `OTEL_TRACES_EXPORTER=console` oraz `OTEL_METRICS_EXPORTER=none` i `OTEL_LOGS_EXPORTER=none`.
3. Uruchom aplikację pod `opentelemetry-instrument` interpreterem środowiska `semgrep`, przekierowując wyjście do pliku.
4. Policz spany: `grep -c '"trace_id"' plik`.
5. Sprawdź atrybuty HTTP i nazwę usługi w pliku.

### 10.3. Wysyłka do Jaegera

1. Upewnij się, że odbiorca OTLP nasłuchuje (przykład z rejestru: `http://127.0.0.1:4318`).
2. Ustaw `OTEL_SERVICE_NAME` i `OTEL_EXPORTER_OTLP_ENDPOINT`.
3. Uruchom aplikację pod `opentelemetry-instrument`.
4. Znajdź ślady w odbiorcy pod nazwą usługi.
5. Jeśli widzisz `unknown_service`, popraw `OTEL_SERVICE_NAME`.

### 10.4. Przejście na venv projektu

1. W katalogu projektu: `uv add opentelemetry-distro opentelemetry-exporter-otlp`.
2. Z venv projektu: `opentelemetry-bootstrap -a install`.
3. Z venv projektu: `OTEL_SERVICE_NAME=nazwa opentelemetry-instrument python aplikacja.py`.
4. Zweryfikuj ślady jak w rozdziale 8.

### 10.5. Ocena kosztu śledzenia

1. Wykonaj pomiar z `references/narzut-i-pomiary.md` na własnym kodzie.
2. Porównaj czas na żądanie bez instrumentacji i z eksporterem `none`.
3. Dodaj eksporter docelowy i porównaj ponownie.
4. Gdy narzut jest za duży, włącz próbkowanie albo wyłącz śledzenie.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| ślad (trace) | zapis przebiegu jednego żądania przez aplikację |
| span | pojedyncza operacja w śladzie |
| OTLP | protokół wysyłki śladów do odbiorcy |
| eksporter | miejsce docelowe danych: `otlp`, `console`, `none` |
| distro | pakiet `opentelemetry-distro` konfigurujący SDK |
| instrumentacja | pakiet `opentelemetry-instrumentation-<biblioteka>` dodający spany |
| odbiorca | usługa przyjmująca ślady, np. Jaeger |
| próbkowanie | zapisywanie tylko części śladów |
| `semgrep` | środowisko Pythona, z którego pochodzi polecenie |

## 12. Najczęstsze pytania

**Czy muszę zmieniać kod aplikacji?**
Nie. Instrumentacja jest automatyczna.

**Dlaczego ślady mają nazwę `unknown_service`?**
Nie ustawiono `OTEL_SERVICE_NAME`.

**Dlaczego log zapełnia się błędami połączenia?**
Bez jawnego eksportera polecenie wysyła OTLP na `127.0.0.1:4317`, gdzie nikt nie nasłuchuje.

**Czy mogę śledzić aplikację uruchamianą systemowym `python3`?**
Nie z wersji `PATH`. Zainstaluj distro w venv aplikacji i użyj poleceń z tego venv.

**Ile to kosztuje?**
Około 0,03–0,08 ms na wywołanie; w pomiarze +13 % z eksporterem `none` i +30 % z `console`.

**Skąd wiem, które biblioteki mają instrumentację?**
`opentelemetry-bootstrap -a requirements` wypisuje pasujące pakiety dla bibliotek środowiska.

**Czy to polecenie przetrwa przebudowę środowiska?**
Niekoniecznie; jest zależnością środowiska `semgrep`.

## 13. Lista kontrolna przed oddaniem

- [ ] Użyto interpretera środowiska `semgrep` albo venv z distro.
- [ ] Ustawiono `OTEL_SERVICE_NAME`.
- [ ] Eksporter ustawiono jawnie.
- [ ] Liczba spanów zgadza się z liczbą operacji.
- [ ] Atrybuty HTTP są obecne.
- [ ] Serwery próbne zatrzymano po numerze procesu.
- [ ] Pliki próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/konfiguracja-i-eksport.md](references/konfiguracja-i-eksport.md) | gdy ustawiasz eksporter, nazwę usługi, próbkowanie i odbiorcę OTLP albo przenosisz śledzenie do venv projektu |
| [references/narzut-i-pomiary.md](references/narzut-i-pomiary.md) | gdy mierzysz koszt instrumentacji albo musisz zdecydować, czy ją włączać w ciasnej pętli |
| [references/pulapki-i-weryfikacja.md](references/pulapki-i-weryfikacja.md) | gdy ślady nie docierają, mają złą nazwę albo ich brakuje, i przed oddaniem wyniku |
| [scripts/skrypt-probny.py](scripts/skrypt-probny.py) | gdy trzeba sprawdzić, jaki dostawca śladów jest aktywny pod instrumentacją |
| [scripts/klient-http.py](scripts/klient-http.py) | gdy trzeba wygenerować żądania `requests` do lokalnego serwera i zmierzyć czas jednego żądania |
| [scripts/minimalna.py](scripts/minimalna.py) | gdy potrzebna jest najmniejsza aplikacja ASGI jako cel żądań |
| [scripts/czekaj-na-gotowosc.sh](scripts/czekaj-na-gotowosc.sh) | gdy skrypt ma poczekać, aż serwer odpowie na wskazanej ścieżce |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opentelemetry-instrument` · danaco-id-0315 · plik `SKILL.md`
