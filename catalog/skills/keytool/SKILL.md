---
name: keytool
description: "Zarządza magazynami kluczy i certyfikatów Javy narzędziem keytool z JDK 21 (Temurin 21.0.12.1): magazyn PKCS12, para kluczy RSA lub EC z certyfikatem samopodpisanym i SAN, żądanie CSR, podpis CSR własnym CA, import odpowiedzi CA i certyfikatów zaufanych, eksport PEM, podgląd certyfikatu, magazyn zaufanych CA JDK, migracja JKS do PKCS12. Używaj zawsze, gdy trzeba utworzyć klucz do podpisu JAR albo aplikacji Android, przygotować CSR dla serwera Java, dodać certyfikat firmowego CA do truststore, obejrzeć .p12/.jks/.crt; także gdy pada „keystore”, „truststore”, „PKIX path building failed”, „zaimportuj certyfikat”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/keytool, JDK 21); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0763
  program: keytool
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# keytool — klucze i certyfikaty Javy (JDK 21)

`keytool` 21.0.12.1 z `/danaco-nexus/danaco-programs/code/java/jdk-21`. Pracuje na magazynach
(`keystore`): PKCS12 (`.p12`, domyślny i zalecany) albo przestarzały JKS (`.jks`). Magazyn trzyma
wpisy pod aliasami: `PrivateKeyEntry` (klucz prywatny z łańcuchem certyfikatów — do podpisu i TLS
serwera) i `trustedCertEntry` (certyfikat zaufany — truststore klienta).

## Zasady na tym serwerze

- **Zawsze `-keystore plik`**. Domyślny magazyn to `~/.keystore`, a `~` jest zamknięty do zapisu:
  `keytool error: java.io.FileNotFoundException: /danaco-nexus/danaco-cache/accounts/danaco-official/.keystore (Brak dostępu)`.
  Magazyn trzymaj w katalogu projektu (z prawami 0600) albo w `$TMPDIR` dla prób.
- **Hasła ze zmiennej**: `-storepass:env HASLO`, `-keypass:env`, `-srcstorepass:env`,
  `-deststorepass:env` (albo `:file`). Hasło w wierszu poleceń trafia do historii i listy procesów.
- **Bez pytań interaktywnych**: `-dname` przy `-genkeypair`, `-noprompt` przy imporcie certyfikatu
  zaufanego; bez nich keytool czeka na terminal i zadanie wisi.
- **`-cacerts`** wskazuje `kod/java/jdk-21/lib/security/cacerts` (119 zaufanych CA, hasło
  `changeit`, plik `root:root` tylko do odczytu). Własnych CA tam nie dopisuj: skopiuj plik do
  projektu i importuj do kopii (przepis 3), a aplikację uruchamiaj z
  `-Djavax.net.ssl.trustStore=… -Djavax.net.ssl.trustStorePassword=…`.

## Przepisy

Para kluczy RSA 3072 z certyfikatem samopodpisanym ważnym 10 lat i nazwą DNS w SAN, potem
podgląd wpisu (właściciel, ważność, algorytmy):

```bash przepis
export HASLO=haslo-proby-123
keytool -genkeypair -alias firma -keyalg RSA -keysize 3072 -validity 3650 -storetype PKCS12 \
  -keystore firma.p12 -storepass:env HASLO -dname 'CN=Danaco Test, O=Danaco, C=PL' -ext SAN=dns:test.danaco.pl
keytool -list -keystore firma.p12 -storepass:env HASLO
keytool -list -v -keystore firma.p12 -storepass:env HASLO -alias firma | grep -E 'Owner|Signature algorithm|DNSName'
# oczekiwane: Your keystore contains 1 entry
# oczekiwane: PrivateKeyEntry
# oczekiwane: Owner: CN=Danaco Test, O=Danaco, C=PL
# oczekiwane: Signature algorithm name: SHA384withRSA
# oczekiwane: DNSName: test.danaco.pl
```

Pełny obieg CSR: własne CA (klucz EC P-384), żądanie z magazynu firmy, podpis CSR przez CA,
import certyfikatu CA i odpowiedzi do magazynu — wpis ma potem łańcuch długości 2:

```bash przepis
export HASLO=haslo-proby-123
keytool -genkeypair -alias ca -keyalg EC -groupname secp384r1 -validity 3650 -keystore ca.p12 -storepass:env HASLO -dname 'CN=Danaco Test CA, O=Danaco, C=PL' -ext bc:c
keytool -genkeypair -alias firma -keyalg RSA -keysize 3072 -keystore firma.p12 -storepass:env HASLO -dname 'CN=Danaco Test, O=Danaco, C=PL'
keytool -certreq -alias firma -keystore firma.p12 -storepass:env HASLO -file firma.csr
keytool -gencert -alias ca -keystore ca.p12 -storepass:env HASLO -infile firma.csr -outfile firma.crt -rfc -validity 365 -ext SAN=dns:test.danaco.pl
keytool -exportcert -alias ca -keystore ca.p12 -storepass:env HASLO -rfc -file ca.crt
keytool -importcert -noprompt -alias ca -file ca.crt -keystore firma.p12 -storepass:env HASLO
keytool -importcert -alias firma -file firma.crt -keystore firma.p12 -storepass:env HASLO
keytool -list -v -keystore firma.p12 -storepass:env HASLO -alias firma | grep -E 'chain length|Issuer'
# oczekiwane: Certificate reply was installed in keystore
# oczekiwane: Certificate chain length: 2
# oczekiwane: Issuer: CN=Danaco Test CA, O=Danaco, C=PL
```

Własny truststore: kopia zaufanych CA z JDK i dopisanie certyfikatu firmowego CA (tak usuwa się
`PKIX path building failed` przy połączeniu z serwerem podpisanym wewnętrznym CA):

```bash przepis
keytool -genkeypair -alias ca -keyalg EC -keystore ca.p12 -storepass haslo-ca -dname 'CN=Firmowe CA' -ext bc:c
keytool -exportcert -alias ca -keystore ca.p12 -storepass haslo-ca -rfc -file ca.crt
keytool -printcert -file ca.crt | grep Owner
cp /danaco-nexus/danaco-programs/code/java/jdk-21/lib/security/cacerts zaufane.p12 && chmod u+w zaufane.p12
keytool -list -cacerts -storepass changeit | grep -c trustedCertEntry
keytool -importcert -noprompt -alias firmowe-ca -file ca.crt -keystore zaufane.p12 -storepass changeit
keytool -list -keystore zaufane.p12 -storepass changeit -alias firmowe-ca
# oczekiwane: Owner: CN=Firmowe CA
# oczekiwane: 119
# oczekiwane: Certificate was added to keystore
# oczekiwane: trustedCertEntry
```

Migracja starego JKS do PKCS12 i rozpoznanie złego hasła po kodzie wyjścia:

```bash przepis
export HASLO=haslo-proby-123
keytool -genkeypair -alias stary -keyalg RSA -keystore stary.jks -storetype JKS -storepass:env HASLO -dname CN=stary
keytool -importkeystore -srckeystore stary.jks -srcstorepass:env HASLO -destkeystore nowy.p12 -deststoretype PKCS12 -deststorepass:env HASLO
keytool -list -keystore nowy.p12 -storepass:env HASLO | grep -E 'Keystore type|stary'
keytool -list -keystore nowy.p12 -storepass zle-haslo || echo "kod wyjścia: $?"
# oczekiwane: The JKS keystore uses a proprietary format
# oczekiwane: 1 entries successfully imported
# oczekiwane: Keystore type: PKCS12
# oczekiwane: keystore password was incorrect
# oczekiwane: kod wyjścia: 1
```

## Pułapki

- **Domyślne algorytmy JDK 21**: RSA 3072 podpisuje SHA384withRSA, RSA bez `-keysize` ma 3072
  bity; stare aplikacje (Java 8 sprzed 2018) mogą nie czytać PKCS12 z nowymi szyframi — wtedy
  `-J-Dkeystore.pkcs12.legacy` przy tworzeniu magazynu.
- **Odpowiedź CA bez certyfikatu CA w magazynie** jest odrzucana (`Failed to establish chain from
  reply`); najpierw `-importcert` CA z `-noprompt`, potem odpowiedź pod aliasem klucza.
- **Ważność**: `-validity` w dniach; domyślnie 90 dni, co zaskakuje przy kluczach podpisujących.
  Klucz do Google Play wymaga ważności co najmniej 25 lat (`-validity 10000`).
- **Daty w wyniku `-list`** są w formacie locale (`10 paź 2026`); do parsowania
  `-J-Duser.language=en`.
- **Magazyn z kluczem prywatnym to sekret**: prawa 0600, poza repozytorium, kopie wyłącznie
  w miejscach wskazanych przez właściciela; próbne magazyny usuwaj `rm` (kosz) po pracy.

## Powiązane programy

- `jarsigner` — podpis i weryfikacja JAR kluczem z tego magazynu; `apksigner` — podpis APK
  schematem v2/v3 (z tym samym magazynem PKCS12).
- `openssl` — klucze i certyfikaty w PEM poza Javą, konwersje formatów, kontrola serwera TLS.
- `java` — uruchamianie aplikacji z własnym truststore (`-Djavax.net.ssl.trustStore`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `keytool` · danaco-id-0763 · plik `SKILL.md`
