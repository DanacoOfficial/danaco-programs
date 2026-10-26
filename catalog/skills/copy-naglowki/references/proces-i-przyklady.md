---
skill: copy-naglowki
danaco-id: danaco-id-0382
program: copy-naglowki
plik: references/proces-i-przyklady.md
temat: "Proces od briefu do zwycięskiego nagłówka, bank kątów, odczyt rankingów hero, e-mail i Google Ads"
---

# Proces i przykłady rankingów

Kiedy czytać ten plik: gdy trzeba napisać warianty nagłówka od zera, przeczytać ranking jak
copywriter (nie tylko po ocenie) albo złożyć z wyników sekcję hero, temat e-maila lub zestaw RSA.
Wyniki rankingów sprawdzono programem `copy-naglowki` 1.0.

## Od briefu do zwycięzcy

1. Brief w jednym zdaniu: dla kogo, jaki problem, jaka obietnica, jaki dowód. Bez niego nie pisz.
2. 5–8 kątów z banku niżej, po 3–5 wariantów na kąt — razem 20–40, jeden w wierszu pliku.
3. `copy-naglowki --plik warianty.txt --typ hero --fraza "…"`; odrzuć dolną połowę, popraw warianty
   z uwagami (frazes, słowo rzadkie, brak konkretu).
4. Połącz mocne elementy: zwycięzca z frazą + liczba z drugiego miejsca → nowy wariant, ocena ponownie.
5. Szlif brzmienia finalistów: `rytm`, `rymy`; kontrole: `copy-claimy`, `copy-limity`, `copy-ton`.
6. 2–4 finalistów różnych kątów → `copy-ab proba` → test → `copy-ab wynik`.

## Bank kątów

| Kąt | Szkielet |
|---|---|
| wynik | „[efekt liczbowy] w [czas]” |
| ból | „Koniec z [ból]. [rozwiązanie]” |
| łatwość | „[efekt] jednym [kliknięciem]” |
| oszczędność | „Oszczędź [kwota lub czas] na [czynność]” |
| dowód | „[liczba] [klientów] [robi X] z [marka]” |
| porównanie | „[cecha] jak [punkt odniesienia], [przewaga]” |
| tożsamość | „Dla tych, którzy [wartość]” |
| ciekawość | „Dlaczego [nieoczywisty fakt]?” |

Rzemiosło: korzyść przed cechą, liczba przed przymiotnikiem, „Ty” przed „my”, najważniejsze słowa
na początku (nagłówek bywa ucinany), jedna myśl na nagłówek, gra słów tylko zrozumiała w sekundę.

## Hero usługi

| Miejsce | Ocena | Nagłówek | Odczyt |
|---|---|---|---|
| 1 | 66 | Biuro rachunkowe Kraków – rozliczamy VAT i ZUS za Ciebie | fraza na początku, konkret, „za Ciebie” |
| 2 | 53 | Oszczędź 10 godzin miesięcznie na księgowości | najmocniejsza obietnica liczbowa, bez frazy |
| 3 | 41 | Księgowość bez stresu dla firm z Krakowa | ogólnik, brak „Ty” |
| 4 | 24 | Kompleksowe usługi księgowe na najwyższym poziomie | dwa frazesy |

Połącz 1 i 2: „Biuro rachunkowe w Krakowie: oszczędź 10 godzin miesięcznie na papierach” —
pod warunkiem, że „10 godzin” wynika z danych klientów.

## Tematy e-maili

Kluczowa treść w pierwszych ok. 35 znakach (telefon), najwyżej jeden wykrzyknik, bez wersalików
i słów spamowych; preheader dopowiada temat. Ranking z przepisu paczki: personalizacja z terminem
i liczbą (62) wygrywa z „Ostatni dzień darmowej dostawy!!!” (kary i ryzyko filtra), a „Nowości
w sklepie” i clickbait wersalikami lądują na końcu. Długości sprawdź `copy-limity -k email-temat`.

## Zestaw RSA (Google Ads)

Google łączy nagłówki w dowolne trójki — każdy musi działać samodzielnie. 15 nagłówków z ról:
3–4 z frazą, 3 korzyści, 2 dowody, 2 oferta lub cena, 2 wezwania, 1–2 marka. Wywołanie:
`copy-naglowki --plik ads.txt --typ ads --fraza "ekspres"`, potem
`copy-limity -k google-ads-naglowek --plik ads.txt` (wykrzykniki i wersaliki Google odrzuca).

## Sekcja hero produktu

Brief: ekspres Aroma 3000 dla pracujących z domu, dowody 30 s, 39 dB, 15 barów, młynek; fraza
„ekspres do kawy”. Kolejność decyzji: H1 = zwycięzca z frazą i konkretem („Cichy ekspres do kawy –
39 dB, czyli ciszej niż rozmowa”); podtytuł = drugi kąt z dowodem (oszczędność policzona z danych);
wezwanie = czasownik z kolokacji („Sprawdź cenę”, „Zamów z dostawą jutro”); pod wezwaniem dowód
(ocena i liczba opinii z informacją o weryfikacji); test A/B dwóch H1 różnych kątów. Ładne, lecz
bez konkretu „Kawa, która budzi zmysły” to materiał na slogan, nie na H1.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-naglowki` · danaco-id-0382 · plik `references/proces-i-przyklady.md`
