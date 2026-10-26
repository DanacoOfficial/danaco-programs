---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/kryteria-jakosci.md
temat: "Po czym poznać sekcję z gotowca dobrą i słabą: progi liczbowe dla hero, cennika i stopki oraz lista kontrolna przed oddaniem"
---

# Kryteria jakości

Kiedy czytać ten plik: przed oddaniem strony albo sekcji z gotowców i wtedy, gdy wynik „wygląda poprawnie”, ale nie
masz pewności, czy jest dobry. Progi poniżej wynikają z trzech źródeł: pomiaru bloków kolekcji (`bloki-html-tailwind-4`,
wszystkie z zerem błędów w 375, 768 i 1280 px), przeglądu galerii wzorców (strony nagradzane i polecane: jedna dominująca skala,
prawdziwa treść, jeden akcent) oraz wzorców Danaco (Nexus Home, marka Nexus, e-kancelaria).

## Progi ogólne dla każdej sekcji

| Cecha | Dobrze | Błąd |
|---|---|---|
| skala | największy element ≥ 2,5 × treść (strona marki ≥ 8 ×) | nagłówek tylko o jeden stopień większy od treści |
| ton tekstu | trzy tony o różnicy ≥ 10 Lc | jeden szary na wszystko |
| akcent | 1–3 elementy na ekran, < 5% powierzchni | akcent w kartach, ikonach, obwódkach i linkach naraz |
| kontrast | WCAG ≥ 4,5:1, APCA ≥ 75 dla treści | `text-gray-400` na białym (2,5:1) |
| długość wiersza | 45–75 znaków (`max-w-prose` albo `max-w-[34rem]`) | akapit na całą szerokość |
| odstępy | skala 4 px; między grupami ≥ 2 × wewnątrz grupy | jednakowy odstęp wszędzie |
| promienie i cienie | 3 promienie, 2 cienie na stronie | `rounded-2xl shadow-lg` na wszystkim |
| treść | konkretna, po polsku, z liczbami klienta | lorem, tekst angielski, „tysiące klientów” |
| zasoby | lokalne | obrazy i kroje z cudzych hostów |
| stany | hover, `focus-visible`, disabled, błąd, pusty | tylko stan spoczynku |

## Hero

| Cecha | Próg |
|---|---|
| nagłówek | ≤ 8 wyrazów, ≤ 3 wiersze przy 1280 px, rozmiar ≥ 56 px (marka ≥ 80 px); na 375 px ≥ 36 px |
| obietnica | jedno zdanie: co dostaje kto; test: podstaw konkurenta, ma przestać pasować |
| opis | ≤ 2 zdania, 18 px, ton `ink-2`, szerokość ≤ 34 rem |
| działanie | 1 przycisk główny (≥ 48 px) i najwyżej 1 pomocniczy jako link z podkreśleniem |
| dowód | w pierwszym ekranie: liczba, okno produktu, rysunek albo zdjęcie klienta; nie ikona w kółku |
| wysokość | pierwszy ekran 375 px: nagłówek i przycisk widoczne bez przewijania |
| obraz | jeśli jest, to klienta albo własny rysunek; zdjęcie stockowe obniża ocenę (1 z 2 w rubryce) |

## Cennik

| Cecha | Próg |
|---|---|
| liczba planów | 3 (najwyżej 4); jeden wyróżniony odwróconym kolorem albo tłem, nie ramką neonową |
| cena | rozmiar ≥ 48 px, ≥ 3 × nazwa planu; jednostka i okres w drugim wierszu (`miesięcznie, netto`) |
| waluta | `199&nbsp;zł`, netto czy brutto nazwane w stopce cennika |
| lista funkcji | 3–5 pozycji na plan, ptaszek lub myślnik, bez ikon w kółkach |
| przycisk | czasownik z efektem („Wypróbuj 30 dni”), ≥ 48 px, w wyróżnionym planie najmocniejszy |
| przełącznik okresu | działa bez JavaScriptu (`has-checked:`), oba stany obejrzane na zrzucie |
| porównanie | tabela, gdy plany różnią się ≥ 5 funkcjami; nagłówki kolumn w `th scope="col"`, wiersze w `th scope="row"` |
| ostrożność | brak gwiazdek i dopisków drobnym drukiem zmieniających cenę |

## Stopka

| Cecha | Próg |
|---|---|
| cele dotyku linków | ≥ 40 px wysokości (`min-h-10`), na telefonie ≥ 44 px |
| kolumny | 3–4 po 3–5 linków; więcej to mapa serwisu, nie stopka |
| dane prawne | nazwa podmiotu, NIP lub REGON dla firm, polityka prywatności, cookies |
| formularz zapisu | etykieta (`label` lub `aria-label`), zdanie o wypisaniu i odesłanie do polityki prywatności |
| kontrast | tekst pomocniczy ≥ 4,5:1 także na ciemnym tle (`night-text`) |
| znak dekoracyjny | `aria-hidden="true"`, nie zasłania tekstu (nie nakłada się na linie prawne) |

## Lista kontrolna przed oddaniem

- [ ] Karta koncepcji istnieje i test zamiany nazwy przechodzi.
- [ ] Każda sekcja pochodzi z obejrzanego bloku; id bloków źródłowych zapisane.
- [ ] Wszystkie sekcje czytają te same tokeny (`kontrola-gotowca.py`: brak kolorów spoza tokenów i rozjazdu promieni).
- [ ] `kontrola-gotowca.py`: 0 błędów, ostrzeżenia przejrzane i uzasadnione.
- [ ] `podglad-bloku.sh` (albo `--strona` dla całości): 0 błędów w 375, 768 i 1280 px; zrzuty obejrzane.
- [ ] Osiem pytań wzrokowych odpowiedzianych dla każdej sekcji (`petla-wzroku.md`).
- [ ] Treść po polsku, `lang="pl"`, twarde spacje przy kwotach, brak lorem i emoji w ikonach.
- [ ] Brak zasobów z obcych hostów; kroje i ikony lokalne.
- [ ] Stany: fokus widoczny na każdej kontrolce, hover, disabled; pola z etykietami.
- [ ] Ciemny motyw (jeśli jest w zakresie): osobny zrzut i pomiar.
- [ ] Oddanie zawiera: ścieżki plików, id bloków, wyniki pomiaru, listę rzeczy nienaprawionych z powodem.

## Czego pomiar nie wykryje

Pomiar mierzy kontrast, przepełnienie, cele dotyku i fokus. Nie powie, że hero niczego nie obiecuje, że cennik ma plan, którego nikt nie
kupi, albo że dwie sekcje mówią różne rzeczy. To zadanie karty koncepcji i oczu: dlatego oglądanie zrzutu jest obowiązkowe, a
rubryka z `dobor-blokow.md` ma kryteria, których żadne narzędzie nie sprawdzi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/kryteria-jakosci.md`
