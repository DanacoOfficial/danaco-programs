---
name: jarsigner
description: "Podpisuje i weryfikuje archiwa JAR kluczem z magazynu keytool (PKCS12, JKS), ze znacznikiem czasu TSA, i wykrywa każdą zmianę treści podpisanego archiwum; -verify -strict z zaufanym magazynem sprawdza łańcuch certyfikatów (jarsigner z JDK 21.0.12.1 Temurin). Używaj zawsze, gdy pada „podpisz JAR”, „sprawdź podpis archiwum Java”, „kto podpisał ten JAR”, „czy JAR był modyfikowany”, „certyfikat podpisu kodu Java”, także gdy użytkownik nie wymienia jarsigner. APK podpisuje tylko schematem v1 — do Androida służy apksigner."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jarsigner, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0735
  program: jarsigner
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jarsigner — podpis i weryfikacja JAR

Podpis dodaje do `META-INF/` trzy wpisy: skróty każdego pliku w `MANIFEST.MF`, plik podpisu `.SF`
i blok z certyfikatem (`.RSA`, `.EC`, `.DSA`). Zmiana choćby jednego bajtu treści psuje skrót, co
`-verify` wykrywa. Klucz i certyfikat bierze z magazynu utworzonego przez `keytool`.

## Wywołania

| Zadanie | Polecenie |
|---|---|
| podpis do nowego pliku | `jarsigner -keystore firma.p12 -storepass:env HASLO -signedjar app-podpisany.jar app.jar firma` |
| podpis ze znacznikiem czasu | dodaj `-tsa http://timestamp.digicert.com` (wymaga sieci) |
| weryfikacja z łańcuchem do zaufanego CA | `jarsigner -verify -strict -keystore zaufane.p12 -storepass:env HASLO app-podpisany.jar` |
| kto podpisał, do kiedy ważne | `jarsigner -verify -verbose -certs app-podpisany.jar` |
| własna nazwa plików podpisu, algorytmy | `-sigfile FIRMA -sigalg SHA256withRSA -digestalg SHA-256` |

Ostatni argument podpisu to **alias** klucza w magazynie. Domyślne algorytmy JDK 21: skrót
SHA-384, podpis SHA384withRSA dla klucza RSA 3072.

## Przepisy

Przepisy przygotowują dane skryptem `scripts/przygotuj-klucze-i-jar.sh`: `app.jar`, magazyn
`firma.p12` z kluczem podpisującym wystawionym przez testowe CA i `zaufane.p12` z samym
certyfikatem CA. Hasło magazynów przechodzi przez zmienną `HASLO`.

Podpis i weryfikacja z łańcuchem do zaufanego CA — tak sprawdza się JAR przed wdrożeniem:

```bash przepis
export HASLO=haslo-testowe
bash "$SKILL_DIR/scripts/przygotuj-klucze-i-jar.sh"
jarsigner -keystore firma.p12 -storepass:env HASLO -signedjar app-podpisany.jar app.jar firma
jarsigner -verify -strict -keystore zaufane.p12 -storepass:env HASLO app-podpisany.jar && echo "kod=0"
jarsigner -verify -verbose -certs app-podpisany.jar | grep -m1 'Signed by'
# oczekiwane: jar signed.
# oczekiwane: jar verified.
# oczekiwane: kod=0
# oczekiwane: Signed by "CN=Danaco Test, O=Danaco, C=PL"
```

Bez magazynu zaufanych certyfikatów łańcuch do prywatnego CA jest nieznany: zwykłe `-verify`
kończy się kodem 0 z ostrzeżeniem, a `-strict` traktuje to jako błąd (kod 4) — w kontroli CI
używaj `-strict`:

```bash przepis
export HASLO=haslo-testowe
bash "$SKILL_DIR/scripts/przygotuj-klucze-i-jar.sh"
jarsigner -keystore firma.p12 -storepass:env HASLO -signedjar app-podpisany.jar app.jar firma >/dev/null
jarsigner -verify app-podpisany.jar >/dev/null && echo "bez -strict: kod 0"
jarsigner -verify -strict app-podpisany.jar || echo "z -strict: kod $?"
# oczekiwane: bez -strict: kod 0
# oczekiwane: certificate chain is invalid
# oczekiwane: z -strict: kod 4
```

Wykrycie podmiany treści w podpisanym archiwum oraz pułapka archiwum bez podpisu, które
`-verify` „zalicza” kodem 0:

```bash przepis
export HASLO=haslo-testowe
bash "$SKILL_DIR/scripts/przygotuj-klucze-i-jar.sh"
jarsigner -keystore firma.p12 -storepass:env HASLO -signedjar app-podpisany.jar app.jar firma >/dev/null
echo 'podmieniony zasób' > komunikat.txt
jar --update --file app-podpisany.jar komunikat.txt
jarsigner -verify -strict app-podpisany.jar || echo "zmieniony: kod $?"
jarsigner -verify app.jar && echo "niepodpisany: kod 0"
# oczekiwane: digest error for komunikat.txt
# oczekiwane: zmieniony: kod 1
# oczekiwane: jar is unsigned.
# oczekiwane: niepodpisany: kod 0
```

Podpis ze znacznikiem czasu z serwera TSA (podpis zostaje ważny po wygaśnięciu certyfikatu):

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia z zewnętrznym serwerem znaczników czasu
jarsigner -keystore firma.p12 -storepass:env HASLO -tsa http://timestamp.digicert.com -signedjar app-podpisany.jar app.jar firma
```

## Pułapki

- **`jar is unsigned` to kod 0.** Kontrola musi sprawdzać tekst `jar verified.` albo używać
  `-strict` z magazynem zaufanych certyfikatów.
- **Bez `-tsa` podpis traci ważność z certyfikatem** (ostrzeżenie „not timestamped”); w wydaniach
  zawsze ze znacznikiem czasu.
- **Hasło** wyłącznie `-storepass:env ZMIENNA` albo `-storepass:file plik` (0600). Jawne
  `-storepass haslo` trafia do historii powłoki i listy procesów.
- **Magazyn kluczy** trzymaj w katalogu projektu z prawami 0600 albo w `$TMPDIR` na czas próby;
  domyślny `~/.keystore` jest niedostępny (`~` zamknięty do zapisu).
- **APK**: jarsigner daje tylko schemat v1 (JAR), odrzucany przez nowe Androidy — do APK i AAB
  służy `apksigner` z Android SDK.
- Bez `-signedjar` podpis nadpisuje plik wejściowy.

## Kiedy nie jarsigner

- Tworzenie kluczy, CSR, certyfikatów i magazynów — `keytool`.
- Podpis plików wykonywalnych Windows (`.exe`, `.msi`) — `osslsigncode`.
- Podpis dokumentów PDF i XML — narzędzia PAdES i XAdES z dziedziny dokumenty.
- Podpis i weryfikacja dowolnego pliku — `gpg`, `minisign`, `cosign`.

## Pliki paczki

- `scripts/przygotuj-klucze-i-jar.sh` — tworzy w bieżącym katalogu `app.jar`, testowe CA (`ca.p12`),
  magazyn podpisujący `firma.p12` (alias `firma`, łańcuch długości 2) i `zaufane.p12` (alias `ca`);
  hasło ze zmiennej `HASLO`. Użyj w przepisach i do prób bez prawdziwych kluczy firmy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jarsigner` · danaco-id-0735 · plik `SKILL.md`
