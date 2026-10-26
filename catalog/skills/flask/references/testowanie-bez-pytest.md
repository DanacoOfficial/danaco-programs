---
skill: flask
danaco-id: danaco-id-1079
program: flask
plik: references/testowanie-bez-pytest.md
temat: "Testy aplikacji Flask bez pytest: test_client, sesja, JSON, polecenie flask jako uruchamiacz, unittest"
---

# Testowanie aplikacji Flask bez pytest

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy trzeba sprawdzić trasy, odpowiedzi błędów, formularze lub sesję, a środowisko
`flask` nie ma `pytest`. Sprawdzono na Flask 3.1.3 w środowisku Sereny.

## Trzy sposoby uruchamiania testów

| Sposób | Kiedy |
|---|---|
| polecenie `flask sprawdz` w aplikacji | kilka kontroli w jednym pliku, zero zależności |
| `unittest` z modułu standardowego | zestaw testów w `tests/`, uruchamiany interpreterem środowiska |
| `pytest` w środowisku projektu | projekt z własnym środowiskiem uv; tu pytest jest dostępny |

Interpreter środowiska to pierwszy wiersz pliku `flask`:

```bash
PY=$(head -1 "$(readlink -f "$(command -v flask)")" | cut -c3-)
$PY -m unittest discover -s tests -v
```

## test_client: wzorce

```python
from app import create_app
klient = create_app({"TESTING": True, "SECRET_KEY": "test"}).test_client()

odp = klient.post("/zamowienia/", json={"ile": 0})
assert odp.status_code == 422 and "większą od zera" in odp.json["blad"]

klient.post("/logowanie", data={"nazwa": "ewa"}, follow_redirects=True)
assert klient.get("/profil").json == {"kto": "ewa"}
```

- `json=` ustawia nagłówek i serializuje; `data=` wysyła formularz.
- Ciasteczka sesji zachowuje ten sam obiekt klienta; do wylogowania stwórz nowego klienta.
- `TESTING=True` przenosi wyjątki z tras do testu zamiast strony 500.
- `follow_redirects=True` idzie za przekierowaniem; bez niego sprawdzasz kod 302 i nagłówek `Location`.
- Sesję ustawisz bez logowania: `with klient.session_transaction() as s: s["uzytkownik"] = "ewa"`.

## unittest

```python
import unittest
from app import create_app

class TrasyTest(unittest.TestCase):
    def setUp(self):
        self.klient = create_app({"TESTING": True}).test_client()

    def test_zdrowie(self):
        self.assertEqual(self.klient.get("/zdrowie").json, {"stan": "ok"})

    def test_ucieczkowanie(self):
        self.assertIn("&lt;script&gt;", self.klient.get("/?t=<script>").text)
```

## Co testować zawsze

1. Ścieżka poprawna i co najmniej jedna błędna dla każdej trasy z wejściem.
2. Kod odpowiedzi i treść komunikatu błędu po polsku.
3. Ucieczkowanie znaków HTML w danych użytkownika.
4. Trasa zabezpieczona bez sesji (302 lub 401), z sesją (200).
5. Konfiguracja: start bez wymaganego sekretu kończy się błędem, nie domyślną wartością.

## Test na żywym serwerze

`scripts/proba-http.sh MODUŁ ŚCIEŻKA…` startuje `flask run --no-reload` na wolnym porcie 127.0.0.1, wypisuje
`KOD ŚCIEŻKA` i zatrzymuje serwer przez `trap`. Służy do potwierdzenia, że aplikacja startuje i serwuje,
czego `test_client` nie sprawdza (serwer, nagłówki, pliki statyczne).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flask` · danaco-id-1079 · plik `references/testowanie-bez-pytest.md`
