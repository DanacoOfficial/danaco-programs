---
name: bubblewrap
description: "Bubblewrap CLI 1.25 (Google) pakuje PWA jako aplikację Android w Trusted Web Activity: projekt Gradle z twa-manifest.json, podpisany APK i pakiet AAB do Google Play, plik Digital Asset Links (assetlinks.json), wszystko bez interakcji. Używaj zawsze, gdy ze strony lub PWA ma powstać aplikacja na Sklep Play, przy TWA, assetlinks.json, pasku adresu, który nie znika w aplikacji, i przy nowej wersji takiej aplikacji. Aplikacje z kodem natywnym to flutter, a sama PWA bez sklepu nie potrzebuje opakowania."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0933
  program: bubblewrap
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "1.25.0"
---

# bubblewrap

Trusted Web Activity (TWA) otwiera stronę w Chrome na pełnym ekranie, bez paska adresu, wewnątrz
zwykłej aplikacji ze Sklepu Play. Aplikacja jest cienką skorupą (ok. 0,9 MB), a treść oraz logika zostają
na stronie, więc zmiany w serwisie trafiają do użytkowników bez nowej wersji w sklepie. O wyniku decydują trzy rzeczy: poprawna PWA, plik Digital Asset Links zgodny z kluczem
podpisu i hasła podane bez interakcji. Reszta to mechanika, którą automatyzują skrypty paczki.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `bubblewrap` 1.25.0, własny JDK 17 i SDK Androida w nakładce; nie nadpisuj `JAVA_HOME` |
| `bubblewrap doctor` | `Your jdkpath and androidSdkPath are valid.` (0,2 s) — pierwszy krok |
| budowa | `update` 0,7 s, `build` 20 s przy ciepłym Gradle (pierwszy raz do ok. 80 s) |
| pamięć Gradle | `/danaco-nexus/danaco-cache/konta/<konto>/gradle`; konfiguracja w pamięci konta, nie w `~` |
| narzędzia SDK | `/danaco-nexus/danaco-programs/kod/android/sdk/build-tools/36.0.0/` (`apksigner`, `aapt2`, `zipalign`) |
| `--help` po podkomendzie | podkomendy z `--help` **wykonują** operację; pomoc daje samo `bubblewrap --help` |
| interakcja | `init` jest interaktywne, więc nie używaj go; `< /dev/null` przy każdym wywołaniu |

## Kiedy TWA ma sens

| Potrzeba | Wybór |
|---|---|
| klient ma działającą PWA i chce obecności w Sklepie Play | bubblewrap |
| natywne API (Bluetooth, NFC, praca w tle) | flutter albo natywny Kotlin |
| aplikacja desktopowa z tej samej strony | tauri |
| strona nie jest jeszcze PWA | najpierw manifest i service worker w projekcie strony |

Uruchamiaj ciężką budowę z niskim priorytetem (`nice -n 10`) i tylko jedną naraz, bo Gradle zajmuje
procesor serwera. Hasła i magazyn kluczy przechowuj wyłącznie w miejscach wskazanych przez właściciela.

## Droga od PWA do AAB

1. Sprawdź PWA (`references/kontrola-pwa.md`): manifest, ikona 512 px, HTTPS, service worker.
2. Wygeneruj `twa-manifest.json` z manifestu PWA: `scripts/twa-z-manifestu.sh`.
3. Utwórz klucz podpisu aplikacji (`keytool`) i trzymaj go poza repozytorium (`references/podpis-i-assetlinks.md`).
4. `bubblewrap update --skipVersionUpgrade < /dev/null`, potem `bubblewrap build --skipPwaValidation < /dev/null` z hasłami w zmiennych.
5. Sprawdź wynik: `scripts/kontrola-apk.sh app-release-signed.apk`.
6. Opublikuj `assetlinks.json` na domenie PWA z odciskami obu kluczy (klucza przesyłania i Play App Signing).
7. Wyślij AAB do Play (`references/wersje-i-publikacja.md`).

## Przepisy

### Diagnoza środowiska

```bash przepis
bubblewrap doctor < /dev/null 2>&1 | grep -o 'Your jdkpath and androidSdkPath are valid'
# oczekiwane: Your jdkpath and androidSdkPath are valid
```

### Od manifestu PWA do podpisanego APK i AAB

Skrypt stawia lokalną PWA, tworzy klucz tymczasowy, generuje `twa-manifest.json`, wykonuje `update` i
`build`; ten sam przebieg zastosujesz do strony klienta, podmieniając adres manifestu w
`scripts/twa-z-manifestu.sh`.

```bash przepis
# limit: 600
bash "$SKILL_DIR/scripts/proba-twa.sh" pl.danaco.proba.twa "$PWD/proba"
# oczekiwane: Project updated successfully
# oczekiwane: Generated Android APK
# oczekiwane: Generated Android App Bundle
# oczekiwane: app-release-bundle.aab
```

