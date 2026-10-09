---
name: grafana
description: "grafana 13.2.2 (Grafana OSS): pulpity metryk i logów, wykresy szeregów czasowych i alerty progowe z Prometheusa, PostgreSQL, Loki i innych źródeł; instancja per projekt z własnym grafana.ini i danymi w katalogu projektu, nasłuch na 127.0.0.1, pulpity i alerty jako pliki provisioning YAML i JSON. OBOWIĄZKOWO użyj, gdy zadanie brzmi pulpit monitoringu strony lub sklepu klienta, wykresy z bazy PostgreSQL dla klienta, alert po przekroczeniu progu metryki albo trzeba przygotować źródła danych i pulpity jako pliki zamiast klikać w interfejsie. Nie uruchamiaj na stałe na serwerze; ustaw paths data, logs i plugins oraz wyłącz preinstalację wtyczek."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program grafana: AGPL-3.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0272
  program: grafana
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "13.2.2"
---

# grafana

Skill opisuje polecenie `grafana` w wersji Grafana OSS 13.2.2, zainstalowane na serwerze danaco-nexus jako kopia
wzorcowa z archiwum, bez usługi systemd. Program służy do budowy pulpitów monitoringu i alertów dla projektów
klientów.

## Do czego służy

Grafana OSS to jedna binarka Go, która rysuje pulpity z paneli zasilanych ze źródeł danych (Prometheus, Loki,
PostgreSQL, MySQL, wbudowane TestData) i wysyła alerty progowe. Dla agenta najważniejszy jest provisioning: źródła
danych, pulpity i alerty zapisane jako pliki YAML i JSON w repozytorium klienta i wczytywane przy starcie.

Najważniejsze cechy:

- domyślna baza SQLite, więc PostgreSQL nie jest potrzebny do pracy instancji,
- wbudowane źródło TestData pozwala zbudować i sprawdzić pulpit bez żadnej usługi zewnętrznej,
- instancja per projekt z własnym `grafana.ini`, danymi w katalogu projektu i nasłuchem na `127.0.0.1`,
- API HTTP do sprawdzania źródeł, pulpitów, zapytań i stanu reguł alertów,
- gotowy wzorzec pulpitu RED dla sklepu, skrypt kontroli jakości pulpitu i skrypt pełnego cyklu próby.

Pomiar z 01.10.2026: `grafana server --homepath ... cfg:default.paths.data=... cfg:default.server.http_port=21510`
dał `/api/health` z `database: ok` i wersją 13.2.2; proces zatrzymano.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| pulpit monitoringu strony lub sklepu klienta | `grafana` | przygotowanie plików provisioning |
| wykresy z bazy PostgreSQL dla klienta | `grafana` | źródło PostgreSQL w provisioning |
| alert po przekroczeniu progu metryki | `grafana` | reguła w pliku `alerting` |
| zrzut pulpitu do raportu | `grafana` (tryb kiosk) | eksport PNG paneli wymaga osobnej usługi renderera |
| pytania biznesowe ad hoc nad bazą, raporty tabelaryczne | `metabase` | dla nietechnicznych odbiorców |
| jednorazowa analiza pliku | `python-analiza` | |
| przejrzenie jednego logu | `lnav` | |
| statyczny wykres do dokumentu | wykres w Pythonie | `python-analiza` |
| ślady rozproszone | `jaeger` | inny rodzaj telemetrii |
| diagram przepływu wdrożenia | `d2`, `mermaid` | |

Zasada rozstrzygania: `grafana` odpowiada na pytanie „jak pokazać metryki w czasie i kiedy alarmować”. Ciągły
monitoring produkcji klienta nie działa z tego serwera: agent przygotowuje konfigurację, a klient uruchamia ją u
siebie.

### Czego grafana nie robi

