---
skill: flask
danaco-id: danaco-id-1079
program: flask
plik: references/struktura-i-konfiguracja.md
temat: "Struktura aplikacji Flask: fabryka, blueprinty, konfiguracja z APP_*, polecenia CLI, szablony i pliki statyczne"
---

# Struktura i konfiguracja aplikacji Flask

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy aplikacja rośnie ponad jeden plik, trzeba podzielić trasy na moduły, wprowadzić
konfigurację ze środowiska albo dodać własne polecenia `flask`. Przykłady sprawdzono na Flask 3.1.3.

## Układ katalogów

```
projekt/
├── app.py              fabryka create_app() i rejestracja blueprintów
├── zamowienia.py       Blueprint z trasami jednej funkcji
├── templates/          szablony Jinja (nazwy po polsku, bez polskich znaków)
└── static/             pliki statyczne serwowane pod /static/
```

`flask --app app` znajduje `create_app` bez dopisków. Gdy fabryka ma inną nazwę: `--app 'app:utworz(config=1)'`.

## Blueprint

```python
zam = Blueprint("zamowienia", __name__, url_prefix="/zamowienia")

@zam.post("/")
def dodaj():
    dane = request.get_json(silent=True)
    if not isinstance(dane, dict) or not isinstance(dane.get("ile"), int) or dane["ile"] < 1:
        return jsonify(blad="Pole ile musi być liczbą całkowitą większą od zera."), 422
    return jsonify(ok=True, ile=dane["ile"]), 201
```

Rejestracja w fabryce: `app.register_blueprint(zam)`. W `flask routes` endpoint ma postać
`zamowienia.dodaj`, a w `url_for` podajesz tę samą nazwę z kropką (w obrębie blueprintu `.dodaj`).
`request.get_json(silent=True)` zwraca `None` przy złym typie treści zamiast wyjątku 415, więc odpowiedź
błędu budujesz sam.

## Konfiguracja

| Mechanizm | Zastosowanie |
|---|---|
| `app.config.from_prefixed_env("APP")` | `APP_TAJNE=x` → `config["TAJNE"]`; wartości przechodzą przez `json.loads`, więc `APP_DEBUG=true` daje `True` |
| `app.config.update(config)` | konfiguracja przekazana do fabryki, nadpisuje zmienne środowiska (testy) |
| `.env` i `.flaskenv` w katalogu | wczytywane przy starcie poleceń `flask`, bez nadpisywania zmiennych procesu |
| `flask -e plik.env` | wskazany plik zmiennych ma pierwszeństwo przed `.env` |

Pułapka: klucz `SECRET_KEY` istnieje w konfiguracji domyślnej z wartością `None`, więc
`config.setdefault("SECRET_KEY", "…")` niczego nie ustawia, a pierwsze użycie `session` kończy się
`RuntimeError: The session is unavailable because no secret key was set`. Ustaw sekret jawnie
(`APP_SECRET_KEY` z `from_prefixed_env`) i w produkcji odmawiaj startu bez niego:

```python
if not app.config.get("SECRET_KEY") and not app.testing:
    raise RuntimeError("Brak APP_SECRET_KEY w środowisku.")
```

## Własne polecenia

```python
@app.cli.group("dane")
def dane(): ...

@dane.command("licz")
@click.argument("n", type=int)
def licz(n):
    click.echo(n * 2)
```

Wywołanie: `flask --app app dane licz 4` → `8`. Polecenie działa w kontekście aplikacji, więc ma dostęp do
`current_app` i konfiguracji. Używaj ich do importów, migracji własnych danych i testów wbudowanych
(`flask sprawdz` ze szkieletu), bo środowisko nie ma pytest.

## Szablony i pliki statyczne

- Szablony `.html` mają automatyczne ucieczkowanie; `render_template_string` stosuj tylko do stałych napisów
  w kodzie, nigdy do tekstu z żądania (wstrzyknięcie szablonu).
- Dziedziczenie: `{% extends "baza.html" %}` i `{% block tresc %}`; jedna baza z `<html lang="pl">`.
- `url_for('static', filename='styl.css')` buduje adres z prefiksem aplikacji.
- Wynik pracy (wygenerowane pliki) zapisuj w katalogu projektu, nie w `instance/` w zamkniętym `~`.

## Wejście i wyjście

| Potrzeba | Narzędzie we Flasku |
|---|---|
| parametry adresu | `request.args`, `request.view_args` |
| formularz | `request.form`, `request.files` |
| JSON | `request.get_json(silent=True)`, `jsonify` |
| przekierowanie | `redirect(url_for(...))` |
| błąd | `abort(kod, opis)` i `@app.errorhandler(kod)` |
| zewnętrzne API | `requests` lub `httpx` (są w środowisku) z limitem czasu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flask` · danaco-id-1079 · plik `references/struktura-i-konfiguracja.md`
