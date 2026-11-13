---
skill: scribus
danaco-id: danaco-id-0607
program: scribus
plik: references/polish-typography.md
temat: "Typografia polska w składzie: style akapitu i znaków, interlinia, dzielenie, wdowy i sieroty, twarde spacje, kroje"
---

# Typografia polska w składzie

## Kiedy czytać ten plik

Przy każdym tekście dłuższym niż hasło. Złe łamanie wierszy (jednoliterowe spójniki na końcu, „zł” w nowej linii,
jedno słowo w ostatnim wierszu) jest pierwszym, co widzi redaktor drukarni, a model robi je domyślnie.

## Style, nie ręczne rozmiary

Cały tekst idzie przez style: styl znaków (krój, rozmiar, kolor, śledzenie, język) i styl akapitu (interlinia, wyrównanie,
odstępy, wcięcie). `skladlib.styl_znakow` i `styl_akapitu` tworzą oba; `ramka_tekstu` stosuje styl do ramki.
Zmiana wyglądu to zmiana jednego stylu, nie dwudziestu ramek. Język stylu to `pl` (dzielenie i cudzysłowy).

| Rola | Rozmiar | Interlinia | Wyrównanie |
|---|---|---|---|
| tekst ulotki, katalogu | 9–10,5 pt | 13,5–15 pt (×1,4–1,5) | do lewej, 45–75 znaków w wierszu |
| tekst listu | 10 pt | 14,5 pt | do lewej |
| podpis, stopka | 6,5–7,5 pt | ×1,25–1,3 | do lewej lub prawej |
| nagłówek poziomu 2 | 12–16 pt, półgruby | ×1,25 | do lewej |
| tytuł duży | 50–400 pt | ×0,88–0,95 | do lewej; śledzenie −0,5 do −1,5 |

Mały tekst: kroje o większej wysokości x (Inter) dają czytelność już od 7 pt; poniżej 6,5 pt w druku offsetowym
nie schodź, szczególnie na kolorowym tle. Dwa kroje (display plus tekstowy) wystarczą, trzeci tylko z powodem.

## Twarde spacje: `scripts/typografia.py`

`typografia.popraw(tekst)` (wywołuje go `ramka_tekstu`) wstawia spacje nierozdzielne i właściwe znaki:

| Reguła | Przykład po poprawie |
|---|---|
| jednoliterowe spójniki i przyimki: a, i, o, u, w, z | `w␣domu`, `a␣w␣domu` |
| liczba i jednostka | `12␣zł`, `5␣mm`, `300␣ppi` |
| skrót i następne słowo | `ul.␣Długa`, `dr␣Nowak`, `nr␣5` |
| grupy cyfr | `12␣500` |
| pauza: spacja twarda przed, zwykła po | `tanio␣– dobre` |
| zakres liczb: półpauza bez spacji | `1939–1945`; kod pocztowy `24-120` i numery `600-100-200` zostają |
| cudzysłowy polskie | „słowo” |
| wielokropek | `…` |
| ostatnie dwa wyrazy akapitu | sklejone twardą spacją (wdowa) |

Reguły działają na surowym tekście UTF-8 bez znaczników. W `ramka_akapitow` wyłączono sklejanie ostatnich wyrazów,
bo akapity są krótkie. Dla HTML i Typst wywołaj `typografia.py` jako filtr i wstaw wynik (twarde spacje to znak U+00A0).

## Dzielenie wyrazów

`ramka_tekstu(..., dziel=True)` wywołuje `hyphenateText`. Dzielenie włączaj dla kolumn węższych niż ok. 60 mm i dla
tekstu justowanego; nie dziel tytułów, nazwisk, adresów i krótkich linii (`dziel=False`). Reguły polskie: nie zostawiaj
jednej litery na końcu ani początku wiersza, nie dziel po jednej głosce przy końcu akapitu, nie dziel wyrazów w nagłówkach.
Po składzie obejrzyj kolumny: więcej niż dwa dzielenia pod rząd na końcach wierszy to znak, by poszerzyć ramkę lub zmienić
rozmiar o 0,25 pt.

## Wdowy i sieroty

- **Wdowa**: ostatni wiersz akapitu to jedno krótkie słowo albo końcówka. Naprawa: twarda spacja przed ostatnim wyrazem
  (robi to `popraw`), a w katalogach drobna zmiana szerokości ramki.
- **Sierota**: pierwszy lub ostatni wiersz akapitu sam na końcu strony lub kolumny. Naprawa: przenieś cały akapit albo
  zmień wysokość ramki o jeden wiersz. Przy płynnym tekście przez wiele ramek (`linkTextFrames`) sprawdź każdy koniec ramki.
- **Numer domu i liczba przy słowie**: `ul. Rynek 12/3` nie dziel w środku; w danych wpisz twardą spację U+00A0 między
  nazwą ulicy a numerem, jeśli wiersz kończy się na nazwie.

## Kroje

Kroje serwera mają komplet polskich znaków (sprawdź `getFontNames()` i pangram „Zażółć gęślą jaźń” w próbie). Rodzina do
tytułów: `Bricolage Grotesque 96pt ExtraBold`, tekstu: `Inter Regular`, `Inter SemiBold`. Eksport osadza kroje; sprawdź
`pdffonts` (kolumna `emb` = yes dla wszystkich).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scribus` · danaco-id-0607 · plik `references/polish-typography.md`
