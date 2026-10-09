---
name: curl
description: "curl 8.18 (OpenSSL 3.5, HTTP/2, brotli, zstd): pojedyncze żądania HTTP(S) i API, czyli nagłówki, kody odpowiedzi, POST z JSON, wysyłka plików, uwierzytelnianie, pobieranie pod wybraną nazwą, ciasteczka, ponowienia i limity czasu; także FTP, SFTP, SMTP i file://. Sięgaj po ten skill zawsze, gdy trzeba pobrać plik lub stronę z internetu, odpytać API REST, sprawdzić czy adres odpowiada i jakim kodem, zmierzyć czas odpowiedzi, wysłać dane formularzem lub JSON-em albo ustalić, dlaczego curl w run_program nie łączy się z adresem (pośrednik sieci Danaco). Rekurencyjne pobieranie całych stron to wget, duże pliki wieloma połączeniami to aria2c, testy API z asercjami to hurl."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program curl: licencja curl (permisywna, typu MIT i ISC)"
compatibility: "danaco-nexus: uruchamianie po nazwie curl; w run_program ruch HTTP(S) idzie przez pośrednika sieci na portach 80 i 443; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0261
  program: curl
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "8.18.0"
---

# curl — pojedyncze żądania HTTP(S) i do API

## 1. Do czego służy i kiedy go użyć

`curl` wysyła pojedyncze żądanie i pokazuje albo zapisuje odpowiedź. To podstawowe narzędzie do:

- wywołań API (REST, JSON) z metodą, nagłówkami i ciałem;
- pobierania pojedynczych plików pod wybraną nazwą;
- sprawdzania nagłówków i kodów odpowiedzi;
- pomiaru czasu odpowiedzi serwera;
- diagnostyki połączenia (DNS, port, certyfikat, limit czasu).

Mocne strony: pełna kontrola nad żądaniem (metoda, nagłówki, ciało, formularze), bogaty raport po transferze (`-w`),
naturalne łączenie z `jq` w potoku API, czytelne kody wyjścia (6, 7, 22, 28, 33, 60). W `run_program` honoruje
zmienne pośrednika sieci Danaco bez dodatkowych flag.

`curl` obsługuje jeden zasób na wywołanie. Do pobrania wielu powiązanych linkami zasobów służy `wget -r`.

## 2. Kiedy innego programu

| Sytuacja | Program |
|---|---|
| rekurencyjne pobieranie stron, mirror fragmentu witryny | `wget` |
| duże pliki wieloma połączeniami | `aria2c` |
| testy API z asercjami | `hurl` |
| gotowe polskie API urzędowe zamiast ręcznego `curl` | `api-pl` |
| gRPC | `buf curl` |
| klonowanie repozytorium git po HTTPS | `git clone` (ten sam mechanizm pośrednika, własna logika protokołu) |
| synchronizacja katalogów | `rsync` (skill `ssh` dla tunelu) |
| pobieranie z serwisów wideo | `yt-dlp` |
| testy obciążeniowe API | `k6`, `autocannon` |
| sprawdzenie wielu linków naraz | `lychee` |

## 3. Instalacja, ścieżki i wersja

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/curl` |
| wersja | curl 8.18.0, libcurl 8.18.0, OpenSSL 3.5.5, brotli 1.2.0, zstd 1.5.7 |
| test działania | `curl -sf file:///etc/hostname >/dev/null` |
| katalog roboczy | `$TMPDIR` (pobrania nie do `~`) |

Build obsługuje HTTP/2, HTTP/3, `--compressed` (brotli, zstd) oraz FTP, SFTP, SMTP i `file://`. Pełne opcje i kody
wyjścia: `references/opcje-i-kody-wyjscia.md`.

## 4. Sieć na serwerze Danaco (sedno tego skilla)

