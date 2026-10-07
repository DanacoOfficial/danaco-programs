# openssl — rozszerzenia certyfikatów, podpisy, klucze Ed25519

Uzupełnienie do `SKILL.md`. Wszystkie przykłady przetestowane w `../proby/`.

## Spis treści

1. Klucz Ed25519 — nowoczesna alternatywa dla RSA/EC
2. SAN (Subject Alternative Name) — certyfikat na wiele domen
3. HMAC — skrót z kluczem współdzielonym
4. Weryfikacja łańcucha certyfikatu
5. Podpis cyfrowy pliku i jego weryfikacja
6. Odcisk (fingerprint) certyfikatu
7. Typowe błędy i ich naprawa

## 1. Klucz Ed25519

```bash
openssl genpkey -algorithm ed25519 -out ed25519.key
```
Plik 119 B — najkrótszy z trzech testowanych algorytmów (RSA 2048: 1704 B, EC P-256: 241 B,
Ed25519: 119 B). Ed25519 jest szybki w podpisywaniu/weryfikacji i odporny na typowe błędy
implementacyjne krzywych eliptycznych „generycznych" (parametry krzywej są stałe, nie do
wyboru) — dobry domyślny wybór dla nowych kluczy SSH/podpisów, gdy druga strona go wspiera.
Nie każdy stary klient TLS/CA akceptuje Ed25519 w certyfikatach — dla certyfikatów HTTPS
publicznych bezpieczniej trzymać się RSA 2048/EC P-256, chyba że wiadomo, że cel je wspiera.

## 2. SAN — certyfikat na wiele domen/adresów IP

Nowoczesne przeglądarki **ignorują** samo pole `CN` i wymagają `subjectAltName`. Certyfikat
bez SAN (jak w przepisie 4 głównego pliku) jest niekompletny dla realnej walidacji TLS.
Poprawny sposób — plik konfiguracyjny:

```ini
[req]
distinguished_name = dn
x509_extensions = ext
prompt = no
[dn]
CN = nexus.danaco-group.pl
[ext]
subjectAltName = DNS:nexus.danaco-group.pl,DNS:www.danaco-group.pl,IP:127.0.0.1
```

```bash
openssl req -x509 -key rsa2048.key -days 30 -out san.crt -config san.cnf
openssl x509 -in san.crt -noout -ext subjectAltName
```
Zweryfikowano: wynik pokazuje wszystkie trzy wpisy (`DNS:...`, `DNS:...`, `IP Address:...`).
Dla certyfikatów produkcyjnych SAN ustawia automatycznie Caddy/ACME na podstawie domen
skonfigurowanych w `Caddyfile` — ten przepis dotyczy głównie certyfikatów testowych/wewnętrznych.

## 3. HMAC — skrót uwierzytelniony kluczem współdzielonym

```bash
openssl dgst -sha256 -hmac "klucz-tajny" dane.txt
```
W odróżnieniu od zwykłego `dgst -sha256` (który liczy tylko skrót treści), HMAC dodaje
tajny klucz do obliczenia — pozwala potwierdzić, że wiadomość nie została zmieniona **i**
pochodzi od strony znającej klucz. Podstawa wielu schematów podpisywania webhooków (API
sprawdza HMAC nagłówka względem oczekiwanego sekretu).

## 4. Weryfikacja łańcucha certyfikatu

```bash
openssl verify -CAfile self.crt self.crt
```
Dla certyfikatu podpisanego przez prawdziwe CA: `openssl verify -CAfile lancuch-posredni.pem
certyfikat.crt` — `-CAfile` musi zawierać certyfikat(y) CA, którym ufasz (np. eksportowany
łańcuch pośredni od dostawcy certyfikatu). Wynik `OK` potwierdza poprawność podpisu i że
certyfikat mieści się w oknie ważności; `verify` **nie** sprawdza, czy certyfikat pasuje do
domeny, na której go używasz — to osobna kontrola (`-verify_hostname` albo porównanie SAN).

## 5. Podpis cyfrowy pliku i weryfikacja

