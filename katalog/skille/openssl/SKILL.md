---
name: openssl
description: "Certyfikaty X.509, klucze RSA/EC, żądania CSR, skróty i szyfrowanie plików, sprawdzanie certyfikatu TLS zdalnej strony (openssl s_client), konwersje formatów PEM/DER/PKCS12, generowanie bezpiecznych haseł i losowych tokenów. Sięgaj po ten skill, gdy zadanie dotyczy: certyfikatu HTTPS/SSL/TLS, klucza prywatnego/publicznego, CSR, weryfikacji daty ważności certyfikatu, sprawdzenia czy certyfikat pasuje do klucza, szyfrowania pliku hasłem, skrótu SHA-256/MD5 pliku, generowania losowego hasła/tokenu/soli, albo konwersji między formatami kryptograficznymi (.pem/.der/.p12/.crt/.key). Nie do zarządzania automatycznym odnawianiem certyfikatów produkcyjnych — tym zajmuje się Caddy."
---

# openssl — certyfikaty, klucze, szyfrowanie, skróty

## Do czego służy i kiedy sięgać

`openssl` to wiersz poleceń biblioteki OpenSSL — zestaw narzędzi kryptograficznych do pracy
z certyfikatami X.509, kluczami asymetrycznymi (RSA, EC, Ed25519), szyfrowaniem symetrycznym,
skrótami i protokołem TLS. Na serwerze Danaco Nexus najczęstsze zastosowania:

- **Kontrola certyfikatu HTTPS strony klienta** — data ważności, wystawca, czy łańcuch jest
  kompletny, przed audytem albo diagnozą „przeglądarka pokazuje ostrzeżenie".
- **Generowanie kluczy i CSR** do zamówienia certyfikatu u zewnętrznego CA, albo certyfikatu
  testowego/samopodpisanego do środowiska deweloperskiego.
- **Szyfrowanie pliku hasłem** przed wysłaniem poza piaskownicę (backup, przekazanie klientowi).
- **Skróty (hash) plików** — weryfikacja integralności pobranego pliku, odcisk wersji.
- **Generowanie losowych ciągów** — hasła tymczasowe, sole, tokeny sesji do testów.
- **Konwersje formatów** — PEM↔DER, budowa paczki PKCS12 dla przeglądarki/klienta pocztowego.

### Kiedy NIE używać i czym zastąpić

