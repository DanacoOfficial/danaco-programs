---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/budowa-i-rozmiar.md
temat: "Budowa APK i AAB, pomiar rozmiaru z --analyze-size, budżet, odchudzanie, kolejność przed podpisem"
---

# Budowa i rozmiar wyniku

## Kiedy czytać ten plik

Przed każdą budową do ludzi i gdy pada pytanie „ile to waży”. Rozmiar nie jest cechą, którą widać na
ekranie, więc model go nie pilnuje: szablon bez jednej linii własnego kodu daje 44 MB w jednym APK.
Podpis i klucze: `android-wydanie.md`.

## Zmierzone na szablonie `rachunki` (10.10.2026, serwer pod obciążeniem)

| Wynik | Rozmiar | Czas budowy |
|---|---|---|
| `build apk --release --analyze-size --target-platform android-arm64` | 15,6 MB | 111 s |
| `build apk --release --split-per-abi`: arm64-v8a | 15,6 MB | 91 s (razem trzy pliki) |
| — armeabi-v7a | 12,8 MB | |
| — x86_64 | 17,0 MB | |
| `build appbundle --release` | 44,7 MB (plik do wysłania, nie to, co pobiera telefon) | 76 s |
| jeden APK ze wszystkimi architekturami (`build apk --release`) | ok. 44 MB (pomiar szablonu z 02.10.2026) | 67 s pierwsza budowa konta |

Rozbicie arm64 (`--analyze-size`; 1 MB = 1 000 000 bajtów, jak w wyjściu Fluttera): silnik `libflutter.so` 11,7 MB,
Dart AOT `libapp.so` 3,4 MB (symbole po rozpakowaniu: `package:flutter` 1,6 MB, kod aplikacji `package:rachunki` 11 KB),
`flutter_assets` 141 KB (krój Figtree, shadery, spis bibliotek), `classes.dex` 238 KB. Wniosek: ok. 75%
wagi to silnik, którego nie zmniejszysz; o rozmiarze aplikacji decydują zasoby i zależności.

## Który plik wysłać

| Cel | Polecenie | Dlaczego |
|---|---|---|
| Google Play | `flutter build appbundle --release` | sklep składa plik dla konkretnego telefonu (jedna architektura, jedna gęstość); użytkownik pobiera plik rzędu rozmiaru pojedynczego APK arm64 (dokładną liczbę da `bundletool`, nie szacunek) |
| instalacja u klienta, testy, dystrybucja wewnętrzna | `flutter build apk --release --split-per-abi` | trzy pliki 13–17 MB zamiast jednego 44 MB; klient bierze `arm64-v8a` (prawie wszystkie telefony od 2017) |
| szybki test na emulatorze x86_64 | `app-x86_64-release.apk` | |

Każde wydanie ma rosnący numer po plusie w `version: 1.2.0+7` i podpis tym samym kluczem co poprzednie.

## Pomiar jednym poleceniem

```text
$SKILL_DIR/scripts/rozmiar-apk.sh KATALOG_PROJEKTU 25     # budżet w MB; kod 3 przy przekroczeniu
```

Skrypt buduje APK arm64 z `--analyze-size` i wypisuje: rozmiar pliku, silnik, `libapp.so`, zasoby,
`classes.dex` i pięć największych pakietów Dart. To ciężka próba (około dwóch minut): puść ją przez
`ciezka-proba.sh` albo z `nice`. Surowe drzewo wagi zapisuje Flutter w
`$HOME/.flutter-devtools/apk-code-size-analysis_NN.json` (ścieżka jest w wyjściu budowy); otwiera je
`dart devtools --appSizeBase=PLIK`, a przy dwóch plikach z różnych wersji `--appSizeTest` pokazuje różnicę.

`--analyze-size` wymaga `--target-platform` (jednej platformy) i budowy release.

## Budżet (przyjęty próg, do zmiany przez właściciela produktu)

| Miara | Próg | Skutek przekroczenia |
|---|---|---|
| APK arm64 (`--split-per-abi`) | 25 MB | rozbicie z `rozmiar-apk.sh`, usunięcie największego pakietu lub zasobu |
| zasoby w `flutter_assets` | 5 MB | obrazy do WebP i właściwej gęstości |
| przyrost między wydaniami | 10% | porównanie `--appSizeTest` dwóch analiz |

Szablon bez własnych zasobów: 15,6 MB, czyli 10 MB zapasu na kod i zasoby.

## Odchudzanie (w kolejności opłacalności)

1. **Zasoby**: obrazy w WebP lub AVIF (`obraz`: `cwebp`, `avifenc`), jedna gęstość 2×–3× zamiast
   czterech, brak nieużywanych plików z `assets/`. Zmniejszenie obrazów daje zwykle więcej niż wszystko
   poniżej razem.
2. **Kroje**: jeden krój zmienny zamiast pięciu statycznych (szablon: 62 KB), podzbiór znaków
   (`fonttools`/`pyftsubset` z polskim zakresem) dla dużych krojów.
3. **Ikony Material**: drzewo zbędnych ikon włączone domyślnie w release (`MaterialIcons` spadło z
   1,6 MB do 1 KB w pomiarze); nie wyłączaj `--no-tree-shake-icons`.
4. **Zależności**: każdy pakiet z pub.dev sprawdź w `--analyze-size`; pakiet na jedną funkcję zastąp
   20 liniami własnego kodu.
5. **Obfuskacja i symbole**: `--obfuscate --split-debug-info=KATALOG_SYMBOLI` zmniejsza `libapp.so`
   (wynik zmierz `rozmiar-apk.sh` przed i po) i utrudnia odczyt; katalog symboli zachowaj poza repozytorium (potrzebny
   do czytania zrzutów awarii).
6. **Silnika nie ruszasz**: 11,7 MB `libflutter.so` jest stałym kosztem Fluttera. Gdy próg jest niższy
   niż 15 MB, Flutter nie jest właściwym narzędziem (`sklep-i-integracje.md`: PWA, `bubblewrap`).

## Kolejność kontroli przed oddaniem wydania

1. `flutter analyze --no-fatal-infos`, `flutter test` zielone (`bledy-typowe-agenta.md`).
2. `flutter build appbundle --release` i `build apk --release --split-per-abi`.
3. `scripts/rozmiar-apk.sh` — liczby do raportu.
4. Podpis kluczem przesyłania i `apksigner verify --print-certs` (`android-wydanie.md`).
5. Instalacja na emulatorze (`android-emulator`), zrzut ekranu z uruchomionej aplikacji, obejrzany.
6. `bundletool` — walidacja AAB i rozmiar pobrania na urządzenie (`sklep-i-integracje.md`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `--analyze-size` kończy się błędem o platformie | brak `--target-platform` | `--target-platform android-arm64` |
| plik analizy nie w katalogu projektu | Flutter zapisuje w `$HOME/.flutter-devtools` | ścieżka w ostatnich liniach wyjścia budowy |
| AAB większy niż APK | AAB zawiera wszystkie architektury; to nie rozmiar pobrania | `bundletool` liczy rozmiar na urządzenie |
| APK po `--obfuscate` nie daje czytelnych śladów awarii | brak katalogu symboli | zachowaj `--split-debug-info` |
| budowa trwa kilka minut | pierwsza budowa konta lub obciążony serwer | jedna budowa naraz, `nice -n 10` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/budowa-i-rozmiar.md`
