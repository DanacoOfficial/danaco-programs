---
name: serwery-obrazow-i-ikon
description: "Dwa lekkie serwery HTTP na żądanie, uruchamiane lokalnie na czas potrzeby — imgproxy (skalowanie, kadrowanie ze smart crop, znak wodny, konwersja AVIF/WebP obrazów przez adres URL z opcjami przetwarzania) i iconify-api (lokalny odpowiednik api.iconify.design na 243 zestawach ikon z dysku, bez internetu: wyszukiwanie, pojedyncze SVG z kolorem, dane JSON do komponentów). Sięgaj po ten skill przy: „responsywne obrazy sklepu/serwisu bez generowania wariantów przy buildzie\", „strona w budowie z komponentami Iconify bez dostępu do api.iconify.design\", „wyszukaj ikonę pasującą do opisu przez HTTP\"."
license: imgproxy — MIT (wersja open source), libvips — LGPL-2.1. iconify-api (iconify/api) — MIT; poszczególne zestawy ikon serwowane przez nią mają własne licencje (MIT, ISC, Apache-2.0, CC-BY, Open Font License…) widoczne w polu `license` odpowiedzi `/collections` dla każdego zestawu z osobna.
---

# Serwery obrazów i ikon na żądanie: imgproxy, iconify-api

## 1. Do czego służy ta paczka i kiedy sięgać

Dwa serwery HTTP, oba uruchamiane **lokalnie i tymczasowo** (na czas projektu/zadania), oba na
`127.0.0.1`, oba czerpiące dane wyłącznie z dysku serwera (zero zależności od zewnętrznego internetu
przy pracy):

| Serwer | Funkcja | Źródło danych |
|---|---|---|
| `imgproxy` | Przetwarzanie obrazu na żądanie przez opcje w adresie URL (skalowanie, kadrowanie, format, znak wodny) | Pliki lokalne (`IMGPROXY_LOCAL_FILESYSTEM_ROOT`) albo zdalne URL |
| `iconify-api` | Wyszukiwanie i serwowanie ikon SVG/JSON (odpowiednik `api.iconify.design`) | 243 zestawy ikon z `/danaco-nexus/danaco-programs/zasoby/web/ikony` |

**Kiedy NIE używać i czym zastąpić:**
- Jednorazowe przetworzenie pojedynczego/kilku plików (nie usługa ciągła) → `vips`/`sharp`/`magick`
  bezpośrednio na pliku — stawianie serwera HTTP po jeden obraz to zbędny narzut.
- Pojedyncza ikona do wstawienia w plik projektu (nie zapytanie HTTP z aplikacji) → `danaco-ikona`
  (bezpośredni CLI bez serwera).
- Produkcja u klienta z ikonami znanymi na etapie budowy strony → wbuduj ikony w paczkę przez
  `@iconify/json` + `unplugin-icons` (bundler), nie serwer HTTP w czasie działania aplikacji —
  `iconify-api` jest do **fazy budowy/wyszukiwania**, nie do zależności produkcyjnej klienta.
- Podpisane, zabezpieczone adresy URL produkcyjnego serwisu klienta → `imgproxy` z ustawionymi
  `IMGPROXY_KEY`/`IMGPROXY_SALT` (HMAC-SHA256) — testy w tym skillu celowo używają trybu
  `/insecure/` (bez podpisu) wyłącznie do szybkiej weryfikacji w piaskownicy, **nigdy** tak w
  konfiguracji wystawionej na świat.