`run_program` uruchamia programy bez bezpośredniej sieci. Cały ruch HTTP(S) idzie przez pośrednika na
`127.0.0.1:3128`, wystawionego przez zmienne `HTTP_PROXY`, `HTTPS_PROXY`, `http_proxy` i `https_proxy`. Zmienne
ustawia `run_program` automatycznie, a `curl` czyta je natywnie, więc w `run_program` działa po prostu „normalnie”:
nie trzeba podawać `--proxy`.

| Cel | Wynik |
|---|---|
| publiczny adres, port 80 lub 443 | działa |
| localhost, sieci prywatne, usługi serwera, metadane chmury | odmowa 403, zamierzona granica piaskownicy |
| porty niestandardowe, SSH | zablokowane |
| bez pośrednika i bez sieci | `curl: (6) Could not resolve host` |

Zawsze ustawiaj `--max-time` i `--connect-timeout` mniejsze niż limit czasu zadania. Szczegóły, testy i zasady
zapisu plików, poświadczeń oraz TLS: `references/siec-i-bezpieczenstwo.md`.

## 5. Najważniejsze opcje

| Opcja | Do czego |
|---|---|
| `-s` i `-S` | ciche (bez paska postępu) i mimo to pokaż błąd; `-sS` to standard w skryptach |
| `-o plik`, `-O` | zapis pod podaną nazwą, zapis pod nazwą z URL |
| `-f` | kod HTTP 400 i wyższy to błąd (kod wyjścia 22); bez niego `curl` kończy się kodem 0 także przy 404 i 500 |
| `--fail-with-body` | jak `-f`, ale pokazuje treść błędu |
| `-L` | podążaj za przekierowaniami; bez niego zatrzymuje się na pierwszym 30x |
| `-I` | tylko nagłówki (żądanie HEAD) |
| `-w format` | własny raport po transferze (`%{http_code}`, `%{time_total}`, `%{size_download}`, `%{num_redirects}`) |
| `-X metoda` | metoda HTTP |
| `-d dane`, `-d @plik` | ciało żądania (dane albo plik); `-d` bez `-X` ustawia POST |
| `--json dokument` | ciało JSON z ustawionymi nagłówkami typu i akceptacji |
| `-H 'Nagłówek: wartość'`, `-H @plik` | własny nagłówek, nagłówki z pliku |
| `-u użytkownik:hasło` | uwierzytelnianie podstawowe |
| `-C -` | wznów przerwane pobieranie (wymaga zakresów bajtów po stronie serwera) |
| `--retry N`, `--retry-delay S` | ponów przy błędach przejściowych (także HTTP 408, 429, 500, 502, 503, 504) |
| `--max-time S`, `--connect-timeout S` | twardy limit transferu i samego łączenia |
| `-c plik`, `-b plik` | zapis i odczyt ciasteczek |
| `-k` | wyłącza weryfikację TLS; tylko świadoma diagnostyka |

Wzorzec bramki w skrypcie: `curl -fsS -o wynik "$URL"` kończy się błędem, gdy serwer zwróci 4xx lub 5xx.

## 6. Przepisy

Przepisy uruchamiane używają lokalnego serwera testowego (`scripts/serwer-testowy.py`) wczytywanego jednym poleceniem
`. "$SKILL_DIR/scripts/serwer-testowy.sh"`. Skrypt uruchamia serwer na wolnym porcie powyżej 20000, ustawia zmienną
`URL`, wyłącza pośrednika dla `127.0.0.1` i zatrzymuje serwer przy wyjściu. Nie wymagają sieci zewnętrznej.

Ścieżki serwera: `/liczby.txt` (200, trzy wiersze), `/json`, `/przekierowanie` (302), `/podwojne` (dwa
przekierowania), `/blad` (500), `/niestabilny` (dwa razy 503, potem 200), `/wolny` (odpowiedź po 5 s), `/naglowki`
(echo nagłówka Authorization), `/ciastko`, `/pokaz` (echo Cookie), `/echo` (echo typu i ciała POST lub PUT).

**Przepis 1. Test działania i wersja**

```bash przepis
curl -sf file:///etc/hostname >/dev/null && echo plik-lokalny
curl --version | head -n 1
# oczekiwane: plik-lokalny
# oczekiwane: curl 8.18
```