- Nie zbiera metryk. Potrzebne jest źródło danych (Prometheus, baza, Loki).
- Nie działa na stałe na serwerze. Instancja jest tymczasowa, per projekt.
- Nie eksportuje paneli do PNG bez osobnej usługi `grafana-image-renderer`, której tu nie ma.
- Nie zapisuje zmian z interfejsu na stałe, jeśli pulpit pochodzi z provisioning (źródłem prawdy jest plik).

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `grafana` (nakładka w `/danaco-nexus/danaco-programs/bin/grafana`) |
| Program | `/danaco-nexus/danaco-programs/serwery/grafana/program/grafana-13.2.2` (tylko do odczytu) |
| Wersja | Grafana OSS 13.2.2 |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `grafana --version` |
| Domyślne dane nakładki | `./grafana-dane` (zmienna `GRAFANA_DANE`) |

Nakładka dla `grafana server` dopisuje `cfg:default.paths.data=$PWD/grafana-dane` i
`cfg:default.paths.logs=$PWD/grafana-dane/log`. Ustawienia `[paths]` z `--config` oraz zmienne `GF_PATHS_*` mają
pierwszeństwo. Nakładka nie przestawia `paths.plugins`, więc bez `[paths] plugins` i bez wyłączenia preinstalacji log
pokazuje `Failed to install plugin ... permission denied`. `/danaco-nexus/danaco-programs` jest szafką tylko do odczytu; dane
instancji trzymaj w katalogu projektu lub w `$TMPDIR`.

## Zasady uruchamiania

1. **`--homepath` obowiązkowo.** Nakładka go nie dodaje; wskaż katalog instalacji.
2. **Własne `paths`.** `data`, `logs` i `plugins` muszą wskazywać katalog zadania (w `grafana.ini` albo jako
   `cfg:default.paths.*`), bo katalog instalacji jest tylko do odczytu.
3. **Bez preinstalacji wtyczek.** Ustaw `GF_PLUGINS_PREINSTALL_DISABLED=true` albo `[plugins] preinstall_disabled =
   true`; inaczej Grafana pobiera kilkanaście wtyczek (około 51 MB) z grafana.com przy każdym starcie.
4. **Nasłuch lokalny i port z puli.** `http_addr = 127.0.0.1`, port powyżej 20000 z puli zadania; domyślny port 3000
   i adres 0.0.0.0 nie nadają się do próby.
5. **Zatrzymanie po PID z `$!`.** Nigdy `pkill -f` ani `pgrep -f grafana`, bo na wspólnym serwerze trafisz w cudzą
   instancję.
6. **Pliki jako źródło prawdy.** Pulpity i alerty zapisuj w plikach provisioning, a eksport z API traktuj jako
   sposób przygotowania pliku.
7. **Sekrety w zmiennych środowiskowych.** Hasła źródeł w `secureJsonData` wypełniaj zmiennymi, nie wartościami w
   repozytorium.
8. **Sprzątanie.** Po próbie zatrzymaj proces i usuń katalog danych poleceniem `rm`.

## Minimalny start

```bash
printf '[server]\nhttp_addr = 127.0.0.1\nhttp_port = PORT_Z_PULI\n' > g.ini
grafana server --homepath /danaco-nexus/danaco-programs/serwery/grafana/program/grafana-13.2.2 --config ./g.ini \
  cfg:default.paths.plugins=$PWD/grafana-dane/plugins cfg:default.plugins.preinstall_disabled=true
```

Pomiar z 02.10.2026 jako `agent`: `grafana.db` o rozmiarze 1,6 MB w `./grafana-dane` i zero błędów zapisu. Instancja
jest zdrowa po około 2 s (`GET /api/health`). Pełny cykl próby (provisioning z `assets/`, start, API, eksport,
zatrzymanie) wykonuje `scripts/start-i-test.sh PORT`. Opis zmiennych `GF_*`, składni provisioning i podkomend
`grafana cli`: `references/konfiguracja-i-api.md`.

## Pliki provisioning

| Plik | Do czego |
|---|---|
| `assets/testdata.yaml` | źródło danych TestData (`uid: testdata_nexus`) bez usług zewnętrznych |
| `assets/dashboards.yaml` | dostawca pulpitów z plików JSON (ścieżkę podmień przed startem) |
| `assets/sklep-red.json` | wzorzec pulpitu RED dla sklepu (5 paneli) |
| `assets/reguly-sklep.yaml` | punkt kontaktowy, polityka i reguła „Czas odpowiedzi sklepu > 800 ms” |

