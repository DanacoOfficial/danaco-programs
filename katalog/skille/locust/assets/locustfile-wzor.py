# skill: locust
# danaco-id: danaco-id-1036
# program: locust
# plik: assets/locustfile-wzor.py
"""Wzorcowy scenariusz Locust: ważone zadania, czas namysłu i jawne kryterium sukcesu odpowiedzi."""
from locust import HttpUser, between, tag, task


class Uzytkownik(HttpUser):
    wait_time = between(0.1, 0.4)

    def on_start(self):
        # Miejsce na logowanie: self.client.post("/logowanie", json={...}) i zapis tokenu w nagłówkach.
        self.client.headers.update({"Accept": "text/html,application/json"})

    @tag("odczyt")
    @task(5)
    def strona_glowna(self):
        with self.client.get("/", name="/", catch_response=True) as odpowiedz:
            if odpowiedz.status_code != 200:
                odpowiedz.failure(f"kod {odpowiedz.status_code}")
            elif len(odpowiedz.content) == 0:
                odpowiedz.failure("pusta odpowiedź")

    @tag("odczyt")
    @task(2)
    def lista_katalogu(self):
        self.client.get("/?lista=1", name="/?lista")

    @tag("rzadkie")
    @task(1)
    def brakujaca_strona(self):
        with self.client.get("/brak", name="/brak", catch_response=True) as odpowiedz:
            if odpowiedz.status_code == 404:
                odpowiedz.success()
            else:
                odpowiedz.failure("oczekiwano kodu 404")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `locust` · danaco-id-1036 · plik `assets/locustfile-wzor.py`