- **Bieżące wystawianie i odnawianie certyfikatów produkcyjnych domen** — na serwerze robi to
  automatycznie **Caddy** (`/danaco-nexus/danaco-programs/serwery/caddy/caddy`, ACME/Let's Encrypt); `openssl`
  używaj tylko do *sprawdzenia* efektu, nie do ręcznego zarządzania cyklem życia certów
  produkcyjnych, żeby nie rozjechać się z tym, co robi Caddy automatycznie.
- **Zarządzanie kluczami GPG (podpisy commitów, szyfrowanie dla konkretnej osoby)** — to
  domena `gpg`, nie `openssl` (inny model zaufania: sieć zaufania vs. CA).
- **Szybkie sumy kontrolne bez potrzeby kryptografii** — `md5sum`/`sha256sum` z `/usr/bin` są
  prostsze składniowo dla zwykłego sprawdzenia integralności pliku; `openssl dgst` ma sens,
  gdy chcesz też HMAC albo podpis kluczem prywatnym.
- **Uwierzytelnione szyfrowanie symetryczne AEAD (AES-GCM/ChaCha20-Poly1305) z pliku
  wiersza poleceń** — polecenie `openssl enc` **nie obsługuje szyfrów AEAD** (błąd „AEAD
  ciphers not supported" — zweryfikowane na tym serwerze, patrz Pułapki). Użyj `gpg -c`
  (szyfrowanie symetryczne z uwierzytelnieniem) albo biblioteki programistycznej.

## Uruchamianie na serwerze Nexusa

- Polecenie: `openssl` — w PATH z `/usr/bin/openssl`, pakiet systemowy Ubuntu, **nie** część
  `/danaco-nexus/danaco-programs`.
- Wersja na tym serwerze: **OpenSSL 3.5.5** (27 stycznia 2026). Sprawdź: `openssl version -a`.
- Brak modeli/danych do mapowania — czyste narzędzie kryptograficzne.
- Praca bez okna, tylko CPU — generowanie kluczy RSA 2048-bit trwa na tym serwerze
  ~10–15 ms, EC P-256 ~3 ms; żadne z zadań w tym skillu nie wymaga `nice`/`ionice`.
- **Sieć**: `openssl s_client` łączy się z siecią (sprawdzanie certyfikatu zdalnej strony) —
  w piaskownicy idzie to przez pośrednika zgodnie z regułami sieciowymi zadania; zweryfikowano
  na tym serwerze połączenie do `danaco-group.pl:443` (patrz przepis 6).
- Pliki kluczy prywatnych generowane w tym skillu trzymaj wyłącznie w katalogu roboczym
  zadania, z uprawnieniami `600` (domyślne dla `genpkey`) — nigdy nie kopiuj do
  `/danaco-nexus/danaco-programs`.

## Przegląd opcji i poleceń istotnych w praktyce

`openssl` ma dziesiątki podpoleceń; poniżej te faktycznie potrzebne w pracy agenta.

| Podpolecenie | Do czego |
|---|---|
| `genpkey` | generuje klucz prywatny (RSA, EC, Ed25519) — nowoczesny następca `genrsa`/`ecparam` |
| `req` | żądanie certyfikatu (CSR) albo certyfikat samopodpisany (`-x509`) |
| `x509` | odczyt/konwersja/weryfikacja certyfikatu X.509 |
| `dgst` | skrót pliku (SHA-256, SHA-1, MD5...), opcjonalnie HMAC |
| `enc` | szyfrowanie/deszyfrowanie symetryczne (bez AEAD — patrz Pułapki) |
| `rand` | losowe bajty (hex/base64) — hasła, tokeny, sole |
| `s_client` | klient TLS — sprawdzenie certyfikatu i parametrów połączenia zdalnego serwera |
| `pkcs12` | budowa/rozpakowanie paczki `.p12` (klucz + certyfikat w jednym pliku, hasłem chronionym) |
| `rsa` / `pkey` | operacje na kluczu (modulus, konwersja formatu, publiczny z prywatnego) |
| `verify` | weryfikacja łańcucha certyfikatu względem zaufanych CA |

### Flagi, które wracają w każdym przepisie

- `-in PLIK` / `-out PLIK` — wejście/wyjście (bez nich część poleceń czyta/pisze stdin/stdout).
- `-noout` — nie wypisuj samego certyfikatu/klucza w PEM, tylko żądane pola (`-text`, `-dates`...).
- `-days N` — ważność certyfikatu w dniach (tylko `req -x509`, `ca`, `x509 -req`).
- `-subj "/C=PL/O=Danaco/CN=nazwa"` — dane podmiotu certyfikatu bez trybu interaktywnego
  (obowiązkowe w skrypcie/agencie — bez tego `req` pyta interaktywnie i zawiesza polecenie).
- `-passout pass:HASLO` / `-passin pass:HASLO` — hasło podane wprost (unika promptu); w
  produkcji wolej `-passout file:plik_z_haslem` niż hasło widoczne w historii poleceń.
- `-pbkdf2 -salt` (przy `enc`) — nowoczesne wyprowadzenie klucza z hasła; bez `-pbkdf2`
  OpenSSL 3.x używa słabszego domyślnego wyprowadzenia i ostrzega.

## Przepisy krok po kroku

Przepisy niżej pochodzą z etapu przed przeprowadzką serwera (ścieżki i przykłady zaktualizowane 28.09.2026); w tej weryfikacji ponownie sprawdzono tylko, że polecenie się uruchamia (`--version`), nie każdy przepis od nowa.

**1. Klucz prywatny RSA 2048-bit**
```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out rsa2048.key
```
Czas: ~14 ms. Plik 1704 B, uprawnienia `600` nadane automatycznie. Sprawdzenie:
`openssl pkey -in rsa2048.key -noout -text | head -1` → `Private-Key: (2048 bit, 2 primes)`.

**2. Klucz EC (krzywa P-256) — szybszy i krótszy niż RSA**
```bash
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out ec256.key
```
Czas: ~3 ms, plik 241 B (vs. 1704 B dla RSA 2048). Dobry wybór, gdy CA/klient akceptuje EC —
mniejsze certyfikaty, szybszy handshake TLS.

**3. CSR — wniosek o certyfikat do zewnętrznego CA**
```bash
openssl req -new -key rsa2048.key \
  -subj "/C=PL/ST=Malopolskie/L=Krakow/O=Danaco/CN=nexus.danaco-group.pl" \
  -out nexus.csr
```
Sprawdzenie: `openssl req -in nexus.csr -noout -text` — pokazuje `Subject` i klucz publiczny;
zweryfikuj, że `CN` to dokładnie domena, dla której CA ma wystawić certyfikat.

**4. Certyfikat samopodpisany (testy/dev, nie produkcja publiczna)**
```bash
openssl req -x509 -key rsa2048.key -subj "/CN=nexus-test" -days 365 -out self.crt
```
Czas: ~3 ms. Sprawdzenie: `openssl x509 -in self.crt -noout -dates` → `notBefore`/`notAfter`
zgodne z `-days`. Przeglądarka pokaże ostrzeżenie o zaufaniu — to oczekiwane dla certyfikatu
niepodpisanego przez znane CA; na produkcji certyfikaty publiczne wystawia Caddy przez ACME.

**5. Szyfrowanie pliku hasłem (AES-256-CBC, nie GCM — patrz Pułapki)**
```bash
openssl enc -aes-256-cbc -pbkdf2 -salt -in dane.txt -out dane.enc -pass pass:test12345
openssl enc -d -aes-256-cbc -pbkdf2 -in dane.enc -out dane.dec -pass pass:test12345
diff dane.txt dane.dec   # brak różnic = odszyfrowano poprawnie
```
Zweryfikowano: plik odzyskany bit w bit identyczny z oryginałem. Dla realnej pracy hasło
podawaj przez `-pass file:sciezka` albo zmienną środowiskową, nie literałem w poleceniu
widocznym w historii powłoki.

**6. Sprawdzenie certyfikatu zdalnej strony HTTPS**
```bash
openssl s_client -connect danaco-group.pl:443 -servername danaco-group.pl </dev/null 2>&1 \
  | openssl x509 -noout -subject -dates -issuer
```
Zweryfikowano na tym serwerze (połączenie przez sieć piaskownicy): wynik pokazał
`subject=CN=danaco-group.pl`, `notAfter=Oct 30 19:46:18 2026 GMT`,
`issuer=C=US, O=Let's Encrypt, CN=YE1` — czyli certyfikat wystawiony automatycznie przez
Let's Encrypt (tak jak robi to Caddy). `-servername` jest konieczny przy SNI (wiele domen na
jednym IP) — bez niego serwer może zwrócić certyfikat domyślny, nie żądanej domeny.

**7. Paczka PKCS12 (klucz + certyfikat w jednym pliku dla klienta/przeglądarki)**
```bash
openssl pkcs12 -export -inkey rsa2048.key -in self.crt -out paczka.p12 -passout pass:test12345
```
Wynik: plik `.p12` 2547 B, chroniony hasłem, gotowy do importu w kliencie pocztowym albo
magazynie certyfikatów systemu.

**8. Sprawdzenie, czy klucz pasuje do certyfikatu**
```bash
openssl x509 -noout -modulus -in self.crt | openssl md5
openssl rsa  -noout -modulus -in rsa2048.key | openssl md5
```
Oba skróty MD5 muszą być identyczne — to dowód, że certyfikat i klucz są parą. Zweryfikowano:
zgadzają się (`31c01a94...`). **Uwaga**: `openssl pkey -noout -modulus` (nowsze uniwersalne
podpolecenie) na tej wersji **nie wypisuje nic** dla klucza RSA i cicho daje pusty wynik
(MD5 pustego ciągu) — do modulusu klucza RSA używaj `openssl rsa`, nie `openssl pkey`.

**9. Sprawdzenie ważności certyfikatu (dla skryptu monitorującego)**
```bash
openssl x509 -in self.crt -noout -checkend 86400 && echo "wazny ponad 24h"
```
Kod wyjścia 0, gdy certyfikat będzie ważny jeszcze przez podaną liczbę sekund (tu: dobę) —
gotowe do użycia w warunku skryptu alarmującego o zbliżającym się wygaśnięciu.

**10. Losowe hasło/token**
```bash
openssl rand -hex 16      # 32 znaki szesnastkowe, np. do ID zadania
openssl rand -base64 24   # krótszy zapis, do hasła tymczasowego
```
Zweryfikowano: generuje kryptograficznie bezpieczne bajty (nie `$RANDOM` powłoki).

**11. Konwersja PEM → DER (format binarny, np. dla Javy/Androida)**
```bash
openssl x509 -in self.crt -outform der -out self.der
```
Sprawdzenie: `openssl x509 -inform der -in self.der -noout -subject` odczytuje z powrotem —
potwierdza poprawność konwersji.

**12. Wyciągnięcie klucza publicznego z certyfikatu**
```bash
openssl x509 -in self.crt -noout -pubkey -out pub.pem
```
Wynik: plik PEM zaczynający się od `-----BEGIN PUBLIC KEY-----` — do przekazania stronie,
która ma tylko weryfikować podpisy, bez dostępu do klucza prywatnego.

**13. Podpisanie CSR własnym urzędem certyfikacji (CA lokalne, wewnętrzne środowisko)**
```bash
openssl x509 -req -in nexus.csr -CA self.crt -CAkey rsa2048.key -CAcreateserial \
  -days 90 -out nexus-podpisany.crt
openssl verify -CAfile self.crt nexus-podpisany.crt
```
Zweryfikowano: `Certificate request self-signature ok` i `nexus-podpisany.crt: OK`. To wzorzec
budowy własnego, wewnętrznego CA — `self.crt`/`rsa2048.key` pełnią rolę urzędu certyfikacji,
a CSR z przepisu 3 zostaje przez nie podpisany. `-CAcreateserial` tworzy plik `.srl` z numerem
seryjnym (kolejne certyfikaty tego CA dostają kolejne numery — nie usuwaj go między
wystawieniami, inaczej numeracja zresetuje się i mogą powstać duplikaty). Przydatne do TLS
między usługami wewnętrznymi serwera, gdzie certyfikat publiczny (ACME/Caddy) nie ma
zastosowania.

**14. Podpis dokumentu kluczem Ed25519 i weryfikacja (sprawdzone 01.10.2026, OpenSSL 3.5.5)**
```bash
openssl genpkey -algorithm ED25519 -out ed.key
openssl pkey -in ed.key -pubout -out ed.pub
openssl pkeyutl -sign -inkey ed.key -rawin -in dok.txt -out dok.sig
openssl pkeyutl -verify -pubin -inkey ed.pub -rawin -in dok.txt -sigfile dok.sig   # Signature Verified Successfully
echo zmiana >> dok.txt
openssl pkeyutl -verify -pubin -inkey ed.pub -rawin -in dok.txt -sigfile dok.sig   # Signature Verification Failure, kod 1
```
Ed25519 podpisuje cały plik (`-rawin`), bez osobnego skrótu; podpis 64 B, klucz publiczny 32 B. Dobre do
podpisywania paczek, raportów i plików wymiany między serwerami (weryfikacja kodem wyjścia w skrypcie).

**15. Kryptografia postkwantowa: ML-DSA (podpis) i ML-KEM (wymiana klucza)**
```bash
openssl genpkey -algorithm ML-DSA-65 -out mldsa.key          # 0,003 s, klucz 5,6 kB
openssl pkey -in mldsa.key -pubout -out mldsa.pub
openssl pkeyutl -sign -inkey mldsa.key -in m.txt -out m.sig   # podpis 3309 B
openssl pkeyutl -verify -pubin -inkey mldsa.pub -in m.txt -sigfile m.sig   # Signature Verified Successfully
openssl list -kem-algorithms | grep -i ml-kem                 # ML-KEM-512/768/1024 w dostawcy default
```
OpenSSL 3.5 ma ML-DSA (FIPS 204) i ML-KEM (FIPS 203) wbudowane; TLS 1.3 domyślnie negocjuje hybrydę
`X25519MLKEM768`, gdy druga strona ją zna – sprawdzone: `s_client` (bez `-brief`) wypisał
`Negotiated TLS1.3 group: X25519MLKEM768` i z lokalnym `s_server`, i z `example.com`. Podpisy ML-DSA są ok. 50× większe niż Ed25519 – do archiwów
długoterminowych tak, do tokenów w nagłówkach HTTP raczej nie.

**16. CSR z nazwami alternatywnymi (SAN) i własne CA dla środowiska testowego**
```bash
openssl req -new -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout sklep.key -out sklep.csr \
  -subj "/C=PL/O=Danaco/CN=sklep.example.pl" -addext "subjectAltName=DNS:sklep.example.pl,DNS:www.sklep.example.pl"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout ca.key -out ca.crt -days 3650 \
  -subj "/CN=Danaco Test CA" -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign"
printf 'subjectAltName=DNS:sklep.example.pl,DNS:www.sklep.example.pl\nextendedKeyUsage=serverAuth\n' > ext.cnf
openssl x509 -req -in sklep.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out sklep.crt -days 397 -extfile ext.cnf
openssl verify -CAfile ca.crt sklep.crt          # sklep.crt: OK
openssl verify sklep.crt                          # error … verification failed (bez CA – zgodnie z oczekiwaniem)
```
Przeglądarki sprawdzają tylko SAN (nie CN) – certyfikat bez SAN jest odrzucany. **Rozszerzenia z CSR nie
przechodzą same do certyfikatu** przy `x509 -req` – trzeba je podać `-extfile` (albo `-copy_extensions
copy`). 397 dni to maksymalna ważność certyfikatu serwera akceptowana przez przeglądarki.

**17. Lokalny serwer TLS i test klienta: wersja protokołu, nazwa hosta, łańcuch**
```bash
openssl s_server -accept 127.0.0.1:18443 -cert sklep.crt -key sklep.key -cert_chain ca.crt -www -quiet &
echo | openssl s_client -connect 127.0.0.1:18443 -servername sklep.example.pl -verify_hostname sklep.example.pl -CAfile ca.crt -brief
# CONNECTION ESTABLISHED / Protocol version: TLSv1.3 / Ciphersuite: TLS_AES_256_GCM_SHA384 / Peer certificate: …CN=sklep.example.pl
echo | openssl s_client -connect 127.0.0.1:18443 -servername inna.pl -verify_hostname inna.pl -CAfile ca.crt -brief
# verify error:num=62:hostname mismatch
echo | openssl s_client -connect 127.0.0.1:18443 -tls1_2 -CAfile ca.crt -brief      # TLSv1.2, ECDHE-ECDSA-AES256-GCM-SHA384
kill %1
```
Tak sprawdzisz konfigurację TLS aplikacji przed wystawieniem (czy przyjmuje TLS 1.2, czy łańcuch jest
pełny, czy nazwa się zgadza). Bez `-verify_hostname` `s_client` nie sprawdza nazwy – sam „CONNECTION
ESTABLISHED” nie oznacza poprawnego certyfikatu.

**18. Podpis HMAC webhooka (zgodność z innymi językami)**
```bash
openssl dgst -sha256 -hmac 'tajny-klucz-webhooka' -hex body.json | awk '{print $2}'
# d816b7aedf89309cf36a38890bb18b11243c67d7c8ec6aad78ef47d69482b855
python3 -c "import hmac,hashlib;print(hmac.new(b'tajny-klucz-webhooka',open('body.json','rb').read(),hashlib.sha256).hexdigest())"
# d816b7ae… – identycznie
```
Liczy się podpis **dokładnie tych bajtów**, które przyszły (bez ponownego formatowania JSON). Klucz w
wierszu poleceń trafia do historii i listy procesów – w skryptach czytaj go ze zmiennej lub pliku 600.

**19. Data wygaśnięcia certyfikatu zdalnego i próg do monitoringu**

Wydajność szyfrowania na tym serwerze (`openssl speed -seconds 1 -evp aes-256-gcm`): ok. **24 GB/s** dla
bloków 16 kB (AES-NI) – szyfrowanie plików i TLS nie są wąskim gardłem; ograniczeniem jest dysk i sieć.
```bash
echo | openssl s_client -connect example.com:443 -servername example.com 2>/dev/null | openssl x509 -noout -enddate -issuer
# notAfter=Dec 25 22:56:35 2026 GMT / issuer=C=US, O=SSL Corporation, CN=Cloudflare TLS Issuing ECC CA 3
echo | openssl s_client -connect example.com:443 -servername example.com 2>/dev/null | openssl x509 -noout -checkend $((30*86400))
# Certificate will not expire  (kod 0; kod 1 = wygaśnie w ciągu 30 dni)
```

## Jakość, wydajność, limity, pułapki

- **`openssl enc` nie obsługuje AEAD (GCM/ChaCha20-Poly1305)** — zweryfikowany błąd na tym
  serwerze: `enc: AEAD ciphers not supported`. To ograniczenie samego podpolecenia `enc`
  (potrzebowałoby osobnego kanału na tag uwierzytelniający), nie błąd konfiguracji. Dla
  szyfrowania z uwierzytelnieniem z linii poleceń użyj `gpg -c` albo bibliotek (`cryptography`
  w Pythonie) — `enc -aes-256-cbc` daje poufność, ale nie integralność/autentyczność.
- **RSA 2048 to obecne minimum praktyczne** — dla nowych kluczy z dłuższym horyzontem
  ważności rozważ RSA 3072/4096 albo EC P-256/P-384 (krótsze, szybsze, tak samo bezpieczne
  przy odpowiedniej krzywej).
- **`-subj` w skrypcie jest obowiązkowe** — bez niego `openssl req` pyta interaktywnie
  o każde pole (kraj, organizacja...) i polecenie w agencie/piaskownicy zawiesza się bez
  odpowiedzi na stdin.
- **Hasła w wierszu poleceń (`-pass pass:...`) trafiają do historii powłoki i listy
  procesów** — w prawdziwej pracy z danymi wrażliwymi używaj `-pass file:sciezka` albo
  zmiennej środowiskowej odczytywanej przez `-pass env:ZMIENNA`.
- **Certyfikat samopodpisany ≠ certyfikat produkcyjny** — przeglądarki i klienci go odrzucą
  jako niezaufany; służy wyłącznie do testów lokalnych albo TLS między usługami wewnętrznymi
  z ręcznie zainstalowanym zaufaniem.
- **Wydajność**: wszystkie operacje w tym skillu (klucze, CSR, skróty, `rand`) trwają
  pojedyncze milisekundy na tym CPU — narzędzie nie wymaga `nice`/`ionice`; jedyny czynnik
  czasu to `s_client` (zależny od opóźnienia sieci, nie CPU).

## Łączenie z innymi programami i weryfikacja wyniku

- **Caddy** — źródło prawdy o certyfikatach produkcyjnych; `openssl` służy do *kontroli*
  tego, co Caddy już wystawił (przepis 6), nie do ręcznego zarządzania nimi.
- **`gpg`** — alternatywa dla szyfrowania plików z uwierzytelnieniem (patrz Pułapki), także
  do podpisywania commitów/wydań.
- **`curl -v`** — dodatkowa kontrola handshake TLS z perspektywy klienta HTTP, gdy sam
  certyfikat jest poprawny, ale coś nie działa na poziomie protokołu.
- **`keytool`** (JDK) — gdy certyfikat/klucz ma trafić do magazynu Javy (`.jks`), skonwertuj
  najpierw do PKCS12 (przepis 7), potem `keytool -importkeystore` z `.p12` do `.jks`.
- **Weryfikacja wyniku**: `openssl x509 -noout -text -in plik.crt` (pełna treść certyfikatu),
  `openssl verify -CAfile ca.pem plik.crt` (łańcuch zaufania), `openssl x509 -noout -checkend
  N -in plik.crt` (ważność), skrót modulusu (przepis 8) do potwierdzenia pary klucz-certyfikat.

## Checklista

- [ ] Klucze: Ed25519/EC P-256 dla nowych zastosowań, RSA ≥ 2048 tylko dla zgodności; pliki kluczy 600, poza repozytorium.
- [ ] Certyfikat serwera: SAN z wszystkimi nazwami, `extendedKeyUsage=serverAuth`, ważność ≤ 397 dni.
- [ ] Test TLS: `s_client -verify_hostname … -CAfile …` (nazwa i łańcuch), wersje 1.2/1.3.
- [ ] Szyfrowanie plików hasłem: `-pbkdf2 -iter` duże, hasło z pliku/zmiennej, nigdy w wierszu poleceń w historii.
- [ ] Monitoring: `-checkend` z progiem 30 dni i kodem wyjścia w bramce.
- [ ] Sekrety (klucze, hasła, tokeny) nie trafiają na ekran ani do dzienników zadania.

## Ścieżka nauki

1. Przepisy 1–4, 16 – klucze, CSR z SAN, certyfikaty, własne CA.
2. Przepisy 6–9, 17, 19 – diagnoza TLS i ważności, zgodność klucza z certyfikatem.
3. Przepisy 5, 10, 18 – szyfrowanie plików, losowe sekrety, HMAC.
4. Przepisy 14–15 – podpisy plików (Ed25519) i kryptografia postkwantowa.

## Licencja

OpenSSL jest na licencji **Apache License 2.0** (od wersji 3.x) — pozwala na użycie
komercyjne, modyfikację i redystrybucję z zachowaniem informacji o prawach autorskich.
