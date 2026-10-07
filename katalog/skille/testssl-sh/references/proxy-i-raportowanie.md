# testssl.sh — praca przez pośrednika, STARTTLS, format raportu, interpretacja oceny

## Praca przez pośrednika HTTP (`--proxy`) — jak to wygląda w docelowej piaskownicy

testssl.sh negocjuje TLS na surowym gnieździe TCP, nie przez semantykę żądania HTTP — do przejścia
przez pośrednika typu forward proxy (jak `127.0.0.1:3128` w piaskownicy Nexusa) potrzebuje metody
`CONNECT` HTTP, którą obsługuje przez jawną flagę:

```bash
testssl.sh --proxy 127.0.0.1:3128 nazwa-hosta-klienta.pl:443
```

**Nie przetestowane wprost w tej sesji** — ns341156 (serwer autora) nie ma takiego pośrednika (pełny,
bezpośredni dostęp do sieci, potwierdzone `ss -ltn`), więc test tej DOKŁADNEJ ścieżki (przez pośrednik
CONNECT) nie był możliwy do wykonania w tym środowisku. W piaskownicy produkcyjnej agenta Nexusa,
gdzie pośrednik 3128 JEST wymagany dla ruchu do adresów publicznych na porcie 443, zawsze dodawaj tę
flagę przy skanowaniu prawdziwego, zewnętrznego hosta klienta — bez niej połączenie do adresu poza
localhost prawdopodobnie zostanie odrzucone przez politykę sieciową piaskownicy dokładnie tak samo,
jak każde inne surowe połączenie TCP omijające pośrednika.

## STARTTLS — testowanie usług innych niż HTTPS

```bash
testssl.sh -t smtp serwer-pocztowy.pl:587
testssl.sh -t imap serwer-pocztowy.pl:993
testssl.sh --mx domena-klienta.pl        # testuje rekordy MX wg priorytetu, port 25, STARTTLS
```

Protokoły STARTTLS obsługiwane (`-t`/`--starttls`): `ftp`, `smtp`, `lmtp`, `pop3`, `imap`, `xmpp`,
`xmpp-server`, `telnet`, `ldap`, `nntp`, `sieve`, `postgres`, `mysql`. Dla usług pocztowych klienta
(serwer SMTP/IMAP własny, nie usługa zewnętrzna) to bezpośrednie zastosowanie praktyczne — audyt
konfiguracji TLS poczty firmowej, nie tylko strony WWW. **Uwaga sieciowa:** porty takich usług (587,
993, 25, 143 itd.) są w większości INNE niż 80/443 — w piaskownicy Nexusa dozwolone są wyłącznie
połączenia do adresów publicznych na 80 i 443, więc testowanie STARTTLS na tych portach z poziomu
piaskownicy zadania **nie jest możliwe** niezależnie od `--proxy` (polityka portów, nie tylko
pośrednika) — to zadanie do wykonania z innego, nieograniczonego środowiska, albo do udokumentowania
jako zalecenie dla klienta bez bezpośredniego wykonania.

## Pełna struktura wpisu w pliku `--jsonfile`

Potwierdzone bezpośrednio z wyniku testu (SKILL.md przepis 4.5):

```json
{
  "id": "engine_problem",
  "ip": "/",
  "port": "443",
  "severity": "WARN",
  "finding": "No engine or GOST support via engine with your /usr/bin/openssl"
}
```

Pola: `id` (identyfikator wewnętrzny testu — stabilny między wersjami, dobry klucz do
filtrowania/porównywania wyników w czasie), `ip`/`port` (cel), `severity` (`OK`, `INFO`, `WARN`,
`LOW`, `MEDIUM`, `HIGH`, `CRITICAL` — skala rosnącej wagi), `finding` (opis tekstowy, czasem
techniczny jak w przykładzie wyżej — informacja o braku wsparcia silnika GOST w lokalnym OpenSSL,
nieistotna dla typowego audytu strony WWW klienta zachodniego, ale MOŻE mieć znaczenie dla klienta
wymagającego zgodności z rosyjskimi standardami kryptograficznymi).

## Filtrowanie wyniku wg progu ważności

```bash
testssl.sh --severity HIGH --jsonfile wynik.json 127.0.0.1:18443
```
Ogranicza wpisy w plikach CSV/JSON do poziomu `HIGH`/`CRITICAL` (pomija `OK`/`INFO`/`WARN`/`LOW`) —
przydatne do zwięzłego raportu "co NAPRAWDĘ wymaga uwagi" zamiast pełnego dziennika wszystkich
sprawdzonych aspektów (w tym tych, które przeszły pozytywnie). Wyjście na EKRAN (`stdout`) nadal
pokazuje wszystko niezależnie od `--severity` — flaga wpływa wyłącznie na pliki CSV/JSON.

## Interpretacja oceny końcowej (Grade) i częste przyczyny jej obniżenia

