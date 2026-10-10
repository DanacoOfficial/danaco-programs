---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/przyklad-pulpit-rachunkow.md
temat: "Rozpracowany przykład: ekran Pulpit aplikacji z rachunkami od koncepcji do zrzutów, z obrotami pętli"
---

# Przykład: Pulpit aplikacji z rachunkami

## Kiedy czytać ten plik

Gdy chcesz zobaczyć całą pętlę na jednym ekranie z realnymi liczbami: zlecenie, koncepcja, kod, zrzuty,
wady wyłapane oglądaniem i pomiarem, poprawki. Gotowy wynik to `assets/szablon-ekranu/`
(`scripts/szkielet-ekranu.sh KATALOG` zakłada z niego projekt w kilka sekund).

## Zlecenie

„Aplikacja mobilna do rachunków domowych; ekran główny”.

## 1. Koncepcja (zamiast pierwszego kodu)

- Rdzeń: „wiem, ile zostaje mi do końca miesiąca”.
- Akcja główna: „Dodaj rachunek”.
- Hierarchia: wielka liczba → akcja → najbliższe terminy.
- Kierunki: papier (ciepłe tło, atrament, jedna liczba) / zegar (ciemny, odliczanie) / koperty (karty
  według pilności). Wybrany: papier — pasuje do rachunku jako dokumentu, ma zwarty wariant ciemny
  (zielona noc), nie wymaga ilustracji.
- Kolor: tło `#F6F3EC`, akcent atramentowa zieleń `#0E5A4B`, kolor stanu pomarańcz tylko dla „pilne”.
- Krój: Figtree, cyfry tabelaryczne, liczba bohatera 56 px ciężar 800.
- Banały odrzucone (po przeglądzie `interfejsy-aplikacji`): kafelki statystyk, ikona w kółku przy każdym
  wierszu, niebieski przycisk na białym.

## 2. Budowa

```text
$SKILL_DIR/scripts/szkielet-ekranu.sh $TMPDIR/k4-flutter/rachunki
cd $TMPDIR/k4-flutter/rachunki && flutter --no-version-check analyze    # No issues found
```

## 3. Obroty pętli (zmierzone i obejrzane 10.10.2026)

| Obrót | Co pokazał zrzut lub pomiar | Zmiana |
|---|---|---|
| 0 | zrzut: prostokąty zamiast liter; pomiar przepełnień oparty na prostokątach (liczby nie do zaufania) | ładowanie kroju w `flutter_test_config.dart` |
| 1 | prawdziwy krój: `tekst-200` — wiersz Nazwa/Kwota/Opłać przepełnia (potwierdzone: test pada) | wiersz pionowy przy skali > 1,3 |
| 2 | `waski-320` — przepełnienie także przy skali 1,0 (potwierdzone: test pada) | układ pionowy także przy szerokości < 360 |
| 3 | oko: szkielet ładowania ma kółka, treść ich nie ma; w wierszu opłaconym kwota „skacze” w prawo | szkielet bez kółek; stała szerokość miejsca na akcję |
| 4 | oko: przycisk „Dodaj rachunek” przy skali 200% jest ściśnięty | pionowy `padding` 12 w motywie przycisków |
| 5 | pomiar `ocena-ekranu.py`: dane 0,77 bez uwag; stan pusty 0,90 `pustka` | świadomie zostawiony (stan pusty z natury ma mało treści), zapisane w uwagach; poprawa: wyśrodkowanie lub własna ilustracja |

Wnioski: dwie z sześciu wad (przepełnienie, ściśnięty przycisk) wyłapał pomiar, trzy oglądanie, a
jedna (prostokąty) dopiero porównanie zrzutu z oczekiwanym wyglądem. Żadnej nie pokazałby sam `flutter build`.

## 4. Wynik

- `flutter analyze`: No issues found.
- `python3 -I scripts/kontrola-kodu-ui.py`: 0 uwag.
- `flutter test`: 14 testów zielonych (11 złotych zrzutów, 3 dostępności i akcji).
- Zrzuty: `test/zlote/pulpit_{dane,ladowanie,pusty,blad}_{jasny,ciemny}.png`, `pulpit_dane_tekst-200`,
  `pulpit_dane_waski-320`, `pulpit_dane_tablet`; arkusz z `scripts/arkusz-zrzutow.py`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/przyklad-pulpit-rachunkow.md`