**Zamienniki na serwerze:** `vips`/`sharp` (przetwarzanie plikowe bez serwera), `magick` (ogólne
przetwarzanie), `danaco-ikona` (pojedyncza ikona z CLI), `danaco-zasoby`/`danaco-web-katalog`
(szersze przeszukiwanie zasobów niż same ikony).

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
imgproxy version   # 4.0.15
```

`imgproxy` → `/danaco-nexus/danaco-programs/bin/imgproxy` (Go, libvips 8.18 — build lokalny z poprawką pliku
`vips/icoload.c` pod nowszy libvips, opisaną w `program/ZRODLO.txt`). `iconify-api` →
`/danaco-nexus/danaco-programs/bin/iconify-api` (Node.js, pakiet `iconify/api` 3.2.0). Oba to **procesy
długożyjące** (serwery), nie polecenia zwracające wynik i kończące się same — **zawsze** uruchamiaj
je w tle (`&`), zapamiętaj PID, i **zawsze zatrzymaj** (`kill $PID; wait $PID`) na końcu zadania,
z potwierdzeniem przez próbę połączenia (sekcje 3–4, ostatni przepis każdej).

**Pułapka potwierdzona testem — `--help` nie działa jak oczekiwano**: `imgproxy --help` poprawnie
pokazuje pomoc (biblioteka `cli` z podkomendami `version`/`health`/`help`) — **ale** `iconify-api
--help` **ignoruje** tę flagę i **uruchamia pełny serwer** na domyślnym porcie, blokując terminal/
sesję SSH w oczekiwaniu na żądania HTTP. **Nigdy nie wywołuj `iconify-api` bez `&`** (tło) — inaczej
zawiesza całą sesję do czasu ręcznego przerwania, a proces może pozostać osierocony na serwerze po
zerwaniu połączenia SSH (potwierdzone podczas przygotowania tego skilla — proces przetrwał
przerwanie lokalnego polecenia, trzeba było go dodatkowo znaleźć przez `ps aux | grep` i zabić
osobnym poleceniem `kill`).

Oba serwery są lekkie pamięciowo i szybkie do uruchomienia (imgproxy natychmiastowo, iconify-api
potrzebuje odrobinę czasu na zaindeksowanie 243 zestawów przy starcie — w testach odpowiadał już na
pierwsze żądanie zaraz po starcie, ale własna dokumentacja projektu zaleca ostrożne ~20 s zapasu przy
skryptowaniu, żeby nie trafić na chwilę tuż-tuż po starcie). Bez sieci zewnętrznej — oba serwują
wyłącznie z danych lokalnych.

## 3. imgproxy — przetwarzanie obrazu przez URL

### Składnia adresu (bez podpisu, tylko test/dev)

```
http://HOST:PORT/insecure/OPCJE.../plain/local:///ŚCIEŻKA-WZGLĘDEM-ROOT@FORMAT
```

| Grupa opcji | Przykład | Działanie |
|---|---|---|
| `rs:TYP:W:H` | `rs:fill:800:600` | Zmiana rozmiaru; `TYP` ∈ **`force, auto, fit, fill, fill-down`** (pełna lista potwierdzona komunikatem błędu narzędzia, patrz przepis 6). |
| `g:TYP` | `g:sm` | Grawitacja/punkt odniesienia kadrowania; `sm` = smart (wykrycie ważnej części obrazu przez libvips). |
| `c:W:H:GRAWITACJA` | `c:800:800:ce` | Przycięcie (crop) do dokładnego rozmiaru; `ce` = środek. |
| `q:N` | `q:80` | Jakość kompresji wynikowej (0–100). |
| `wm:NIEPRZEZROCZYSTOŚĆ:POZYCJA` | `wm:0.5:soea` | Znak wodny wbudowany (wymaga wcześniej skonfigurowanego obrazu znaku wodnego po stronie serwera — samo `wm:` bez osobnej konfiguracji wpływa na opacity/pozycję domyślnego watermarku instalacji). |
| `bl:N` | `bl:5` | Rozmycie gaussowskie o promieniu N. |
| `@FORMAT` | `@avif`, `@webp`, `@png`, `@jpg` | Format wyjściowy — konwersja niezależna od formatu źródłowego. |

### Przepisy przetestowane

Serwer testowy: `IMGPROXY_BIND=127.0.0.1:8193 IMGPROXY_LOCAL_FILESYSTEM_ROOT=.../zdjecia imgproxy &`,
plik źródłowy: gradient marki 1600×1200 JPEG (49 365 B).

**1. Zmiana rozmiaru `fill` ze smart gravity, konwersja do AVIF.**
```bash
curl -o wynik.avif 'http://127.0.0.1:8193/insecure/rs:fill:800:600/g:sm/plain/local:///produkt.jpg@avif'
```
Wynik próby: **11 ms** (log wewnętrzny `Completed in 11.309341ms`), **1188 B**, AVIF 800×600
potwierdzone `magick identify`. Ekstremalnie szybkie — libvips + AVIF na obrazie tej skali to
praktycznie natychmiastowa operacja.

**2. Zmiana rozmiaru `fit` (zachowanie proporcji), jakość, znak wodny, WebP.**
```bash
curl -o wynik.webp 'http://127.0.0.1:8193/insecure/rs:fit:400:400/q:80/wm:0.5:soea/plain/local:///produkt.jpg@webp'
```
Wynik próby: **7 ms**, **1074 B**, WebP **400×300** (proporcje 4:3 źródła zachowane przez `fit` w
granicach 400×400 — dopasowanie do **mniejszego** wymiaru ograniczającego, analogicznie do `-resize`
w `magick`).

**3. Przycięcie (`c:`) do dokładnego kwadratu z centrowaniem.**
```bash
curl -o wynik.png 'http://127.0.0.1:8193/insecure/c:800:800:ce/plain/local:///produkt.jpg@png'
```
Wynik próby: **10 ms**, **4352 B**, PNG dokładnie **800×800** — różnica względem `rs:fill` (przepis 1):
`c:` **przycina** (fragment obrazu, może utracić treść na brzegach), `rs:fill` **skaluje i
dociąga/kadru**je łącznie — dobór zależy od tego, czy ważniejsze jest pokazanie **całej** treści
(przybliżone dopasowanie) czy **dokładny** rozmiar kosztem możliwego przycięcia brzegów.

**4. Pułapka potwierdzona testem: nieprawidłowa nazwa opcji przetwarzania.**
```bash
curl 'http://127.0.0.1:8193/insecure/rs:fill:400:300/bl:5/gr:1/plain/local:///produkt.jpg@jpg'
```
Wynik: **404**, `error="Unknown processing option gr"` + `error_docs_url` z odnośnikiem do
dokumentacji. **`gr` nie jest realną opcją** tej wersji imgproxy (błędne przypuszczenie co do nazwy
opcji skali szarości) — **zawsze** sprawdzaj dokładną nazwę opcji w dokumentacji/komunikacie błędu
zamiast zgadywać po intuicji z innych narzędzi; imgproxy **zwraca 404** (nie 400) dla nieznanej
opcji — rozróżniaj „prawdziwy 404" (brak pliku źródłowego) od „404 z powodu błędnej składni opcji"
przez odczyt pola `error` w treści odpowiedzi, nie sam kod HTTP.

**5. Kontrola bezpieczeństwa: próba wyjścia poza skonfigurowany katalog źródłowy (`../../`).**
```bash
curl 'http://127.0.0.1:8193/insecure/rs:fill:100:100/plain/local:///../../etc/passwd@png'
```
Wynik: **404**, `error="can't download source image: status: 404; /etc/passwd doesn't exist"`, w
logu wewnętrznym ścieżka po normalizacji: `local:/etc/passwd`. **Potwierdzone: próba przejścia w
górę drzewa katalogów (`../../`) nie ujawniła** żadnego pliku spoza `IMGPROXY_LOCAL_FILESYSTEM_ROOT`
— serwer zgłosił po prostu brak pliku pod (bezpiecznie znormalizowaną) ścieżką, nie prawdziwą
zawartość systemowego `/etc/passwd`. Pozytywny wynik kontroli bezpieczeństwa, **ale nie traktuj tego
jako gwarancji ogólnej** — zawsze i tak ogranicz `IMGPROXY_LOCAL_FILESYSTEM_ROOT` do **wyłącznie**
katalogu z materiałami projektu, nigdy do katalogu nadrzędnego zawierającego coś wrażliwego, jako
dodatkowa warstwa ochrony niezależna od zachowania samego narzędzia.

**6. Pełna lista prawidłowych typów `rs:` ujawniona przez celowo błędne żądanie.**
```bash
curl 'http://127.0.0.1:8193/insecure/rs:zlytryb:800:600/plain/local:///produkt.jpg@avif'
```
Wynik: **404**, `error="Invalid resizing_type: zlytryb (expected force, auto, fit, fill, fill-down)"`
— najszybszy, autorytatywny sposób poznania **dokładnej** listy dozwolonych wartości danej opcji w
zainstalowanej wersji: celowo błędna wartość, komunikat błędu **sam** wypisuje kompletną listę
poprawnych opcji, zamiast zgadywać z dokumentacji internetowej, która może dotyczyć innej wersji.

**7. Health check i czyste zatrzymanie serwera.**
```bash
curl http://127.0.0.1:8193/health   # 200 podczas pracy
kill $PID; wait $PID
curl -m 2 http://127.0.0.1:8193/health   # curl: (7) Failed to connect — potwierdzone zatrzymanie
```
`/health` to gotowy punkt kontrolny „czy serwer żyje" bez wysyłania realnego żądania przetwarzania
obrazu — używaj go do sprawdzenia gotowości zaraz po starcie, zamiast zgadywać czas oczekiwania.

### Format i jakość na prawdziwym zdjęciu (pomiar 01.10.2026)

Przepisy wyżej działają na gradiencie, który kompresuje się do 1 KB — nic nie mówi o jakości. Zdjęcie
1920×2560 (`unsplash-lite/1920/PeRzeg-g-Ic.jpg`, dużo faktury), `rs:fit:1200:1200` (→ 900×1200), porównanie
z bezstratnym PNG z tego samego potoku (`magick compare`, PSNR i 1−SSIM, niżej = lepiej):

| Format | q:50 | q:65 | q:80 | q:90 | Czas (q:70) |
|---|---|---|---|---|---|
| JPEG | 189 KB · 28,4 dB · 0,051 | 235 KB · 29,5 dB · 0,041 | 324 KB · 31,5 dB · 0,028 | 566 KB · 36,3 dB · 0,013 | 0,05 s |
| WebP | 188 KB · 30,2 dB · 0,037 | 225 KB · 31,4 dB · 0,029 | 300 KB · 33,6 dB · 0,018 | 447 KB · 36,7 dB · 0,009 | 0,12 s |
| AVIF | 182 KB · 30,9 dB · 0,035 | 292 KB · 34,0 dB · 0,018 | 394 KB · 36,0 dB · 0,012 | 684 KB · 43,5 dB · 0,004 | 0,26 s |

Jak to czytać:
- **`q:` nie jest porównywalne między formatami** — ta sama liczba to inna jakość. Porównuj przy równej
  jakości: przy ~31,5 dB JPEG q80 = 324 KB, WebP q65 = 225 KB (−31%), AVIF q50 = 182 KB (−44%); przy
  ~36 dB JPEG q90 = 566 KB, WebP q90 = 447 KB, AVIF q80 = 394 KB (−30%).
- Rozsądne punkty startowe dla zdjęć: **WebP q75–80, AVIF q60–65, JPEG q80–85**; ostateczne q dobierz na
  2–3 reprezentatywnych zdjęciach serwisu tak, by 1−SSIM ≤ ok. 0,02 (różnica niewidoczna przy 100%).
- AVIF koduje się 5× wolniej niż JPEG — przy przetwarzaniu „w locie” ustaw pamięć podręczną (CDN/proxy)
  przed imgproxy, inaczej pierwszy odbiorca czeka.

**Negocjacja formatu i `srcset`.** Z `IMGPROXY_AUTO_WEBP=true IMGPROXY_AUTO_AVIF=true` adres bez `@format`
zwraca AVIF albo WebP zależnie od nagłówka `Accept` przeglądarki (sprawdzone: `image/avif`, `image/webp`,
odpowiedź z `Vary: Accept`); bez tych zmiennych — JPEG. Szerokości do `srcset` (`rs:fit:W:0`, WebP q75):
480 px — 85 KB, 800 px — 204 KB, 1200 px — 424 KB, 1600 px — 672 KB; typowy zestaw 480/800/1200/1600
z `sizes` dopasowanym do układu strony.

**Produkcja**: ostrzeżenia `No keys defined, signature checking is disabled` (`IMGPROXY_KEY`,
`IMGPROXY_SALT`) oznaczają, że każdy może zamówić dowolne przetwarzanie — publicznie wystawiony imgproxy
musi mieć klucz i sól, a adresy podpisywane po stronie aplikacji (ścieżka `/insecure/` tylko lokalnie).

## 4. iconify-api — lokalny serwer ikon

### Endpointy istotne w praktyce

| Endpoint | Działanie |
|---|---|
| `GET /search?query=TEKST&limit=N&prefixes=zestaw1,zestaw2` | Wyszukiwanie ikon po nazwie w opisach zestawów. |
| `GET /ZESTAW/NAZWA.svg?color=%23HEX&height=N&width=N` | Pojedyncza ikona jako gotowy SVG z zastosowanym kolorem/rozmiarem. |
| `GET /collections` | Metadane **wszystkich** 243 zestawów: nazwa, liczba ikon, wersja, autor, **licencja** (tytuł, SPDX, URL), przykładowe ikony, kategoria. |
| `GET /ZESTAW.json?icons=nazwa1,nazwa2,...` | Dane JSON wielu ikon naraz (format natywny biblioteki Iconify — `body` z `currentColor`) do komponentów `@iconify/react`/`iconify-icon`. |

### Przepisy przetestowane

Serwer testowy: `iconify-api 3187 &`, indeksuje 243 zestawy ikon z dysku (`ICONIFY_SOURCE=none`, bez
pobierania z sieci, zgodnie z konfiguracją narzędzia w tej instalacji).

**1. Wyszukiwanie — pułapka potwierdzona testem: `limit` NIE ogranicza liczby wyników.**
```bash
curl 'http://127.0.0.1:3187/search?query=calendar&limit=5'
```
Wynik próby: **32 ikony** zwrócone (nie 5!) — pole odpowiedzi `total: 32, limit: 32, start: 0` (pole
`limit` w odpowiedzi po prostu **odzwierciedla rzeczywistą liczbę wyników**, nie żądaną wartość),
mimo że `request.limit` w echu żądania poprawnie pokazuje `"5"` jako to, co wysłano. **Parametr
`limit` w tej instalacji/wersji `/search` jest przyjmowany, ale nie egzekwowany** na liczbę zwracanych
ikon. **Jeśli kod klienta/agenta zakłada, że `limit=5` da maksymalnie 5 wyników — przytnij listę
samodzielnie po stronie odbiorcy** (`data["icons"][:5]` w Pythonie albo `.slice(0,5)` w JS), nie ufaj
serwerowi w tej kwestii.

**2. Pojedyncza ikona SVG z kolorem marki i rozmiarem.**
```bash
curl -o ikona.svg 'http://127.0.0.1:3187/lucide/house.svg?color=%236d5ce8&height=48'
```
Wynik: `<svg ... width="48" height="48" viewBox="0 0 24 24"><g fill="none" stroke="#6d5ce8" ...>
<path .../></g></svg>` — kolor i rozmiar zastosowane bezpośrednio w zwróconym pliku, gotowe do
zapisania wprost jako plik `.svg` projektu bez dalszej obróbki (parametr `color` w URL musi być
URL-encoded — `#` jako `%23`).

