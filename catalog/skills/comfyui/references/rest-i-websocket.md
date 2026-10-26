---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/rest-i-websocket.md
temat: "Protokół serwera ComfyUI: wysłanie grafu przez POST /prompt, odbiór wyniku z /history, postęp przez websocket, kolejka, przerwanie i pobranie obrazu; bez okna przeglądarki"
---
# REST i websocket: cały obieg zadania bez okna

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz własnego klienta, diagnozujesz zadanie, które „wisi”, albo musisz odczytać postęp i wynik inaczej niż robi to `scripts/comfy.py`
(prosta seria ziaren) lub `scripts/przeplyw.py` (kolejka wielu zadań z postępem).

## Obieg w sześciu krokach

1. **Graf** w formacie API: słownik `{"id": {"class_type": "…", "inputs": {…}}}`; wejście to wartość albo odwołanie `["id_węzła", numer_wyjścia]`. Graf zapisany w interfejsie
   graficznym pod nazwą „zapisz (API)” ma ten sam kształt; zwykły zapis interfejsu (z kluczami `nodes` i `links`) serwer odrzuci.
2. **Websocket** `ws://127.0.0.1:PORT/ws?clientId=IDENTYFIKATOR` otwierasz przed wysłaniem zadania, z własnym `clientId` (dowolny napis, np. uuid). Zdarzenia dostajesz tylko dla zadań wysłanych z tym samym `client_id`.
3. **Wysłanie**: `POST /prompt` z ciałem `{"prompt": GRAF, "client_id": IDENTYFIKATOR}`. Odpowiedź: `prompt_id`, `number` (pozycja w kolejce) i `node_errors`.
4. **Postęp**: zdarzenia z websocketu (tabela niżej).
5. **Wynik**: `GET /history/PROMPT_ID`. Puste `{}` do końca zadania; potem `status.status_str` (`success` albo `error`), `outputs` z nazwami plików i `status.messages` z błędem wykonania.
6. **Pobranie obrazu**: `GET /view?filename=NAZWA&subfolder=&type=output` albo odczyt z `output/` katalogu zadania (serwer na tej samej maszynie).

Walidacja grafu dzieje się przy kroku 3, zanim cokolwiek policzy się na procesorze. Błędna nazwa modelu, brak wejścia i nieistniejąca klasa węzła wracają jako kod HTTP 400
z `node_errors` w ciągu sekund. To tańsze niż czekanie na render, dlatego `scripts/przeplyw.py sprawdz` robi to samo bez wysyłania zadania.

## Punkty końcowe, które się przydają

| Zapytanie | Działanie |
|---|---|
| `GET /system_stats` | wersja, wolna pamięć, urządzenie (na tym serwerze `cpu`) |
| `GET /object_info/KLASA` | wejścia i wyjścia węzła, w tym lista dozwolonych nazw modeli |
| `GET /models/TYP` | pliki modeli danego typu (`unet_gguf`, `clip_gguf`, `vae`, `loras`, `upscale_models`, `checkpoints`) |
| `POST /prompt` | wysłanie grafu do kolejki |
| `GET /queue` | `queue_running` (jedno zadanie) i `queue_pending` (czekające) |
| `POST /queue` z `{"delete": ["PROMPT_ID"]}` albo `{"clear": true}` | usunięcie zadań czekających |
| `POST /interrupt` | przerwanie zadania, które liczy się teraz; kolejka idzie dalej |
| `POST /free` z `{"unload_models": true, "free_memory": true}` | zwolnienie pamięci modeli między zadaniami o różnych modelach |
| `GET /history/PROMPT_ID`, `POST /history` z `{"delete": […]}` | wynik i czyszczenie historii |
| `POST /upload/image` (multipart: pole `image`, `overwrite=true`) | wgranie obrazu lub maski do `input/`; odpowiedź ma `name` |
| `GET /view?filename=…&type=output` | pobranie pliku wyniku |

