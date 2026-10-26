---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/petla-wzroku.md
temat: "Pętla wzroku dla sekcji z gotowców: warianty, zrzuty w trzech szerokościach, pomiar, osiem pytań, progi i kryterium zatrzymania"
---

# Pętla wzroku

Kiedy czytać ten plik: gdy masz już zaadaptowany blok (albo kilka) i chcesz wiedzieć, czy jest dobry. Kod bloku nie mówi,
jak wygląda: ta sama klasa daje inny efekt z inną treścią, krojem i szerokością. Dlatego każdą sekcję oceniasz
**zrzutem, który oglądasz** (narzędzie Read na PNG), a pomiar liczbowy wyłapuje to, czego oko nie widzi (kontrast,
przepełnienie, cele dotyku). Pętla: warianty → zrzuty → pomiar → oglądanie → poprawa → wybór.

## Kroki

1. **Warianty.** Dla sekcji przygotuj 2–3 bloki zaadaptowane do tych samych tokenów. Różnica ma dotyczyć układu
   (archetypu), nie koloru.
2. **Zrzuty i pomiar jednym poleceniem:**
   `scripts/porownaj-bloki.sh --tokeny tokeny.css --katalog por A.html B.html C.html`.
   Wynik to tabela (błędy, ostrzeżenia, najsłabszy kontrast, wysokość na telefonie) oraz `arkusz-1280.png` i
   `arkusz-375.png`: warianty obok siebie z numerami.
3. **Odpadanie.** Wariant z błędami pomiaru odpada przed oceną wzrokową. Ostrzeżenia czytaj: APCA poniżej 75 przy tekście
   12–14 px to realny problem, a przy nagłówku 60 px już nie.
4. **Oglądanie.** Obejrzyj oba arkusze narzędziem Read. Najpierw 375 px (tu psują się najczęściej układy), potem 1280 px.
   Odpowiedz na osiem pytań poniżej, dla każdego wariantu jednym słowem.
5. **Poprawa.** Napraw to, co wyszło słabe, w zwycięskim wariancie; nie łącz elementów dwóch wariantów (patchwork).
6. **Zrzut końcowy** pojedynczego bloku: `scripts/podglad-bloku.sh blok.html --tokeny tokeny.css --katalog wynik`. Dla
   całej strony (kilka sekcji w jednym pliku): dodaj `--strona`; wtedy sprawdzany jest też jeden `h1`.
7. **Ciemny motyw**, jeśli projekt go ma: `--ciemny` (albo `--klasa-ciemna dark`), osobny zrzut i pomiar.

## Osiem pytań wzrokowych

| # | Pytanie | Dobrze | Słabo |
|---|---|---|---|
| 1 | co widać najpierw? (przymróż oczy albo zmniejsz zrzut do 300 px) | jeden dominujący kształt | kilka kształtów o podobnej wadze |
| 2 | czy obietnicę przeczytasz w 3 sekundy? | nagłówek ≤ 3 wiersze, konkretny | długi, ogólnikowy albo ucięty |
| 3 | gdzie jest jedno działanie? | jeden przycisk główny, drugi cichszy | trzy przyciski o tej samej wadze |
| 4 | czy są trzy tony tekstu? | tytuł, opis, pomocniczy wyraźnie różne | wszystko jednym szarym albo jednym czarnym |
| 5 | czy odstępy grupują? | wewnątrz grupy 8–16 px, między grupami ≥ 2 × więcej | równe odstępy wszędzie |
| 6 | czy telefon (375 px) jest użyteczny? | brak poziomego przewijania, przyciski ≥ 44 px, nagłówek mieści się | ucięte, ściśnięte, drobne |
| 7 | ile jest akcentu? | 1–3 miejsca, poniżej 5% powierzchni | kolor akcentu w kartach, ikonach i obwódkach |
| 8 | czy to ta marka, czy szablon? | podstawienie nazwy konkurenta psuje sens | pasuje do każdej firmy |

