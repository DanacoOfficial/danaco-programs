# mitmproxy — katalog wzorców addonów i pełny język filtrów

## Cykl życia przepływu i dostępne hooki addonu

Addon Pythona (przepis 4.4 głównego pliku) to moduł z funkcjami o ZASTRZEŻONYCH nazwach, wywoływanymi
automatycznie przez mitmproxy na odpowiednim etapie:

| Hook | Kiedy wywoływany |
|---|---|
| `request(flow)` | żądanie odebrane od klienta, PRZED wysłaniem do serwera — modyfikacja tu zmienia to, co dostanie serwer |
| `response(flow)` | odpowiedź odebrana od serwera, PRZED wysłaniem do klienta — użyte w przepisie 4.4 (dopisanie nagłówka) |
| `error(flow)` | błąd połączenia (np. serwer nieosiągalny) |
| `load(loader)` | inicjalizacja addonu, rejestracja własnych opcji konfiguracyjnych |
| `running()` | proxy w pełni uruchomiony i gotowy |
| `done()` | zamknięcie mitmproxy — sprzątanie zasobów addonu |

## Wzorce addonów gotowe do adaptacji

### Blokowanie/przekierowanie żądań do konkretnej domeny
```python
from mitmproxy import http

def request(flow: http.HTTPFlow):
    if "zablokowana-domena.pl" in flow.request.pretty_host:
        flow.response = http.Response.make(403, b"Zablokowane przez addon testowy")
```

### Symulacja opóźnienia sieciowego (test odporności aplikacji na wolne API)
```python
import time

def response(flow):
    if "wolne-api" in flow.request.path:
        time.sleep(2)
```

### Zapisywanie ciał żądań POST do osobnych plików (audyt przesyłanych danych)
```python
def request(flow):
    if flow.request.method == "POST":
        with open(f"posty/{flow.id}.json", "wb") as f:
            f.write(flow.request.content or b"")
```

### Podmiana treści odpowiedzi (test frontendu na nietypowe dane API)
```python
import json

def response(flow):
    if "/api/dane" in flow.request.path and flow.response.status_code == 200:
        dane = json.loads(flow.response.content)
        dane["flaga_testowa"] = True
        flow.response.content = json.dumps(dane).encode()
```

### Rejestrowanie własnych statystyk (np. czasu odpowiedzi per endpoint)
```python
czasy = {}

def response(flow):
    sciezka = flow.request.path
    czas = flow.response.timestamp_end - flow.request.timestamp_start
    czasy.setdefault(sciezka, []).append(czas)

def done():
    for sciezka, lista in czasy.items():
        print(f"{sciezka}: srednio {sum(lista)/len(lista):.3f}s ({len(lista)} zadan)")
```

## Pełny język filtrów — katalog operatorów

Potwierdzone bezpośrednio z `--help` i zastosowane w przepisie 4.5 głównego pliku (`~u`):

| Operator | Dopasowuje |
|---|---|
| `~u WZORZEC` | URL zawiera wzorzec (regex) |
| `~m METODA` | metoda HTTP (`GET`, `POST`...) |
| `~c KOD` | kod odpowiedzi HTTP |
| `~d DOMENA` | domena docelowa |
| `~h WZORZEC` | nagłówek pasuje do wzorca |
| `~t WZORZEC` | typ treści (Content-Type) |
| `~q` | tylko żądania bez jeszcze odebranej odpowiedzi |
| `~s` | tylko przepływy zakończone błędem/timeoutem |
| `~a` | tylko przepływy z odpowiedzią (dowolną) |
| `~all` | wszystkie przepływy (przydatne do negacji: `!~all` = żadne) |

Łączenie: `&` (AND), `|` (OR), `!` (negacja), nawiasy do grupowania:
```
"~m POST & ~c 500"                    # tylko POST-y zakonczone bledem serwera
"~u api/klienci & ~m GET | ~u api/produkty & ~m GET"   # GET do jednego z dwoch endpointow
```

## Praca z certyfikatem CA mitmproxy dla klientów wymagających zaufania HTTPS

Przy pierwszym uruchomieniu mitmproxy generuje własny certyfikat CA w `confdir` (domyślnie
`~/.mitmproxy/mitmproxy-ca-cert.pem`). Klient (np. `curl`) łączący się PRZEZ mitmproxy do celu HTTPS
musi albo zaufać temu certyfikatowi (`curl --cacert ~/.mitmproxy/mitmproxy-ca-cert.pem`), albo
pominąć weryfikację (`curl -k`, tylko do testów, nigdy w kodzie produkcyjnym klienta):
```bash
mitmdump --listen-port 18103 -w https-test.flow &
curl -x http://127.0.0.1:18103 --cacert ~/.mitmproxy/mitmproxy-ca-cert.pem https://cel-testowy.pl/
```
Nie testowane wprost w tej sesji (przepisy głównego pliku używały celu HTTP, nie HTTPS, dla
prostoty) — mechanizm certyfikatu CA jest standardową, udokumentowaną częścią mitmproxy, ale przy
pierwszym realnym użyciu z celem HTTPS zweryfikuj dokładną ścieżkę certyfikatu w swoim `confdir`
(`ls confdir/*.pem` po pierwszym uruchomieniu, żeby potwierdzić dokładną nazwę pliku).