## Projekt pulpitu w skrócie

- Kto patrzy i jaką decyzję podejmuje? Jeden pulpit obsługuje jedną rolę; powyżej około 25 paneli dziel go.
- Usługi i strony: metoda RED (żądania na sekundę, odsetek błędów 5xx, p95 czasu odpowiedzi). Zasoby: metoda USE.
- Jednostka na każdym panelu liczbowym, progi zgodne z umową z klientem, opis każdego panelu.
- Odświeżanie co najmniej 30 s. Liczniki przez `rate()` z `$__rate_interval`.

Pełny opis, tabela doboru wizualizacji i zapytania: `references/projekt-pulpitu.md`.

## Kontrola jakości pulpitu

Skrypt `scripts/sprawdz-pulpit.py` sprawdza plik JSON pulpitu: `uid` i tytuł, `id: null`, źródło danych, jednostki,
progi, opisy, nachodzenie paneli, wyjście poza 24 kolumny, liczbę paneli i odświeżanie. Kod wyjścia 1 oznacza błędy.
Działa na pliku provisioning i na eksporcie API.

## Przepisy

Przepisy uruchamiane nie wymagają sieci ani usług zewnętrznych. Pulpit i reguły pochodzą z `assets/`, a cykl próby
używa wbudowanego źródła TestData.

### Przepis 1: wersja programu

```bash przepis
grafana --version 2>&1 | grep -o '13.2.2' | sort -u
# oczekiwane: 13.2.2
```

### Przepis 2: kontrola jakości wzorcowego pulpitu

```bash przepis
python3 "$SKILL_DIR/scripts/sprawdz-pulpit.py" "$SKILL_DIR/assets/sklep-red.json"
# oczekiwane: OK (5 paneli)
```

### Przepis 3: niezdefiniowana zmienna źródła

Po zamianie zmiennej `${ds}` na niezdefiniowaną `${zrodlo}` skrypt zgłasza błąd i kończy się kodem 1.

```bash przepis
sed 's/\${ds}/${zrodlo}/g' "$SKILL_DIR/assets/sklep-red.json" > zepsuty.json
python3 "$SKILL_DIR/scripts/sprawdz-pulpit.py" zepsuty.json || true
# oczekiwane: zmienna źródła ${zrodlo} nie jest zdefiniowana
```

### Przepis 4: nachodzące na siebie panele

```bash przepis
jq '.panels[4].gridPos.x = 8' "$SKILL_DIR/assets/sklep-red.json" > nachodzace.json
python3 "$SKILL_DIR/scripts/sprawdz-pulpit.py" nachodzace.json || true
# oczekiwane: nachodzi na panel 4
```

### Przepis 5: struktura wzorca pulpitu

```bash przepis
jq -r '.uid, (.panels | length)' "$SKILL_DIR/assets/sklep-red.json"
# oczekiwane: sklep-red
# oczekiwane: 5
```

### Przepis 6: reguła alertu w pliku provisioning

```bash przepis
grep -o 'Czas odpowiedzi sklepu > 800 ms' "$SKILL_DIR/assets/reguly-sklep.yaml" | sort -u
# oczekiwane: Czas odpowiedzi sklepu > 800 ms
```

### Przepis 7: podkomendy administracyjne grafana cli

```bash przepis
grafana cli admin --help 2>&1 | grep -o 'reset-admin-password' | sort -u
# oczekiwane: reset-admin-password
```

### Przepis 8: pełny cykl próby z TestData

Skrypt przygotowuje provisioning z `assets/`, uruchamia instancję na podanym porcie, sprawdza API, eksportuje pulpit
i zatrzymuje proces po PID.

```bash przepis
# limit: 300
sh -c 'bash "$1" $((20000 + $(od -An -N2 -tu2 /dev/urandom | tr -d " ") % 5000)) 2>&1' _ "$SKILL_DIR/scripts/start-i-test.sh" | grep -E 'liczba paneli|tytuł'
# oczekiwane: liczba paneli: 5
# oczekiwane: tytuł: Sklep - ruch, błędy, czas odpowiedzi
```

