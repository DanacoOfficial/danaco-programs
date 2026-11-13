---
skill: grafana
danaco-id: danaco-id-0272
program: grafana
plik: references/alerts-and-api.md
temat: "Alerty jako pliki provisioning, kryteria dobrej reguły, test alertu, przydatne punkty końcowe API Grafany"
---

# Alerty i API Grafany

## Kiedy czytać ten plik

Czytaj go, gdy definiujesz reguły alertów jako pliki, oceniasz, czy reguła jest dobra, testujesz doręczenie
powiadomienia albo potrzebujesz punktu końcowego API do sprawdzenia stanu instancji. Projekt pulpitu opisuje
`references/dashboard-design.md`, a konfigurację `references/configuration-and-api.md`.

## Alerty jako pliki

Plik `assets/reguly-sklep.yaml` zawiera punkt kontaktowy (webhook), politykę powiadomień i regułę „Czas odpowiedzi
sklepu > 800 ms”. Reguła składa się z trzech kroków danych:

```yaml
data:
  - refId: A            # zapytanie (u klienta: PromQL p95)
    relativeTimeRange: {from: 300, to: 0}
    datasourceUid: testdata_nexus
    model: {refId: A, scenarioId: csv_metric_values, stringInput: "900,950,1000,980"}
  - refId: B            # redukcja serii do jednej liczby
    datasourceUid: __expr__
    model: {refId: B, type: reduce, expression: A, reducer: last}
  - refId: C            # warunek
    datasourceUid: __expr__
    model: {refId: C, type: threshold, expression: B, conditions: [{evaluator: {type: gt, params: [800]}}]}
condition: C
```

Wynik pomiaru z 01.10.2026: po około 10 s `GET /api/prometheus/grafana/api/v1/rules` pokazuje stan `firing` i zdrowie `ok`;
adnotacja `summary: "p95 czasu odpowiedzi {{ $values.B.Value }} ms"` renderuje się jako „p95 czasu odpowiedzi 980 ms”, a
webhook na 127.0.0.1 dostał `POST /alert`.

## Kryteria dobrej reguły

1. **Alarmuj na objaw odczuwany przez klienta** (błędy, czas odpowiedzi, brak zamówień), nie na każdą przyczynę
   (CPU 80 %). Przyczyny zostaw na pulpicie diagnostycznym.
2. **`for:` od 2 do 5 minut na produkcji.** Próbna reguła ma `0s` dla szybkości testu; dłuższy czas tłumi pojedyncze skoki.
3. **`noDataState` świadomie.** Dla metryki, która zawsze powinna płynąć, brak danych oznacza `Alerting`.
4. **Adnotacje z wartością** (`$values.B.Value`), jednostką i `runbook_url`, żeby dyżurny wiedział, co zrobić, bez
   otwierania Grafany.
5. **Etykieta wagi** (`waga: krytyczny`) i trasowanie w `policies` po niej; `repeat_interval` co najmniej 1 h.
6. **Test alertu:** tymczasowo wartości ponad próg (jak w pliku), sprawdź stan `firing` i doręczenie, przywróć wartości.
7. Punkt końcowy `.../config/api/v1/receivers/test` usunięto w wersji 13.x (odpowiedź „This endpoint has been
   removed”), więc doręczenie testuj regułą, jak wyżej.

## Przydatne punkty końcowe API

Wywołania z uwierzytelnianiem podstawowym (`curl -u admin:admin`) na adresie instancji:

| Punkt końcowy | Do czego |
|---|---|
| `GET /api/health` | `{"database":"ok","version":"13.2.2"}`, kontrola startu |
| `GET /api/datasources` | czy provisioning źródeł zadziałał (`uid`, `type`) |
| `GET /api/search?type=dash-db` | lista pulpitów (także z provisioning) |
| `GET /api/dashboards/uid/<uid>` | eksport; do ponownego użycia weź `dashboard`, ustaw `id` na `null`, zostaw `uid` |
| `POST /api/dashboards/db` | zapis pulpitu `{"dashboard": ..., "overwrite": true}` (szybka zmiana; trwale przez plik) |
| `POST /api/ds/query` | wykonanie zapytania panelu bez UI, test, czy zapytanie zwraca dane |
| `GET /api/prometheus/grafana/api/v1/rules` | stan reguł (`inactive`, `pending`, `firing`) |
| `GET /api/v1/provisioning/contact-points` i `/policies` | weryfikacja provisioningu alertów |

Konto `danaco-official` z hasłem `admin` działa w API przez `curl -u`; zmianę hasła wymusza tylko interfejs. Hasło klienta
ustawia `grafana cli --homepath ... --config ... admin reset-admin-password` na zatrzymanej instancji. W produkcji
hasła i tokeny przekazuj zmiennymi środowiskowymi, nie zapisuj ich w plikach repozytorium.

## Pulpit z pliku a edycja w UI

Pulpit z dostawcą ustawionym na `allowUiUpdates: true` można edytować w UI, ale zmiany giną przy następnym wczytaniu
pliku. Źródłem prawdy jest plik w repozytorium klienta. Zmiany wprowadzaj w pliku, a eksport z API traktuj jako
sposób przygotowania pliku, nie jako stan docelowy.

## Kolejność wdrożenia alertów

1. Ustal objawy, na które klient chce być powiadamiany, i progi uzgodnione z nim.
2. Zbuduj punkt kontaktowy i politykę (adres webhooka klienta lub inny kanał).
3. Napisz regułę z trzema krokami: zapytanie, redukcja, warunek.
4. Uruchom instancję próbną, wymuś przekroczenie progu i sprawdź `firing` oraz doręczenie.
5. Przywróć wartości realne, dołącz `runbook_url` i oddaj pliki klientowi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `grafana` · danaco-id-0272 · plik `references/alerts-and-api.md`