**3. Metadane wszystkich zestawów — licencje per zestaw.**
```bash
curl http://127.0.0.1:3187/collections
```
Wynik: obiekt JSON z 243 kluczami (jeden na zestaw), każdy z polami `name`, `total` (liczba ikon w
zestawie), `version`, `author` (nazwa + URL), **`license`** (`title`, `spdx`, `url`), `samples`
(przykładowe nazwy ikon), `height`/`displayHeight`, `category`. **Kluczowe dla zgodności prawnej**:
pole `license.spdx` per zestaw pozwala **automatycznie** sprawdzić w skrypcie agenta, czy wybrany
zestaw ikon ma licencję zgodną z wymogami projektu klienta (np. odrzuć zestawy z licencją inną niż
lista dozwolonych `["MIT", "Apache-2.0", "ISC", "CC0-1.0"]`), zamiast sprawdzać ręcznie dla każdego
wybranego zestawu osobno.

**4. Dane JSON wielu ikon naraz — format natywny do komponentów.**
```bash
curl 'http://127.0.0.1:3187/lucide.json?icons=house,mail,calendar'
```
Wynik: `{"prefix":"lucide","lastModified":...,"width":24,"height":24,"icons":{"house":{"body":"<g
fill=\"none\" stroke=\"currentColor\" ...>...</g>"}, "mail":{...}, "calendar":{...}}}` — zauważ
`stroke="currentColor"` (nie kolor stały jak w przepisie 2 przez parametr `color`) — ten format jest
przeznaczony do **komponentu** renderującego SVG w przeglądarce, gdzie kolor dziedziczony jest przez
CSS `color`, nie do zapisania jako samodzielny, gotowy plik z narzuconym kolorem.