### Przepis 9: reset hasła administratora

```bash przepis-bez-uruchomienia
# powód: wymaga zatrzymanej instancji z plikiem bazy w katalogu projektu i konfiguracji grafana.ini
grafana cli --homepath /danaco-nexus/danaco-programs/serwery/grafana/program/grafana-13.2.2 --config ./grafana.ini admin reset-admin-password "$NOWE_HASLO"
```

### Przepis 10: test alertu przez przekroczenie progu

```bash przepis-bez-uruchomienia
# powód: wymaga działającej instancji z wczytanymi regułami i nasłuchującego webhooka, a stan firing pojawia się po około 10 s
curl -s -u admin:admin "http://127.0.0.1:$PORT/api/prometheus/grafana/api/v1/rules"
```

### Przepis 11: zapytanie panelu bez interfejsu

```bash przepis-bez-uruchomienia
# powód: wymaga działającej instancji i ciała zapytania w pliku zapytanie.json dla źródła TestData
curl -s -u admin:admin -H 'Content-Type: application/json' -d @zapytanie.json "http://127.0.0.1:$PORT/api/ds/query"
```

## Scenariusze zleceń

### A. Pulpit monitoringu sklepu klienta

1. Ustal rolę odbiorcy, decyzje i 3 do 6 metryk kluczowych z progami (RED dla strony, metryka biznesowa).
2. Skopiuj `assets/sklep-red.json` i podmień zapytania na PromQL z opisów paneli.
3. Uruchom `scripts/sprawdz-pulpit.py` i usuń błędy oraz uwagi.
4. Uruchom instancję próbną (`scripts/start-i-test.sh`) i sprawdź w API, że pulpit jest widoczny.
5. Sprawdź zapytania panelu przez `POST /api/ds/query`.
6. Oddaj katalog provisioning i pulpitów oraz instrukcję wdrożenia (skopiuj, restart Grafany) i opis progów.

### B. Alert po przekroczeniu progu

1. Uzgodnij z klientem objaw (np. p95 czasu odpowiedzi > 800 ms) i czas `for:`.
2. Zbuduj regułę z `assets/reguly-sklep.yaml`: zapytanie A, redukcja B, warunek C.
3. Zdefiniuj punkt kontaktowy i politykę, `runbook_url` i etykietę wagi.
4. Wymuś przekroczenie progu na danych próbnych i sprawdź stan `firing` oraz doręczenie.
5. Przywróć dane realne i oddaj pliki.

### C. Wykresy z bazy PostgreSQL dla klienta

1. Napisz plik `datasources/*.yaml` ze źródłem PostgreSQL i hasłem w `secureJsonData` z zmiennej środowiskowej.
2. Zbuduj panele z zapytaniami SQL i jednostkami.
3. Sprawdź zapytania przez `POST /api/ds/query` na bazie klienta.
4. Oddaj pliki; hasło klient wprowadza u siebie.

### D. Kontrola pulpitu dostarczonego przez klienta

1. Uruchom `scripts/sprawdz-pulpit.py` na pliku klienta.
2. Opisz uwagi: brak jednostek, progów, opisów, przeładowanie.
3. Zaproponuj poprawki; błędy (brak `uid`, nachodzenie paneli) popraw od razu.

### E. Zrzut pulpitu do raportu

1. Uruchom instancję próbną i wczytaj pulpit.
2. Użyj trybu kiosk w przeglądarce bezgłowej do zrzutu ekranu albo przygotuj wykres statyczny w Pythonie.
3. Nie obiecuj eksportu PNG paneli z samej Grafany bez renderera.

## Układ plików oddawanych klientowi

Wynik zlecenia to katalog, który klient kopiuje na swoją instancję Grafany:

