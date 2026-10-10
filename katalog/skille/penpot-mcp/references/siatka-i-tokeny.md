---
skill: penpot-mcp
danaco-id: danaco-id-0589
program: penpot-mcp
plik: references/siatka-i-tokeny.md
temat: "Siatka 8, skala pisma, kolor z rolami, tokeny Penpota jako źródło wartości"
---

# Siatka, skala i tokeny

Kiedy czytać ten plik: przed zapisem zestawu tokenów i przed budową ekranu.

## Siatka i odstępy

- Wszystko w wielokrotnościach 4, a główne odstępy w 8: 4, 8, 16, 24, 40 (tokeny `odstep.xs` … `odstep.xl`). Wzór: padding treści 40/48, odstęp między blokami 24, w
  komórce tabeli 16/24.
- Odstęp wewnątrz grupy mniejszy niż między grupami (zasada bliskości): podtytuł 16 pod tytułem, tabela 24 niżej.
- Szerokość: ekran 1280 = menu 248 + treść 1032 z paddingiem 48; tabela 936. Dla telefonu osobna plansza 390 z jedną kolumną,
  nie skalowanie pulpitu.
- Układy: każdy kontener to plansza flex (`dir`, `gap`, `padding`), nigdy ręczne `x/y` wewnątrz układu. Dzięki temu zmiana odstępu w jednym miejscu
  przestawia cały ekran, a projektant klienta edytuje strukturę, nie piksele.

## Skala pisma (stosunek ok. 1,25–1,33)

| Rola | Rozmiar | Waga | Wzór |
|---|---|---|---|
| tytuł ekranu | 36 | 600 szeryfowy | „Sprawy w toku” |
| podtytuł | 16 | 400, kolor przytłumiony | linia podsumowania |
| treść | 14–15 | 400 | komórki |
| nagłówek kolumny | 12 | 600, wielkie litery | SYGNATURA |

Próg: stosunek największego do podstawowego pisma co najmniej 2,4 na ekranie aplikacji (36/15). Dwa kroje, nie więcej: jeden z charakterem
(nagłówki), jeden neutralny (dane). Domyślny Inter jako jedyny krój to decyzja nieświadoma; wybierz parę z koncepcji.

## Kolor z rolami

Paleta ma role, nie nazwy kolorów: `papier` (tło), `tusz` (tekst, menu), `tuszBlady` (tekst drugorzędny), `linia`, `biel` (powierzchnia),
`ceglasty` (akcent pilności), `zielen` i `bursztyn` (stany). Zasady:

- akcent w 1–3 miejscach na ekran; reszta w neutralnych z jedną rodziną barwy (tu: granat);
- kontrast tekstu 4,5:1 (13 px i mniej: sprawdź `apca-kontrast`, Lc 60 i więcej dla treści); stan nie tylko kolorem: kropka plus słowo;
- kolory stanu przyciemnione do kontrastu na bieli: `#2F6B4F` (zieleń, 6,3:1 na bieli), `#9A6A12` (bursztyn, 4,7:1 na bieli, ale 4,2:1 na papierze `#F5F1E8`, więc tylko na białej powierzchni), `#B3432A` (cegła, 5,6:1 na bieli, 5,0:1 na papierze). Liczby z obliczenia WCAG, 10.10.2026.

## Tokeny w Penpocie

Zestaw `kancelaria` ma `kolor.*` (typ `color`) i `odstep.*` (typ `spacing`). Kod ekranu w `assets/ekran-rejestr-spraw.js` zakłada zestaw i kolory
biblioteki; ekran korzysta z tej samej stałej `T`, więc zmiana palety to zmiana jednej linii. Pełne podpięcie kształtów do tokenów
(`applyToken`) robisz dla elementów, które projektant będzie przełączał motywem (tło, tekst, akcent): `kod-plugin-api.md`.
Gotowa paleta z logo klienta: `okolors`, `python-kolor`; plik marki: `python-brand-yml`; eksport tokenów do CSS: `style-dictionary`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `references/siatka-i-tokeny.md`