**5. Wyszukiwanie ograniczone do wybranych zestawów (`prefixes`).**
```bash
curl 'http://127.0.0.1:3187/search?query=arrow&prefixes=lucide,tabler&limit=5'
```
Wynik: wyłącznie ikony z prefiksem `lucide:` i `tabler:` (np. `lucide:arrow-up`,
`tabler:arrow-back`) — **`prefixes` faktycznie filtruje** wyniki (w przeciwieństwie do `limit` z
przepisu 1, które nie ogranicza liczby) — zawężaj wyszukiwanie do zestawów już wybranych dla
systemu projektowego klienta, żeby uniknąć mieszania stylów wielu bibliotek ikon w jednym projekcie.

**6. Nieistniejąca ikona — kontrola błędu.**
```bash
curl http://127.0.0.1:3187/lucide/nieistniejaca-ikona-xyz.svg
```
Wynik: **404**, treść `Not found` — czysta, jednoznaczna odpowiedź błędu, łatwa do rozpoznania w
skrypcie agenta (`if response.status_code == 404: ...`).

**7. Zatrzymanie serwera z potwierdzeniem.**
```bash
kill $PID; wait $PID
curl -m 2 http://127.0.0.1:3187/collections   # curl: (7) Failed to connect — potwierdzone
```