## Zdarzenia websocketu

| `type` | Znaczenie | Co z tym zrobić |
|---|---|---|
| `status` | liczba zadań w kolejce (`exec_info.queue_remaining`) | przy połączeniu przychodzi od razu: to test, że kanał działa |
| `execution_start` | zadanie wyszło z kolejki i się liczy | zapisz czas startu |
| `execution_cached` | węzły pominięte, bo ich wejścia się nie zmieniły | normalne przy powtórce z innym ziarnem lub tekstem |
| `progress` | `value` i `max` kroku próbnika, `prompt_id`, `node` | pasek postępu; czas na krok przeliczy się na czas do końca |
| `executed` | wynik jednego węzła wyjściowego | nazwy plików |
| `execution_success` | zadanie skończone poprawnie | odczytaj `/history` |
| `execution_error` | wyjątek w węźle (`exception_message`, `node_id`) | zadanie jest martwe; diagnoza z dziennika serwera |
| `execution_interrupted` | przerwanie przez `/interrupt` | nie próbuj ponawiać bez zmiany |

Ramki binarne to podglądy obrazu w trakcie próbkowania; klient wsadowy je pomija. Zdarzenia nie są trwałe: gdy klient się rozłączy, wynik zostaje w `/history`,
więc po utracie kanału odpytuj `/history/PROMPT_ID` co kilka sekund zamiast zakładać, że zadanie przepadło. `scripts/przeplyw.py kolejka` robi to samo: czyta websocket z limitem 5 s i przy każdym obrocie pętli sprawdza `/history`.

## Zasady, które chronią przed typowymi pomyłkami

| Zasada | Powód |
|---|---|
| status zadania czytaj z `status.status_str`, nie z pola `completed` | po błędzie `completed` nigdy nie zmienia się na `true`; pętla czekająca na nie wisi do limitu |
| ustaw własny limit czasu pętli oczekiwania | zadanie w kolejce za długim renderem wygląda jak zawieszone; limit zamienia to w jawny błąd |
| to samo ziarno i ten sam graf nie liczą się drugi raz | węzły o niezmienionych wejściach są brane z pamięci podręcznej; zmień ziarno, tekst albo `filename_prefix` |
| jeden serwer, jedna kolejka | zadania wykonują się po kolei; równoległość daje drugi serwer i kosztuje pamięć (zob. `references/modele-i-czasy.md`) |
| obraz wejściowy wgrywaj `POST /upload/image` | pole `image` węzła `LoadImage` przyjmuje tylko nazwę pliku z `input/`; ścieżka bezwzględna daje błąd z listy wartości |
| graf wysyłaj z `client_id` | bez niego nie dostaniesz zdarzeń postępu |

## Minimalny klient w Pythonie (sam `urllib`, bez zależności)

```python
import json, urllib.request
def api(port, sciezka, dane=None):
    zadanie = urllib.request.Request(f"http://127.0.0.1:{port}{sciezka}", data=json.dumps(dane).encode() if dane is not None else None,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(zadanie, timeout=30) as odpowiedz:
        return json.loads(odpowiedz.read() or b"{}")
```

Dla błędu walidacji `urlopen` rzuca `HTTPError` z kodem 400; ciało odpowiedzi zawiera `node_errors` i trzeba je odczytać z `blad.read()` (tak robi `api()` w `scripts/comfy.py`).
Klienta websocket z ręcznym uzgadnianiem (RFC 6455) zawiera `scripts/przeplyw.py`, klasa `Websocket`: nie wymaga pakietu `websocket-client`, którego nie ma w środowisku programu.

## Powiązane

`references/parametryzacja-i-kolejka.md` (podmiana pól i seria zadań), `references/bledy-i-dziennik.md` (co znaczą błędy walidacji i wykonania), `references/uruchamianie-i-api.md` (start serwera).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/rest-i-websocket.md`
