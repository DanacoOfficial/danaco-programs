---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/dostepnosc.md
temat: "Dostępność: role, etykiety, cele dotyku 48, kontrast, test przez getByRole"
---

# Dostępność aplikacji

## Kiedy czytać ten plik

Przed oddaniem ekranu i gdy `getByRole` w teście nie znajduje elementu: role, etykiety, cele dotyku, kontrast, skala tekstu.

Cztery miary, wszystkie sprawdzalne: **nazwy**, **role**, **cele dotyku**, **kontrast**. Czytnik ekranu
(TalkBack, VoiceOver) czyta to, co zadeklarujesz; bez deklaracji czyta napis lub nic.

## Etykiety i role

| Element | Wymaganie |
|---|---|
| `Pressable` | `accessibilityRole="button"` (albo `link`, `radio`, `tab`), `accessibilityLabel` gdy napis nie opisuje akcji |
| `TextInput` | `accessibilityLabel` równa widocznej etykiecie; błąd w osobnym `Text` z `accessibilityRole="alert"` |
| grupa wyboru | rodzic `accessibilityRole="radiogroup"`, dzieci `radio` ze stanem `checked` |
| nagłówek ekranu | `accessibilityRole="header"` |
| wiersz listy | jedna etykieta z całą treścią (`"Palarnia Krucza, Etiopia Guji, 1000 gramów"`), nie cztery osobne fokusy |
| spinner | `accessibilityRole="progressbar"` + opis; `accessibilityLiveRegion="polite"` |
| przycisk z ikoną | etykieta obowiązkowa — ikona nie ma tekstu |
| obraz informacyjny | `alt`/`accessibilityLabel`; dekoracyjny: `accessible={false}` |

Etykieta w liczbie mnogiej i jednostkach zapisanych słownie („1000 gramów”, nie „1000 g”) czyta się
poprawnie. Nie dopisuj „przycisk” do etykiety — rola jest ogłaszana osobno.

## Cele dotyku

Minimum **48 × 48 dp** (Android), 44 × 44 pt (iOS). Przycisk niższy wydłużaj przez `minHeight`, a ikonę
małą przez `hitSlop={12}`. `zrzuty-ekranow.cjs` mierzy w wersji web każdy `a`, `button`, `input`
i element z rolą: wynik `małe cele 0` to wymóg. Szczególnie zdradliwe: pasek zakładek bez ikon
(32 px), pigułki z `padding` zamiast `minHeight`, linki w tekście.

## Kontrast

Tekst 4,5:1 (duży 3:1), elementy interfejsu 3:1. Wartości tokenów sprawdza
`kontrast-tokenow.py`, a efektywny kontrast na ekranie — `zrzuty-ekranow.cjs` (używa realnego tła pod
tekstem). Typowe przekroczenia: tekst pomocniczy w szarości, tekst na zdjęciu, kolor akcentu użyty jako
kolor małego tekstu na tle powierzchni.

## Ruch i skala

- Skala tekstu do 200% bez ucinania i bez przepełnienia (patrz `motyw-i-tokeny.md`).
- Animacje: `AccessibilityInfo.isReduceMotionEnabled()` — przy włączonej opcji bez ruchu dekoracyjnego.
- Informacja nie tylko kolorem: błąd = kolor + tekst, wybrana pigułka = kolor + wypełnienie + stan `checked`.
- Klawiatura i focus w web: `Pressable` jest fokusowalny, a w wersji web Tab przechodzi po elementach.
  Sprawdź `playwright` skryptem `ocena-wizualna.mjs` (fokus i kolejność Tab).

## Test w jest

```tsx
screen.getByRole('button', { name: 'Zapisz zamówienie' });
screen.getByRole('radio', { name: 'Etiopia Guji' });
screen.getByLabelText('Adres e-mail');
```

Jeżeli `getByRole` z nazwą nie znajduje elementu, to czytnik ekranu też go nie znajdzie — test dostępności
dostajesz przy okazji testu funkcji. Lista kontrolna przed oddaniem: każdy dotykalny element ma rolę
i nazwę, każde pole ma etykietę, `małe cele 0`, `słaby kontrast 0`, `kontrola-kodu-ui.py` bez
`dotyk-bez-roli`, `pole-bez-etykiety`, `obraz-bez-opisu`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/dostepnosc.md`
