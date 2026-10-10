# skill: celery
# danaco-id: danaco-id-0255
# program: celery
# plik: assets/zadania.py
"""Aplikacja Celery do prób bez serwera kolejki: broker i wyniki w katalogach bieżących."""
from celery import Celery

app = Celery("zadania")
app.conf.broker_url = "filesystem://"
app.conf.broker_transport_options = {
    "data_folder_in": "kolejka",
    "data_folder_out": "kolejka",
    "data_folder_processed": "przetworzone",
}
app.conf.result_backend = "file://wyniki"
app.conf.beat_schedule = {
    "raport-co-2-sekundy": {"task": "zadania.raport", "schedule": 2.0},
}


@app.task
def dodaj(a, b):
    return a + b


@app.task(bind=True, autoretry_for=(ConnectionError,), retry_backoff=True, max_retries=3)
def pobierz(self, adres):
    if self.request.retries < 1:
        raise ConnectionError(f"chwilowy błąd połączenia z {adres}")
    return f"pobrano {adres} po {self.request.retries} ponowieniu"


@app.task
def raport():
    return "raport gotowy"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `celery` · danaco-id-0255 · plik `assets/zadania.py`
