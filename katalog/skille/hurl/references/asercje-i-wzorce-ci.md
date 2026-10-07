# hurl — pełny katalog asercji i wzorce integracji CI

## Pełny katalog typów zapytań w sekcji `[Asserts]`

Potwierdzone bezpośrednio (`jsonpath`, `header` — SKILL.md przepis 4.2) oraz udokumentowane w
`--help`/specyfikacji formatu:

| Zapytanie | Sprawdza |
|---|---|
| `status` | kod odpowiedzi HTTP (alternatywa dla `HTTP 200` w linii statusu) |
| `header "Nazwa"` | wartość konkretnego nagłówka odpowiedzi |
| `jsonpath "$.wyrazenie"` | wartość wyciągniętą z ciała JSON przez JSONPath |
| `xpath "wyrazenie"` | wartość z ciała XML/HTML przez XPath |
| `regex "wzorzec"` | dopasowanie wyrażenia regularnego do ciała odpowiedzi |
| `body` | całe ciało odpowiedzi (dokładne dopasowanie albo z predykatem) |
| `duration` | czas trwania żądania w milisekundach (asercje wydajnościowe) |
| `bytes` | rozmiar odpowiedzi w bajtach |
| `sha256` | suma kontrolna ciała odpowiedzi (weryfikacja plików binarnych) |
| `cookie "nazwa"` | wartość konkretnego ciasteczka ustawionego przez serwer |
| `certificate` | szczegóły certyfikatu TLS (dla żądań HTTPS) |

## Predykaty do porównania wartości (używane po każdym zapytaniu)

```
jsonpath "$.liczba" == 42
jsonpath "$.nazwa" != "zly"
jsonpath "$.cena" > 0
jsonpath "$.tagi" contains "premium"
jsonpath "$.opis" matches "^[A-Z]"
jsonpath "$.lista" count == 3
duration < 500
header "Content-Type" startsWith "application/json"
```
Pełny zestaw predykatów (`==`, `!=`, `>`, `>=`, `<`, `<=`, `contains`, `startsWith`, `endsWith`,
`matches` (regex), `exists`, `isEmpty`, `count`) pozwala wyrazić większość typowych sprawdzeń API bez
pisania kodu — istotna przewaga nad ręcznym parsowaniem JSON w skrypcie powłoki.

## Wzorzec: bramka CI z wieloma plikami `.hurl` i raportem zbiorczym

```bash
#!/bin/bash
hurl --test --report-junit wyniki/junit.xml --report-html wyniki/html testy/*.hurl
kod=$?
echo "Wykonano wszystkie pliki testowe, kod wyjścia: $kod"
exit $kod
```
Podanie WIELU plików (`testy/*.hurl`) w jednym wywołaniu daje JEDEN, zbiorczy raport JUnit/HTML
obejmujący wszystkie testy razem — właściwy wzorzec dla całego zestawu testów API projektu, zamiast
uruchamiania `hurl` osobno per plik i ręcznego składania wyników.

## Testowanie z różnymi środowiskami (dev/staging/produkcja) tym samym plikiem

```bash
hurl --test --variable host=http://127.0.0.1:18110 testy/*.hurl          # lokalnie
hurl --test --variable host=https://staging.klient.pl testy/*.hurl        # staging (przez pośrednika w piaskownicy)
```
Plik `.hurl` z adresem bazowym jako zmienną (`GET {{host}}/api/klienci`, nie zahardkodowany adres)
pozwala uruchomić IDENTYCZNY zestaw testów przeciw różnym środowiskom bez duplikowania plików —
zmienia się tylko wartość `--variable` przy wywołaniu. Dla adresu `staging.klient.pl` (prawdziwy,
zewnętrzny host) w piaskownicy zadania pamiętaj o ustawieniu `http_proxy`/`https_proxy` na
`127.0.0.1:3128` w środowisku wywołania, zgodnie z ogólną zasadą sieciową piaskownicy — Hurl
(zbudowany na libcurl) honoruje te zmienne standardowo.

## Struktura projektu testów API zorganizowana wg zasobu

```
testy/
  klienci/
    utworz.hurl
    pobierz.hurl
    usun.hurl
  zamowienia/
    utworz.hurl
    anuluj.hurl
  wspolne/
    zaloguj.hurl    # generuje token, uzywany przez --variable w innych plikach po recznym wyciagnieciu
```
Dla większego projektu API klienta, organizacja plików `.hurl` w podkatalogi wg zasobu/encji
(analogicznie do struktury samego API) ułatwia nawigację i selektywne uruchamianie
(`hurl --test testy/klienci/*.hurl` tylko dla jednego zasobu podczas prac nad nim) zamiast zawsze
uruchamiać cały, potencjalnie duży zestaw testów.

## Porównanie z alternatywnymi formatami testów API

| Narzędzie | Format | Kiedy wybrać zamiast Hurl |
|---|---|---|
| Hurl | tekstowy `.hurl`, bliski surowemu HTTP | domyślny wybór dla czytelnych, ręcznie pisanych testów kontraktowych |
| Postman/Newman | kolekcje JSON, GUI do edycji | zespół preferuje edycję wizualną zamiast plików tekstowych |
| `schemathesis` | generowane z OpenAPI | pokrycie AUTOMATYCZNE wielu przypadków brzegowych z samej specyfikacji, nie ręczne scenariusze |
| `pytest` + `httpx`/`requests` | pełny kod Python | logika testowa wykraczająca poza prosty łańcuch żądań (pętle, warunki, fixtures) |

