---
skill: bundletool
danaco-id: danaco-id-0934
program: bundletool
plik: references/aab-i-apks.md
temat: "Tryby build-apks, podpis kluczem, rozmiar pobrania, wyodrębnienie APK i poprawny układ modułu AAB"
---
# AAB i zestawy APK

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy z AAB trzeba uzyskać pliki do instalacji, podać klientowi rozmiar pobrania
albo złożyć AAB z modułów przygotowanych poza Gradle.

## Tryby `build-apks`

| Tryb | Zawartość `.apks` | Zastosowanie |
|---|---|---|
| `--mode=universal` | `universal.apk` + `toc.pb` | jeden plik działający na każdym urządzeniu; przekazanie klientowi, testy |
| domyślny | `splits/base-master*.apk` + `toc.pb` | warianty dla konfiguracji urządzeń; instalacja przez `install-apks` |

Zestaw `.apks` to archiwum zip. Uniwersalny APK wyodrębnisz `unzip -p app.apks universal.apk > app.apk`.

## Podpis

```bash
bundletool build-apks --bundle=app.aab --output=app.apks --mode=universal --overwrite \
  --ks=klucz.keystore --ks-key-alias=klucz --ks-pass=file:haslo.txt --key-pass=file:haslo.txt
```

- Bez `--ks` powstaje niepodpisany zestaw i ostrzeżenie `WARNING: The APKs won't be signed …`; kod wyjścia 0.
- Wartość hasła musi mieć prefiks `pass:` lub `file:`. Zapis `env:ZMIENNA` kończy się błędem
  `Passwords must be prefixed with "pass:" or "file:"`. Plik z hasłem utwórz `umask 077`.
- Podpisany uniwersalny APK z próby ma 8,4 KB wobec 1,6 KB niepodpisanego (certyfikat i podpis).
- Do sklepu klucz podpisu wydania trzyma Play App Signing; podpis `--ks` służy do instalacji poza sklepem.

## Rozmiar pobrania

`bundletool get-size total --apks=app.apks` wypisuje CSV `MIN,MAX` w bajtach. W trybie uniwersalnym obie
wartości są równe; w domyślnym MIN to najmniejszy, a MAX największy wariant urządzenia.
Opcje `--dimensions` i `--device-spec` zawężają obliczenie do wybranych wymiarów lub urządzenia.

## Układ modułu do `build-bundle`

Moduł bazowy to zip z `manifest/AndroidManifest.xml` w formacie proto (`aapt2 link --proto-format`),
opcjonalnie `dex/`, `res/`, `resources.pb`, `lib/`. Typowy zapis AAB dla prawdziwej aplikacji tworzy
wtyczka Android Gradle (`bundleRelease`); `scripts/probny-aab.sh` pokazuje najmniejszy poprawny moduł.

```bash
aapt2 link --proto-format -o baza-surowa.zip --manifest AndroidManifest.xml -I android.jar --min-sdk-version 24
mkdir -p rozp/manifest && (cd rozp && unzip -q ../baza-surowa.zip && mv AndroidManifest.xml manifest/ && zip -q -r ../baza.zip .)
bundletool build-bundle --modules=baza.zip --output=app.aab
```

## Kontrola przed wysłaniem do Play

1. `bundletool validate --bundle=app.aab` — bez błędów.
2. `bundletool dump manifest --bundle=app.aab` — pakiet, `versionCode` większy od wysłanego wcześniej, `targetSdkVersion` zgodny z wymaganiem sklepu.
3. `scripts/aab-na-apk.sh` — instalowalny APK z tego samego AAB do testu na urządzeniu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bundletool` · danaco-id-0934 · plik `references/aab-i-apks.md`