### Kontrola podpisanej aplikacji

```bash przepis
# limit: 600
bash "$SKILL_DIR/scripts/proba-twa.sh" pl.danaco.kontrola.twa "$PWD/proba" > /dev/null
bash "$SKILL_DIR/scripts/kontrola-apk.sh" "$PWD/proba/projekt/app-release-signed.apk"
# oczekiwane: pakiet: pl.danaco.kontrola.twa
# oczekiwane: podpis: zgodny
# oczekiwane: sha256 certyfikatu:
```

Raport podaje też odcisk z dwukropkami, gotowy do `bubblewrap fingerprint add`, oraz ostrzeżenie, gdy
APK ma pustą nazwę wersji.

### Plik Digital Asset Links z odcisku

```bash przepis
# limit: 300
mkdir -p proj && cd proj
cat > twa-manifest.json <<'EOF'
{"packageId":"pl.danaco.demo.twa","host":"demo.example.pl","name":"Demo","launcherName":"Demo","display":"standalone","themeColor":"#1A2B6D","navigationColor":"#1A2B6D","backgroundColor":"#FFFFFF","startUrl":"/","iconUrl":"https://demo.example.pl/icon-512.png","signingKey":{"path":"/tmp/nie-uzywany.keystore","alias":"klucz"},"appVersionCode":1,"appVersion":"1.0.0","fallbackType":"customtabs","fullScopeUrl":"https://demo.example.pl/","minSdkVersion":23,"webManifestUrl":"https://demo.example.pl/manifest.json"}
EOF
bubblewrap fingerprint add 3F:81:8C:B9:8D:80:1F:89:1A:B8:49:03:AE:E1:BD:6F:16:FD:5A:3D:91:26:4B:28:8E:7E:8B:8C:A9:5D:8E:68 < /dev/null > /dev/null 2>&1
jq -r '.[0].target.package_name, (.[0].target.sha256_cert_fingerprints | length)' assetlinks.json
# oczekiwane: pl.danaco.demo.twa
# oczekiwane: 1
```

`fingerprint add` dopisuje odcisk SHA-256 do `twa-manifest.json` i od razu zapisuje `assetlinks.json`; plik
publikujesz na `https://DOMENA/.well-known/assetlinks.json`. Drugi odcisk (klucz Play App Signing) dodajesz
tym samym poleceniem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pasek adresu widoczny w aplikacji | brak lub niezgodny `assetlinks.json` (tylko klucz przesyłania, a Play podpisuje swoim) | odciski obu kluczy, `references/podpis-i-assetlinks.md` |
| `build` pyta o aktualizację projektu | manifest zmieniony po ostatnim `update` | `update --skipVersionUpgrade` |
| proces zawieszony | brak `< /dev/null` albo brak haseł w zmiennych | zmienne `BUBBLEWRAP_KEYSTORE_PASSWORD`, `BUBBLEWRAP_KEY_PASSWORD` |
| APK ma `versionName=''` | w pliku jest `appVersionName` zamiast `appVersion` | pole `appVersion` |
| `update` kończy się `ECONNREFUSED` | ikony pobierane z `iconUrl` przy każdym `update` | strona musi odpowiadać |
| `validate` daje `429` | zdalne API PageSpeed | `--skipPwaValidation`, kontrola z `references/kontrola-pwa.md` |
| Gradle odrzuca JDK | zmieniony `JAVA_HOME` | nie zmieniaj zmiennych nakładki |
| `yes \| bubblewrap init` obciąża procesor | odpowiedzi wpadają w pola kreatora | nie używaj `init` |
| Play odrzuca AAB | zbyt niski `targetSdkVersion` lub powtórzony `appVersionCode` | `update --appVersionName` i aktualna wersja programu |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/twa-manifest.md` | znaczenie pól `twa-manifest.json`, wartości zalecane, pełny wzór |
| `references/podpis-i-assetlinks.md` | klucz podpisu, Play App Signing, odciski i publikacja assetlinks |
| `references/wersje-i-publikacja.md` | nowa wersja, `targetSdkVersion`, wysyłka AAB, ikony i grafiki sklepu |
| `references/kontrola-pwa.md` | ocena PWA przed opakowaniem, Lighthouse bez kategorii PWA, test offline |
| `scripts/twa-z-manifestu.sh` | `twa-manifest.json` z manifestu PWA bez kreatora |
| `scripts/kontrola-apk.sh` | raport z APK: pakiet, wersja, SDK, nazwa, certyfikat i odcisk |
| `scripts/proba-twa.sh` | próbna budowa od zera na lokalnej PWA: sprawdza całą drogę i środowisko |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bubblewrap` · danaco-id-0933 · plik `SKILL.md`