**Przepis 2. Pułapka: bez -f kod 404 kończy się kodem 0**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -o /dev/null -w "%{http_code}\n" "$URL/nie-istnieje"; echo kod=$?
# oczekiwane: 404
# oczekiwane: kod=0
```

W skrypcie z `set -e` taki `curl` „udaje się” nawet wtedy, gdy pobrał stronę błędu zamiast oczekiwanych danych.

**Przepis 3. Z opcją -f kod 404 to błąd**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -f -o /dev/null "$URL/nie-istnieje" 2>&1; echo kod=$?
# oczekiwane: returned error: 404
# oczekiwane: kod=22
```

**Przepis 4. Treść błędu z --fail-with-body**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS --fail-with-body "$URL/blad" 2>&1; echo kod=$?
# opcja-spoza-pomocy: --fail-with-body — opcja z rejestru programu (pułapka kodów 404 i 500)
# oczekiwane: blad serwera
# oczekiwane: kod=22
```

Opcja zachowuje kod 22, ale pozwala odczytać treść komunikatu serwera.

**Przepis 5. Raport -w: kod i rozmiar**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -o /dev/null -w "kod=%{http_code} rozmiar=%{size_download}B\n" "$URL/liczby.txt"
# oczekiwane: kod=200 rozmiar=6B
```

**Przepis 6. Same nagłówki**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -I "$URL/liczby.txt"
# oczekiwane: 200 OK
# oczekiwane: Content-Length: 6
```

Szybkie sprawdzenie typu i rozmiaru przed pobraniem dużego zasobu.

**Przepis 7. Przekierowania z -L i bez**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -o /dev/null -w "kod=%{http_code} przekierowan=%{num_redirects}\n" -L "$URL/podwojne"
curl -sS -o /dev/null -w "kod=%{http_code}\n" "$URL/podwojne"
# oczekiwane: kod=200 przekierowan=2
# oczekiwane: kod=302
```

**Przepis 8. POST z JSON i nagłówkiem**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -X POST "$URL/echo" -H "Content-Type: application/json" -d '{"klucz":"wartosc"}'
# oczekiwane: typ=application/json tresc={"klucz":"wartosc"}
```

Bez nagłówka `Content-Type` wiele API odrzuci ciało jako `application/x-www-form-urlencoded`, czyli typ domyślny `-d`.

**Przepis 9. POST z opcją --json**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS --json '{"a":1}' "$URL/echo"
# opcja-spoza-pomocy: --json — opcja ustawiająca nagłówki JSON, opisana w dotychczasowym skillu curl
# oczekiwane: typ=application/json tresc={"a":1}
```

**Przepis 10. Domyślny typ formularza i ciało z pliku**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -d 'a=1&b=2' "$URL/echo"
printf '{"x":1}' > dane.json
curl -sS -d @dane.json -H 'Content-Type: application/json' "$URL/echo"
# oczekiwane: typ=application/x-www-form-urlencoded tresc=a=1&b=2
# oczekiwane: typ=application/json tresc={"x":1}
```

**Przepis 11. Wartość z odpowiedzi JSON przez jq**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS "$URL/json" | jq -r '.pole.podpole'
# oczekiwane: wartosc
```

**Przepis 12. Token w nagłówku z pliku, nie w liście procesów**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
printf '%s\n' 'Authorization: Bearer abc' > naglowki.txt
chmod 600 naglowki.txt
curl -sS -H @naglowki.txt "$URL/naglowki"
# oczekiwane: Authorization=Bearer abc
```

**Przepis 13. Uwierzytelnianie podstawowe**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -u uzytkownik:haslo "$URL/naglowki"
# oczekiwane: Authorization=Basic
```

