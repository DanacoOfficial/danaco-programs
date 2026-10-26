---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/stemple-i-znaki-wodne.md
temat: "Numeracja, POUFNE, KOPIA, znak wodny: położenie, kolor, przezroczystość, polskie znaki"
---

# Stemple, numeracja i znaki wodne

Kiedy czytać ten plik: gdy dodajesz do gotowego PDF numer strony, napis POUFNE, KOPIA, WERSJA ROBOCZA, datę, logo
albo inny znak, który ma być czytelny, ale nie przeszkadzać w czytaniu treści.

## 1. Stempel czy znak wodny

| | `stamp` | `watermark` |
|---|---|---|
| warstwa | nad treścią | pod treścią |
| zasłaniają go zdjęcia i tła | nie | tak |
| typowe użycie | numeracja, POUFNE, data, pieczątka | WERSJA ROBOCZA, wzór, KOPIA po przekątnej |
| usuwanie | `stamp remove` | `watermark remove` |

Gdy dokument ma tła lub zdjęcia na całą stronę, znak wodny jest niewidoczny: użyj `stamp` z `op:0.25`.

## 2. Składnia

```bash
pdfcpu stamp add [-p zakres] -- "tekst" "opis" we.pdf wy.pdf
pdfcpu watermark add [-p zakres] -- "tekst" "opis" we.pdf wy.pdf
```

Opis to pary `klucz:wartość` rozdzielone przecinkami. Klucze w pełni; skrót (`sc:`) kończy się błędem `ambiguous parameter prefix`.

| Klucz | Wartość | Uwaga |
|---|---|---|
| `fontname` | `Roboto-Regular` lub inny font z `pdfcpu fonts list` | **obowiązkowy przy polskim tekście** |
| `points` | rozmiar w punktach | numer strony 9, napis ostrzegawczy 14, znak wodny wynika ze `scale` |
| `pos` | `tl tc tr l c r bl bc br` | kotwica |
| `off` | `dx dy` w punktach | od kotwicy; ujemne wartości przesuwają w dół i w lewo |
| `scale` | `0.5 rel` (część strony) albo `1 abs` | `abs` zachowuje `points`, `rel` skaluje do strony |
| `rot` | stopnie 0 do 360 | `diag:1` i `diag:2` zamiast `rot` dla przekątnych |
| `op` | 0 do 1 | znak wodny 0.12 do 0.25, stempel informacyjny 0.6 do 1 |
| `fillcolor` | `#RRGGBB` albo `r g b` (0 do 1) | zwykle ciemny szary lub kolor ostrzegawczy |
| `aligntext` | `l c r` | wielowierszowy tekst |
| `mode` | `text`, `image`, `pdf` | tryb stempla; obraz: `pdfcpu stamp add -m image -- logo.png "…" …` |

Zmienne w tekście: `%p` numer strony, `%P` liczba stron, `%t` data bieżąca. Ostrożnie ze zmienną `%P`: liczy strony
w chwili stemplowania, więc numerację dodaj po ostatniej zmianie liczby stron.

## 3. Polskie znaki

Domyślne fonty (Helvetica, Times, Courier) mają tylko znaki podstawowe. „KOPIA – zażółć” po cichu staje się „KOPIA – za ó”
i nie ma ostrzeżenia ani kodu błędu. Dlatego każdy stempel z tekstem po polsku ma `fontname:Roboto-Regular`. Własny krój marki:
`pdfcpu fonts install kroj.ttf` (TrueType z polskimi znakami), potem jego nazwa w `fontname:`.

Kontrola: tekst nakładki widzi `mutool draw -F txt -o - wynik.pdf` oraz `kontrola-pdf.py --fraza` (`pdftotext` go nie widzi).

## 4. Receptury

| Cel | Polecenie |
|---|---|
| numeracja „Strona 2 z 9” na dole środka | `stamp add -- "Strona %p z %P" "fontname:Roboto-Regular, points:9, pos:bc, off:0 20, scale:1 abs, rot:0"` |
| numer w prawym dolnym rogu bez „z” | `… "%p" "fontname:Roboto-Regular, points:9, pos:br, off:-40 20, scale:1 abs, rot:0"` |
| POUFNE w prawym górnym rogu tylko na stronach 2 i dalej | `stamp add -p 2- -- "POUFNE" "fontname:Roboto-Regular, points:12, pos:tr, off:-30 -30, scale:1 abs, rot:0, fillcolor:#B42318"` |
| WERSJA ROBOCZA po przekątnej, pod treścią | `watermark add -- "WERSJA ROBOCZA" "fontname:Roboto-Regular, scale:0.8 rel, rot:45, op:0.15, fillcolor:#6B7280"` |
| inna numeracja parzystych i nieparzystych | dwa polecenia z `-p odd` i `-p even` i różnym `pos` (`bl`, `br`) |
| usunąć wszystkie stemple | `stamp remove we.pdf wy.pdf` |

## 5. Jak ocenić wygląd

- Stempel nie wchodzi na treść: odstęp od krawędzi co najmniej 20 punktów (7 mm), od treści co najmniej jeden wiersz.
- Numeracja w tym samym miejscu na każdej stronie; w druku dwustronnym lustrzanie (parzyste po lewej, nieparzyste po prawej).
- Znak wodny: kontrast do tła wyraźnie niższy niż tekstu (op 0.12 do 0.25), a tekst pod spodem nadal czytelny.
- Rozmiar napisu ostrzegawczego proporcjonalny do strony: za duży zasłania, za mały jest niezauważalny.
- Zrzut strony z najgęstszą treścią obejrzyj w całości; sama strona 1 bywa pusta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/stemple-i-znaki-wodne.md`