```bash
openssl dgst -sha256 -sign rsa2048.key -out dane.sig dane.txt
openssl dgst -sha256 -verify pub.pem -signature dane.sig dane.txt
```
Zweryfikowano: `Verified OK`. Wzorzec do potwierdzenia autentyczności i integralności pliku
(np. wydania oprogramowania, raportu) — odbiorca z samym kluczem publicznym (`pub.pem`,
przepis 12 głównego pliku) może zweryfikować podpis bez dostępu do klucza prywatnego.
Różnica względem HMAC: podpis asymetryczny weryfikuje każdy posiadacz klucza publicznego,
HMAC weryfikuje tylko ten, kto zna wspólny sekret.

## 6. Odcisk (fingerprint) certyfikatu

```bash
openssl x509 -in self.crt -noout -fingerprint -sha256
```
Krótki, unikalny skrót całego certyfikatu (`53:D2:9D:...`) — używany do ręcznego
potwierdzenia tożsamości certyfikatu (np. przy pinningu albo porównaniu „czy to ten sam
certyfikat, który widzieliśmy wczoraj") bez porównywania całej treści PEM.

## 7. Lista obsługiwanych szyfrów TLS

```bash
openssl ciphers -v 'HIGH'
```
Przydatne przy diagnozie „klient nie może się połączyć" — pokazuje, które zestawy szyfrów
ta instalacja OpenSSL potrafi negocjować (np. `TLS_AES_256_GCM_SHA384` dla TLS 1.3,
`ECDHE-RSA-AES256-GCM-SHA384` dla TLS 1.2). Jeśli zdalny serwer wymaga zestawu spoza tej
listy, `s_client`/`curl` zgłosi błąd negocjacji (handshake failure) niezależnie od tego, czy
certyfikat jest poprawny.

## 8. Rozdzielenie łańcucha certyfikatów z jednego pliku PEM

Plik `fullchain.pem` (typowy dla Let's Encrypt/Caddy) często zawiera kilka certyfikatów
połączonych jeden po drugim. Rozdzielenie na osobne pliki:

```bash
awk '/BEGIN CERTIFICATE/{n++} {print > ("cert" n ".pem")}' lancuch.pem
```
Zweryfikowano na pliku z dwoma certyfikatami: powstały `cert1.pem` (liść) i `cert2.pem`
(kolejny w łańcuchu), każdy odczytywalny osobno przez `openssl x509 -noout -subject`.
Przydatne, gdy narzędzie docelowe (np. import do magazynu kluczy) wymaga pojedynczego
certyfikatu, a masz tylko połączony `fullchain.pem`.

## 9. Typowe błędy i ich naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `enc: AEAD ciphers not supported` | próba użycia `-aes-256-gcm`/ChaCha20-Poly1305 w `openssl enc` | użyj `-aes-256-cbc` z `-pbkdf2 -salt`, albo `gpg -c` dla AEAD |
| `req` zawiesza się bez odpowiedzi | brak `-subj` lub `-config` z `prompt = no` w trybie nieinteraktywnym | zawsze podawaj `-subj "/CN=..."` albo plik `.cnf` z `prompt = no` |
| Przeglądarka odrzuca certyfikat mimo poprawnego `CN` | brak `subjectAltName` — nowoczesne przeglądarki ignorują sam CN | dodaj SAN przez plik `.cnf` (patrz sekcja 2) |
| `openssl pkey -noout -modulus` nic nie wypisuje dla RSA | niektóre wersje `pkey` nie obsługują `-modulus` dla wszystkich typów kluczy | użyj `openssl rsa -noout -modulus` dla kluczy RSA |
| `verify` zwraca błąd `unable to get local issuer certificate` | brakuje certyfikatu pośredniego w `-CAfile`/łańcuchu | dołącz pełny łańcuch (leaf + intermediate), nie tylko certyfikat root |
| Hasło do `-pass pass:...` widoczne w `ps aux` innego procesu na maszynie | hasło jako argument wiersza poleceń jest publiczne dla innych procesów tego samego użytkownika | `-pass file:sciezka` albo `-pass env:ZMIENNA` z ograniczonymi uprawnieniami pliku/zmiennej |
