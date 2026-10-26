---
skill: rcodesign
danaco-id: danaco-id-0944
program: rcodesign
plik: references/notaryzacja.md
temat: "Przygotowanie do notaryzacji Apple, klucz App Store Connect, wysyłka, zszycie biletu i odczyt odrzucenia"
---
# Notaryzacja

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy podpisana aplikacja macOS ma przejść notaryzację, żeby Gatekeeper uruchamiał ją bez
ostrzeżeń. Wysyłka wymaga konta Apple Developer klienta i klucza App Store Connect API; bez nich zakończ zadanie
na podpisie i napisz w raporcie, że notaryzacja czeka na klucz klienta.

## Warunki

| Warunek | Sprawdzenie |
|---|---|
| certyfikat Developer ID wydany przez Apple | `analyze-certificate`: profil `DeveloperIdApplication`, `Signed by Apple?: true` |
| hardened runtime | `--code-signature-flags runtime` |
| znacznik czasu Apple | domyślny `--timestamp-url`, sieć |
| wszystkie zagnieżdżone binarki podpisane | `scripts/sprawdz-bundle.sh` |
| brak `get-task-allow` w uprawnieniach | pole `entitlements_plist` w `rcodesign print-signature-info` |

## Podpis z kontrolą wymagań

```bash
rcodesign sign --for-notarization --p12-file "$P12" --p12-password-file "$HASLO_PLIK" \
  --entitlements-xml-file uprawnienia.plist Aplikacja.app
```

`--for-notarization` sprawdza certyfikat przed podpisem. Zmierzone komunikaty:

| Sytuacja | Komunikat |
|---|---|
| brak certyfikatu | `--for-notarization requires use of a Developer ID signing certificate; no signing certificate was provided` |
| certyfikat samopodpisany | `Error: signing settings are not compatible with notarization` oraz `hint: use a signing certificate issued by Apple …` |

## Klucz App Store Connect

```bash
rcodesign encode-app-store-connect-api-key -o "$TMPDIR/asc.json" "$ISSUER_ID" "$KEY_ID" "$KLUCZ_P8"
rcodesign notary-submit --api-key-file "$TMPDIR/asc.json" --wait --staple Aplikacja.dmg
rcodesign notary-log --api-key-file "$TMPDIR/asc.json" ID_ZGLOSZENIA
```

Plik `.p8`, hasła i `asc.json` pochodzą z miejsc wskazanych przez klienta, mają prawa 0600 i nie trafiają do wiersza
poleceń ani do odpowiedzi; `asc.json` usuń po pracy. `notary-submit` przyjmuje `.dmg`, `.pkg` lub `.zip` z aplikacją.
Opcje `--wait` i `--max-wait-seconds` czekają na wynik, `--staple` dokleja bilet, a `rcodesign staple PLIK` robi to później.

## Typowe odrzucenia

Komunikaty pochodzą z dokumentacji Apple i z praktyki notaryzacji; nie powstały na tym serwerze (brak konta), więc
czytaj rzeczywisty wynik `notary-log`.

| Komunikat w logu | Przyczyna | Naprawa |
|---|---|---|
| The executable does not have the hardened runtime enabled | brak `runtime` | podpisz ponownie z `runtime` |
| The signature does not include a secure timestamp | podpis bez znacznika czasu | domyślny serwer Apple, sieć |
| The binary uses an SDK older than 10.9 | stara binarka lub wersja platformy | zbuduj nowszym SDK |
| The signature of the binary is invalid | zmiana pliku po podpisie lub niepodpisany zagnieżdżony plik | podpisz wszystko, `sprawdz-bundle.sh` |
| The binary is not signed with a valid Developer ID certificate | zły typ certyfikatu | Developer ID Application |

## Po notaryzacji

Bilet zszyty z aplikacją pozwala uruchomić ją offline. Sprawdzenie na Macu wykonuje klient (`spctl --assess`); na
tym serwerze możesz tylko potwierdzić podpis i obecność biletu w pakiecie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rcodesign` · danaco-id-0944 · plik `references/notaryzacja.md`
