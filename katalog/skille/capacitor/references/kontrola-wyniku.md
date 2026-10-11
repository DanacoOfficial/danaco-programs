---
skill: capacitor
danaco-id: danaco-id-1248
program: capacitor
plik: references/kontrola-wyniku.md
temat: "Kontrola wyniku: podgląd Playwright w szerokości telefonu, kontrola projektu, aapt2, apkanalyzer, bundletool, emulator, progi"
---

# Kontrola wyniku

## Kiedy czytać ten plik

Po każdej zmianie wyglądu (podgląd) i przed oddaniem pakietu (kontrola pakietu). Zasada: **nic, czego nie zmierzono i
nie obejrzano, nie jest sprawdzone**. Model chętnie pisze „aplikacja wygląda dobrze” po udanej budowie; budowa nie mówi nic
o wyglądzie, uprawnieniach ani o tym, czy w pakiecie jest aktualna strona.

## Cztery warstwy kontroli

| Warstwa | Narzędzie | Co wykrywa | Kiedy |
|---|---|---|---|
| 1. projekt | `scripts/kontrola-projektu.py KATALOG [--wydanie]` | zły `appId`, brak `index.html`, niezgodne wersje `@capacitor/*`, `server.url`, `viewport-fit=cover` bez `env()`, `http://` w stronie, ikona domyślna, klucz w projekcie | przed budową |
| 2. wygląd | `scripts/podglad-telefonu.mjs KATALOG_WEB` | poziome przewijanie, cele dotyku poniżej 48 px, pismo poniżej 12 px, kontrast poniżej 4,5:1 (3:1 dla dużego), treść pod paskiem stanu, element pod paskiem gestów, dolny pasek zasłaniający treść, błędy konsoli i nieudane żądania | po każdej zmianie wyglądu |
| 3. pakiet | `scripts/kontrola-apk.sh app.apk [--wydanie]` | wersje SDK, uprawnienia spoza listy, `debuggable`, ruch jawny, brak strony w pakiecie, rozmiar | po budowie |
| 4. urządzenie | emulator albo telefon | aparat, zgody, zapis pliku, paski, klawiatura | gdy dostępne; inaczej zapis w raporcie |

## Podgląd w szerokości telefonu (warstwa 2)

```bash
node $SKILL_DIR/scripts/podglad-telefonu.mjs www --wyniki podglad
```

Skrypt serwuje katalog, otwiera go w Chromium jako telefon (dotyk, `isMobile`, skala 2) w trzech rozmiarach: 360×740
(mały), 390×844 (średni), 412×915 (duży), w trybie jasnym i ciemnym, ze zmiennymi `--safe-area-inset-top/bottom`
ustawionymi jak na telefonie z paskiem stanu i gestów (28/16, 47/24, 36/20 px). Zapisuje `podglad/<telefon>-<tryb>.png`
i **`podglad/arkusz.png`** (sześć widoków obok siebie). Kod wyjścia 1, gdy są usterki.

**Obejrzenie arkusza jest obowiązkowe** (narzędzie Read na `arkusz.png`, potem na pojedynczy zrzut, jeśli coś budzi
wątpliwość). Pytania do obrazu, na które liczby nie odpowiedzą:

1. Czy w trzy sekundy wiadomo, co jest najważniejsze i co zrobić? (hierarchia: nagłówek wyraźnie większy od reszty)
2. Czy tryb ciemny jest zaprojektowany, a nie odwrócony? (akcent jaśniejszy, tło ciepła ciemność, nie czerń)
3. Czy elementy się stykają lub nachodzą (kropki osi, ikony, etykiety)? Liczby tego nie wykryją.
4. Czy odstępy mają rytm (4/8 px), a akcent jest w jednym miejscu?
5. Czy tekst jest polski, konkretny, bez zastępczego?
6. Czy na małym telefonie (360 px) nic nie jest ściśnięte, a na dużym nie zostaje pusty pas?