**Przepis 14. Zapis pod wybraną nazwą i pod nazwą z URL**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -o pobrane.txt "$URL/liczby.txt"
wc -l < pobrane.txt
curl -sS -O "$URL/liczby.txt"
test -s liczby.txt && echo zapisano-pod-nazwa-z-url
# oczekiwane: 3
# oczekiwane: zapisano-pod-nazwa-z-url
```

**Przepis 15. Ponowienia przy błędzie przejściowym**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS --retry 2 --retry-delay 1 -o /dev/null -w "%{http_code}\n" "$URL/niestabilny"
# opcja-spoza-pomocy: --retry — opcja z dotychczasowego skilla curl
# opcja-spoza-pomocy: --retry-delay — opcja z dotychczasowego skilla curl
# oczekiwane: 200
```

Serwer dwa razy zwraca 503, a potem 200. `--retry` pomaga przy błędach przejściowych; nie naprawi endpointu, który
deterministycznie zwraca zły kod.

**Przepis 16. Limit czasu transferu**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS --max-time 1 -o /dev/null "$URL/wolny" 2>&1; echo kod=$?
# opcja-spoza-pomocy: --max-time — opcja z dotychczasowego skilla curl
# oczekiwane: Operation timed out
# oczekiwane: kod=28
```

**Przepis 17. Połączenie odrzucone**

```bash przepis
NO_PROXY='*' curl -sS http://127.0.0.1:1/ 2>&1; echo kod=$?
# oczekiwane: Failed to connect
# oczekiwane: kod=7
```

**Przepis 18. Brak nazwy w DNS**

```bash przepis
NO_PROXY='*' curl -sS http://nie-istnieje.invalid/ 2>&1; echo kod=$?
# oczekiwane: kod=6
```

**Przepis 19. Wznawianie wobec serwera bez zakresów bajtów**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
printf '1\n' > czesciowy.bin
curl -sS -C - -o czesciowy.bin "$URL/liczby.txt" 2>&1; echo kod=$?
# oczekiwane: byte ranges
# oczekiwane: kod=33
```

Zamiast cichego uszkodzenia pliku `curl` zgłasza czytelny błąd. Po `-C -` zawsze sprawdzaj kod wyjścia.

**Przepis 20. Ciasteczka między żądaniami**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -c ciasteczka.txt -o /dev/null "$URL/ciastko"
curl -sS -b ciasteczka.txt "$URL/pokaz"
# oczekiwane: Cookie=sesja=abc
```

**Przepis 21. Metoda PUT z ciałem**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -X PUT -d 'dane' "$URL/echo"
# oczekiwane: tresc=dane
```

**Przepis 22. Czas całkowity jako liczba**

```bash przepis
. "$SKILL_DIR/scripts/serwer-testowy.sh"
curl -sS -o /dev/null -w "%{time_total}" "$URL/liczby.txt" | grep -Eq '^[0-9]+[.,][0-9]+$' && echo czas-liczbowy
# oczekiwane: czas-liczbowy
```

Zmienna `%{time_total}` zwraca sekundy z częścią ułamkową, więc nadaje się do progów w skryptach monitorujących.

**Przepis 23. Zewnętrzny adres HTTPS przez pośrednika**

```bash przepis-bez-uruchomienia
# powód: wymaga sieci zewnętrznej i pośrednika sieci Danaco (zmienne HTTPS_PROXY ustawia run_program)
curl -sSL -o /dev/null -w '%{http_code} %{time_total}s\n' https://example.com
```

W `run_program` zmienne pośrednika są ustawione automatycznie, więc polecenie nie wymaga `--proxy`. Test z 1 października 2026
zwrócił kod 200.

**Przepis 24. Pobranie z ponowieniami i limitem**

