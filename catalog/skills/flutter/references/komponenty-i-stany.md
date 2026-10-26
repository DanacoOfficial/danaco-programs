---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/komponenty-i-stany.md
temat: "Komponenty Flutter i cztery stany ekranu: dane, ładowanie, pusty, błąd; układ odporny na skalę tekstu"
---

# Komponenty i stany ekranu

## Kiedy czytać ten plik

Przy budowie ekranu i komponentów. Wzorzec w `assets/szablon-ekranu/lib/ekrany/pulpit.dart`,
`lib/komponenty/`. Błąd typowy: ekran rysuje tylko stan z danymi; ładowanie to wirujące kółko, pusty
to biała plansza, błąd to czerwony tekst z wyjątkiem.

## Ekran jako czysta funkcja stanu

```dart
sealed class StanPulpitu { const StanPulpitu(); }
class PulpitLadowanie extends StanPulpitu { ... }
class PulpitPusty extends StanPulpitu { ... }
class PulpitBlad extends StanPulpitu { final String komunikat; ... }
class PulpitDane extends StanPulpitu { ... }
// widżet: switch (stan) { PulpitLadowanie() => ..., PulpitDane(:final rachunki) => ... }
```

Dlaczego: ekran dostaje gotowy stan z zewnątrz i nie wie, skąd pochodzą dane, więc test i złoty zrzut
ustawiają każdy stan jednym wierszem, a kompilator wymusza obsługę wszystkich czterech (`switch` na
`sealed` bez gałęzi domyślnej). Logika pobierania danych jest osobno i ma testy jednostkowe.

## Cztery stany: co każdy ma pokazywać

| Stan | Zawartość | Wada typowa |
|---|---|---|
| dane | liczba/obraz bohatera, akcja główna, lista | wszystko równorzędne |
| ładowanie | **szkielet o kształcie treści** (te same wysokości wierszy), `Semantics(liveRegion, label: 'Wczytuję …')` | kółko pośrodku pustego ekranu; szkielet z kółkami, których treść nie ma |
| pusty | tytuł mówiący, co będzie, zdanie dlaczego, **jedna akcja** prowadząca do pierwszej treści | „Brak danych” bez drogi dalej |
| błąd | co się stało po ludzku, co zrobić, przycisk „Spróbuj ponownie” | `e.toString()` na ekranie |

Teksty błędów piszesz dla użytkownika („Brak połączenia z siecią. Sprawdź internet i spróbuj jeszcze
raz.”), a szczegóły techniczne idą do dziennika. Animację szkieletu (pulsowanie) dodaj dopiero po
zatwierdzeniu statycznego kształtu; w testach wyłączaj animacje, bo `pumpAndSettle` na animacji
nieskończonej nigdy się nie kończy.

## Układ odporny na skalę tekstu i wąski ekran

Użytkownicy z powiększonym pismem mają skalę 1,3–2,0. Ekran, który się tego nie spodziewa, ucina
napisy albo zgłasza `RenderFlex overflowed`. Zasady, sprawdzone zrzutami `tekst-200` i `waski-320`:

- Wiersz z nazwą, kwotą i przyciskiem przełącz na układ pionowy, gdy
  `MediaQuery.textScalerOf(context).scale(1) > 1.3` **albo** `MediaQuery.sizeOf(context).width < 360`
  (`WierszRachunku`). Samo `Expanded` nie wystarcza: kwota i przycisk nie zwężają się.
- Liczbę bohatera owiń w `FittedBox(fit: BoxFit.scaleDown)`; tytuły niech się łamią (bez `maxLines: 1`).
- Treść ogranicz `ConstrainedBox(maxWidth: 560)` i wyśrodkuj — na tablecie 834 pt lista rozciągnięta
  na całą szerokość jest nieczytelna (zrzut `tablet`).
- Wysokość wiersza to `minHeight`, nie stała `height`.
- Przewijanie: główny ekran to `ListView` (nie `Column` w `SingleChildScrollView` bez potrzeby);
  `SafeArea` zawsze.

Test przepełnienia mieści się w pomocniku zrzutów: po `pumpWidget` sprawdź `tester.takeException()` —
przepełnienie jest wyjątkiem renderowania i test pada, zanim zrobisz zrzut.

## Zasady komponentów

1. Komponent bierze **dane i wywołania zwrotne**, nie wie o `Navigator` ani repozytoriach.
2. Kolor, krój i odstęp wyłącznie z motywu i tokenów (`Theme.of(context)`, `Odstep.m`).
3. Karta (`Card`) tylko dla obiektu, który użytkownik wybiera lub przesuwa. Lista wierszy rozdzielona
   `Divider` jest czytelniejsza niż stos kart; ikona w kółku przed każdym wierszem to banał.
4. Jedna akcja główna na ekran (`FilledButton`), reszta `TextButton`. Przycisk z napisem mówiącym, co robi
   („Dodaj rachunek”, nie „OK”).
5. Wiersze w jednej kolumnie mają ten sam układ także wtedy, gdy czegoś brakuje (opłacony rachunek nie ma
   przycisku, ale zachowuje jego miejsce — inaczej kwoty „skaczą” w prawo; to wyłapał dopiero zrzut).
6. Stałe wymiary ikon i awatarów w tokenach; obrazy z `cacheWidth` zbliżonym do wyświetlanego rozmiaru
   w pikselach.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `pumpAndSettle` wisi | animacja nieskończona (szkielet, `CircularProgressIndicator`) | `pump(Duration)` albo stan bez animacji w teście |
| kwota przycięta na wąskim ekranie | `Row` bez zawijania | `Wrap` lub układ pionowy, patrz wyżej |
| `Text` bez końca w `Row` | brak `Expanded`/`Flexible` | owiń najdłuższy element |
| ekran miga przy zmianie stanu | nowy `Key` przy każdej budowie | stały `ValueKey` dla wierszy według id |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/komponenty-i-stany.md`