**8. Nagłówki odpowiedzi `imgproxy` — cache'owanie włączone domyślnie, bez dodatkowej konfiguracji.**
```bash
curl -sD - -o /dev/null 'http://127.0.0.1:8193/insecure/rs:fill:800:600/plain/local:///produkt.jpg@avif'
```
**Pułapka metodologiczna warta odnotowania**: `curl -sI` (żądanie `HEAD`) zwrócił dla tego serwera
mylące `Content-Type: text/plain`/`Content-Length: 1` — `imgproxy` w tej wersji **nie generuje**
pełnego zestawu nagłówków dla żądań `HEAD` na endpoint przetwarzania (prawdopodobnie nie liczy
obrazu, żeby oszczędzić pracę, skoro `HEAD` i tak nie zwraca treści). **Do realnej kontroli nagłówków
zawsze rób pełne `GET` z `-D -` (zrzut nagłówków) i `-o /dev/null`** (odrzucenie treści), nie `-I`.

Wynik próby z poprawną metodą: `Cache-Control: max-age=31536000, public` — **cache na rok włączony
domyślnie, bez żadnej dodatkowej konfiguracji** (mylne było moje początkowe przypuszczenie, że
wymaga to osobnej flagi — sprawdzone bezpośrednio na tej instalacji). Dodatkowo: `Content-Type:
image/avif` (poprawny, zgodny z `@avif`), `Content-Disposition: inline; filename="produkt.avif"`
(sensowna nazwa pliku do pobrania wygenerowana automatycznie), `Etag` i `Last-Modified` (oparte na
czasie modyfikacji pliku źródłowego — wspierają poprawną rewalidację `304 Not Modified` po stronie
przeglądarki/CDN bez ręcznej konfiguracji). Przy stawianiu za `caddy`/CDN (łańcuch produkcyjny,
sekcja 6) upewnij się jedynie, że warstwa proxy **nie nadpisuje/usuwa** tych już poprawnych
nagłówków, zamiast doszukiwać się dodatkowych ustawień cache po stronie `imgproxy`.

