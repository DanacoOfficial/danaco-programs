---
skill: capacitor
danaco-id: danaco-id-1248
program: capacitor
plik: references/wyglad-w-aplikacji.md
temat: "Obszary bezpieczne, edge-to-edge Androida 15 i 16, tryb ciemny, paski systemowe, dotyk, klawiatura, przycisk wstecz: strona wygląda jak aplikacja"
---

# Wygląd w aplikacji: obszary bezpieczne, tryb ciemny, dotyk

## Kiedy czytać ten plik

Zanim pokażesz aplikację komukolwiek. Strona, która jest dobra w przeglądarce, w WebView ma typowe wady: tekst pod
paskiem stanu, przyciski pod paskiem gestów, biały błysk w trybie ciemnym, zaznaczanie tekstu przy dotknięciu,
przesuwanie całej strony zamiast jej wnętrza. Model ich nie widzi, bo nie ogląda telefonu. Każdą z nich mierzy
`scripts/podglad-telefonu.mjs` — uruchom go po każdej zmianie wyglądu i **obejrzyj arkusz**.

## Koncepcja najpierw: aplikacja to nie strona w ramce

Aplikacja ma jedną rzecz do zrobienia w ciągu dnia użytkownika i robi ją od pierwszego ekranu. Przed kodem napisz
jedno zdanie rdzenia i wskaż jedną akcję główną (wzór: strona wzorcowa — technik w terenie widzi, ile wizyt zostało,
i jednym dotknięciem dodaje zdjęcie do następnej). Wzorce z galerii (`wzorce-przegladaj`) powtarzają trzy cechy:
**jedna idea na ekranie** w dużej skali pisma, **ograniczona paleta** (neutralne tło, tekst, jeden kolor akcentu)
i **konkretna treść zamiast ogólnika** (godziny, adresy, liczby). Banały do ominięcia: gradienty bez funkcji, trzy
jednakowe karty pod nagłówkiem, ikony-emoji, szarość bez hierarchii, tekst zastępczy.

## Edge-to-edge: co system robi z Twoją stroną

Od Androida 15 (targetSdk 35) aplikacje rysują pod paskami systemowymi; od Androida 16 nie da się tego wyłączyć.
Capacitor 8 rozwiązuje to wtyczką `SystemBars` z rdzenia (`insetsHandling`, domyślnie `css`). Zachowanie, sprawdzone
w źródłach wtyczki:

| Strona ma `viewport-fit=cover` | Efekt |
|---|---|
| **nie** | WebView dostaje margines równy paskom systemowym; treść nie wchodzi pod paski, ale tło pod paskami to kolor okna, nie strony |
| **tak** | WebView rysuje pod paskami; strona odpowiada za odstępy. WebView 140+ podaje `env(safe-area-inset-*)`; starsze dostają zmienne `--safe-area-inset-top/right/bottom/left` w pikselach CSS wstrzyknięte na `:root` |

Zalecany wybór: **`viewport-fit=cover`** i tło strony pod paskami (aplikacja wygląda na ciągłą). Odstępy z obu źródeł:

```css
:root {
  --gora: max(env(safe-area-inset-top, 0px), var(--safe-area-inset-top, 0px));
  --dol: max(env(safe-area-inset-bottom, 0px), var(--safe-area-inset-bottom, 0px));
}
body { padding: var(--gora) var(--prawo) calc(64px + var(--dol)) var(--lewo); }
.pasek-dolny { padding-bottom: var(--dol); }
```

`max()` łączy oba źródła bez wykrywania wersji WebView. Przypięty dolny pasek ma mieć **własny** dolny odstęp
`var(--dol)` w środku, a treść pod nim dopełnienie równe wysokości paska plus odstęp (skrypt zgłasza „dolny pasek
zasłania koniec treści”). Zmienna `initialViewportFitValueHint: "cover"` w konfiguracji `SystemBars` zapobiega
przeskokowi układu przy pierwszym rysunku. Nie ustawiaj `Keyboard.resizeOnFullScreen` — wtyczka ostrzega, że
koliduje z obsługą marginesów.

Kolor ikon pasków (jasne na ciemnym tle i odwrotnie): `SystemBars` w trybie `DEFAULT` podąża za trybem telefonu.
Gdy aplikacja ma własny przełącznik motywu, wołaj `SystemBars.setStyle({ style: 'DARK' | 'LIGHT' })` — `DARK`
oznacza jasne ikony na ciemnym tle.

## Tryb ciemny

Telefon ustawia tryb systemowo; aplikacja ma go zachować bez przełącznika, jeśli klient go nie zamawia.