Podgląd nie pokaże: prawdziwych pasków systemowych (są symulowane jako odstępy), klawiatury, wtyczek natywnych (w
przeglądarce `Capacitor.isNativePlatform()` jest fałszem, więc aplikacja pokazuje komunikaty zastępcze), czcionek
systemowych Androida ani wydajności WebView. Napisz to w raporcie.

## Kontrola pakietu (warstwa 3)

```bash
$SKILL_DIR/scripts/kontrola-apk.sh app-release.apk --wydanie --dozwolone INTERNET,POST_NOTIFICATIONS,RECEIVE_BOOT_COMPLETED,WAKE_LOCK
```

Odczyt: `aapt2 dump badging` (pakiet, `versionCode`, SDK, uprawnienia), `apkanalyzer manifest print` (flagi aplikacji),
`apkanalyzer apk download-size` (szacowany rozmiar pobrania), listing archiwum (strona, największe pozycje). Wzorcowy
wynik dla projektu „Dziennik wizyt” (APK debug):

```
pakiet:   pl.danaco.dziennik  kod 1  wersja 1.0
sdk:      minSdk 24, targetSdk 36
uprawnienia: INTERNET pl.danaco.dziennik.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION POST_NOTIFICATIONS RECEIVE_BOOT_COMPLETED WAKE_LOCK
strona:   assets/public/index.html w pakiecie
rozmiar:  8.40 MB, pobranie ok. 6.83 MB, limit kontroli 12 MB
```

Uprawnienie `<appId>.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` jest wewnętrzne dla AndroidX (nie wymaga uzasadnienia).
Brak `SCHEDULE_EXACT_ALARM` potwierdza, że usunięcie w manifeście zadziałało.

| Próg | Wartość | Powód |
|---|---|---|
| `targetSdk` | co najmniej 35 | sklep odrzuca aktualizacje z niższym docelowym SDK; Capacitor 8 daje 36 |
| uprawnienia | tylko z listy dozwolonych | każde ponad potrzebę wydłuża recenzję i obniża zaufanie |
| `debuggable` | brak w wydaniu | pakiet debug pozwala podglądać aplikację z zewnątrz |
| rozmiar APK release | do 12 MB bez dużych zasobów | aplikacja wzorcowa ma w release 5,8 MB (AAB); powyżej 12 MB szukaj dużych zasobów strony |
| mapy źródeł (`.map`) w `assets/public` | 0 | ujawniają źródła i dokładają rozmiar |

AAB: `bundletool validate --bundle=app-release.aab` (kod 0), `bundletool dump manifest --bundle=app-release.aab`
(uprawnienia i SDK jak w APK), podpis w `META-INF/*.RSA`. Podpis APK: `apksigner verify -v --print-certs app.apk`
(program `adb`): certyfikat spoza `CN=Android Debug`, schematy v2 i v3.

## Emulator i urządzenie (warstwa 4)

Serwer nie ma telefonu i KVM. Droga do ekranu aplikacji: strefa `android-emulator` (jednorazowe urządzenie Android 15 ze
strefy środowisk), instalacja APK, zrzut ekranu, drzewo interfejsu i logcat; polecenia opisuje paczka programu `android-emulator`.
Gdy emulator jest dostępny, sprawdź: start aplikacji i ekran startowy w obu trybach, zgodę i zdjęcie z aparatu, zapis
pliku, przycisk wstecz na drugim ekranie, klawiaturę przy polu na dole ekranu, obrót ekranu. Gdy nie jest — w raporcie
wymień te punkty jako niesprawdzone.

## Raport kontroli

W raporcie końcowym: tabela pomiarów z `buduj.sh`, wynik `kontrola-projektu.py` i `kontrola-apk.sh`, liczba usterek
z podglądu przed i po poprawkach, ścieżka arkusza obejrzanego, lista tego, czego nie sprawdzono.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `references/kontrola-wyniku.md`