| Ścieżka | Zawartość |
|---|---|
| `provisioning/datasources/` | pliki YAML źródeł danych (hasła w `secureJsonData` ze zmiennych) |
| `provisioning/dashboards/` | plik YAML dostawcy pulpitów z bezwzględną ścieżką katalogu JSON |
| `provisioning/alerting/` | pliki YAML punktów kontaktowych, polityk i reguł |
| `dashboards-json/` | pliki JSON pulpitów po kontroli `sprawdz-pulpit.py` |
| `README.md` | opis progów, zmiennych środowiskowych i kroków wdrożenia |

Plik `README.md` zawiera cel, wykaz plików, listę zmiennych środowiskowych do ustawienia, port i adres nasłuchu oraz
kroki: skopiuj katalogi, ustaw zmienne, zrestartuj Grafanę, sprawdź `GET /api/health`.

## Plan wdrożenia u klienta

1. Klient kopiuje katalogi `provisioning/` i `dashboards-json/` do katalogów swojej instancji.
2. Klient ustawia zmienne środowiskowe z hasłami źródeł danych.
3. Klient podmienia `uid` źródła w pulpitach, jeśli jego źródło ma inny identyfikator, albo ustawia zmienną
   `ds` na właściwe źródło (wzorzec używa zmiennej typu `datasource`).
4. Klient restartuje Grafanę i sprawdza `GET /api/health`, listę źródeł i pulpitów.
5. Klient sprawdza, że reguły alertów mają stan `normal`, a punkt kontaktowy ma właściwy adres.
6. Klient wymusza przekroczenie progu na kopii danych i potwierdza doręczenie powiadomienia.

## Kolejność działań w skrócie

1. Ustal rolę odbiorcy, metryki i progi.
2. Przygotuj pliki provisioning z `assets/` i zbuduj pulpit.
3. Sprawdź pulpit `scripts/sprawdz-pulpit.py`.
4. Uruchom instancję próbną (`scripts/start-i-test.sh`) na porcie z puli zadania.
5. Sprawdź API: zdrowie, źródła, pulpity, zapytania paneli, stan reguł.
6. Zatrzymaj proces po PID i usuń dane próbne.
7. Oddaj katalog z plikami i instrukcją wdrożenia.

## Co zapisać w raporcie o progach

Progi i cele są umową z klientem, więc raport podaje dla każdej metryki: nazwę, jednostkę, wartość docelową,
wartość alarmową i miejsce, w którym próg jest zapisany (panel i reguła). Przykład dla wzorca RED: błędy 5xx cel
poniżej 0,5 %, alarm powyżej 2 %; czas odpowiedzi p95 cel poniżej 500 ms, alarm powyżej 800 ms.

## Najczęstsze pułapki

1. **Zapis do katalogu programu.** Bez własnych `paths.data`, `paths.logs`, `paths.plugins` Grafana próbuje pisać w
   katalogu instalacji (tylko do odczytu).