| Reguła | Dlaczego |
|---|---|
| paleta jako zmienne na `:root`, para jasna i ciemna w `@media (prefers-color-scheme: dark)` | jedno źródło koloru; zmiana akcentu to jedna linijka |
| `color-scheme: light dark` oraz `<meta name="color-scheme">` | pola formularzy, paski przewijania i tło przed rysunkiem dostosują się same |
| tło ciemne `#14130f`, nie `#000` | czerń zlewa się z wygaszonym ekranem OLED, a cienie przestają działać; ciepła, prawie czarna daje głębię |
| akcent rozjaśniony w ciemnym (`#c2410c` jasny, `#ff7a3d` ciemny) | ten sam odcień na ciemnym tle ma za niski kontrast; mierzysz, nie zgadujesz |
| tekst pomocniczy kontrast 4,5:1 w **obu** trybach | najczęstsza usterka to szary tekst, który w jednym z trybów znika |
| `<meta name="theme-color">` z `media` dla obu trybów | kolor paska w przeglądarce; w aplikacji pasuje do niego `backgroundColor` w konfiguracji |
| splash jasny i ciemny z jednego znaku | `ikony-z-znaku.mjs` robi oba; patrz `ikony-i-ekran-startowy.md` |

Błysk: WebView przed pierwszym rysunkiem pokazuje `backgroundColor` z konfiguracji (jeden kolor), więc w trybie
ciemnym może mignąć jasne tło. Ukrywa to ekran startowy, jeśli trwa do pierwszego rysunku (domyślnie tak); nie
skracaj `launchShowDuration` ponad 0 s bez sprawdzenia.

## Dotyk i ruch

| Element | Wartość | Powód |
|---|---|---|
| cel dotyku | co najmniej 48×48 px CSS, odstęp 8 px | kciuk; wytyczne Androida i próg skryptu |
| pismo podstawowe | 16 px; nic poniżej 12 px | poniżej 16 px przeglądarka powiększa pola formularza przy fokusie |
| `user-select: none` na elementach interfejsu | tak; na treści do kopiowania zostaw | długie przytrzymanie nie może zaznaczać przycisków |
| `-webkit-tap-highlight-color: transparent` plus stan `:active` | tak | systemowy szary błysk wygląda jak strona |
| `overscroll-behavior: none` na `body` | tak | bez gumowego odbicia całej strony; przewija się wnętrze |
| wysokość ekranu | `100dvh`, nie `100vh` | `vh` ignoruje paski i klawiaturę |
| animacje | tylko `transform` i `opacity`, w `@media (prefers-reduced-motion: no-preference)` | płynność w WebView i szacunek dla ustawień dostępności |
| `:hover` jako jedyny stan | nie | dotyk go nie ma; stan `:active` i `:focus-visible` |
| przeglądarkowe menu kontekstowe, powiększanie | `meta viewport` bez `user-scalable=no` | blokada powiększania to usterka dostępności; układ ma się obejść bez niej |

## Przycisk wstecz

Android wysyła zdarzenie wstecz także wtedy, gdy strona nie ma historii. Domyślnie zamyka aplikację, co przy
ekranach „wgłębnych” wygląda jak awaria. Wzorzec: zdarzenie `backButton` z `@capacitor/app` cofa o jeden poziom
nawigacji aplikacji, a dopiero z ekranu głównego woła `App.exitApp()`:

```js
App.addListener('backButton', () => {
  if (karta !== 'dzis') { karta = 'dzis'; rysuj(); } else { App.exitApp(); }
});
```

Po zarejestrowaniu nasłuchu domyślna obsługa jest wyłączona — odpowiadasz za każdy przypadek, także otwarte okna.

## Klawiatura ekranowa

Pola formularza na dole ekranu zasłania klawiatura, gdy układ rośnie z `100vh`. Z `100dvh` i pasku
przypiętym do dołu WebView przesuwa treść sam (obsługa `ime` w `SystemBars`). Sprawdź to na emulatorze albo
telefonie: podgląd w przeglądarce klawiatury nie pokaże. Pole z typem (`type=tel`, `inputmode=numeric`,
`autocomplete`) wybiera właściwą klawiaturę — to jedna linijka, która najbardziej poprawia wprowadzanie danych.

## Lista kontrolna przed oddaniem ekranu

1. `podglad-telefonu.mjs` — 0 usterek w 6 wariantach, arkusz obejrzany.
2. Pismo nagłówka skaluje się (`clamp`), a nic nie wychodzi poza 320 px szerokości.
3. Każdy stan danych ma wygląd: pełny, pusty, ładowanie, błąd (tekst mówi, co zrobić).
4. Aparat, powiadomienia, pliki wołane przez `try/catch` z komunikatem po polsku; w przeglądarce komunikat zamiast wyjątku.
5. Przycisk wstecz zdefiniowany; zgoda systemowa prosi się po akcji użytkownika.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `references/wyglad-w-aplikacji.md`