## Tryb reverse proxy — stawianie mitmproxy PRZED prawdziwym serwerem

```bash
mitmdump --mode reverse:http://127.0.0.1:18098/ --listen-port 18104
curl http://127.0.0.1:18104/dane.json   # trafia do 127.0.0.1:18098 przez mitmproxy, bez -x
```
W trybie `reverse:SPEC` mitmproxy działa jak zwykły serwer (klient NIE musi konfigurować proxy,
`-x`) — cały ruch na porcie nasłuchu mitmproxy jest automatycznie przekierowywany do wskazanego
serwera docelowego. Przydatne do wstawienia warstwy obserwacji/modyfikacji PRZED serwerem aplikacji
klienta bez zmiany konfiguracji klienta (np. przeglądarki), kosztem dodatkowego punktu w architekturze
(mitmproxy jako pojedynczy punkt awarii między klientem a serwerem, jeśli używane poza jednorazowym
zadaniem diagnostycznym).

## Dlaczego nagrane pliki `.flow` wymagają ostrożności

Plik `.flow` zawiera PEŁNĄ treść każdego przechwyconego żądania/odpowiedzi, łącznie z nagłówkami
autoryzacji (`Cookie`, `Authorization`), jeśli były obecne w ruchu. Przy przechwytywaniu ruchu
prawdziwej integracji klienta (nie testowego celu jak w przepisach tego skilla) traktuj wynikowe
pliki `.flow` z tą samą ostrożnością co inne materiały zawierające potencjalne sekrety — nie
zostawiaj ich w wyniku zadania bez wyraźnej potrzeby, nie kopiuj do skilla/dokumentacji bez
uprzedniego sprawdzenia i ewentualnego oczyszczenia wrażliwych nagłówków.

## Eksport przepływów do postaci tekstowej

```bash
mitmdump -nr przechwycone.flow --set flow_detail=1 > tekst.log
```
Plik `.flow` jest formatem binarnym specyficznym dla mitmproxy — do udostępnienia treści bez
zainstalowanego narzędzia, przekieruj czytelne wyjście `mitmdump -nr` do zwykłego pliku tekstowego.
Dla integracji programowej addon z hookiem `done()` (wzorzec wyżej) może zapisywać dane we własnym
formacie JSON/CSV na bieżąco, zamiast post-processingu gotowego pliku `.flow` po fakcie.

## Porównanie trzech poleceń z perspektywy zasobów w piaskownicy

| Polecenie | Zużycie pamięci | Kiedy wybrać |
|---|---|---|
| `mitmdump` | najniższe (brak bufora UI) | zawsze w piaskownicy bezokiennej |
| `mitmproxy` | średnie (bufor przepływów TUI) | tylko z prawdziwym terminalem interaktywnym |
| `mitmweb` | najwyższe (serwer WWW + zasoby front-endu) | tylko z dostępną przeglądarką wskazującą jego port |

Dla długiego przechwytywania z wieloma tysiącami przepływów, `mitmdump -w PLIK.flow` (zapis na
bieżąco na dysk) skaluje się lepiej niż próba trzymania wszystkiego w pamięci procesu.

## Debugowanie: dlaczego klient nie widzi ruchu przez proxy

Typowe przyczyny: klient nie ma jawnie ustawionego `-x http://127.0.0.1:PORT` (mitmproxy nie
przechwytuje automatycznie całego ruchu systemowego bez trybu `transparent`, poza zakresem tego
skilla); port nasłuchu koliduje z innym procesem (`ss -ltn | grep PORT` przed startem); dla HTTPS —
klient odrzuca połączenie z powodu niezaufanego certyfikatu CA (sekcja wyżej) zamiast dać jawny błąd
"brak ruchu w ogóle".

## Wielokrotne addony w jednym wywołaniu

```bash
mitmdump -s addon1.py -s addon2.py --listen-port 18105
```
Flagę `-s` można powtórzyć — addony wykonują się w kolejności podania dla każdego hooka, co pozwala
łączyć niezależne funkcje (np. jeden addon loguje statystyki, drugi modyfikuje nagłówki) bez
scalania ich w jeden plik. Przy zależnościach między addonami (jeden modyfikuje coś, na czym polega
kolejny) kolejność flag `-s` ma bezpośrednie znaczenie — ustawiaj ją świadomie, nie przypadkowo, tak jak
kolejność middleware w typowym frameworku webowym. Każdy addon może też zdefiniować własne opcje
konfiguracyjne przez hook `load(loader)`, odczytywane potem przez `--set nazwa_opcji=wartosc` —
przydatne, gdy ten sam addon ma być reużywany w wielu zadaniach z różnymi parametrami bez edycji
samego kodu Pythona za każdym razem.
