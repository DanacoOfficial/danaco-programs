---
name: openssl
description: "Zestaw narzędzi kryptograficznych wiersza poleceń (OpenSSL 3.5.5): certyfikaty X.509, klucze RSA i EC, wnioski CSR, konwersje PEM/DER/PKCS#12, skróty, szyfrowanie plików i liczby losowe; s_client pokazuje certyfikat i TLS zdalnego serwera. Używaj, gdy pada: sprawdź certyfikat domeny i datę wygaśnięcia, wygeneruj klucz i wniosek CSR, przekonwertuj certyfikat PEM do PFX, policz skrót SHA-256 pliku, zaszyfruj plik hasłem, obejrzyj certyfikat serwera. Pełny audyt konfiguracji TLS serwera prowadzi testssl.sh."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie openssl; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0081
  program: openssl
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "3.5.5"
---

# openssl — narzędzia kryptograficzne wiersza poleceń

`openssl` to zestaw podkomend do pracy z certyfikatami, kluczami, skrótami i szyfrowaniem. Każda
podkomenda ma własną pomoc (`openssl <podkomenda> -help`). Na serwerze to systemowy OpenSSL 3.5.5.

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| certyfikaty, klucze, CSR, konwersje, skróty, szyfrowanie plików | `openssl` |
| pełny audyt konfiguracji TLS serwera (protokoły, szyfry, podatności) | `testssl.sh` |
| szyfrowanie plików dla odbiorcy kluczem publicznym (prostsze) | `age` |
| sekrety w plikach konfiguracyjnych | `sops` |

## 2. Najczęstsze podkomendy

| Podkomenda | Zastosowanie |
|---|---|
| `genrsa`, `genpkey`, `ecparam -genkey` | generowanie kluczy |
| `req` | wniosek CSR i certyfikat samopodpisany (`-x509`) |
| `x509` | podgląd i konwersja certyfikatu, daty, podmiot, wystawca |
| `s_client -connect host:443 -servername host` | certyfikat i TLS zdalnego serwera |
| `dgst -sha256` | skrót pliku |
| `enc -aes-256-cbc -pbkdf2` | szyfrowanie i odszyfrowanie pliku hasłem |
| `pkcs12 -export` | pakowanie klucza i certyfikatu do PFX |
| `rand -hex N` | losowe bajty |

## 3. Zasady pracy

- Hasła do kluczy podawaj przez `-passin file:plik` albo `-passin env:ZMIENNA`, nie w argumentach
  wiersza poleceń (są widoczne w liście procesów).
- `s_client` bez `-servername` pokaże certyfikat domyślny serwera, nie certyfikat domeny (SNI).
- Klucze prywatne trzymaj z prawami 600; nie kopiuj ich poza zadanie.
- Do szyfrowania `enc` zawsze dodawaj `-pbkdf2` (mocne wyprowadzenie klucza z hasła); bez niego
  OpenSSL używa słabego, przestarzałego schematu.

## 4. Przepisy

Uruchamiaj w pustym katalogu.

### Przepis 1: wersja

```bash przepis
openssl version
# oczekiwane: OpenSSL 3.5
```

### Przepis 2: klucz RSA i certyfikat samopodpisany

```bash przepis
openssl req -x509 -newkey rsa:2048 -keyout klucz.pem -out cert.pem -days 1 -nodes -subj "/CN=test.local" 2>/dev/null
openssl x509 -in cert.pem -noout -subject
# oczekiwane: test.local
```

### Przepis 3: skrót SHA-256 pliku

```bash przepis
echo "dane do podpisu" > plik.txt
openssl dgst -sha256 plik.txt | awk '{print "dlugosc="length($NF)}'
# oczekiwane: dlugosc=64
```

### Przepis 4: szyfrowanie i odszyfrowanie pliku hasłem

```bash przepis
echo "tajne dane klienta" > jawny.txt
openssl enc -aes-256-cbc -pbkdf2 -pass pass:haslo123 -in jawny.txt -out szyfr.bin
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:haslo123 -in szyfr.bin -out odszyfr.txt
cmp -s jawny.txt odszyfr.txt && echo odszyfrowano-ok
# oczekiwane: odszyfrowano-ok
```

### Przepis 5: liczby losowe i konwersja certyfikatu PEM do DER

```bash przepis
test "$(openssl rand -hex 16 | wc -c)" -eq 33 && echo rand-ok
openssl req -x509 -newkey rsa:2048 -keyout k.pem -out c.pem -days 1 -nodes -subj "/CN=x" 2>/dev/null
openssl x509 -in c.pem -outform der -out c.der
openssl x509 -inform der -in c.der -noout -subject
# oczekiwane: rand-ok
# oczekiwane: x
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `s_client` pokazuje nie ten certyfikat | brak `-servername` (SNI) | dodaj `-servername domena` |
| hasło klucza widoczne w `ps` | podane w argumencie | `-passin file:` lub `env:` |
| odszyfrowanie starym OpenSSL się nie udaje | brak `-pbkdf2` przy szyfrowaniu | szyfruj i odszyfrowuj z `-pbkdf2` |
| `x509` nie czyta pliku DER | domyślnie oczekuje PEM | dodaj `-inform der` |

## 6. Weryfikacja wyniku

1. `openssl version` wypisuje OpenSSL 3.5.5.
2. Certyfikat samopodpisany ma oczekiwany podmiot (`x509 -noout -subject`).
3. Zaszyfrowany plik po odszyfrowaniu jest identyczny z oryginałem (`cmp`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openssl` · danaco-id-0081 · plik `SKILL.md`
