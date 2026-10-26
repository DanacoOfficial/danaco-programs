---
skill: capacitor
danaco-id: danaco-id-1248
program: capacitor
plik: references/ikony-i-ekran-startowy.md
temat: "Ikony adaptacyjne i ekran startowy jasny i ciemny z jednego znaku: strefa bezpieczna, ikony-z-znaku.mjs, capacitor-assets"
---

# Ikony i ekran startowy z jednego źródła

## Kiedy czytać ten plik

Przy pierwszej budowie i przy każdej zmianie znaku. Model zostawia ikonę domyślną Capacitora (niebieski „X” — wygląda jak
niedokończona aplikacja i zdradza, że nikt nie obejrzał wyniku) albo wkłada logo z napisem, które na ikonie 48 dp
jest nieczytelne. `kontrola-projektu.py` rozpoznaje ikonę domyślną po skrócie pliku.

## Znak ikony: reguły, które wynikają z przeglądu galerii

Z 72 ikon aplikacji w galerii (`wzorce-przegladaj -k ikony-aplikacji`) powtarzają się trzy cechy: **jeden prosty kształt**
na jednolitym tle, **jeden lub dwa kolory**, **rozpoznawalność w rozmiarze 48 px**. Banały: gradient z odblaskiem,
napis zamiast znaku, wiele drobnych szczegółów, zdjęcie. Znak ma wynikać z tego, co aplikacja robi: znak wzorcowy
(`assets/szablon-aplikacji/ikony/znak.svg`) to oś czasu wizyt — pomarańczowy punkt „teraz” i trzy wiersze o malejącej
długości. Mówi „lista na dziś, pierwsza pozycja czeka” bez jednej litery.

Test znaku, zanim go zbudujesz w plikach: zmniejsz do 48 px (`podglad` w przeglądarce, zoom 100%) i zapytaj, czy
widać, co jest akcentem. Jeśli nie — uprość.

## Strefa bezpieczna ikony adaptacyjnej

Android 8+ składa ikonę z dwóch warstw 108×108 dp (tło i pierwszy plan) i przycina maską (koło, kwadrat z zaokrągleniem,
„łza” — zależy od producenta). Widoczna jest tylko środkowa strefa o średnicy **66 dp, czyli 61%** szerokości warstwy.

| Warstwa | Zasada |
|---|---|
| pierwszy plan | znak mieści się w kole o średnicy 61% płótna; skrypt rysuje go w polu 800 px na płótnie 1024 (znak zajmuje ok. 58%) |
| tło | jednolity kolor albo prosta grafika; **bez** elementów, które maska przetnie |
| ikona pełna (`icon-only.png`) | dla Androida 7 i starszych: tło i znak razem, znak większy (86% pola) |
| przezroczystość | pierwszy plan z przezroczystym tłem; obraz z białym tłem da białą ramkę wokół maski |

## Przepływ: jedno źródło, jedno polecenie

```bash
node $SKILL_DIR/scripts/ikony-z-znaku.mjs znak.svg assets \
  --tlo-ikony '#14130f' --znak-ikony '#f4efe6' \
  --tlo-jasne '#f4efe6' --znak-jasny '#1b1a16' \
  --tlo-ciemne '#14130f' --znak-ciemny '#f1ece0'
capacitor-assets generate --android
```

Znak SVG używa `currentColor` dla elementów neutralnych i `#e2570f` dla akcentu — skrypt podstawia kolory per wariant
(akcent jaśniejszy na ciemnym tle: `--akcent-ciemny`). Wynik w `assets/`: `icon-foreground.png`, `icon-background.png`,
`icon-only.png`, `splash.png`, `splash-dark.png` (nazwy, których oczekuje `capacitor-assets`). Plik SVG sam nie wystarcza —
program zgłasza `No assets found`, a kod wyjścia i tak jest 0 (`capacitor-assets` kończy z 0 przy błędzie; sprawdzaj
liczbę plików w `android/app/src/main/res`).

Co powstaje (sprawdzone na projekcie wzorcowym): `mipmap-*/ic_launcher*.png` we wszystkich gęstościach,
`mipmap-anydpi-v26/ic_launcher.xml` (adaptacyjna z warstwami), `drawable-port-*` i `drawable-land-*` ekranu startowego oraz
warianty `-night-` dla trybu ciemnego. Po wygenerowaniu: `capacitor sync android` i **obejrzyj** `ic_launcher.png`
(xxxhdpi) oraz `ic_launcher_foreground.png`.

## Ekran startowy

Android 12 i nowszy rysuje własny ekran startowy z ikony aplikacji na kolorze tła motywu; pełny `splash.png`
widać na starszych wersjach. Dlatego znak musi działać jako ikona w środku — i dlatego dopasuj kolor tła ekranu do
tła strony (`#f4efe6` jasny, `#14130f` ciemny): przejście ze startu do pierwszego ekranu ma być niezauważalne.
Wtyczka `@capacitor/splash-screen` ukrywa ekran, gdy WebView jest gotowy; `launchShowDuration: 0` w konfiguracji
znaczy „bez sztucznego opóźnienia”. Nie wydłużaj ekranu startowego „dla efektu” — to czas, w którym użytkownik nic nie robi.

## Ikona powiadomienia

Mała ikona w pasku powiadomień musi być **biała na przezroczystym** (system koloruje ją sam), 24 dp, wektorowa:
`res/drawable/ic_stat_icon.xml`, wskazana w `plugins.LocalNotifications.smallIcon`. Ikona kolorowa zamienia się w
biały kwadrat. `iconColor` ustawia akcent w szufladzie powiadomień.

## Ikony PWA

Strona z manifestem: `capacitor-assets generate --pwa` wpisuje ikony WebP do `manifest.json` (z `type: image/png`, który
trzeba poprawić na `image/webp` przy ścisłej walidacji). Dla zwykłej strony WWW (favicon) wybierz program `favicons`.

## iOS

Brak: `capacitor-assets generate --ios` wymaga projektu z macOS (`ios/App/App/Assets.xcassets`). Na tym serwerze
ikon iOS nie wygenerujesz; wyniki z `assets/` przenieś na komputer z Xcode.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `references/ikony-i-ekran-startowy.md`
