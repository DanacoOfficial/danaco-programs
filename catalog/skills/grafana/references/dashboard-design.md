---
skill: grafana
danaco-id: danaco-id-0272
program: grafana
plik: references/dashboard-design.md
temat: "Projekt pulpitu: pytanie przed pierwszym panelem, metody RED i USE, dobór wizualizacji, czytelność, zapytania, wzorzec sklep-red"
---

# Projekt pulpitu, który ktoś naprawdę czyta

## Kiedy czytać ten plik

Czytaj go przed zbudowaniem pulpitu dla klienta, gdy trzeba dobrać metryki i typy paneli, gdy pulpit jest
nieczytelny albo przeładowany, i gdy piszesz zapytania do Prometheusa. Kontrolę jakości gotowego pliku wykonuje
`scripts/sprawdz-pulpit.py`, a konfigurację instancji opisuje `references/configuration-and-api.md`.

## Pytanie przed pierwszym panelem

Kto patrzy i jaką decyzję podejmuje? Pulpit dyżurny („czy coś się pali?”) to 3 do 6 liczb z kolorem na górze i kilka
wykresów do diagnozy. Pulpit właściciela sklepu to trend tygodniowy. Jeden pulpit obsługuje jedną rolę. Powyżej
około 25 paneli pulpit przestaje być czytany: dziel go albo zwijaj w wiersze (`row`).

## Metody doboru metryk

- **RED** (usługi, strony, API): Rate to żądania na sekundę, Errors to odsetek błędów 5xx, Duration to p95 i p99
  czasu odpowiedzi. Dla sklepu dodaj metrykę biznesową (zamówienia na godzinę, porzucone koszyki).
- **USE** (zasoby: serwer, baza, dysk): Utilization, Saturation (kolejki, load), Errors.
- Średnia czasu odpowiedzi ukrywa problem, więc zawsze pokazuj percentyl (p95), najlepiej obok mediany.

## Dobór wizualizacji

| Pytanie | Panel | Ustawienia, które decydują |
|---|---|---|
| ile teraz i czy dobrze | `stat` | `reduceOptions.calcs` (`lastNotNull` albo `mean`), progi, `colorMode: background` dla stanów |
| jak zmienia się w czasie | `timeseries` | jednostka, `min: 0` dla wielkości nieujemnych, linia progu (`thresholdsStyle: line+area`) |
| wykorzystanie względem limitu | `gauge`, `bargauge` | `min` i `max` ustawione jawnie, inaczej skala z danych |
| rozkład czasów | `heatmap`, `histogram` | kubełki z histogramu Prometheusa |
| lista zdarzeń, top N | `table` | sortowanie, nadpisania kolumn (`overrides`), linki |
| stany usług | `state-timeline` | mapowanie wartości na tekst i kolor |

Unikaj: `piechart` dla więcej niż 4 do 5 kategorii, dwóch osi Y na jednym wykresie, wykresów z ponad dziesięcioma
seriami (legenda nieczytelna; użyj `topk` albo zmiennej).

## Reguły czytelności

1. **Jednostka na każdym panelu liczbowym** (`fieldConfig.defaults.unit`): `ms`, `s`, `reqps`, `percentunit` dla 0–1,
   `percent` dla 0–100, `bytes`, `short`. Bez jednostki wartość 0,012 nie mówi, czy to 1,2 % czy 12 ms.
2. **Progi to umowa z klientem** (cel i alarm). Te same liczby występują w panelu i w regule alertu.
3. **Opis panelu** (`description`): co mierzy i jaki stan jest dobry. Widać go po najechaniu na ikonę „i”.
4. **Kolejność:** od ogółu (panele `stat` na górze) do szczegółu. Siatka ma 24 kolumny.
5. **Waluta:** wbudowana jednostka PLN wyświetla się jako „PLN0.161” (według lokalnej dokumentacji instalacji,
   niesprawdzone renderem), więc dla polskiego odbiorcy użyj jednostki `short` z sufiksem „ zł”.
6. **Odświeżanie** `refresh` co najmniej 30 s (typowo `1m`); krótsze obciąża źródło przy każdym otwartym pulpicie.

## Zapytania do Prometheusa (przy wdrożeniu u klienta)

- Liczniki zawsze przez `rate()` albo `increase()` z `$__rate_interval`, a nie ze stałym oknem `[1m]`: przy zmianie
  zakresu czasu okno dopasuje się do rozdzielczości.
- Percentyl z histogramu: `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[$__rate_interval])))`.
- Zmienne (`templating`) zamiast kopii pulpitu per środowisko lub instancja. Źródło danych też jako zmienna typu
  `datasource`: ten sam JSON zadziała u klienta z innym `uid` źródła.

## Wzorzec gotowy: assets/sklep-red.json

Pulpit RED sklepu: trzy panele `stat` (żądania na sekundę w `reqps`, błędy 5xx w `percentunit` z progami 0,5 % i 2 %,
p95 w `ms` z progami 500 i 800 ms) oraz dwa `timeseries` (p95 z linią progu 800 ms i ruch), zmienne `ds` (źródło) i
`srodowisko`, opisy wszystkich paneli. Pomiar z 01.10.2026: wczytany przez provisioning, widoczny w `/api/search`
pod `uid` `sklep-red`, zapytanie panelu przez `/api/ds/query` zwraca `[420, 460, 510, 980]`. Dane pochodzą z TestData
(`csv_metric_values`, `random_walk`); u klienta podmieniasz `targets` na PromQL z opisów paneli.

## Kontrola jakości pliku pulpitu

```bash
python3 "$SKILL_DIR/scripts/sprawdz-pulpit.py" pulpit.json
```

Skrypt sprawdza: `uid` i tytuł, `id: null`, źródło danych (uid lub zdefiniowaną zmienną), jednostki paneli liczbowych,
progi w `stat` i `gauge`, opisy, nachodzenie paneli na siatce, wyjście poza 24 kolumny, liczbę paneli i `refresh`.
Kod wyjścia 1 oznacza błędy. Działa na pliku provisioning i na eksporcie `GET /api/dashboards/uid/<uid>` (bierze pole
`dashboard`). Pomiar: `sklep-red.json` daje `OK (5 paneli)`, a celowo zepsuty wariant `BŁĄD: ... zmienna źródła
${zrodlo} nie jest zdefiniowana` i `BŁĄD: panel 5 „Ruch”: nachodzi na panel 4`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `grafana` · danaco-id-0272 · plik `references/dashboard-design.md`