2. **Preinstalacja wtyczek.** Kilkanaście błędów „Failed to install plugin” i 51 MB danych; wyłącz ją.
3. **Port 3000 i adres 0.0.0.0.** Ustaw `127.0.0.1` i port z puli zadania.
4. **`pkill -f grafana`.** Zatrzymuje cudzą instancję; używaj PID z `$!`.
5. **Brak jednostek i progów.** Wartość 0,012 nie mówi, czy to 1,2 % czy 12 ms.
6. **Zmiany w UI zamiast w pliku.** Giną przy następnym wczytaniu pliku.
7. **Brak katalogu `provisioning/plugins`.** Błąd w logu; utwórz pusty katalog.
8. **Odświeżanie poniżej 30 s.** Obciąża źródło danych przy każdym otwartym pulpicie.
9. **Hasła w repozytorium.** Użyj zmiennych środowiskowych i `secureJsonData`.
10. **Alarmowanie na przyczyny.** Alarmuj na objaw odczuwany przez klienta.
11. **`admin reset-admin-password` przy działającym serwerze.** Ryzyko blokady pliku SQLite; zatrzymaj serwer.
12. **Punkt końcowy `receivers/test`.** Usunięty w 13.x; testuj regułą.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Failed to install plugin ... permission denied` | preinstalacja do katalogu tylko do odczytu | `preinstall_disabled`, własne `paths.plugins` |
| `Failed to read plugin provisioning files` | brak katalogu `provisioning/plugins` | utwórz pusty katalog |
| `/api/health` nie odpowiada | port zajęty lub błędny `--homepath` | inny port z puli, sprawdź `grafana.log` |
| pulpit nie pojawia się w `/api/search` | zła ścieżka w `dashboards.yaml` | bezwzględna ścieżka katalogu JSON |
| panel pusty | zła zmienna źródła lub zapytanie | `sprawdz-pulpit.py`, `POST /api/ds/query` |
| reguła nie przechodzi w `firing` | zbyt długie `for:` albo dane poniżej progu | skróć `for:` na próbę, sprawdź wartości |
| nie można zalogować do API | zmienione hasło | `grafana cli admin reset-admin-password` na zatrzymanej instancji |
| edycje z UI znikają | pulpit z provisioning | zmieniaj plik w repozytorium |

## Weryfikacja wyniku

1. `scripts/sprawdz-pulpit.py` bez błędów i bez uwag (albo z uzasadnionymi).
2. `GET /api/health` zwraca `database: ok` i wersję 13.2.2.
3. `GET /api/datasources` pokazuje źródła z provisioning, `GET /api/search?type=dash-db` pulpity.
4. `POST /api/ds/query` zwraca dane dla każdego zapytania panelu.
5. `GET /api/prometheus/grafana/api/v1/rules` pokazuje stan reguł; dla próby `firing`.
6. Proces zatrzymano po PID, a katalog danych usunięto.

## Łączenie z innymi programami

1. `postgres`, `sqlite3` zasilają źródła danych i pozwalają sprawdzić dane.
2. `jaeger` zbiera ślady, a Grafana pokazuje metryki i logi.
3. `caddy` publikuje pulpit klienta za odwrotnym proxy z uwierzytelnianiem.
4. `jq` czyta odpowiedzi API i sprawdza pliki pulpitów.
5. `d2` i `mermaid` rysują diagram przepływu wdrożenia.
6. `curl` wywołuje API.

## Listy kontrolne

### Przed startem instancji

- [ ] `grafana.ini` z `paths`, `server` (127.0.0.1 i port z puli) i wyłączoną telemetrią.
- [ ] `GF_PLUGINS_PREINSTALL_DISABLED=true` lub odpowiednik w ini.
- [ ] Pliki provisioning w katalogu zadania, ścieżka dostawcy pulpitów bezwzględna.
- [ ] Katalog `provisioning/plugins` istnieje.
- [ ] Zapisany PID procesu do zatrzymania.

### Przed oddaniem klientowi

- [ ] Pulpit przeszedł `sprawdz-pulpit.py`.
- [ ] Jednostki, progi i opisy na wszystkich panelach.
- [ ] Progi w panelach i regułach alertów są te same.
- [ ] Hasła i tokeny w zmiennych, nie w plikach.
- [ ] Instrukcja wdrożenia: skopiuj pliki, zrestartuj Grafanę.
- [ ] Instancja próbna zatrzymana, dane usunięte.

## Wzór raportu

| Pole | Treść |
|---|---|
| Cel | rola odbiorcy i decyzje |
| Metryki | lista z progami (RED lub USE) |
| Pliki | pulpity, źródła, reguły i ich lokalizacja |
| Weryfikacja | wynik `sprawdz-pulpit.py`, zapytań panelu i stanu reguł |
| Ograniczenia | dane demonstracyjne z TestData, brak renderera PNG |
| Wdrożenie | kroki dla klienta |

## Rozstrzyganie niejasności w zleceniu

- „Zrób dashboard”: ustal, czy dla dyżurnego (stan bieżący) czy dla właściciela (trend), i jakie źródło danych istnieje.
- „Zrób alerty”: ustal objawy, progi, kanał powiadomień i czas `for:`.
- „Uruchom Grafanę dla klienta”: instancja tymczasowa służy do przygotowania i sprawdzenia plików; produkcję
  uruchamia klient.
- „Dodaj wtyczkę”: wymaga sieci do grafana.com i świadomego włączenia preinstalacji lub `grafana cli plugins install`.
- „Pokaż logi”: źródło Loki; bez niego użyj `lnav` do jednorazowego przeglądu.

## Najczęstsze pytania

**Czy muszę mieć Prometheusa?**
Nie do próby; wbudowane TestData wystarcza. Do pulpitu produkcyjnego potrzebne jest rzeczywiste źródło.

**Czy mogę zostawić Grafanę uruchomioną?**
Nie. Instancja jest per projekt i tymczasowa; stałą instancję uruchamia klient.

**Gdzie są dane instancji?**
W katalogu wskazanym `paths.data` (nakładka domyślnie `./grafana-dane`).

**Dlaczego pulpit z UI znika?**
Pulpit z provisioning wraca do stanu pliku przy następnym wczytaniu.

**Czy działa po polsku?**
Tak, `default_language = pl-PL` w sekcji `[users]`.

## Słownik pojęć

- **Provisioning:** zapis źródeł, pulpitów i alertów w plikach wczytywanych przy starcie.
- **Źródło danych:** połączenie z miejscem, z którego Grafana pobiera dane.
- **Pulpit:** zbiór paneli na siatce 24 kolumn.
- **RED:** Rate, Errors, Duration; metoda doboru metryk dla usług.
- **USE:** Utilization, Saturation, Errors; metoda dla zasobów.
- **Próg (threshold):** wartość zmieniająca kolor panelu lub uruchamiająca alert.
- **TestData:** wbudowane źródło danych do demonstracji.

## Granice zastosowania

Skill pozwala przygotować i sprawdzić konfigurację Grafany, ale nie zapewnia monitoringu produkcji klienta.
Dane demonstracyjne z TestData nie odzwierciedlają rzeczywistego ruchu, więc zapytania PromQL i progi trzeba
zweryfikować na źródle klienta. Jeżeli zlecenie wymaga ciągłego monitoringu 24 godziny na dobę z tego serwera,
zgłoś zamawiającemu, że instancja jest tymczasowa i wskaż klienta jako miejsce uruchomienia.

## Pliki paczki

- `references/konfiguracja-i-api.md`: sięgnij po nią, gdy ustawiasz konfigurację instancji, piszesz pliki
  provisioning, resetujesz hasło `grafana cli` albo diagnozujesz pobieranie wtyczek.
- `references/projekt-pulpitu.md`: sięgnij po nią przed zbudowaniem pulpitu, gdy dobierasz metryki i panele albo
  pulpit jest nieczytelny.
- `references/alerty-i-api.md`: sięgnij po nią, gdy definiujesz reguły alertów, testujesz doręczenie albo
  potrzebujesz punktu końcowego API.
- `scripts/sprawdz-pulpit.py`: uruchom go na pliku JSON pulpitu, żeby sprawdzić `uid`, jednostki, progi, opisy i
  układ paneli.
- `scripts/start-i-test.sh`: uruchom go z numerem portu, żeby wykonać pełny cykl próby z TestData i wzorcowym
  pulpitem.
- `assets/sklep-red.json`: wzorzec pulpitu RED dla sklepu do skopiowania i zmiany zapytań.
- `assets/testdata.yaml`: źródło danych TestData do prób.
- `assets/dashboards.yaml`: dostawca pulpitów z plików JSON; podmień ścieżkę przed startem.
- `assets/reguly-sklep.yaml`: wzorzec punktu kontaktowego, polityki i reguły alertu.

## Licencja programu

Grafana OSS jest wydawana na licencji AGPL-3.0 od kwietnia 2021 (wcześniej Apache-2.0); tekst licencji znajduje się w
pliku `LICENSE` instalacji. Uruchomienie niezmodyfikowanej Grafany dla klienta i konfiguracja przez provisioning i
API nie rodzą dodatkowych obowiązków. Zmodyfikowany kod udostępniany przez sieć wymaga publikacji źródeł zmian.
Wtyczki spoza rdzenia mają własne licencje; sprawdzaj `plugin.json` każdej dodawanej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `grafana` · danaco-id-0272 · plik `SKILL.md`
