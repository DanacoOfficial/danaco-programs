---
skill: danaco-web-katalog
danaco-id: danaco-id-0099
program: danaco-web-katalog
plik: references/koncepcja-strony.md
temat: "Etap koncepcji strony z gotowców: karta, kierunki rozróżnione ideą, test, banały stron z presetów"
---

# Koncepcja strony przed wyborem gotowca

Kiedy czytać ten plik: zanim wybierzesz preset, motyw albo sekcję. Gotowiec ogranicza wybór do tego, co jest w katalogu, więc bez
idei strona staje się średnią presetu. Ogólną metodę (rdzeń, złoża znaczeń, kierunki, test) opisuje skill `myslenie-koncepcyjne`;
wersja robocza karty i tabela archetypów sekcji są w paczce `bloki-ui` (`references/dobor-blokow.md`). Tu zostaje to, co dotyczy
Kitu: jak z karty dojść do presetu, motywu i układu strony oraz jakie banały wnosi sam katalog.

## Karta w pięciu polach

Wzór do skopiowania: `assets/karta-koncepcji-strony.md`. Pola: rdzeń (fakt, nie hasło), trzy kierunki w jednym zdaniu każdy,
wybór z uzasadnieniem, ton, dowód. Dla strony dodaj szóste pole: **jedno zdanie na pierwszy ekran**, takie, którego nie da się
podpisać nazwą konkurenta.

Przykład (piekarnia, `references/przyklad-piekarnia.md`):

| Pole | Treść |
|---|---|
| Rdzeń | jeden piec na drewno, zakwas prowadzony od 2014 roku, 24 godziny od zmieszania do bochenka, 8 rodzajów chleba |
| Kierunki | (1) „Doba chleba” — czas jako bohater: duży nagłówek z liczbą godzin, brąz skórki jako jedyny akcent; (2) „Okno piekarni” — fotografia witryny o świcie, ciepłe światło; (3) „Cennik tablicowy” — strona jak kreda na tablicy przy kasie |
| Wybór | (1): jest prawdziwa liczba, nie wymaga zdjęć, których klient jeszcze nie ma, a konkurent z drożdży nie powtórzy zdania |
| Ton | rzemieślniczy, spokojny |
| Dowód | proces (godziny), zakwas z datą, piec |
| Pierwszy ekran | „Mąka, woda, sól i dwadzieścia cztery godziny” |

## Trzy kierunki różne ideą, nie wariantem

Zły zestaw: „jasne tło z brązem”, „ciemne tło z brązem”, „jasne tło z beżem”. To ten sam pomysł w trzech kolorach. Dobry zestaw
różni się tym, co strona uważa za bohatera: czas, miejsce, człowiek, produkt, liczba, dokument. Test: opisz każdy kierunek bez
użycia słów „kolor”, „font”, „układ”; jeśli opisy brzmią tak samo, to jest jeden kierunek.

## Banały, które wnosi katalog

| Banał | Skąd | Jak go poznać | Co zamiast |
|---|---|---|---|
| tekst domyślny presetu | `home.md` presetu bywa pusty, a typ `home` dokłada domyślny blok „Porozmawiajmy o Twoim projekcie” | napis, którego nie napisałeś, na pierwszym ekranie albo w CTA | własne sekcje strony głównej z `replace: true` |
| fikcyjna marka | każdy preset ma firmę (Bistro Sól, Planora) | `grep -ri` po nazwie w `content`, `site.yaml`, `dist` | `scripts/podmien-marke.py` |
| hero z atrapą okna | domyślne hero typu `home` bez obrazu rysuje okno z kartami i kreskami | w hero prostokąty z kreskami zamiast zdjęcia lub produktu | hero typograficzne albo prawdziwe zdjęcie klienta |
| motyw „bo ładny” | wybór z listy 51 motywów bez związku z marką | uzasadnienie wyboru to przymiotnik | motyw z `recommendedThemes` presetu, kolor marki w bloku `@danaco:marka` |
| siatka sześciu kart „Od czego zacząć” | domyślna strona główna | sześć kart z ikonami strzałek | trzy zasady albo trzy kroki z numerami |
| gradientowa siatka w hero | motywy w stylu SaaS | rozmyte plamy bez znaczenia | gradient tylko wtedy, gdy marka ma go w znaku |

## Test koncepcji po złożeniu

1. Zasłoń nazwę i logo w zrzucie. Czy da się odgadnąć branżę i ton? Jeśli tak, strona ma charakter.
2. Przeczytaj tylko nagłówki sekcji strony głównej, jeden po drugim. Czy tworzą jedno zdanie o rdzeniu?
3. Czy jest jeden element, który obejrzysz najpierw (skala ≥ 7 razy treść na 1280 px)? Jeśli są trzy równorzędne, hierarchii nie ma.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-katalog` · danaco-id-0099 · plik `references/koncepcja-strony.md`