Hurl i `schemathesis` (patrz paczka `python-jakosc`) DOBRZE się uzupełniają w tym samym projekcie:
Hurl dla precyzyjnych, ręcznie zaprojektowanych scenariuszy biznesowych ("zarejestruj klienta, złóż
zamówienie, sprawdź fakturę"), `schemathesis` dla szerokiego, automatycznego pokrycia przypadków
brzegowych wynikających wprost ze specyfikacji OpenAPI.

## Debugowanie niepowodzenia testu — kolejność diagnostyki

1. **`hurl --verbose plik.hurl`** (przepis 4.3 głównego pliku) — zobacz DOKŁADNIE, co poszło do
   serwera i co wróciło, zanim zaczniesz podejrzewać samą asercję.
2. Sprawdź, czy serwer docelowy w ogóle odpowiada niezależnie od Hurl (`curl` na ten sam URL).
3. Sprawdź literówkę w wyrażeniu JSONPath — błędne `$.statuss` zamiast `$.status` da błąd "nie
   znaleziono wartości", łatwy do pomylenia z rzeczywistym niepowodzeniem API.
4. Dla asercji `duration`/wydajnościowych — pamiętaj, że czas w piaskownicy współdzielonego serwera
   może być mniej przewidywalny niż w dedykowanym środowisku testowym; nie ustawiaj progów czasowych
   zbyt restrykcyjnie dla testów uruchamianych w tym kontekście.

## Nagłówki niestandardowe i uwierzytelnianie w żądaniu

```
GET http://127.0.0.1:18110/api/prywatne
X-Api-Key: {{klucz_api}}
Authorization: Bearer {{token}}
User-Agent: Nexus-Test-Agent/1.0
HTTP 200
```
Nagłówki dowolne (w tym niestandardowe, specyficzne dla API klienta jak `X-Api-Key`) wpisuje się
bezpośrednio pod linią żądania, każdy w osobnej linii `Nazwa: wartość` — bez specjalnej składni,
identycznie jak w surowym żądaniu HTTP. Dla kluczy/tokenów pochodzących z sekretów (nie z odpowiedzi
poprzedniego żądania jak w `[Captures]`) zawsze przekazuj je przez `--variable` z wartością
odczytaną ze zmiennej środowiskowej zadania, nigdy wpisaną na stałe w pliku `.hurl`, który może
trafić do repozytorium/dokumentacji współdzielonej z zespołem.

## Testowanie przesyłania plików (multipart/form-data)

```
POST http://127.0.0.1:18110/api/upload
[Multipart]
pole1: wartosc-tekstowa
plik: proby/przyklad.png; type=image/png
HTTP 200
[Asserts]
jsonpath "$.rozmiar" > 0
```
Sekcja `[Multipart]` (nie testowana bezpośrednio w tej sesji — minimalny serwer testowy nie miał
endpointu przyjmującego upload — ale udokumentowana jako standardowa część formatu Hurl) pozwala
testować przesyłanie plików w formacie `multipart/form-data`, typowym dla formularzy z załącznikami,
bez ręcznego budowania granic multipart jak w surowym `curl -F`.

## Testowanie odpowiedzi z przekierowaniem

```
GET http://127.0.0.1:18110/stara-sciezka
HTTP 301
[Asserts]
header "Location" == "http://127.0.0.1:18110/nowa-sciezka"
```
```bash
hurl --test --location test-przekierowanie.hurl   # podazaj za przekierowaniem automatycznie
```
Domyślnie Hurl NIE podąża automatycznie za przekierowaniami (pozwala to jawnie zweryfikować SAM
kod 301/302 i nagłówek `Location`, jak w przykładzie wyżej) — flaga `--location` (ta sama konwencja
co `curl -L`) włącza automatyczne podążanie, gdy interesuje Cię wyłącznie stan PO przekierowaniu, nie
sam fakt jego wystąpienia.

## Porównanie czasu wykonania — hurl kontra ręczny skrypt curl+jq

Dla scenariusza z SKILL.md przepis 4.2 (dwa żądania z asercjami), równoimportant zadanie napisane
ręcznie jako skrypt bash z `curl`+`jq`+ręcznym porównaniem wymagałoby: wywołania `curl`, przechwycenia
kodu HTTP osobno, sparsowania JSON przez `jq`, porównania wartości, sprawdzenia nagłówka osobnym
wywołaniem `curl -I`, i własnej logiki raportowania sukcesu/porażki — Hurl daje to wszystko w 7 ms
jednym plikiem deklaratywnym. Różnica nie jest tylko kosmetyczna: plik `.hurl` jest jednocześnie
CZYTELNĄ DOKUMENTACJĄ kontraktu API (widać dokładnie, jakiego żądania i jakiej odpowiedzi oczekuje
się), czego nie da powiedzieć o rozproszonym skrypcie bash z wieloma wywołaniami narzędzi pomocniczych.