```bash przepis-bez-uruchomienia
# powód: wymaga sieci zewnętrznej i adresu publicznego pliku
curl -fsSL --retry 3 --retry-delay 2 --max-time 60 -o "$TMPDIR/plik.bin" https://przyklad.pl/plik.bin
# opcja-spoza-pomocy: --retry — opcja z dotychczasowego skilla curl
# opcja-spoza-pomocy: --retry-delay — opcja z dotychczasowego skilla curl
# opcja-spoza-pomocy: --max-time — opcja z dotychczasowego skilla curl
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod wyjścia 0 mimo 404 lub 500 | brak `-f` | `-f` albo `--fail-with-body`; sprawdzaj `%{http_code}` |
| w odpowiedzi tylko 301 lub 302 i pusta treść | brak `-L` | `-L` |
| token widoczny w liście procesów | `-H 'Authorization: …'` w argumentach | `-H @plik` z prawami 0600 |
| token w historii i logach | poświadczenie w URL | nagłówek ze zmiennej lub `--netrc` |
| `curl: (60) SSL certificate problem` | zły lub samopodpisany certyfikat | napraw certyfikat; `-k` tylko do testu lokalnego |
| `curl: (6) Could not resolve host` | brak pośrednika w sesji bez sieci | uruchom przez `run_program` |
| odmowa 403 dla `127.0.0.1` lub sieci prywatnej | granica piaskownicy | zamierzone; użyj adresu publicznego |
| wznowienie kończy się kodem 33 | serwer nie wspiera zakresów | pobierz od nowa |
| zawieszone żądanie zjada budżet zadania | brak limitu czasu | `--max-time`, `--connect-timeout` |
| POST wysyła złe dane | zły `Content-Type` | `--json` albo `-H 'Content-Type: …'` |

### 7.1. Scenariusze zleceń

| Zlecenie | Polecenie |
|---|---|
| „sprawdź, czy strona odpowiada i jak szybko” | `curl -sS -o /dev/null -w '%{http_code} %{time_total}s\n' URL` |
| „pobierz plik i zapisz pod nazwą” | `curl -fsSL -o "$TMPDIR/nazwa" URL` |
| „wywołaj API i wyciągnij pole” | `curl -fsS URL \| jq -r '.pole'` |
| „wyślij JSON do API z tokenem” | `curl -fsS --json @ciało.json -H @naglowki.txt URL` |
| „pokaż nagłówki odpowiedzi” | `curl -sSI URL` |
| „dokąd prowadzi przekierowanie” | `curl -sS -o /dev/null -w '%{url_effective}\n' -L URL` |
| „pobierz niestabilny plik” | `curl -fsSL --retry 3 --retry-delay 2 --max-time 60 -o plik URL` |
| „zaloguj się i pobierz stronę” | `curl -c ciasteczka.txt …`, potem `curl -b ciasteczka.txt …` |

### 7.2. Procedura diagnozy błędu połączenia

1. Odczytaj kod wyjścia `curl` i porównaj z tabelą w `references/opcje-i-kody-wyjscia.md`.
2. Kod 6: brak rozwiązania nazwy. W `run_program` sprawdź, czy zmienne pośrednika są ustawione; poza nim nazwa jest
   błędna albo DNS nie działa.
3. Kod 7: zamknięty port lub nieosiągalny host. W `run_program` dozwolone są tylko porty 80 i 443.
4. Kod 22: serwer zwrócił 4xx lub 5xx. Dodaj `--fail-with-body`, żeby zobaczyć treść błędu.
5. Kod 28: limit czasu. Zwiększ `--max-time` albo sprawdź, czy serwer odpowiada (`-I`).
6. Kod 33: serwer nie obsługuje wznawiania; pobierz od nowa bez `-C -`.
7. Kod 60: problem z certyfikatem. Napraw certyfikat; `-k` wyłącznie do testu lokalnego.
8. Odmowa 403 od pośrednika: adres jest niepubliczny; to granica piaskownicy, nie błąd do naprawienia.

### 7.3. Czego nie robić

- Nie używaj `-k` jako obejścia błędu certyfikatu na zasobie, którego tożsamości nie możesz zweryfikować.
- Nie wpisuj tokenów ani haseł do URL.
- Nie zostawiaj `curl` bez `--max-time` w skrypcie uruchamianym w `run_program`.
- Nie zapisuj pobrań w katalogu domowym ani w `/danaco-nexus/danaco-programs`.
- Nie polegaj na kodzie wyjścia 0 bez `-f` jako dowodzie, że pobrano właściwe dane.
- Nie zastępuj `wget -r` pętlą `curl` do pobierania całych witryn.
- Nie oczekuj, że `curl` połączy się z usługami serwera przez pośrednika: są niepubliczne.
- Nie zostawiaj plików z odpowiedziami zawierającymi dane poufne poza `$TMPDIR`.
- Nie ustawiaj `--retry` na deterministycznie błędnym endpoincie: marnuje czas bez poprawy wyniku.
- Nie ukrywaj błędów opcją `-s` bez `-S` w skryptach, w których błąd ma być widoczny.

### 7.4. Pytania, które padają najczęściej

**Dlaczego `curl` w `run_program` nie widzi mojego localhosta?**
Pośrednik odrzuca adresy niepubliczne (403). To zamierzona granica piaskownicy.

**Czy muszę podawać `--proxy`?**
Nie. `run_program` ustawia zmienne pośrednika, a `curl` czyta je sam.

**Jak sprawdzić kod HTTP, a nie tylko kod wyjścia?**
`-w '%{http_code}'` z `-o /dev/null`. Albo `-f`, który zamienia 4xx i 5xx w kod wyjścia 22.

**Jak wysłać JSON?**
`--json` ustawia nagłówki. Alternatywa: `-H 'Content-Type: application/json' -d '{…}'` albo `-d @plik.json`.

**Jak pobrać plik, który ma w URL dziwną nazwę?**
`-o nazwa` z własną nazwą; `-O` użyje nazwy z URL.

**Czy `curl` zapamięta sesję?**
Tylko z plikiem ciasteczek: `-c` zapisuje, `-b` odczytuje.

## 8. Weryfikacja wyniku

1. Sprawdzaj parę: kod wyjścia programu i kod HTTP z `-w '%{http_code}'`. Kod 0 bez `-f` oznacza tylko udane
   połączenie.
2. Po pobraniu sprawdź plik: rozmiar niezerowy, typ (`file`, `magick identify`, `mediainfo`).
3. Odpowiedź JSON przepuść przez `jq`; błąd parsowania oznacza, że przyszła strona błędu.
4. W skryptach używaj `-fsS`, `--max-time` i `--retry` świadomie.
5. Nie zostawiaj tokenów w historii, plikach wynikowych ani logach.
6. Pobrania kieruj do `$TMPDIR` lub potoku, nigdy do katalogu domowego.

## 9. Łączenie z innymi programami

- `jq`: standardowy łańcuch API REST (pobierz JSON, wyciągnij pole, dalej do raportu).
- `wget`: rekurencyjne pobieranie i `--spider` do sprawdzenia istnienia adresu kodem wyjścia.
- `lychee`: sprawdzanie wielu linków naraz zamiast pętli `curl`.
- `file`, `magick identify`, `mediainfo`: kontrola pobranego pliku.
- `api-pl`: gotowe polskie API urzędowe zamiast ręcznego `curl`.
- `hurl`: testy API z asercjami.

## 10. Licencja programu

`curl`: licencja curl, permisywna (typu MIT i ISC), bez ograniczeń komercyjnych. Brak modeli i komponentów o licencji
niekomercyjnej. Licencja nie obejmuje pobieranych danych, które mają własne warunki.

## 11. Pliki paczki

- `references/opcje-i-kody-wyjscia.md` — sięgnij przy doborze opcji do zadania, przygotowaniu raportu `-w` i rozpoznawaniu przyczyny po kodzie wyjścia.
- `references/siec-i-bezpieczenstwo.md` — sięgnij, gdy `curl` w `run_program` nie łączy się z adresem, przy zapisie plików, poświadczeniach, TLS i ciasteczkach.
- `scripts/serwer-testowy.py` — lokalny serwer HTTP z odpowiedziami do ćwiczeń z `curl`; używany w przepisach.
- `scripts/serwer-testowy.sh` — wczytywany jednym poleceniem; uruchamia serwer w tle, ustawia `URL` i zatrzymuje serwer przy wyjściu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `curl` · danaco-id-0261 · plik `SKILL.md`