## 5. Jakość studyjna, wydajność, limity, pułapki — zbiorczo

- **Wydajność `imgproxy`**: operacje rzędu **kilku–kilkunastu milisekund** na obraz średniej
  wielkości (1600×1200 źródło) — praktycznie pomijalny narzut na żądanie, zgodnie z przeznaczeniem
  „serwer na tysiące zdjęć sklepu bez generowania wariantów przy buildzie".
- **Zawsze `&` + zapisany PID + `kill`+`wait` na końcu dla OBU serwerów** — szczególnie krytyczne dla
  `iconify-api`, które **nie ma** trybu „wykonaj i zakończ" (nawet `--help` uruchamia pełny serwer,
  sekcja 2) — ryzyko osieroconego procesu nasłuchującego port na współdzielonym serwerze jest
  realne i potwierdzone podczas przygotowania tego skilla.
- **`imgproxy` zwraca 404 zarówno dla braku pliku, jak i dla błędnej składni opcji** — zawsze czytaj
  pole `error` w treści odpowiedzi (albo log serwera), nie polegaj wyłącznie na kodzie HTTP do
  rozróżnienia przyczyny.
- **`iconify-api`: `limit` w `/search` nie ogranicza wyniku, `prefixes` owszem** (sekcja 4, przepisy
  1 i 5) — nie zakładaj symetrii działania parametrów podobnie nazwanych w różnych endpointach/
  wersjach API bez sprawdzenia każdego osobno.
