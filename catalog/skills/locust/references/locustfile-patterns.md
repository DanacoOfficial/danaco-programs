---
skill: locust
danaco-id: danaco-id-1036
program: locust
plik: references/locustfile-patterns.md
temat: "Wzorce scenariuszy Locust: logowanie, sekwencje, dane z plików, kształt obciążenia, własne zdarzenia i progi w kodzie"
---
# Wzorce scenariuszy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy podstawowy scenariusz z `assets/locustfile-wzor.py` nie wystarcza: potrzebne jest logowanie,
kolejność kroków, dane testowe, zmienne w czasie obciążenie albo twardy próg wbudowany w test.

## Logowanie i stan użytkownika

```python
class Klient(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        odpowiedz = self.client.post("/api/logowanie", json={"login": "test", "haslo": "..."})
        self.client.headers["Authorization"] = f"Bearer {odpowiedz.json()['token']}"
```

`on_start` wykonuje się raz na użytkownika. Dane logowania pobieraj ze zmiennych środowiskowych, nie z kodu, i używaj
kont testowych. Błąd w `on_start` oznacza, że użytkownik nie wykona zadań, więc sprawdzaj kod odpowiedzi.

## Kolejność kroków

```python
from locust import SequentialTaskSet, task

class Zakup(SequentialTaskSet):
    @task
    def lista(self): self.client.get("/produkty")
    @task
    def koszyk(self): self.client.post("/koszyk", json={"id": 1})
    @task
    def koniec(self): self.interrupt()
```

`SequentialTaskSet` wykonuje zadania po kolei; `TaskSet` wybiera losowo wedle wag. Użytkownik z `tasks = [Zakup]`
przechodzi ścieżkę zakupową. Wagi (`@task(3)`) powinny odpowiadać proporcjom z prawdziwego ruchu.

## Dane testowe

```python
import csv, itertools
with open("dane.csv", newline="") as plik:
    WIERSZE = list(csv.DictReader(plik))
LICZNIK = itertools.cycle(WIERSZE)
```

Wczytaj dane raz na poziomie modułu i podawaj kolejne wiersze użytkownikom (`next(LICZNIK)`). Unikaj tych samych
danych we wszystkich żądaniach zapisu, bo kolizje kluczy zafałszują wynik.

## Kryterium sukcesu

`catch_response=True` pozwala oznaczyć odpowiedź jako błąd mimo kodu 200 (pusta lista, zły JSON, zbyt długi czas):

```python
with self.client.get("/api/zamowienia", catch_response=True) as odpowiedz:
    if odpowiedz.elapsed.total_seconds() > 1.0:
        odpowiedz.failure("zbyt wolno")
```

`name="/api/zamowienia/[id]"` grupuje adresy z identyfikatorami w jeden wiersz statystyk.

## Kształt obciążenia

`LoadTestShape` opisuje obciążenie jako funkcję czasu:

```python
from locust import LoadTestShape

class Schody(LoadTestShape):
    kroki = [(60, 10, 5), (120, 30, 5), (180, 60, 5)]   # (do sekundy, użytkownicy, tempo)
    def tick(self):
        t = self.get_run_time()
        for do, uzytkownicy, tempo in self.kroki:
            if t < do:
                return uzytkownicy, tempo
        return None
```

Taki test pokazuje punkt przełamania: obciążenie rośnie schodami, a w wynikach widać, na którym stopniu p95 skacze.

## Twardy próg w kodzie

```python
from locust import events

@events.quitting.add_listener
def sprawdz_progi(environment, **kwargs):
    if environment.stats.total.fail_ratio > 0.01:
        environment.process_exit_code = 1
    elif environment.stats.total.get_response_time_percentile(0.95) > 500:
        environment.process_exit_code = 1
```

Zdarzenie `quitting` ustawia kod wyjścia procesu, więc CI przerywa się bez dodatkowego skryptu. Wersja zewnętrzna: `scripts/progi.py`.

## Szybszy klient

`FastHttpUser` (z `locust`) używa `geventhttpclient` i przy tysiącach żądań na sekundę zużywa mniej procesora niż `HttpUser`.
API klienta jest podobne, ale bez pełnej zgodności z `requests` (brak niektórych adapterów); sprawdź scenariusz po zamianie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `locust` · danaco-id-1036 · plik `references/locustfile-patterns.md`
