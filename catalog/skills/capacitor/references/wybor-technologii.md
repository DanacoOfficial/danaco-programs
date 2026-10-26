---
skill: capacitor
danaco-id: danaco-id-1248
program: capacitor
plik: references/wybor-technologii.md
temat: "Capacitor, expo-nowy, flutter czy PWA przez bubblewrap: decyzja z pomiarów i z pytań o aplikację"
---

# Wybór technologii: kiedy Capacitor

## Kiedy czytać ten plik

Zanim założysz `android/`. Model zwykle wybiera narzędzie z nazwy zlecenia („aplikacja mobilna” to Flutter albo
React Native), a nie z tego, co klient już ma. Zła decyzja kosztuje tydzień: przepisanie interfejsu, który już działa,
albo odwrotnie — WebView tam, gdzie klient oczekuje natywnego ruchu palca.

## Pięć pytań, w tej kolejności

1. **Czy interfejs już istnieje jako strona (Vite, React, Vue, Svelte, statyczny HTML)?** Tak: Capacitor albo
   Bubblewrap. Nie: pytania 3–5.
2. **Czy aplikacja musi działać bez sieci i sięgać do urządzenia (aparat, pliki, powiadomienia lokalne)?**
   Tak: Capacitor (strona leży w pakiecie, wtyczki dają API urządzenia). Nie, wystarczy to, co umie przeglądarka,
   a strona to PWA pod publicznym HTTPS: `bubblewrap` (Trusted Web Activity, ok. 0,9 MB, aplikacja ładuje
   stronę z sieci, aktualizacje bez nowej wersji w sklepie).
3. **Czy ekran ma listy tysięcy wierszy, gesty z fizyką, własne animacje 60 fps, mapy, wideo na żywo?**
   Tak: WebView będzie najsłabszym ogniwem — `flutter` albo `expo-nowy`. Capacitor wytrzymuje formularze,
   listy do kilkuset wierszy, panele, dashboardy, sklepy.
4. **Czy potrzebny iOS?** Capacitor iOS wymaga macOS i Xcode; tego serwera nie ma. Nowa aplikacja na oba systemy:
   `expo-nowy` + `eas` (budowa iOS w chmurze Expo). Capacitor na tym serwerze kończy się na Androidzie.
5. **Czy zespół klienta pisze w TypeScript/React?** Tak: Capacitor (ten sam kod) lub `expo-nowy` (React Native,
   inny zestaw komponentów). Nie: `flutter` (Dart) — przepisanie ekranów i tak będzie konieczne.

## Zmierzone różnice (Android, ten serwer, 11.10.2026)

| Wariant | Rozmiar pustej aplikacji | Co dostajesz | Ukryty koszt |
|---|---|---|---|
| Capacitor 8 (APK release, bez wtyczek wizualnych) | patrz `budowa-i-wydanie.md`, tabela pomiarów | ten sam kod co strona, API urządzenia przez wtyczki | wydajność ogranicza WebView; wygląd trzeba dopracować pod telefon (`wyglad-w-aplikacji.md`) |
| Bubblewrap (TWA) | ok. 0,9 MB | strona z sieci w pełnym ekranie, bez własnego kodu natywnego | wymaga publicznego HTTPS, `assetlinks.json` i sieci; bez wtyczek |
| Flutter 3.47 (APK arm64) | ok. 15,6 MB (silnik 11,7 MB) | własny silnik graficzny, jednakowy wygląd | cały interfejs od zera w Dart |
| Expo SDK 57 | zob. paczkę `expo-nowy` | React Native, iOS przez `eas` | inny model komponentów niż strona |

Rozmiar pustej aplikacji nie rozstrzyga — rozstrzyga pytanie 1. Przepisywanie działającego interfejsu to koszt
rzędu tygodni; dołożenie Capacitora do strony to godziny.

## Typowe sytuacje

| Zlecenie | Wybór | Uzasadnienie |
|---|---|---|
| „Zrób z naszego panelu (React, Vite) aplikację na Androida z aparatem” | **Capacitor** | gotowy interfejs, aparat przez `@capacitor/camera` |
| „Wrzućmy naszą PWA do Google Play”, strona działa pod HTTPS | **Bubblewrap**, nie Capacitor | TWA nie kopiuje plików; mniej do utrzymania |
| „PWA do Google Play, ale offline i z powiadomieniami o godzinie” | **Capacitor** | pliki w pakiecie, powiadomienia lokalne |
| „Nowa aplikacja od zera, Android i iPhone” | **expo-nowy** + `eas` | iOS niedostępny z Capacitora na tym serwerze |
| „Aplikacja z własnym, bardzo animowanym interfejsem” | **flutter** | WebView nie da stałych 60 fps |
| „Strona treściowa z SEO” | żadna z nich | `hugo`, `zola`, `astro-nowy` — aplikacja nie pomaga w SEO |

## Granice zakresu

Capacitor to powłoka: nie buduje strony (to `vite` albo inny budowniczy), nie robi ikon (`capacitor-assets`,
w tej paczce opakowane skryptem `ikony-z-znaku.mjs`), nie podpisuje (Gradle z kluczem), nie publikuje
(`fastlane`, ręcznie w konsoli sklepu). Kontrola gotowego pakietu: `adb` (aapt2, apksigner), `bundletool` dla AAB.
Test na urządzeniu: `android-emulator` albo telefon przez `adb`; bez nich zostaje podgląd w przeglądarce
(`kontrola-wyniku.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `references/wybor-technologii.md`
