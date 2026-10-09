---
name: caddy
description: "Caddy 2.11.4: serwer WWW i odwrotne proxy z automatycznym HTTPS. Produkcyjną bramę danaco-nexus obsługuje usługa danaco-caddy (/etc/caddy/Caddyfile, porty 80 i 443); agent sprawdza konfigurację (validate, adapt, fmt), przygotowuje treść pliku witryny albo stawia własną instancję próbną na porcie powyżej 1024. Sięgaj po caddy przy „pokaż wygenerowaną stronę”, „postaw lokalny serwer”, „napisz lub sprawdź Caddyfile”, „reverse proxy do aplikacji”, „nagłówki bezpieczeństwa i cache”, „dlaczego strona nie działa za Caddy”. Nie zmieniaj /etc/caddy i nie restartuj danaco-caddy; aplikacje PHP obsługuje frankenphp."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program caddy: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0254
  program: caddy
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "2.11.4"
---

# Caddy — serwer WWW, odwrotne proxy, automatyczne HTTPS

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Polecenia i konfiguracja
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

Caddy jest napisany w Go.
Serwuje pliki, przekazuje ruch do aplikacji i sam pozyskuje certyfikaty TLS (Let's Encrypt).

Konfiguracja:

- Caddyfile, adaptowany do JSON;
- albo JSON przez API administracyjne;
- przeładowanie odbywa się bez zrywania połączeń.

### Kiedy użyć `caddy`

- sprawdzenie poprawności Caddyfile przed wdrożeniem;
- podgląd statycznej strony na lokalnym porcie (`file-server`);
- odwrotne proxy do aplikacji projektu;
- Caddyfile przetłumaczony do JSON (`adapt`);
- przygotowanie pliku nowej witryny dla bramy HTTPS danaco-nexus.

### Kiedy nie używać

- Nie zmieniaj `/etc/caddy` i nie restartuj `danaco-caddy`; nowa domena wymaga zgody Operatora.
- Aplikacje PHP: `frankenphp` (Caddy z modułem PHP).
- Test obciążeniowy: `k6`, `autocannon`.
- Audyt TLS gotowej domeny: `testssl-sh`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| aplikacje PHP | `frankenphp` | Caddy z `php_server` |
| test obciążeniowy | `k6`, `autocannon` | `caddy` nie mierzy wydajności |
| audyt TLS gotowej domeny | `testssl-sh` | po wdrożeniu |
| zaplecze aplikacji ASGI | `uvicorn` | osobny skill; stawiany za Caddy |
| zaplecze aplikacji WSGI | `gunicorn` | osobny skill |
| sprawdzenie odpowiedzi HTTP | `curl` | do prób każdej reguły |
| analiza dziennika JSON | `lnav` | tabela `caddy_log` |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie próbne w `PATH` | `/danaco-nexus/danaco-programs/bin/caddy` → `/danaco-nexus/danaco-programs/serwery/caddy/caddy` |
| Brama produkcyjna | `/danaco-nexus/danaco-services/caddy/caddy`, usługa `danaco-caddy`, użytkownik `caddy` |
| Konfiguracja bramy | `/etc/caddy/Caddyfile` i pliki `/etc/caddy/witryny/*.caddy` |
| API administracyjne bramy | gniazdo `unix//run/caddy/admin.sock` |
| Wersja | 2.11.4 (`caddy version`) |
| Opis w rejestrze | `danaco-id-0254`, dział `devops` |

### Dwie instancje

- Brama produkcyjna obsługuje witryny Nexusa na portach 80 i 443.
- Polecenie `caddy` z `PATH` służy do prób na własnej konfiguracji.
- Szczegóły porównania obu instancji: `references/instancje-proby-i-api.md`.

### Gdzie działa

- Program działa wyłącznie na danaco-nexus.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-devops`.

## 4. Polecenia i konfiguracja

| Polecenie | Do czego |
|---|---|
| `caddy version` | wersja programu |
| `caddy validate --config Caddyfile --adapter caddyfile` | sprawdza konfigurację; wynik `Valid configuration` |
| `caddy adapt --config Caddyfile --adapter caddyfile` | zamienia Caddyfile na JSON |
| `caddy fmt Caddyfile` | wypisuje wersję kanoniczną; `--overwrite` zapisuje, `--diff` pokazuje różnice |
| `caddy file-server --root KATALOG --listen ADRES` | podgląd katalogu jako strony |
| `caddy run --config Caddyfile` | uruchamia serwer z konfiguracją |
| `caddy reload --config Caddyfile --address ADRES` | przeładowuje konfigurację bez przerwy |
| `caddy stop --address ADRES` | zatrzymuje instancję |
| `caddy reverse-proxy --from ADRES --to ZAPLECZE` | szybkie odwrotne proxy |
| `caddy respond --listen ADRES "TEKST" --status 200` | punkt kontrolny odpowiadający stałym tekstem |
| `caddy hash-password --plaintext HASLO` | hash bcrypt do `basic_auth` |

### Blok globalny pliku próbnego

```
{
	admin unix/{$PWD}/admin.sock
	auto_https off
}
```

Własne gniazdo API nie koliduje z innymi instancjami, a `auto_https off` pozwala na próby po `http` na `127.0.0.1`.

### Wzorce wywołań

Podgląd katalogu bez pliku konfiguracji:

```
caddy file-server --root www --listen 127.0.0.1:16030
```

Sprawdzenie przed wdrożeniem:

```
caddy validate --config Caddyfile --adapter caddyfile
```

Efekt konfiguracji jako JSON:

```
caddy adapt --config Caddyfile --adapter caddyfile | jq '.apps.http.servers'
```

Odwrotne proxy na wysokim porcie (ze schematem `http://`):

```
caddy reverse-proxy --from http://127.0.0.1:16033 --to 127.0.0.1:16031
```

Pełny opis polecenia `reload`, API i portów: `references/instancje-proby-i-api.md`.

## 5. Zasady pracy

- **Nie ruszaj bramy.** Zmiany w `/etc/caddy` i restart `danaco-caddy` należą do właściciela.
- **Przygotuj treść i dowód.** Plik witryny plus wynik `fmt`, `validate` i próby na własnej instancji.
- **Nasłuch lokalny.** `bind 127.0.0.1` i porty powyżej 1024 z przydzielonego zakresu.
- **Własne API.** `admin unix/…` albo `admin off`, nigdy domyślny `localhost:2019`.
- **Schemat `http://`.** Adres bez schematu włącza HTTPS i przekierowanie z portu 80.
- **Stan w katalogu próby.** `XDG_DATA_HOME` i `XDG_CONFIG_HOME` wskaż na katalog próby.
- **`validate` przed `reload`.**
- **Zatrzymaj to, co uruchomiłeś.** Serwer w tle kończ po numerze procesu.

### Wzorzec nagłówków z bramy produkcyjnej

Odpowiedź dobrze skonfigurowanej witryny ma (sprawdzone `curl -sI https://danaco-nexus.pl`, 01.10.2026):

- HTTP/2 i `alt-svc: h3`;
- `strict-transport-security: max-age=31536000; includeSubDomains`;
- `content-security-policy` z `default-src 'self'` i `frame-ancestors 'none'`;
- `x-content-type-options: nosniff`;
- `x-frame-options: DENY`;
- `referrer-policy: same-origin`;
- `permissions-policy`;
- HTML z `cache-control: no-cache`;
- brak nagłówka `Server` z wersją.

### Lista kontrolna nowej witryny

1. **Nagłówki bezpieczeństwa** wspólne dla domeny w fragmencie `(naglowki)` oraz usunięty `Server` (`-Server`).
2. **Cache.** HTML z `no-cache` (zawsze sprawdzany). Zasoby z odciskiem w nazwie (`app.3f9a1c.css`) z `public, max-age=31536000, immutable`. Zasoby bez odcisku tylko krótko.
3. **Kompresja** `encode zstd gzip` dla tekstu (HTML, CSS, JS, JSON, SVG); nie dla już skompresowanych obrazów i wideo.
4. **Ścieżki wewnętrzne aplikacji zamknięte** (`respond … 404`). Nagłówki zaufania (sekrety, `X-Forwarded-*` od klienta) usuwane przed przekazaniem.
5. **Dziennik JSON bez sekretów.** Tokeny w zapytaniu zamaskowane, rotacja i retencja ustawione.
6. **Kontrola.** `caddy fmt` bez zmian, `caddy validate` daje `Valid configuration`, każda reguła sprawdzona `curl`.

## 6. Przepisy

Przepisy używają własnych instancji na portach 21310–21316 i katalogu bieżącego jako stanu.
Skrypt `scripts/czekaj-na-gotowosc.sh` czeka, aż serwer odpowie.

### 6.1. Wersja

```bash przepis
caddy version
# oczekiwane: v2.11.4
```

### 6.2. Próba działania z rejestru

```bash przepis
caddy version > /dev/null 2>&1 && echo caddy-dziala
# oczekiwane: caddy-dziala
```

### 6.3. Walidacja wzorca witryny

```bash przepis
caddy validate --config "$SKILL_DIR/assets/witryna.Caddyfile" --adapter caddyfile
# oczekiwane: Valid configuration
```

### 6.4. Formatowanie niechlujnego pliku

```bash przepis
printf ':18082{\nroot * www\nfile_server\n}\n' > brzydki.Caddyfile
caddy fmt brzydki.Caddyfile
# oczekiwane: :18082 {
```

### 6.5. Adaptacja Caddyfile do JSON

```bash przepis
printf ':21310 {\n\troot * www\n\tfile_server\n}\n' > Caddyfile
caddy adapt --config Caddyfile --adapter caddyfile | awk '/file_server/ {print "jest-file-server"; exit}'
# oczekiwane: jest-file-server
```

### 6.6. Podgląd katalogu jako strony

```bash przepis
mkdir -p www xdg
printf '<h1>Danaco - strona testowa</h1>\n' > www/index.html
XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg" caddy file-server --root www --listen 127.0.0.1:21311 &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21311 /
curl -s -o /dev/null -w '%{http_code} %{content_type}\n' http://127.0.0.1:21311/
kill $P; wait $P 2>/dev/null
# oczekiwane: 200 text/html
```

### 6.7. Własna instancja z Caddyfile

```bash przepis
mkdir -p xdg
cp "$SKILL_DIR/assets/proba-instancji.Caddyfile" Caddyfile
XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg" caddy run --config Caddyfile --adapter caddyfile &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21312 /
curl -s http://127.0.0.1:21312/
echo
kill $P; wait $P 2>/dev/null
# oczekiwane: dziala
```

### 6.8. Nagłówki bezpieczeństwa i zamknięta ścieżka

```bash przepis
mkdir -p xdg
cp "$SKILL_DIR/assets/proba-naglowkow.Caddyfile" Caddyfile
XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg" caddy run --config Caddyfile --adapter caddyfile &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21313 /
curl -sI http://127.0.0.1:21313/ | awk 'tolower($0) ~ /nosniff/ {print "naglowek-jest"}'
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:21313/tajne
kill $P; wait $P 2>/dev/null
# oczekiwane: naglowek-jest
# oczekiwane: 404
```

### 6.9. Punkt kontrolny i odwrotne proxy

```bash przepis
mkdir -p xdg
export XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg"
caddy respond --listen 127.0.0.1:21314 "zaplecze-ok" --status 200 &
ZAPLECZE=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21314 /
caddy reverse-proxy --from http://127.0.0.1:21315 --to 127.0.0.1:21314 &
PROXY=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21315 /
curl -s http://127.0.0.1:21315/
echo
kill $PROXY $ZAPLECZE; wait $PROXY $ZAPLECZE 2>/dev/null
# oczekiwane: zaplecze-ok
```

### 6.10. Hash hasła do `basic_auth`

```bash przepis
caddy hash-password --plaintext probne-haslo | awk '{print substr($0, 1, 4)}'
# oczekiwane: $2a$
```

### 6.11. Odpowiedź bramy produkcyjnej

```bash przepis-bez-uruchomienia
# powód: wymaga dostępu do sieci i działającej domeny produkcyjnej
curl -sI https://danaco-nexus.pl
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| start pada: `listening on :80 … permission denied` | automatyczne HTTPS i przekierowanie z :80 | `http://` w adresie, `auto_https off` lub `disable_redirects` |
| `admin endpoint … address already in use` | dwie instancje na `localhost:2019` | `admin unix/…/admin.sock` albo `admin off` |
| reguła nagłówka nie działa na `/` | dopasowanie po ścieżce żądania | `@html path / *.html` |
| zasoby nie są kompresowane | brak `encode` albo zbyt mała odpowiedź | `encode zstd gzip` |
| `502` od proxy | zaplecze nie działa albo zły adres | `curl` zaplecza wprost, `ss -ltnp` |
| aplikacja widzi adres 127.0.0.1 | czyta `RemoteAddr` | `X-Forwarded-For` od Caddy, `trusted_proxies` |
| sekret w dzienniku | parametry zapytania logowane wprost | `format filter … query { replace … }` |
| `too many unflagged arguments` | status podany pozycyjnie w `respond` | `--status 200` |
| certyfikaty i stan w `~` | domyślne katalogi XDG | `XDG_DATA_HOME` na katalog projektu |

Pełne omówienie: `references/witryna-naglowki-i-zaplecze.md` i `references/instancje-proby-i-api.md`.

## 8. Weryfikacja wyniku

- `caddy fmt` nie wprowadza zmian w pliku.
- `caddy validate` zwraca `Valid configuration`.
- Każda reguła sprawdzona `curl -sI`: status, nagłówki, `Content-Encoding`, `Cache-Control`.
- Reguła negatywna sprawdzona jednym żądaniem (ścieżka zamknięta daje 404).
- Gotowa domena: `testssl-sh` (TLS) i porównanie z wzorcem nagłówków z `references/witryna-naglowki-i-zaplecze.md`.
- Dziennik JSON przejrzany w `lnav`.
- Serwery próbne zatrzymano, porty zwolniono.

## 9. Licencja programu

Caddy jest udostępniany na licencji Apache-2.0.

Licencja zezwala na:

- swobodne użycie komercyjne, także jako brama produkcyjna;
- modyfikację;
- redystrybucję.

## 10. Procedury krok po kroku

### 10.1. Podgląd wygenerowanej strony

1. Wygeneruj stronę do katalogu (np. `www`).
2. Uruchom `caddy file-server --root www --listen 127.0.0.1:PORT &`.
3. Poczekaj na gotowość skryptem `czekaj-na-gotowosc.sh`.
4. Sprawdź `curl -s -o /dev/null -w '%{http_code} %{content_type}\n' http://127.0.0.1:PORT/`.
5. Zatrzymaj serwer po numerze procesu.

### 10.2. Plik nowej witryny dla bramy

1. Wzorzec weź z `assets/witryna.Caddyfile`.
2. Dostosuj adres, katalog `root` i zaplecze.
3. Sprawdź: `caddy fmt`, `caddy validate`, `caddy adapt`.
4. Uruchom na własnej instancji i sprawdź reguły `curl`.
5. Przekaż właścicielowi treść pliku i dowód; nie edytuj `/etc/caddy`.

### 10.3. Odwrotne proxy do aplikacji

1. Uruchom aplikację na `127.0.0.1:PORT_ZAPLECZA`.
2. W Caddyfile użyj `reverse_proxy 127.0.0.1:PORT_ZAPLECZA` w bloku `handle`.
3. Usuń nagłówki zaufania od klienta (`request_header -X-Sekret`).
4. Zamknij ścieżki wewnętrzne (`respond … 404`).
5. Dla strumieni dodaj `flush_interval -1`.

### 10.4. Przeładowanie konfiguracji bez przerwy

1. Zmień Caddyfile.
2. Wykonaj `caddy validate`.
3. Wykonaj `caddy reload --config Caddyfile --address unix/$PWD/admin.sock`.
4. Sprawdź nową regułę `curl`.
5. Błędny plik zostanie odrzucony, a stara konfiguracja zostanie.

### 10.5. Hasło przed stroną

1. Wygeneruj hash: `caddy hash-password --plaintext "$HASLO"`.
2. Wpisz użytkownika i hash w `basic_auth`.
3. Samo hasło nie trafia do plików ani dzienników.
4. Sprawdź `curl` bez hasła (401) i z hasłem (200).

### 10.6. Diagnoza „strona nie działa za Caddy”

1. Sprawdź zaplecze wprost: `curl` na adres zaplecza.
2. Sprawdź nasłuch: `ss -ltnp`.
3. Zobacz efekt konfiguracji: `caddy adapt`.
4. Przejrzyj dziennik (`lnav`).
5. Dla błędu `permission denied` na :80 użyj `http://` albo `auto_https off`.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| Caddyfile | plik konfiguracji w formacie Caddy |
| adapter | moduł zamieniający Caddyfile na JSON |
| fragment (`snippet`) | nazwany blok `(nazwa) { … }` wywoływany przez `import` |
| odwrotne proxy | serwer przekazujący ruch do aplikacji |
| API administracyjne | interfejs do odczytu i zmiany konfiguracji |
| gniazdo uniksowe | adres API w postaci pliku `unix//ścieżka` |
| `auto_https` | automatyczne HTTPS i przekierowanie z portu 80 |
| `trusted_proxies` | adresy, którym Caddy ufa w sprawie `X-Forwarded-*` |
| brama | produkcyjna instancja `danaco-caddy` |

## 12. Najczęstsze pytania

**Czy mogę zmienić `/etc/caddy`?**
Nie. To decyzja właściciela; przygotuj treść pliku i dowód.

**Dlaczego start kończy się `permission denied` na :80?**
Adres bez schematu włącza HTTPS i przekierowanie z portu 80. Użyj `http://`.

**Jak uruchomić dwie instancje naraz?**
Daj każdej własne API (`admin unix/…` albo `admin off`) i własny port.

**Jak sprawdzić Caddyfile bez uruchamiania?**
`caddy validate`, `caddy adapt` i `caddy fmt`.

**Jak zachować przeładowanie bez zrywania połączeń?**
`caddy reload` z adresem API instancji.

**Dlaczego reguła cache nie działa na `/`?**
Dopasowanie idzie po ścieżce żądania; użyj `@html path / *.html`.

**Gdzie trafiają certyfikaty próbnej instancji?**
Do `$XDG_DATA_HOME/caddy`; ustaw go na katalog próby.

**Jak chronić stronę hasłem?**
`caddy hash-password` i `basic_auth` z hashem.

## 13. Lista kontrolna przed oddaniem

- [ ] Nie zmieniono `/etc/caddy` i nie restartowano `danaco-caddy`.
- [ ] `caddy fmt` i `caddy validate` przeszły.
- [ ] Nasłuch tylko na `127.0.0.1`, porty powyżej 1024.
- [ ] Własne API albo `admin off`.
- [ ] Nagłówki bezpieczeństwa i cache sprawdzone `curl`.
- [ ] Ścieżki wewnętrzne zamknięte, nagłówki zaufania usunięte.
- [ ] Dziennik nie zawiera sekretów.
- [ ] Serwery próbne zatrzymano po numerze procesu.
- [ ] Zmienne `XDG_DATA_HOME` i `XDG_CONFIG_HOME` wskazują katalog próby.
- [ ] Adresy bez schematu nie włączają niechcący HTTPS i portu 80.
- [ ] Wynik `adapt` zgadza się z intencją kolejności dyrektyw.
- [ ] Treść pliku witryny przekazano właścicielowi razem z dowodem działania.
- [ ] Pliki próbne z katalogu roboczego usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/witryna-naglowki-i-zaplecze.md](references/witryna-naglowki-i-zaplecze.md) | gdy piszesz lub oceniasz Caddyfile witryny: nagłówki, cache, kompresja, proxy, hasło, dziennik |
| [references/instancje-proby-i-api.md](references/instancje-proby-i-api.md) | gdy uruchamiasz instancję próbną, przeładowujesz konfigurację, korzystasz z API albo napotykasz błąd portu 80 |
| [assets/proba-instancji.Caddyfile](assets/proba-instancji.Caddyfile) | gdy potrzebna jest najmniejsza instancja próbna odpowiadająca tekstem na porcie 21312 |
| [assets/proba-naglowkow.Caddyfile](assets/proba-naglowkow.Caddyfile) | gdy trzeba sprawdzić nagłówek bezpieczeństwa, usunięty `Server` i zamkniętą ścieżkę na porcie 21313 |
| [assets/witryna.Caddyfile](assets/witryna.Caddyfile) | gdy potrzebny jest wzorzec witryny z fragmentami, nagłówkami, cache, kompresją i dziennikiem bez sekretów |
| [scripts/czekaj-na-gotowosc.sh](scripts/czekaj-na-gotowosc.sh) | gdy skrypt ma poczekać, aż serwer odpowie na wskazanej ścieżce |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `SKILL.md`
