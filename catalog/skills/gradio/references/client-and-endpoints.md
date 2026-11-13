---
skill: gradio
danaco-id: danaco-id-0036
program: gradio
plik: references/client-and-endpoints.md
temat: "Wywoływanie aplikacji Gradio z kodu: gradio_client, nazwy endpointów, protokół 6.x, obsługa błędów"
---

# Klient programowy i endpointy Gradio

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy testujesz aplikację Gradio bez przeglądarki, wywołujesz ją z innego
programu, dostajesz błąd `Cannot find a function with api_name` albo próbujesz użyć `curl` do
starego adresu `/api/predict`. Przepisy z gotowym klientem są w `SKILL.md`.

## Spis treści

1. Dlaczego klient, a nie curl
2. Nazwy endpointów
3. Wywołanie krok po kroku
4. Stała nazwa endpointu
5. Błędy z funkcji aplikacji
6. Protokół 6.x w skrócie
7. Wzorzec testu: serwer, klient, zatrzymanie

## 1. Dlaczego klient, a nie curl

Gradio 6.15.1 (wersja w środowisku `rembg`) nie udostępnia prostego endpointu
`POST /api/predict`. Zapytanie `curl -X POST .../api/predict` kończy się odpowiedzią
`{"detail":"Not Found"}`. Protokół 6.x opiera się na zdarzeniach SSE pod adresem
`/gradio_api/call/<nazwa>`. Najprostszy i stabilny sposób to biblioteka `gradio_client`,
która jest w środowisku `rembg` razem z `gradio`.

## 2. Nazwy endpointów

Nazwa endpointu jest nazwą funkcji aplikacji: dla funkcji `oblicz_brutto` endpoint nazywa się
`/oblicz_brutto`, a nie `/predict`, jak w starych przykładach. Wywołanie z `api_name='/predict'`
kończy się komunikatem `Cannot find a function with api_name: /predict`.

Zasada: najpierw sprawdź, jakie endpointy ma aplikacja.

```python
from gradio_client import Client
klient = Client("http://127.0.0.1:14120", verbose=False)
opis = klient.view_api(print_info=False, return_format="dict")
print(list(opis["named_endpoints"]))   # ['/oblicz_brutto']
```

Skrypt `$SKILL_DIR/scripts/klient-gradio.py` robi to samo i wypisuje wiersz
`endpointy: ['/oblicz_brutto']`.

## 3. Wywołanie krok po kroku

1. Uruchom aplikację w tle na `127.0.0.1` i porcie jawnym (np. 14120).
2. Poczekaj na gotowość: `bash $SKILL_DIR/scripts/czekaj-na-port.sh 14120`.
3. Zbuduj klienta: `Client("http://127.0.0.1:14120", verbose=False)`.
4. Wywołaj funkcję argumentami w kolejności pól wejściowych:
   `klient.predict(250, 8, api_name="/oblicz_brutto")`.
5. Wynik jest zwykłym obiektem Pythona (dla `gr.Textbox` to napis). Dla aplikacji z kilkoma
   wyjściami wynik to krotka.
6. Zatrzymaj aplikację po PID i sprawdź, że port jest wolny (sekcja 7).

Kolejność argumentów jest kolejnością komponentów w `inputs`. Argument pominięty przy
komponencie z wartością domyślną przyjmuje wartość domyślną aplikacji.

## 4. Stała nazwa endpointu

Nazwa funkcji bywa zmieniana przy refaktoryzacji, więc dla kontraktu z innym programem nadaj
endpointowi stałą nazwę:

```python
gr.Interface(fn=oblicz_brutto, inputs=[...], outputs=..., api_name="oblicz")
```

Skrypt `demo-gradio.py` robi to opcją `--nazwa-api oblicz`. Wtedy
`klient-gradio.py --endpoint /oblicz` wywołuje funkcję pod stałą nazwą.

## 5. Błędy z funkcji aplikacji

Wyjątek `gr.Error` zgłoszony w funkcji aplikacji kończy wywołanie klienta wyjątkiem po stronie
klienta, z treścią błędu. Skrypt `klient-gradio.py` łapie go i wypisuje wiersz
`błąd klienta: <typ wyjątku> <treść>`, żeby test był czytelny:

```
python klient-gradio.py --port 14120 --netto -5 --stawka 23
```

Wniosek dla testów: test aplikacji powinien sprawdzać także ścieżkę błędu, bo to ona decyduje o
tym, co zobaczy użytkownik. Komunikat w `gr.Error` ma być po polsku i zrozumiały dla
użytkownika końcowego.

## 6. Protokół 6.x w skrócie

| Element | Opis |
|---|---|
| Adres wywołania | `/gradio_api/call/<nazwa>` |
| Przebieg | żądanie zwraca identyfikator zdarzenia, wynik dostarcza strumień SSE |
| Klient | `gradio_client` ukrywa te kroki za `predict` |
| Opis API | `view_api` zwraca nazwy endpointów, parametry i typy |

Nie implementuj protokołu ręcznie, jeśli możesz użyć `gradio_client`. Ręczne wywołania SSE
są potrzebne tylko wtedy, gdy klient nie jest programem w Pythonie.

## 7. Wzorzec testu: serwer, klient, zatrzymanie

```bash
G=/danaco-nexus/danaco-programs/images/rembg/srodowisko/bin/python
env -u DISPLAY GRADIO_ANALYTICS_ENABLED=False $G $SKILL_DIR/scripts/demo-gradio.py --port 14120 &
P=$!
bash $SKILL_DIR/scripts/czekaj-na-port.sh 14120 || kill $P
$G $SKILL_DIR/scripts/klient-gradio.py --port 14120
kill $P; wait $P 2>/dev/null || true
ss -ltn | grep -c ':14120 '
```

Ostatni wiersz powinien wypisać `0`: port jest zwolniony. Zatrzymuj proces po PID zapisanym przy
starcie (`$!`). Nie używaj `pkill -f` ani `pgrep -f` ze wzorcem z wiersza poleceń: trafiają także
we własną powłokę i potrafią przerwać bieżące polecenie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gradio` · danaco-id-0036 · plik `references/client-and-endpoints.md`
