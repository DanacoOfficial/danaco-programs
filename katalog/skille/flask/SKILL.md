---
name: flask
description: "flask: Flask 3.1.3 (Werkzeug 3.1.7) w środowisku Serena na danaco-nexus, do małych aplikacji i punktów końcowych WWW w Pythonie: fabryka aplikacji create_app, trasy, szablony Jinja, konfiguracja ze zmiennych APP_*, własne polecenia flask, serwer deweloperski, testy przez test_client bez pytest. Używaj, gdy zlecenie brzmi: mały serwis w Pythonie, webhook, prototyp API, strona z formularzem, flask run. Środowisko nie ma gunicorn, SQLAlchemy ani pytest; aplikacja z zależnościami wymaga własnego środowiska uv, a model danych, panel i konta to Django w python-web."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie flask (środowisko Serena); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1079
  program: flask
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "3.1.3"
---

# flask — mała aplikacja WWW w Pythonie

Polecenie `flask` to Flask ze środowiska agenta Serena, a nie osobna instalacja WWW. Wystarcza na serwis bez
bazy danych: webhook, prototyp API, formularz, panel jednej funkcji. Gdy aplikacja potrzebuje własnych
pakietów, bazy, kont i panelu, zmienia się narzędzie (sekcja „Kiedy co innego”).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `flask` → `/danaco-nexus/danaco-programs/kod/serena/srodowisko/bin/flask` |
| wersje | Flask 3.1.3, Werkzeug 3.1.7, Jinja2 3.1.6, Click 8.5.0, Python 3.13.15 |
| obecne pakiety | `requests`, `httpx`, `pydantic` 2.12, `python-dotenv`, `itsdangerous`, `starlette` |
| brak | `pytest`, `gunicorn`, `waitress`, `SQLAlchemy`, `Flask-SQLAlchemy`, `asgiref` |
| interpreter | pierwszy wiersz pliku `flask` (shebang); ten sam Python uruchamia skrypty paczki |

Środowisko należy do Sereny i może się zmienić przy jej aktualizacji; nie instaluj do niego pakietów. Aplikacja
z własnymi zależnościami dostaje środowisko projektu: `uv venv` i `uv pip install flask gunicorn …` w katalogu
projektu, z pamięcią podręczną uv w `/danaco-nexus/danaco-cache`.

## Kiedy co innego

| Zadanie | Narzędzie |
|---|---|
| model danych, konta, panel administracyjny, migracje | Django w `python-web` |
| treść redagowana przez ludzi | Wagtail w `python-web` |
| API typowane z OpenAPI, bez Flaska | `django-ninja` w `python-web` albo FastAPI w środowisku projektu |
| backend bez pisania kodu | `pocketbase` |
| strona statyczna | `hugo`, `starlight-nowy` |
| produkcja | gunicorn lub granian w środowisku projektu za `caddy` |

## Szybki start

Szkielet w `assets/szkielet-app.py` to fabryka aplikacji ze zdrowiem, błędem JSON, konfiguracją z `APP_*`
i poleceniem `flask sprawdz`, które testuje trasy bez pytest.

```bash
cp $SKILL_DIR/assets/szkielet-app.py app.py
flask --app app routes
flask --app app sprawdz
bash $SKILL_DIR/scripts/proba-http.sh app /zdrowie /api/suma?a=1\&b=2
```

Drugie polecenie wypisuje trasy, trzecie uruchamia testy wbudowane w aplikację, czwarte startuje serwer na
wolnym porcie, odpytuje ścieżki i zawsze go zatrzymuje.

## Zasady dobrej aplikacji Flask

1. **Fabryka `create_app()` zamiast globalnego `app`.** Test tworzy świeżą aplikację z własną konfiguracją,
   a `flask --app app` rozpoznaje `create_app` bez dopisków.
2. **Konfiguracja ze zmiennych środowiska**: `app.config.from_prefixed_env("APP")` czyta `APP_TAJNE` jako
   `config["TAJNE"]`. Sekret nie trafia do kodu ani repozytorium.