Test mrużenia w praktyce: `scripts/kolumny.py maly.png 300 zrzut-1280.png`, potem Read na `maly.png`. Przy 300 px znikają
detale i zostaje hierarchia: jeśli nie widać, co jest najważniejsze, hierarchia jest rozproszona.

## Progi pomiaru

| Wielkość | Próg | Skąd |
|---|---|---|
| błędy pomiaru | 0 w 375, 768 i 1280 px | wynik `Razem błędów` |
| kontrast tekstu WCAG | ≥ 4,5:1 (3:1 dla tekstu ≥ 24 px) | `najsłabszy kontrast` |
| kontrast APCA | \|Lc\| ≥ 75 dla treści, ≥ 60 dla tekstu ≥ 24 px, ≥ 45 dla ≥ 36 px | ostrzeżenia |
| poziome przewijanie | brak (treść nie jest ucięta przez `overflow`) | błąd „treść przycięta” |
| cele dotyku | ≥ 44 px główne, ≥ 24 px absolutne minimum | błąd „cel dotyku” |
| rozmiary tekstu na ekran | 5–9 różnych | `rozmiary tekstu (px)` |
| fokus | widoczny obrys 2 px na każdej kontrolce | kontrola fokusu |
| wysokość strony na telefonie | do 2 × wysokość na komputerze dla sekcji z kolumnami | porównanie wysokości |

## Czytanie wyniku pomiaru

```
== 375px  zrzut: ...  wysokość strony: 1066px
   rozmiary tekstu (px): 12, 14, 16, 18, 24, 48
   najsłabszy kontrast: 5.85:1, Lc 80.5 – span.rounded-full „−20%”
   BŁĄD: treść przycięta przez overflow: div.overflow-hidden (scrollWidth 369 > 333)
   ostrzeżenie: kontrast APCA Lc 74.1 < 75 (16px/400, ×1): p.mt-2 „Od bryły gliny …”
```

- **Błąd przycięcia** to zwykle tabela albo okno z kolumnami szerszymi niż telefon: ukryj kolumny na małych ekranach
  (`hidden sm:table-cell`) albo daj kontenerowi `overflow-x-auto` z `role="region"` i `tabindex="0"`.
- **Cel dotyku 1×1 px** to pole `sr-only` (radio, checkbox) ukryte pod etykietą: opakuj w `label` i daj polu
  `absolute inset-0 opacity-0`, stan stylizuj przez `has-checked:` na etykiecie.
- **Ostrzeżenie APCA na tekście pomocniczym:** ściemnij `ink-2` w tokenach o 0,03–0,05 jasności OKLCH zamiast zmieniać klasy.
- **Kontrast „najsłabszy” na plakietce z akcentem:** to para `on-accent` na `accent`; zmień `accent`, nie tekst.

## Kiedy przestać

Trzy iteracje poprawek na sekcję. Po trzeciej wybierz wariant o najlepszym wyniku w rubryce z `dobor-blokow.md` i zapisz,
czego nie naprawiłeś i dlaczego. Pętla bez końca daje wygładzony przeciętny wynik: lepsza decyzja koncepcyjna (inny
archetyp) niż piąta korekta odstępów.

## Błędy typowe pętli

- Oglądanie tylko 1280 px. Bloki psują się na 375 px: tabele, okna, trzy kolumny, długie ceny.
- Ocena po kodzie albo po pierwszym zrzucie bez poprawek: wynik z pierwszego strzału rzadko jest finalny.
- Poprawianie klasą tam, gdzie problem leży w tokenie (kontrast, krój): naprawa w jednym miejscu psuje inne sekcje.
- Wybór wariantu „po kolorze”: warianty różnią się archetypem, a nie odcieniem.
- Zrzut bez prawdziwej treści: z krótkim hasłem w próbie blok wygląda dobrze, z długą ceną i polskimi wyrazami pęka.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/petla-wzroku.md`
