---
skill: capacitor
danaco-id: danaco-id-1248
program: capacitor
plik: references/budowa-i-wydanie.md
temat: "APK debug i AAB release, podpis kluczem próbnym i kluczem przesyłania, wersje, pomiary czasu i rozmiaru"
---

# Budowa i wydanie

## Kiedy czytać ten plik

Przy każdej budowie pakietu. Model buduje `assembleDebug`, oddaje plik debug i pisze „gotowe do sklepu”. Sklep przyjmuje
**AAB** podpisany **kluczem przesyłania**, z nowym `versionCode`; APK debug jest podpisany kluczem debug i oznaczony jako
debuggable. Ten plik pokazuje, jak zbudować właściwy pakiet, ile to trwa i ile waży.

## Pomiary (projekt wzorcowy „Dziennik wizyt”, 11.10.2026)

Projekt: strona wzorcowa z krojem 62 KB, 5 wtyczek oficjalnych, ikony i splash jasny/ciemny. Serwer w tym czasie miał
obciążenie ok. 90 (równolegle pracowało kilku agentów), więc czasy są **górną granicą**; `--max-workers=4`, `--no-daemon`.

| Wariant | Czas | Rozmiar | Uwagi |
|---|---|---|---|
| APK debug | 194 s | 8,40 MB (pobranie ok. 6,8 MB) | pierwsza budowa na koncie, z pobraniem zależności; kod nieoptymalizowany, debuggable |
| AAB release | 274 s | 5,77 MB | plik do sklepu; telefon pobierze mniej (podział wg gęstości i języka) |
| APK release | 104 s (zależności już w pamięci) | 6,61 MB (pobranie ok. 5,3 MB) | podpisany kluczem próbnym (schemat v2; `apksigner verify` pokazuje v3: false przy minSdk 24 — to normalne dla tej konfiguracji); do instalacji u klienta, nie do sklepu |

Co waży: kod `classes*.dex` (AndroidX, Capacitor, wtyczki) ok. 14 MB nieskompresowanych w debug i 12,2 MB w AAB (release bez
zmniejszania kodu); `resources.arsc` 1,2 MB; ikony i ekrany startowe w pięciu gęstościach po ok. 54 KB na splash; strona z krojem w
`assets/public` (krój 62 KB). Pusty Capacitor bez wtyczek jest tylko nieznacznie mniejszy — koszt stały to biblioteki
AndroidX i WebView API, nie Twoja strona. Pierwsze budowy konta dłuższe; kolejne tego samego projektu 30–60 s.

## Wersje

| Pole | Gdzie | Zasada |
|---|---|---|
| `versionCode` | `android/app/build.gradle` | liczba całkowita rosnąca przy **każdym** wydaniu do sklepu (sklep odrzuci powtórzenie) |
| `versionName` | `android/app/build.gradle` | tekst dla ludzi, np. `1.2.0` |
| `applicationId` | `build.gradle` i `capacitor.config.json` | z `appId`; nie zmieniaj po publikacji |
| `targetSdk` | `android/variables.gradle` | nie niżej niż 35; wymóg sklepu rośnie co roku — sprawdź aktualny przed wydaniem |

## Podpis

Dwa różne klucze, których nie wolno mylić:

| Klucz | Do czego | Gdzie leży |
|---|---|---|
| **próbny** | prób budowy, testu skryptów, instalacji w zespole | `scripts/buduj.sh` tworzy go w `$TMPDIR` (`mktemp -d`) i usuwa po budowie; nigdy w projekcie ani paczce |
| **przesyłania** (upload key) | podpis AAB wysyłanego do Google Play (przy podpisie aplikacji przez sklep) | poza repozytorium, kopia w sejfie właściciela; hasło w zmiennej środowiskowej |

Podpis wydania wpięty w `android/app/build.gradle` czyta zmienne środowiskowe, więc w plikach nie ma haseł:

```groovy
signingConfigs {
    release {
        def plikKlucza = System.getenv("KS_PLIK")
        if (plikKlucza) {
            storeFile file(plikKlucza)
            storePassword System.getenv("KS_HASLO")
            keyAlias System.getenv("KS_ALIAS")
            keyPassword System.getenv("KS_HASLO")
        }
    }
}
buildTypes { release { signingConfig System.getenv("KS_PLIK") ? signingConfigs.release : null } }
```

Wzorzec tworzenia klucza (hasło przez zmienną, nie w poleceniu — `pass:` byłoby widoczne w liście procesów):

```bash
export KS_HASLO="$(head -c 18 /dev/urandom | od -An -tx1 | tr -d ' \n')"
keytool -genkeypair -keystore "$KS_PLIK" -alias "$KS_ALIAS" -keyalg RSA -keysize 2048 -validity 10000 \
  -dname "CN=Firma, O=Firma, C=PL" -storepass:env KS_HASLO -keypass:env KS_HASLO
```

`capacitor build android` z opcjami `--keystorepath`, `--keystorepass`, `--androidreleasetype AAB` robi to samo, ale
przekazuje hasła w argumentach (widoczne w `ps`); do prób wystarcza, do pracy z kluczem prawdziwym używaj `buduj.sh` ze
zmiennymi. Utrata klucza przesyłania blokuje aktualizacje bez procedury resetu w konsoli sklepu; przy podpisie przez sklep
traci się klucz przesyłania, nie aplikację. Skróty certyfikatu (SHA-256) zapisz w dokumentacji klienta.

## Polecenia

```bash
# jeden wariant lub wszystkie trzy, z pomiarem czasu i rozmiaru
ciezka-proba.sh $SKILL_DIR/scripts/buduj.sh KATALOG_PROJEKTU wszystko    # debug, aab, apk-release
$SKILL_DIR/scripts/buduj.sh KATALOG_PROJEKTU aab                          # sam AAB
```

`buduj.sh` wypisuje tabelę (wariant, czas, rozmiar, ścieżka). Ścieżki wyników:
`android/app/build/outputs/apk/debug/app-debug.apk`, `.../bundle/release/app-release.aab`,
`.../apk/release/app-release.apk`. Długą budowę uruchom w tle i pracuj nad czymś innym.

## Zmniejszanie pakietu (kiedy limit jest przekroczony)

Kolejność od największego efektu: (1) AAB zamiast APK dla sklepu — telefon dostaje tylko potrzebne zasoby; (2) wytnij
mapy źródeł z `webDir` (`build.sourcemap: false` w Vite); (3) obrazy w WebP/AVIF i zmniejszone do realnych rozmiarów;
(4) jeden krój zmienny zamiast kilku plików; (5) usuń niewykorzystane wtyczki (każda to kod Java w `classes*.dex`);
(6) `minifyEnabled true` i `shrinkResources true` w `release` (wymaga reguł `proguard-rules.pro` dla wtyczek — sprawdź
aplikację na urządzeniu, bo zbyt agresywne zmniejszenie psuje wywołania natywne). Rozbiór: `apkanalyzer files list`,
`apkanalyzer dex packages` (ścieżka: `kod/android/sdk/cmdline-tools/latest/bin`).

## Wydanie do sklepu

Wysyłka AAB do konsoli, opisy i zrzuty to praca poza serwerem: `fastlane` (ścieżka automatyczna z kontem usługi),
`open-screenshot-generator` (zrzuty do sklepu). Przed wysyłką: `kontrola-apk.sh --wydanie` na APK release (te same
uprawnienia i ustawienia co AAB), `bundletool validate --bundle=app-release.aab`, `versionCode` wyższy od wersji w sklepie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `references/budowa-i-wydanie.md`