testssl.sh (wzorem popularnych zewnętrznych usług audytu SSL) przypisuje literową ocenę końcową
(A+ do F/T) na podstawie kombinacji czynników. Potwierdzona w tej sesji przyczyna obniżenia do `T`
("trust issues", nie związane z samą siłą kryptografii): **certyfikat samopodpisany albo z
niezaufanym łańcuchem** (przepis 4.5 SKILL.md). Inne typowe przyczyny obniżenia oceny (udokumentowane
zachowanie narzędzia, nie wszystkie osobno wywołane w tej sesji na świeżym, poprawnie
skonfigurowanym serwerze testowym): obsługa przestarzałych protokołów (SSLv3/TLS 1.0/1.1) obok
nowych, brak forward secrecy w części zestawów szyfrów, słabe/krótkie klucze, brak nagłówka HSTS.
Ocena `T` nie oznacza "najgorsza z możliwych" — to specyficzna kategoria "problem z zaufaniem
łańcucha", ODDZIELNA od oceny SIŁY samej konfiguracji kryptograficznej, którą serwer testowy w tej
sesji miał poprawną (TLS 1.2/1.3, nowoczesne zestawy szyfrów, potwierdzone przepisami 4.2 i 4.4).

## Testowanie wielu hostów naraz (`--file`)

```
# lista.txt:
klient1.pl
klient2.pl:8443
klient3.pl -t smtp
```
```bash
testssl.sh --file lista.txt --mode parallel --warnings batch --jsonfile zbiorczy.json
```
`--warnings batch` włącza się automatycznie z `--file` — tryb nieinteraktywny, nie zatrzymuje się na
potwierdzeniach przy nietypowych sytuacjach (np. przekierowaniu na inny host). `--mode parallel`
znacząco skraca czas dla wielu celów kosztem większego obciążenia sieciowego naraz — rozważ, czy
piaskownica/limit czasu `run_program` (600 s domyślnie) wystarczy na pełną listę hostów klienta przy
trybie SERIAL (domyślny) zanim przełączysz na równoległy, który jest szybszy, ale mniej przewidywalny
w logach (wyniki różnych hostów mogą się przeplatać w jednym strumieniu wyjścia).

## Kiedy NIE ufać wynikowi bez dodatkowej weryfikacji

testssl.sh testuje to, co serwer REALNIE oferuje w odpowiedzi na sondy narzędzia — jeśli
infrastruktura klienta ma warstwę pośredniczącą (load balancer, CDN, WAF) terminującą TLS PRZED
właściwym serwerem aplikacji, wynik opisuje konfigurację TEJ warstwy pośredniczącej (np. Cloudflare,
AWS ALB), nie koniecznie samego serwera aplikacji za nią. Przy audycie warto to jawnie ustalić z
klientem (czy jest CDN/load balancer przed właściwym serwerem) zamiast zakładać, że wynik testssl.sh
opisuje bezpośrednio konfigurację aplikacji klienta.

## Kolorowanie i tryb bez kolorów dla logów/CI

```
testssl.sh --color 0 127.0.0.1:18443     # bez znacznikow ANSI - czyste logi tekstowe
testssl.sh --color 3 127.0.0.1:18443     # dodatkowy kolor kazdego szyfru wg sily
```
Domyślnie `--color 2`. Przy przekierowaniu wyjścia do pliku logu odczytywanego przez inne narzędzie
(nie terminal) `--color 0` eliminuje kody ucieczki ANSI, które inaczej zaśmiecają plik tekstowy —
podobna zasada jak `--no-color` w wielu innych narzędziach CLI tego serwera (`actionlint`, `spectral`).

## Debugowanie samego testssl.sh (nie celu skanowania)

```
testssl.sh --debug 2 127.0.0.1:18443
```
Poziomy `1`–`6` (rosnąca szczegółowość) zapisują dodatkowe informacje diagnostyczne do `/tmp` —
przydatne wyłącznie przy podejrzeniu błędu w SAMYM narzędziu (nieoczekiwane zachowanie, awaria
skryptu), nie przy zwykłej interpretacji wyników audytu. W piaskownicy pamiętaj, że `/tmp` jest
częścią efemerycznego środowiska zadania — pliki debugowania znikną razem z nim, jeśli nie zostaną
jawnie skopiowane do katalogu roboczego przed końcem zadania.

## Mapowanie nazw zestawów szyfrów (`--mapping`)

```
testssl.sh --mapping iana -E 127.0.0.1:18443
```
Ta sama informacja o szyfrach (przepis 4.4 SKILL.md) może być prezentowana pod nazwami OpenSSL
(domyślnie, np. `ECDHE-RSA-AES256-GCM-SHA384`) albo IANA/RFC (np.
`TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384`) — obie formy są widoczne jednocześnie w tabeli domyślnej
(kolumna dodatkowa), ale `--mapping` pozwala wybrać, która nazwa jest PIERWSZORZĘDNA w raporcie. Przy
komunikacji z klientem nietechnicznym albo przy porównywaniu z dokumentacją zgodności (część
standardów cytuje nazwy IANA/RFC, nie OpenSSL) warto świadomie wybrać spójny format nazewnictwa w
całym raporcie.

## Podsumowanie decyzji: który tryb testu na jakie zadanie

| Zadanie | Polecenie |
|---|---|
| Szybkie sprawdzenie "czy TLS w ogóle działa poprawnie" | `-p` (protokoły) |
| Sprawdzenie certyfikatu przed odnowieniem/audytem | `-S` |
| Rekomendacja wyłączenia słabych szyfrów | `-E` |
| Pełny raport przed audytem bezpieczeństwa/zgodności | pełny `testssl.sh URI` bez dodatkowych flag testowych, z `--jsonfile`/`--htmlfile` |
| Wiele hostów klienta naraz | `--file lista.txt --mode parallel` |
| Usługa pocztowa/bazodanowa zamiast HTTPS | `-t PROTOKÓŁ` (poza zasięgiem portów piaskownicy, patrz wyżej) |
