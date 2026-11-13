---
skill: pycaps
danaco-id: danaco-id-1153
program: pycaps
plik: references/templates-and-style.md
temat: "pycaps: 12 szablonów w próbie na kadrze 9:16, układ i styl napisów, własny szablon z CSS, pułapki czytelności"
---

# Szablony i styl napisów

## Kiedy czytać ten plik

Czytaj, gdy wybierasz wygląd napisów, zmieniasz pozycję, kolor lub rozmiar, albo budujesz szablon marki.
Obserwacje pochodzą z 10.10.2026: klip 720x1280, lektor `piper`, wideo `--video-quality low`, obejrzane klatki.

## 1. Szablony wbudowane

`pycaps template list` zwraca: `classic`, `default`, `explosive`, `fast`, `hype`, `line-focus`, `minimalist`, `model`,
`neo-minimal`, `retro-gaming`, `vibrant`, `word-focus`. Wynik na kadrze 9:16 (klatki w trzech punktach mowy):

| Szablon | Obserwacja |
|---|---|
| `hype` | duże, kolorowe, pochylone słowa, aktywne słowo żółte; **kroj nie ma pełnych polskich znaków**: `ń` i `ł` wypadają w krój zastępczy lub z brakującym glifem — nie dla polskiego tekstu bez zmiany kroju |
| `word-focus` | wersaliki, białe słowa z czarnym obrysem, aktywne słowo na pomarańczowym tle; polskie znaki poprawne; domyślnie **na środku kadru** — przesuń na dół |
| `classic`, `default` | mały biały tekst na dole, cały segment; czytelny, ale w pionie drobny |
| `minimalist`, `neo-minimal` | bardzo mały, półprzezroczysty tekst; na telefonie w pionie słabo czytelny |
| `explosive`, `fast`, `line-focus`, `vibrant`, `retro-gaming`, `model` | nie oglądano w tej próbie; zawsze sprawdź klatki przed pełnym renderem (wcześniej odnotowano błąd `model` z `JSONDecodeError` i błąd `fast` na jednym słowie z „Clipped area”) |

Wybór: rolki pionowe i wideo marketingowe — `word-focus` z napisami na dole; spokojne nagrania poziome —
`classic`. Gdy render zawodzi na jednym słowie komunikatem „Clipped area is either empty or outside”, zmień szablon.

## 2. Układ i nadpisanie stylu z linii poleceń

- `--layout-align bottom|center|top` i `--layout-align-offset X` (dodatnie przesuwa w dół, ujemne w górę):
  `--layout-align bottom --layout-align-offset -0.15` unosi napis nad interfejs aplikacji (sprawdzone).
- `--style "word.color=red"` nadpisuje regułę CSS szablonu; powtarzaj opcję dla kilku reguł. Uwaga: `word.color`
  zmienia kolor **wszystkich** słów (w próbie aktywne słowo zostało na tle szablonu, ale tekst zrobił się czerwony).
  Kolor słowa aktualnie czytanego stylizuje klasa `.word-being-narrated` w CSS własnego szablonu.
- `--video-quality low|middle|high|very_high`: na prostym tle plik 6,9 s miał 0,3–1 MB, a czas renderu różnił się
  nieznacznie; do publikacji ustaw `high`.
- Rozdzielczość wyniku to rozdzielczość wejścia.

## 3. Własny szablon (styl marki)

```bash
pycaps template create -n marka -f word-focus     # katalog marka/ z styles.css, pycaps.template.json i kroje w resources/
# edycja marka/styles.css (rozmiar, kolory, .word, .word-being-narrated) i marka/pycaps.template.json (układ, dzielenie)
bash $SKILL_DIR/scripts/napisy.sh film.mp4 wynik.mp4 marka --transcript slowa.json --transcript-format whisper_json
```

`--name` jest obowiązkowe, `-f` kopiuje wskazany szablon (domyślnie `default`). Szablon podajesz nazwą katalogu
(lokalny w bieżącym katalogu) albo ścieżką (`tpl/marka`). W `pycaps.template.json` ważne pola: `layout`
(`max_width_ratio`, `max_number_of_lines`, `vertical_align.align`), `splitters` (`limit_by_chars` z `min_chars` i
`max_chars` — większa czcionka wymaga mniejszych wartości, inaczej linii jest więcej niż planowano) i `effects`.
Kroje własne w `resources/` (`@font-face` w CSS, ścieżka względna); krój musi mieć polskie znaki.

**Zmiana rozmiaru czcionki wymaga ponownego układu.** Plik `--subtitle-data` (JSON zapisany po poprzednim
renderze) zawiera wymiary słów policzone dla starego stylu: po zmianie `font-size` napis wychodzi poza kadr
(sprawdzone: obcięte „ONTEKST I DZIA”). Po zmianie rozmiaru lub kroju podaj transkrypcję przez `--transcript`
(układ liczony od nowa), a `--subtitle-data` stosuj tylko do zmian koloru i szablonu o tych samych wymiarach.

## 4. Kontrola wizualna

Arkusz klatek: `bash $SKILL_DIR/scripts/arkusz-klatek.sh wynik.mp4 arkusz.png 4`, potem obejrzenie narzędziem Read.
Sprawdź: napis w kadrze (także przy najdłuższym słowie), nie zasłania twarzy ani produktu, kontrast na jasnych
fragmentach tła, `ń`, `ł`, `ś`, `ż`, `ź`, `ó`, `ą`, `ę` narysowane tym samym krojem.
Na telefonie wysokość wersalików powinna wynosić co najmniej ok. 3% wysokości kadru.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pycaps` · danaco-id-1153 · plik `references/templates-and-style.md`
