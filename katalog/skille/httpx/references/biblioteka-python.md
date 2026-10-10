---
skill: httpx
danaco-id: danaco-id-0282
program: httpx
plik: references/biblioteka-python.md
temat: "Biblioteka httpx w Pythonie: Client i AsyncClient, limity czasu, ponowienia, wyjątki, HTTP/2, strumieniowanie"
---

# httpx w kodzie Pythona

Kiedy czytać ten plik: gdy żądania HTTP mają być częścią skryptu Pythona — klient API, pobieranie
wielu adresów, obsługa błędów i ponowień, duże pliki strumieniem, HTTP/2. Wzorce sprawdzone
10.10.2026 w `python-wiedza` (httpx 0.28.1).

## Interpreter

`python-wiedza skrypt.py` — środowisko ma httpx i `h2`. Projekt z własnym `venv` instaluje httpx
u siebie (`uv add httpx`); do środowiska `wiedza` nie doinstalowuj pakietów, bo jest wspólne.

## Klient wielokrotnego użytku

```python
import httpx

limity = httpx.Timeout(10, connect=3)                  # 10 s na operację, 3 s na połączenie
transport = httpx.HTTPTransport(retries=2)              # ponawia tylko błędy połączenia, nie 5xx
with httpx.Client(base_url="https://api.nbp.pl/api", timeout=limity, transport=transport,
                  headers={"Accept": "application/json"}, follow_redirects=True) as klient:
    odp = klient.get("/exchangerates/rates/a/eur/", params={"format": "json"})
    odp.raise_for_status()                              # HTTPStatusError dla 4xx i 5xx
    kurs = odp.json()["rates"][0]["mid"]
```

Jeden `Client` na cały skrypt trzyma pulę połączeń (keep-alive) — osobne `httpx.get()` w pętli
otwierają połączenie za każdym razem. `follow_redirects` jest domyślnie wyłączone także w bibliotece.

## Wyjątki

| Wyjątek | Kiedy |
|---|---|
| `httpx.ConnectError` | brak połączenia (port zamknięty, DNS) — sprawdzone: po `retries=2` nadal ten wyjątek |
| `httpx.ConnectTimeout`, `httpx.ReadTimeout` | przekroczony limit połączenia lub odczytu |
| `httpx.HTTPStatusError` | tylko po `raise_for_status()`; `e.response.status_code` (sprawdzone: 404 z api.nbp.pl) |
| `httpx.HTTPError` | klasa bazowa wszystkich powyższych — łap ją na końcu |

Ponowienia dla 429 i 5xx pisz sam (pętla z `time.sleep` rosnącym wykładniczo i odczytem
nagłówka `Retry-After`); transport ponawia wyłącznie nieudane połączenia.

## Wiele żądań naraz

```python
import asyncio, httpx

async def main(adresy):
    semafor = asyncio.Semaphore(4)                      # nie więcej niż 4 połączenia naraz
    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as klient:
        async def jeden(a):
            async with semafor:
                return await klient.get(a)
        return await asyncio.gather(*(jeden(a) for a in adresy), return_exceptions=True)
```

Gotowa wersja z zapisem do plików i raportem TSV: `scripts/pobierz-wiele.py`. `return_exceptions=True`
oddaje wyjątek w miejscu wyniku zamiast przerywać całą partię.

## HTTP/2

`httpx.Client(http2=True)` negocjuje HTTP/2 przez TLS (ALPN). Sprawdzone: cloudflare.com odpowiedziało
`HTTP/2`, api.nbp.pl — `HTTP/1.1` (serwer nie oferuje HTTP/2). Wersję odczytasz z `odp.http_version`.
Bez TLS (zwykłe `http://`) httpx używa HTTP/1.1.

## Duże odpowiedzi strumieniem

```python
with httpx.stream("GET", adres, timeout=60, follow_redirects=True) as odp:
    odp.raise_for_status()
    with open("plik.bin", "wb") as f:
        for kawalek in odp.iter_bytes(1 << 20):
            f.write(kawalek)
```

`odp.content` wczytuje całe ciało do pamięci — przy plikach liczonych w setkach MB używaj `stream`.

## Pośrednik, certyfikaty, logowanie

- `proxy="http://pośrednik:3128"` w kliencie albo zmienne `HTTPS_PROXY`, `NO_PROXY` (czytane domyślnie,
  `trust_env=False` je wyłącza).
- `verify="/ścieżka/ca.pem"` dla własnego urzędu certyfikacji; `verify=False` tylko na próbę.
- `auth=("jan", haslo)` — Basic; `httpx.DigestAuth(...)` — Digest; token: nagłówek `Authorization: Bearer …`
  z zmiennej środowiskowej, nigdy w kodzie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `httpx` · danaco-id-0282 · plik `references/biblioteka-python.md`
