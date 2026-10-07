# Format P12, binarki uniwersalne i dodatkowe polecenia inspekcyjne

Uzupełnienie SKILL.md — alternatywny format przechowywania certyfikatu (PKCS#12 zamiast pary plików
PEM), tworzenie binarek uniwersalnych oraz dwa dodatkowe polecenia inspekcyjne.

## Certyfikat w formacie PKCS#12 (`.p12`) zamiast pary PEM — przetestowane

Obok pary plików `.crt`/`.key` (PEM, użytej w SKILL.md), `rcodesign` potrafi zapisać i odczytać
certyfikat w jednym pliku `.p12` chronionym hasłem — wygodniejsze do przekazania klientowi jako
POJEDYNCZY plik (dokładnie tak, jak Apple Developer Portal eksportuje certyfikaty z prawdziwego
Keychain na macOS):

```
rcodesign generate-self-signed-certificate --person-name "Danaco P12" --algorithm ecdsa \
  --p12-file test-cert.p12 --p12-password "haslo-tymczasowe"
```
Wynik: `writing PKCS#12 certificate to test-cert.p12` — plik 1187 B.

Odczyt/analiza z formatu P12 (zamiast `--pem-source`, flagi `--p12-file`/`--p12-password`):
```
rcodesign analyze-certificate --p12-file test-cert.p12 --p12-password "haslo-tymczasowe"
```
Wynik: identyczny format raportu jak dla PEM (przepis 3 w SKILL.md) — `Subject CN`, `Team ID`,
odciski SHA-1/SHA-256, ważność. **Uwaga bezpieczeństwa:** hasło P12 podane wprost w poleceniu jest
widoczne w liście procesów (`ps aux`) — w realnej pracy z certyfikatem klienta podawaj hasło przez
zmienną środowiskową odczytywaną przez program, jeśli `rcodesign` to wspiera (sprawdź `--help` danej
podkomendy pod kątem opcji odczytu hasła ze zmiennej/pliku zamiast argumentu), albo minimalizuj czas,
przez jaki polecenie z hasłem pozostaje w historii powłoki.

**Kiedy wybrać P12, kiedy PEM:** P12 — gdy trzeba przekazać JEDEN plik chroniony hasłem (bliższe temu,
jak działa prawdziwy eksport z macOS Keychain, mniej podatne na przypadkowe pomieszanie pliku
publicznego z prywatnym). PEM (para `.crt`/`.key`) — gdy automatyzacja/CI ma czytać klucz bez
interakcji (hasło P12 wymaga podania przy każdym użyciu, klucz PEM bez hasła można wczytać wprost).

## Binarki uniwersalne („fat") — `macho-universal-create`

Odpowiednik polecenia `lipo -create` z Xcode — łączy kilka jednoarchitekturowych binarek Mach-O
(np. zbudowanych osobno dla `arm64` i `x86_64`) w jedną binarkę uniwersalną:
```
rcodesign macho-universal-create --output aplikacja-uniwersalna aplikacja-arm64 aplikacja-x86_64
```
(składnia potwierdzona przez `--help`, nie wykonana z realnymi binarkami Mach-O — brak takich plików
na tym serwerze Linux; gdy klient dostarczy oddzielne buildy per-architektura, to polecenie jest
właściwym narzędziem do ich scalenia PRZED podpisaniem finalnej binarki uniwersalnej).

## `print-signature-info` — szybki przegląd bez wybierania konkretnej podkomendy `extract`

Gdzie `extract <podkomenda>` (SKILL.md przepis 9) daje bardzo szczegółowe, pojedyncze informacje
(tylko nagłówek, tylko segmenty, tylko code directory...), `print-signature-info <ścieżka>` daje
JEDNO polecenie z ogólnym podsumowaniem stanu podpisu danej ścieżki (binarki/bundle/dmg/pkg) — dobry
PIERWSZY krok przy inspekcji nieznanego pliku od klienta, zanim zdecydujesz, której szczegółowej
podkomendy `extract` użyć do dalszej analizy.

## Kolejność praktyczna przy realnym zleceniu klienta (podsumowanie łańcucha)

1. `generate-self-signed-certificate` (test) ALBO `generate-certificate-signing-request` +
   przekazanie CSR klientowi do wymiany na Apple Developer Portal (produkcja).
2. `analyze-certificate` na otrzymanym/wygenerowanym certyfikacie — potwierdź, że to certyfikat
   code-signing, właściwy profil (Apple Development / Developer ID Application / itd.).
3. `sign` na docelowej binarce/bundle/dmg/pkg.
4. `print-signature-info` albo `extract code-directory` — potwierdzenie, że podpis się zapisał.
5. (opcjonalnie, wymaga konta) `notary-submit --staple` — notaryzacja i doklejenie ticketu.
6. `diff-signatures` między wersją przed i po, jeśli trzeba udokumentować klientowi DOKŁADNIE co się
   zmieniło.
