---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/bledy-typowe-agenta.md
temat: "Czego model zwykle nie robi albo robi źle we Flutterze: przykłady słabo i dobrze"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Po napisaniu pierwszej wersji ekranu i przed oddaniem. Każda pozycja to wada zaobserwowana lub
łatwa do wywołania; część łapie `scripts/kontrola-kodu-ui.py` (kolumna „Maszyna”).

| # | Błąd | Dlaczego zły | Dobrze | Maszyna |
|---|---|---|---|---|
| 1 | `flutter create` z licznikiem kliknięć zostawiony lub przerobiony | szablon demonstracyjny, nie produkt | `create --empty`, własna struktura `lib/motyw`, `lib/komponenty`, `lib/ekrany` | — |
| 2 | `ColorScheme.fromSeed(seedColor: Colors.blue)` bez dalszych decyzji | każda aplikacja wygląda tak samo | kolor z karty koncepcji, `copyWith` na `surface` i `primary` | `kolor-poza-tokenami` |
| 3 | `Color(0xFF…)`, `Colors.grey` w ekranach | zmiana marki to przegląd dziesiątek plików; tryb ciemny się psuje | tokeny i `Theme.of(context)` | `kolor-poza-tokenami` |
| 4 | `TextStyle(fontSize: 17)` w ekranach | skala pisma rozłazi się | `textTheme.titleMedium` | `rozmiar-pisma-wprost` |
| 5 | odstępy 5, 7, 13, 15 | brak rytmu | siatka 4: `Odstep.s/m/l` | `odstep-nie-z-siatki` |
| 6 | test złotych zrzutów bez ładowania kroju | PNG z prostokątami; fałszywy wynik przepełnień | `flutter_test_config.dart` z `FontLoader` | — |
| 7 | zrzut tylko jasny i tylko z danymi | ciemny tryb i stany pokazują inne wady | 4 warianty × 4 stany, **obejrzane** | — |
| 8 | „testy przechodzą”, bo `--update-goldens` | wzorzec odświeżony bez oglądania nie testuje niczego | wzorzec zatwierdzony po obejrzeniu | — |
| 9 | stan ładowania: `CircularProgressIndicator` na środku | skok układu, brak kształtu treści | szkielet o wymiarach wierszy | — |
| 10 | pusty ekran: „Brak danych” | użytkownik nie wie, co dalej | tytuł, zdanie, jedna akcja | — |
| 11 | błąd: `Text(e.toString())` | żargon, brak wyjścia | zdanie po ludzku + „Spróbuj ponownie” | — |
| 12 | `GestureDetector(onTap)` na wierszu | brak semantyki, cel dotyku niezdefiniowany | `InkWell` w `Semantics`, `minHeight: 48` | `dotyk-bez-semantyki` |
| 13 | `IconButton` bez `tooltip` | czytnik: „przycisk” | `tooltip: 'Usuń rachunek'` | `ikona-bez-nazwy` |
| 14 | wiersz `Row(Text, Text, Button)` bez planu na wąski ekran | `RenderFlex overflowed` przy 320 px lub skali 200% | `Wrap` lub układ pionowy (`komponenty-i-stany.md`) | test z `takeException` |
| 15 | emoji w tekście interfejsu lub jako ikony | niespójny wygląd per urządzenie | własne ikony marki | `emoji-w-tekscie` |
| 16 | nazwy z polskimi literami w kodzie (`_krój`, `kwotaZł`) | błąd kompilacji `Illegal character` | nazwy ASCII, polskie litery w tekstach | `identyfikator-nie-ascii` |
| 17 | `print` / `debugPrint` w `lib/` | śmieci w produkcji | rejestrowanie przez `dart:developer` `log` lub brak | `print-w-kodzie` |
| 18 | `flutter analyze` ignorowany, bo „info” | kod 1 w kontroli; uwagi narastają | `--no-fatal-infos` i zero ostrzeżeń | — |
| 19 | `build apk --release` z kluczem debug, oddane klientowi | nie wejdzie do Play, aktualizacji innym kluczem nie będzie | `android-wydanie.md` | — |
| 20 | jeden duży APK dla wszystkich | ok. 3× większy niż jedna architektura | AAB do sklepu, `--split-per-abi` poza | — |
| 21 | rozmiar „na oko” | brak progu = brak kontroli | `--analyze-size` i `scripts/rozmiar-apk.sh` | — |
| 22 | wersja web bez `--base-href` w podkatalogu | biała strona | `--base-href /sciezka/` | — |
| 23 | pakiet z pub.dev dodany bez sprawdzenia sieci | `pub get` wisi | `flutter pub add --offline` albo rozwiązanie bez pakietu | — |
| 24 | `withOpacity` | przestarzałe, traci precyzję | `withValues(alpha:)` | `analyze` |
| 25 | koncepcja pominięta | wynik poprawny, płaski, bez idei | `koncepcja-ekranu.md`, karta przed kodem | — |

## Przykład: wiersz listy

Słabo (typowe pierwsze podejście):

```dart
ListTile(
  leading: CircleAvatar(child: Icon(Icons.receipt)),
  title: Text(r.nazwa),
  subtitle: Text('${r.dni} dni'),
  trailing: Text('${r.kwota} zł'),
  onTap: onOplac,
)
```

Wady: ikona w kółku przy każdym wierszu (banał), kwota `187.4 zł` bez formatu, termin bez słowa
„termin” i bez wyróżnienia pilności, cały wiersz jest przyciskiem bez nazwy akcji, układ pęka przy
skali 200%.

Dobrze: `WierszRachunku` z szablonu — nazwa i status po lewej, kwota z cyframi tabelarycznymi po prawej,
osobna akcja „Opłać” z nazwą kontekstową, pilność jako tło + tekst, układ pionowy przy dużym tekście,
jeden węzeł semantyki na wiersz.

## Przed oddaniem (lista kontrolna)

- [ ] koncepcja zapisana (karta), 3 cechy i 3 banały nazwane
- [ ] `flutter analyze --no-fatal-infos` = 0 błędów i ostrzeżeń
- [ ] `python3 -I scripts/kontrola-kodu-ui.py KATALOG` = 0 uwag
- [ ] `flutter test` zielony, w tym `meetsGuideline` w obu trybach
- [ ] zrzuty 4 warianty × 4 stany **obejrzane** (arkusz), uwagi z ośmiu pytań rozwiązane
- [ ] AAB i APK zbudowane, rozmiar zmierzony i poniżej progu, podpis kluczem przesyłania sprawdzony
- [ ] raport zawiera liczby z uruchomień, nie przymiotniki

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/bledy-typowe-agenta.md`
