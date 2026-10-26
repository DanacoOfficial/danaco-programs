---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/zlote-zrzuty.md
temat: "Złote zrzuty jako ocena wyglądu: ładowanie kroju, warianty, oglądanie PNG, regresja"
---

# Złote zrzuty: test, który pokazuje wygląd

## Kiedy czytać ten plik

Zawsze, gdy ekran Fluttera ma być oceniony wzrokiem lub chroniony przed regresją. `matchesGoldenFile`
zapisuje PNG widżetu bez emulatora i telefonu; na serwerze bez urządzeń to jedyny sposób, by **zobaczyć**
ekran (obejrzeć PNG narzędziem Read), a przy okazji dostać test regresji.

## Pułapka numer jeden: prostokąty zamiast liter

Domyślnie `flutter test` rysuje **każdy krój** jako prostokąty (krój Ahem). Zmierzone 10.10.2026 na
szablonie: zrzut z prostokątami nie pokazuje żadnej cechy wyglądu (krój, ciężar, kolor liter), a
szerokości tekstu są inne niż na telefonie, więc liczby przepełnień nie dają się zaufać. Samo wpisanie kroju w `pubspec.yaml` **nie**
wystarcza. Ładujesz go w `test/flutter_test_config.dart` (wykonuje się przed każdym plikiem testów):

```dart
Future<void> testExecutable(FutureOr<void> Function() testMain) async {
  TestWidgetsFlutterBinding.ensureInitialized();
  final dane = File('assets/kroje/Figtree.ttf').readAsBytesSync();
  final ladowarka = FontLoader('Figtree')..addFont(Future.value(ByteData.sublistView(dane)));
  await ladowarka.load();
  await testMain();
}
```

Ścieżka jest względna do katalogu projektu (tam `flutter test` ustawia katalog roboczy). Dla kilku
krojów powtórz `FontLoader` na rodzinę. Ikon Material szablon nie używa; gdy ekran je ma, obejrzyj zrzut pod kątem prostokątów w miejscu ikon
i w razie potrzeby wczytaj `MaterialIcons-Regular.otf` tym samym `FontLoader` (plik leży w
`/danaco-nexus/danaco-programs/code/flutter/bin/cache/artifacts/material_fonts/`).

## Zestaw wariantów (szablon `test/pomoc/zrzut.dart`)

| Wariant | Co wykrywa |
|---|---|
| `jasny` 390×844 | punkt odniesienia |
| `ciemny` | kontrast, kolory stanu, napis na przycisku |
| `tekst-200` (skala 2,0) | przepełnienia, ścisk przycisków, łamanie tytułów |
| `waski-320` 320×640 | najmniejsze telefony, zawijanie wierszy |
| `tablet` 834×1112 | maksymalna szerokość treści, puste boki |

Stany `ladowanie`, `pusty`, `blad` rysujesz co najmniej w jasnym i ciemnym. 11 zrzutów powstaje w
kilka sekund (`+14: All tests passed` w 4 s na szablonie). Gęstość pikseli 2,0 daje PNG 780×1688:
na tyle ostry, żeby ocenić odstępy, i na tyle mały, by Read go nie zmniejszył do nieczytelności.

## Obiegi

```text
$SKILL_DIR/scripts/zrzuty-zlote.sh KATALOG            # odświeża wzorce, wypisuje ścieżki PNG
python-ocena $SKILL_DIR/scripts/arkusz-zrzutow.py KATALOG/test/zlote arkusz.png --wys 600   # jeden obraz do obejrzenia
```

Po zatwierdzeniu wyglądu: `flutter test` bez `--update-goldens` porównuje piksel w piksel i pada przy
zmianie. Zrzuty zależą od silnika i systemu: trzymaj wzorce wygenerowane w tym samym środowisku, w
którym uruchamia je CI (ten sam serwer), i nie porównuj między maszynami. Przy świadomej zmianie wyglądu
odśwież wzorce (`--update-goldens`), **obejrzyj** i dopiero commituj; odświeżanie „żeby test przeszedł”
bez oglądania to obejście kontroli.

## Osiem pytań do zrzutu (odpowiedz na piśmie, po jednym zdaniu)

1. Co oko widzi pierwsze i czy to jest to, co miało być (jedna liczba lub obraz bohatera)?
2. Czy hierarchia pisma jest czytelna bez czytania treści (kroki co najmniej 1,25×)?
3. Czy odstępy mają rytm z jednej jednostki (4/8/16/24) i czy powiązane elementy są bliżej niż niepowiązane?
4. Czy kolor ma funkcję (akcent tylko na akcji głównej i liczbie bohatera; kolor stanu tylko dla stanu)?
5. Czy coś jest obcięte, nachodzi albo przykleja się do krawędzi (zwłaszcza `waski-320`, `tekst-200`)?
6. Czy kolumny wartości wyrównują się między wierszami także przy braku elementu (np. brak przycisku)?
7. Czy ekran ma charakter z koncepcji, czy mógłby należeć do dowolnej aplikacji?
8. Czy puste miejsce jest świadome (oddech), czy to dziura po brakującej treści?

Wszystkie wady, które wyłapało oglądanie szablonu (10.10.2026): szkielet ładowania z kółkami, których
treść nie ma; kwoty „skaczące” w prawo w wierszu bez przycisku; przycisk ściśnięty przy skali 200%;
przepełnienie wiersza na 320 px przy skali 1,0 (pomiar na prostokątach podawał inne liczby). Żadna z nich nie
ujawniała się przy samej kompilacji.

## Pomiar maszynowy zrzutu

`python-ocena` ma `scripts/ocena-ekranu.py --rodzaj aplikacja zrzut.png` (kontrast, kolory, oddech,
krawędzie). Wynik na zrzutach szablonu: `oddech` 0,77 dla ekranu z danymi (bez uwag), 0,90 dla stanu
pustego z uwagą `pustka` — to uwaga do rozstrzygnięcia wzrokiem: ekran pusty ma z natury mało treści,
ale dolne 55% ekranu bez niczego jest słabe; wyśrodkuj treść stanu pustego w pionie albo dodaj
ilustrację własną. Próg i sens miar: `python-ocena/references/progi.md`. Model oceny estetyki zdjęć
(`ocena-estetyki`) nie nadaje się do ekranów aplikacji.

## Dostępność w tym samym obiegu

Testy `meetsGuideline` (`dostepnosc.md`) uruchamiają się w tym samym `flutter test`; zrzut nie
zastępuje ich, a one nie zastępują zrzutu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zrzut z prostokątami | krój niezaładowany | `flutter_test_config.dart` jak wyżej |
| `Test failed. See: …/failures/…_masterImage.png` | wzorca brak lub wygląd się zmienił | obejrzyj `testImage` i `isolatedDiff`, odśwież wzorzec świadomie |
| ścieżka wzorca ląduje w katalogu projektu zamiast `test/zlote/` | `matchesGoldenFile('../zlote/…')` liczone od pliku testu | ścieżka względna do **pliku testu**: `'zlote/nazwa.png'` |
| `pumpAndSettle` timeout | animacja nieskończona | `pump()` |
| PNG różni się między uruchomieniami | czas lub losowość w widżecie (data, animacja) | wstrzyknij stałą datę, zatrzymaj animację |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/zlote-zrzuty.md`
