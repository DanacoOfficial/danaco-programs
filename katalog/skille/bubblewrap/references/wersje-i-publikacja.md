---
skill: bubblewrap
danaco-id: danaco-id-0933
program: bubblewrap
plik: references/wersje-i-publikacja.md
temat: "Nowa wersja aplikacji, targetSdkVersion, wysyłka AAB do Google Play, ikony i grafiki sklepu"
---
# Wersje i publikacja

## Kiedy czytać ten plik

Sięgnij po ten plik przy kolejnej wersji aplikacji, przy odrzuceniu AAB przez Play albo przy
przygotowaniu ikon i grafik do wpisu sklepu.

## Nowa wersja

```bash
bubblewrap update --appVersionName 1.1.0 < /dev/null     # appVersionCode rośnie o 1
nice -n 10 timeout 1500 bubblewrap build --skipPwaValidation < /dev/null
```

Treść strony aktualizuje się bez nowej wersji aplikacji. Nowa wersja jest potrzebna tylko przy zmianie
ikony, nazwy, kolorów, zakresu adresów, uprawnień albo wymaganego `targetSdkVersion`. `update` pobiera
ikony z `iconUrl`, więc strona musi odpowiadać; przy `ECONNREFUSED` wersja w pliku nie zostaje zapisana.

## Zgodność z wymaganiami Play

- `targetSdkVersion` zbudowanej aplikacji sprawdź w `scripts/kontrola-apk.sh` (nowa budowa daje bieżący poziom, w próbie 36); próg Play sprawdź w Play Console.
- `appVersionCode` musi być większy od każdego wysłanego wcześniej.
- Wysyłasz plik `app-release-bundle.aab`; APK służy do instalacji na urządzeniu (`adb install`).

## Wysyłka

`fastlane supply` wysyła AAB do ścieżki testowej lub produkcyjnej (wymaga klucza konta usługi Google
Play klienta). Ręcznie: Play Console, Wersje, wybrana ścieżka, przesłanie AAB.

## Ikony i grafiki

```bash
magick logo.png -resize 512x512 -background '#1A2B6D' -gravity center -extent 512x512 icon-512.png
magick logo.png -resize 410x410 -background '#1A2B6D' -gravity center -extent 512x512 icon-512-maskable.png
```

Ikona maskowalna ma logo w ok. 80% pola (410 z 512 px), a tło sięgające krawędzi, bo launcher przytnie ją do koła
lub zaokrąglonego kwadratu. Wpis sklepu wymaga ikony 512 × 512 i grafiki funkcji 1024 × 500.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bubblewrap` · danaco-id-0933 · plik `references/wersje-i-publikacja.md`