3. **Błędy jako JSON w trasach API**: `abort(400, "opis")` plus `@app.errorhandler(400)`; użytkownik dostaje
   komunikat po polsku, nie stronę z śladem stosu.
4. **Szablony Jinja mają włączone automatyczne ucieczkowanie** dla `.html`; nie obchodź go filtrem `|safe`
   dla danych od użytkownika. Test w szkielecie sprawdza, że `<script>` w parametrze wraca jako `&lt;script&gt;`.
5. **Trasy mają metody**: `@app.get`, `@app.post`; metoda spoza listy daje 405, nie ciche przejęcie.
6. **Walidacja wejścia na granicy**: `int(request.args["a"])` w `try`, a dla ciała JSON `request.get_json()`
   z kontrolą typów lub model `pydantic` (jest w środowisku).
7. **Debug i debugger tylko na `127.0.0.1`.** Debugger Werkzeug wykonuje kod z przeglądarki.
8. **Serwer `flask run` to serwer deweloperski**; produkcja wymaga serwera WSGI w środowisku projektu.

## Pułapki

- `flask` bez `--app` i bez `app.py` lub `wsgi.py` w katalogu: „Could not locate a Flask application”.
- Domyślny port 5000 bywa zajęty; zawsze `--port` wolny. `proba-http.sh` sam wybiera port.
- `flask run` w tle bez `timeout` zostaje po sesji. W skryptach używaj `timeout` albo `trap … EXIT`.
- `--debug` uruchamia przeładowanie z drugim procesem: przy `--debug` PID z `$!` nie jest procesem serwera;
  w próbach dawaj `--no-reload`.
- `from flask import Flask` w `python3` systemowym i w `python-web` kończy się `No module named flask`;
  Flask jest tylko w środowisku Sereny i we własnym środowisku projektu.
- Ścieżka `instance/` jest tworzona obok aplikacji; wskazuje katalog bieżący, więc uruchamiaj z katalogu
  projektu, nie z `~` (zamknięty do zapisu).
- Pliki `.env` i `.flaskenv` są wczytywane automatycznie (jest `python-dotenv`); nie zapisuj w nich sekretów
  commitowanych do repozytorium.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/struktura-i-konfiguracja.md` | aplikacja większa niż jeden plik: blueprinty, konfiguracja, polecenia CLI, szablony |
| `references/testowanie-bez-pytest.md` | testy tras, formularzy, sesji i JSON przy braku pytest |
| `references/produkcja-i-bezpieczenstwo.md` | wdrożenie za Caddy, nagłówki, CSRF, ciasteczka, pułapki serwera |
| `scripts/proba-http.sh` | uruchomienie aplikacji na wolnym porcie, odpytanie ścieżek, zatrzymanie |
| `assets/szkielet-app.py` | punkt wyjścia nowej aplikacji z fabryką i testami wbudowanymi |

## Przepisy

### Wersje środowiska

```bash przepis
flask --version
# oczekiwane: Flask 3.1.3
```

### Szkielet: trasy i testy wbudowane

```bash przepis
cp $SKILL_DIR/assets/szkielet-app.py app.py
flask --app app routes
flask --app app sprawdz
# oczekiwane: /api/suma
# oczekiwane: trasy: OK
```

### Serwer na wolnym porcie z odpytaniem

```bash przepis
cp $SKILL_DIR/assets/szkielet-app.py app.py
bash $SKILL_DIR/scripts/proba-http.sh app /zdrowie '/api/suma?a=2&b=5' '/api/suma?a=x'
# oczekiwane: 200 /zdrowie
# oczekiwane: 400 /api/suma?a=x
```

### Konfiguracja ze zmiennej środowiska

```bash przepis
cp $SKILL_DIR/assets/szkielet-app.py app.py
APP_TAJNE=abc123 flask --app app shell <<< 'print("tajne=" + app.config["TAJNE"])' 2>&1 | grep tajne=
# oczekiwane: tajne=abc123
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flask` · danaco-id-1079 · plik `SKILL.md`
