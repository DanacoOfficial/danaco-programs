---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/motyw-i-tokeny.md
temat: "Motyw Material 3, tokeny, kolor marki, tryb ciemny, pismo z krojem zmiennym"
---

# Motyw i tokeny

## Kiedy czytać ten plik

Przy zakładaniu motywu, zmianie koloru marki, dodawaniu trybu ciemnego i kroju. Wzorzec działającego
motywu leży w `assets/szablon-ekranu/lib/motyw/` (powstaje z niego `scripts/szkielet-ekranu.sh`).

## Zasada: wygląd żyje w trzech plikach

`tokeny.dart` (odstępy, promienie, rozmiary, kolory marki, rozszerzenie kolorów stanu), `motyw.dart`
(`ThemeData` dla jasnego i ciemnego) i krój w `assets/kroje/`. Ekrany i komponenty **nie zawierają**
`Color(0x…)`, `Colors.red`, `fontSize:` ani liczb odstępów spoza siatki — `scripts/kontrola-kodu-ui.py`
łapie je z numerem linii. Dzięki temu zmiana marki to zmiana jednego pliku, a tryb ciemny nie wymaga
przeglądania ekranów.

## Kolor: Material 3 z decyzją, nie z losowania

`ColorScheme.fromSeed(seedColor: marka)` daje spójną paletę tonalną, ale **jest punktem startu**.
Model zwykle zostawia wynik bez zmian i dostaje ekran „Material domyślny”. Zrób trzy rzeczy:

| Rola | Reguła | Wartość w szablonie |
|---|---|---|
| `surface` (tło) | z koncepcji, nie `#FFFFFF` ani `#121212`; ciepły papier lub zielona noc | `#F6F3EC` / `#0C1714` |
| `primary` (akcent) | jeden; w trybie ciemnym jaśniejszy ton tej samej barwy, nie ten sam kolor | `#0E5A4B` / `#7FD6BF` |
| `onSurfaceVariant` | tekst drugorzędny, nadal kontrast co najmniej 4,5:1 | `#55615D` / `#A9B8B3` |
| kolor stanu (pilne, opłacone) | `ThemeExtension`, nie `colorScheme.error` (błąd ≠ pilność) | pomarańcz tło+tekst, zieleń |

Kontrast sprawdzasz liczbą, nie okiem: w teście `meetsGuideline(textContrastGuideline)` (próg 4,5:1,
3:1 dla dużego pisma) w obu trybach; osobna para kolorów — `apca-kontrast` albo
`scripts/kontrast-tokenow.py` z paczki `shadcn` (liczy WCAG dla zmiennych CSS; dla Fluttera przepisz
pary na hex). Zmierzone pary szablonu (WCAG 2, 10.10.2026): tekst `#8A3B00` na tle stanu `#FBE7CF` 6,44:1; tekst
drugorzędny `#55615D` na `#F6F3EC` 5,82:1; akcent `#0E5A4B` na papierze 7,34:1; biały na akcencie
8,13:1; ciemny: `#7FD6BF` na `#0C1714` 10,69:1, `#A9B8B3` 8,88:1, `#FFC38A` na `#3A2614` 9,15:1.
Próg tekstu 4,5:1 (3:1 od 24 px albo 19 px pogrubionego). Każdą nową parę policz, zanim wejdzie do tokenów.

### Tryb ciemny

- Nie odwracaj kolorów. Tło ciemne ma odcień marki (zielona noc, nie czysta czerń i nie szary
  `#121212`), akcent jaśniejszy, kolory stanu osobna para (`KoloryStanu.ciemny`).
- Napis na przycisku z jasnego akcentu jest ciemny (`onPrimary`), nie biały.
- Zrzut ciemny jest obowiązkowy dla każdego stanu ekranu; błąd kontrastu pojawia się tam, gdzie jasny
  wariant wygląda dobrze.

## Pismo

- **Krój zmienny z `zasoby/kroje`** (np. `Figtree[wght].ttf`, 62 KB, ma polskie znaki) skopiuj do
  `assets/kroje/` i zadeklaruj w `pubspec.yaml` pod `flutter: fonts:`. Ciężary ustawiasz przez
  `fontVariations: [FontVariation('wght', 650)]`, a `fontWeight` zostaw jako przybliżenie dla silnika
  bez obsługi osi.
- **Skala**: nie więcej niż 8 stylów (`displayLarge` do liczby bohatera, `headlineMedium` tytuł ekranu,
  `titleLarge`/`titleMedium` sekcje i wiersze, `bodyLarge`/`bodyMedium` tekst, `labelLarge`/`labelMedium`
  przyciski i etykiety). Sąsiednie rozmiary różnią się co najmniej 1,25×; w szablonie 12/14/16/22/28/56.
- **Cyfry tabelaryczne** (`FontFeature.tabularFigures()`) dla kwot i liczników: kolumny kwot wyrównują
  się, liczba nie „tańczy” przy zmianie.
- **Odstęp liter**: duże pismo ciaśniej (−1,5 przy 56), małe etykiety odrobinę luźniej (+0,3).
- Nazwy w kodzie bez polskich liter (kompilator odrzuca `_krój`, `kwotaZł`); polskie litery tylko w
  tekstach interfejsu.

## Odstępy, promienie, cele dotyku

`Odstep` (4, 8, 16, 24, 32, 48), `Promien` (10, 16, 28), `Rozmiar.celDotyku` = 48. Dlaczego 48, a nie
44: wytyczna Androida to 48 dp, iOS 44 pt; 48 spełnia obie (`androidTapTargetGuideline`,
`iOSTapTargetGuideline`). Przyciski motywu mają `minimumSize` 48×48 i pionowy `padding` 12 — bez niego
przycisk przy skali tekstu 200% jest ściśnięty (zrzut `tekst-200` to pokazuje).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ekran ma „kolor Material domyślny” | `fromSeed` bez `copyWith` na `surface`/`primary` | role z karty koncepcji |
| `Color.withOpacity` zgłasza uwagę | przestarzałe | `color.withValues(alpha: 0.5)` |
| tryb ciemny ma te same kolory stanu | stałe kolory w komponencie | `ThemeExtension` z parą jasną i ciemną |
| napisy mają ciężar 400 mimo `FontWeight.w700` | krój zmienny bez deklaracji osi | `fontVariations` + plik w `pubspec.yaml` |
| zrzut ma prostokąty zamiast liter | test nie ładuje kroju | `test/flutter_test_config.dart` (patrz `zlote-zrzuty.md`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/motyw-i-tokeny.md`