- **Bezpieczeństwo**: zawsze `IMGPROXY_BIND=127.0.0.1:PORT` (nigdy `0.0.0.0` w piaskownicy/na
  serwerze współdzielonym), zawsze docelowo `IMGPROXY_KEY`/`IMGPROXY_SALT` dla wdrożenia
  produkcyjnego (tryb `/insecure/` wyłącznie do szybkich testów, jak w tym skillu) — bez klucza
  **każdy**, kto zna adres serwera, może zażądać przetworzenia **dowolnego** pliku w skonfigurowanym
  katalogu źródłowym z dowolnymi parametrami, co dla publicznie wystawionego serwisu jest realnym
  ryzykiem (choć nie ujawnia plików **spoza** katalogu, jak potwierdzono w przepisie 5 sekcji 3).
- **Poziom studyjny**: dla materiałów marki Nexus w projekcie klienta korzystającym z `imgproxy` w
  produkcji zawsze konfiguruj `IMGPROXY_ENABLE_AVIF_DETECTION`/`IMGPROXY_ENABLE_WEBP_DETECTION` (per
  nagłówek `Accept` przeglądarki klienta) zamiast sztywno wymuszać jeden format przez `@rozszerzenie`
  w każdym adresie — lepsza kompatybilność bez ręcznego rozgałęziania logiki po stronie frontendu.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch wdrożenia `imgproxy` dla projektu klienta**: katalog zdjęć projektu → wygenerowanie klucza/
soli (`openssl rand -hex 32`, dwa razy) → jednostka systemd z `IMGPROXY_KEY`/`IMGPROXY_SALT`/
`IMGPROXY_LOCAL_FILESYSTEM_ROOT` → `caddy` jako odwrotne proxy (`handle_path /img/* { reverse_proxy
127.0.0.1:PORT }`) → biblioteka klienta (PHP/JS/Python) podpisująca adresy HMAC-SHA256 po stronie
aplikacji.

**Łańcuch wyboru ikon do systemu projektowego**: `iconify-api PORT &` → `/search?query=...` (szkic
kandydatów) → `/collections` (sprawdzenie licencji wybranego zestawu, sekcja 4 przepis 3) →
`/ZESTAW/nazwa.svg?color=...` (pojedyncze pliki do przeglądu wizualnego) albo `/ZESTAW.json?icons=...`
(dane do komponentu) → `svgo`/`svglint` (skill `generatory-i-kontrola-ikon-svg`, optymalizacja i
kontrola jakości finalnych plików) → `kill` serwera.

**Weryfikacja wyniku**:
- `imgproxy`: `magick identify plik` (wymiary/format zgodne z żądaniem), `curl -w "%{http_code}"`
  (200 = sukces, 404 z polem `error` = problem z opcją/plikiem).
- `iconify-api`: `curl -w "%{http_code}"` (200/404), dla zestawu wybranego do produkcji —
  automatyczne sprawdzenie `license.spdx` z `/collections` względem listy dozwolonych licencji
  projektu (sekcja 4, przepis 3) jako bramka przed włączeniem zestawu do repozytorium klienta.
- Oba: `curl -m 2 http://127.0.0.1:PORT/...` **po** `kill` jako potwierdzenie czystego zatrzymania —
  `curl: (7) Failed to connect` = sukces (port zwolniony), jakakolwiek odpowiedź = proces nadal żyje,
  wymaga dodatkowej interwencji (`ps aux | grep`, ręczny `kill` po PID).

## 7. Licencja

`imgproxy` (wersja open source) — **MIT**; `libvips` (zależność) — **LGPL-2.1** (dynamiczne
linkowanie, nie nakłada obowiązków na kod korzystający z gotowego binarium). `iconify-api`
(`iconify/api`) — **MIT**. Poszczególne **zestawy ikon** serwowane przez `iconify-api` mają **własne,
zróżnicowane** licencje (MIT, ISC, Apache-2.0, CC-BY, SIL Open Font License i inne) — zawsze
weryfikuj pole `license` z `/collections` dla **konkretnego** wybranego zestawu przed użyciem w
materiale komercyjnym klienta, nie zakładaj z góry jednej wspólnej licencji dla wszystkich 243
zestawów naraz. Brak wymaganych kluczy API, praca w pełni offline (poza teoretycznym trybem
aktualizacji `iconify-api`, wyłączonym w tej instalacji przez `ALLOW_UPDATE=false`).
