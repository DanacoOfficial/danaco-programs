---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/dostepnosc.md
temat: "Dostępność we Flutterze: semantyka, rozmiary celów dotyku, kontrast, skala tekstu, testy meetsGuideline"
---

# Dostępność aplikacji Flutter

## Kiedy czytać ten plik

Przy każdym ekranie przed oddaniem. Flutter rysuje własnym silnikiem, więc czytnik ekranu widzi tylko to,
co opiszesz drzewem semantyki; standardowe widżety Material robią większość sam, a pisane od zera
(`GestureDetector`, własne wiersze, ikony) — nic. Testy z `meetsGuideline` sprawdzają to maszynowo
w tym samym `flutter test`, bez emulatora (szablon: `test/dostepnosc_test.dart`).

## Cztery wytyczne w teście

```dart
final uchwyt = tester.ensureSemantics();
await tester.pumpWidget(...);
await expectLater(tester, meetsGuideline(androidTapTargetGuideline));   // co najmniej 48×48 dp
await expectLater(tester, meetsGuideline(iOSTapTargetGuideline));       // co najmniej 44×44 pt
await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));   // każdy dotykalny ma nazwę
await expectLater(tester, meetsGuideline(textContrastGuideline));       // 4,5:1 (3:1 dla dużego)
uchwyt.dispose();
```

Uruchom dla jasnego **i** ciemnego motywu. Wytyczna kontrastu liczy z prawdziwego zrzutu, więc wymaga
załadowanego kroju (`zlote-zrzuty.md`). Test przechodzi tylko dla widżetów, które widać na ekranie —
stany ładowania i błędu testuj osobno.

## Semantyka: co dodać ręcznie

| Element | Reguła | Wzorzec |
|---|---|---|
| nagłówek sekcji | `Semantics(header: true)` | pozwala skakać po nagłówkach |
| wiersz listy | jeden węzeł: `Semantics(container: true, label: 'Prąd, 187,40 zł, termin jutro')` | czytnik czyta wiersz jednym zdaniem, nie trzema fragmentami |
| przycisk z samym „Opłać” w wielu wierszach | nazwa z kontekstem: `Semantics(label: 'Opłać Prąd', excludeSemantics: true)` | 5 przycisków „Opłać” bez kontekstu to 5 identycznych poleceń |
| ikona-akcja | `IconButton(tooltip: '…')` (tooltip jest nazwą) | ikona bez nazwy to „przycisk” |
| ikona dekoracyjna | `ExcludeSemantics` lub `Icon(…, semanticLabel: null)` w węźle z opisem | czytnik pomija |
| liczba bohatera | `Semantics(label: '2 340,50 zł', excludeSemantics: true)` | czytnik nie rozbija „2 340,50” na „2”, „340”, „50” |
| stan ładowania, błąd | `Semantics(liveRegion: true, label: …)` | zmiana jest ogłaszana bez ruchu fokusu |
| obraz informacyjny | `Image(semanticLabel: …)` | dekoracyjny: `excludeFromSemantics: true` |
| `GestureDetector`/`InkWell` | zawsze `Semantics(button: true, label: …)` i cel co najmniej 48 dp | `kontrola-kodu-ui.py` zgłasza `dotyk-bez-semantyki` |

Test akcji po nazwie semantycznej (`find.bySemanticsLabel('Opłać Czynsz')`) jest jednocześnie dowodem,
że nazwa istnieje i jest unikalna.

## Rozmiary celów dotyku

- Minimum 48×48 dp, także gdy ikona ma 24: `IconButton` i przyciski motywu robią to same przez
  `minimumSize`; własne wiersze: `ConstrainedBox(minHeight: 48)`.
- Odstęp między sąsiednimi celami co najmniej 8 dp (nie przyklejaj „Opłać” do „Usuń”).
- Przycisk w wierszu listy, którego cel jest mniejszy niż 48, to najczęstsza wada; test
  `androidTapTargetGuideline` wskaże go z rozmiarem.

## Skala tekstu i ruch

- Zrzut `tekst-200` jest obowiązkowy (patrz `komponenty-i-stany.md`). Użytkownik z systemową skalą 2,0
  nie może stracić treści ani akcji.
- Nie ograniczaj skali (`TextScaler.noScaling`) „żeby ekran wyglądał jak w makiecie”. Ograniczenie do
  1,5–2,0 jest dopuszczalne tylko dla elementów o stałej geometrii (np. pasek kart na dole) i z zapisem
  decyzji.
- Animacje: respektuj `MediaQuery.disableAnimationsOf(context)`; dla powiadomień i błędów nie polegaj na
  samym kolorze (dodaj tekst lub ikonę z nazwą).

## Kolor

Informacja nigdy nie jest tylko kolorem: „pilne” to tło i tekst „termin jutro”, nie sama pomarańcza.
Zrzut w skali szarości (przepuść PNG przez `magick zrzut.png -colorspace Gray`) powinien nadal
pokazywać, które wiersze są pilne.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `labeledTapTargetGuideline` pada | dotykalny widżet bez tekstu i bez `Semantics` | `tooltip` lub `Semantics(label)` |
| `textContrastGuideline` pada na szkielecie | blok placeholderowy ma tekst-widmo | `ExcludeSemantics` na szkielecie |
| test przechodzi, a TalkBack czyta bzdury | testy sprawdzają obecność, nie jakość etykiet | sprawdź drzewo: `debugDumpSemanticsTree()` lub zrzut drzewa z emulatora (`android-emulator`) |
| wytyczna dotyku pada dla `TextButton` w `Wrap` | `tapTargetSize: shrinkWrap` w motywie | usuń lub podnieś `minimumSize` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/dostepnosc.md`
