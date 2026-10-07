---
skill: copy-naglowki
danaco-id: danaco-id-0382
program: copy-naglowki
plik: references/rankingi-przyklady-i-proces.md
temat: "Rankingi nagłówków sprawdzone na przykładach: hero usługi, tematy e-maili, Google Ads, pełna sekcja hero produktu, zasady tematu e-maila i RSA, proces od briefu do testu"
---

# Rankingi nagłówków: przykłady i proces

**Kiedy czytać ten plik.** Sięgnij po niego, gdy chcesz zobaczyć, jak wygląda ranking prawdziwych wariantów, jak go czytać jak copywriter i jak z wyniku zbudować sekcję hero, temat e-maila albo zestaw nagłówków Google Ads. Wyniki sprawdzono 01.10.2026.

## Nagłówek hero usługi

```
copy-naglowki "Księgowość bez stresu dla firm z Krakowa" "Oszczędź 10 godzin miesięcznie na księgowości" "Biuro rachunkowe Kraków – rozliczamy VAT i ZUS za Ciebie" "Kompleksowe usługi księgowe na najwyższym poziomie" --fraza "biuro rachunkowe"
```

| Miejsce | Ocena | Nagłówek | Uwagi |
|---|---|---|---|
| 1 | 66 | Biuro rachunkowe Kraków – rozliczamy VAT i ZUS za Ciebie | fraza na początku, konkret VAT i ZUS, „za Ciebie” |
| 2 | 53 | Oszczędź 10 godzin miesięcznie na księgowości | liczba, tryb rozkazujący, brak frazy |
| 3 | 41 | Księgowość bez stresu dla firm z Krakowa | |
| 4 | 24 | Kompleksowe usługi księgowe na najwyższym poziomie | frazes „kompleksowe”, „na najwyższym poziomie” |

Czytanie jak copywriter:

- zwycięzca łączy frazę SEO z korzyścią;
- drugi wariant ma najmocniejszą obietnicę liczbową, ale bez frazy;
- połącz je: „Biuro rachunkowe w Krakowie: oszczędź 10 godzin miesięcznie na papierach” i oceń ponownie;
- liczba „10 godzin” musi mieć pokrycie w danych (średnia z danych klientów), inaczej to claim wprowadzający w błąd.

## Tematy e-maili

```
copy-naglowki --plik tematy.txt --typ email
```

| Miejsce | Ocena | Temat | Uwagi |
|---|---|---|---|
| 1 | 62 | Anna, Twoja kawa czeka – -15% do niedzieli | personalizacja, termin, liczba |
| 2 | 53 | Ostatni dzień darmowej dostawy!!! | claim „darmowej”, wiele wykrzykników, słowa spamowe |
| 3 | 46 | 3 sposoby na espresso jak z kawiarni | wartość, liczba |
| 4 | 35 | Czy Twój ekspres potrzebuje odkamieniania? | słowo rzadkie „odkamieniania” |
| 5 | 25 | Nowości w sklepie | nic konkretnego |
| 6 | 23 | NIE UWIERZYSZ, co zrobiliśmy z kawą | clickbait, wersaliki |

Zasady tematu e-maila:

- kluczowa treść w pierwszych około 35 znakach (telefon);
- co najwyżej jeden wykrzyknik, bez WERSALIKÓW i „$$$”;
- preheader dopowiada temat, nie powtarza go;
- długości sprawdź: `copy-limity -k email-temat` i `-k email-preheader`;
- w teście A/B tematów miarą jest otwarcie albo lepiej kliknięcie, bo otwarcia zawyża ochrona prywatności poczty Apple.

## Nagłówki Google Ads (RSA)

```
copy-naglowki --plik ads.txt --typ ads --fraza "ekspres"
copy-limity -k google-ads-naglowek --plik ads.txt
```

Ranking z próby: „Darmowa dostawa jutro” 44, „Espresso w 30 sekund” 43, „Cichy ekspres do biura” 43, „Ekspres Aroma 3000” 42, „Kawa jak z kawiarni w domu” 36.

- W RSA Google łączy nagłówki losowo, więc każdy musi działać samodzielnie i nie powtarzać innego.
- Zestaw 15 nagłówków ułóż z ról: 3–4 z frazą kluczową, 3 korzyści, 2 dowody (liczby, oceny), 2 oferta lub cena, 2 wezwania do działania, 1–2 marka.
- Google Ads nie przyjmie wykrzyknika w nagłówku ani nadmiaru wersalików (`copy-limity` to wskaże).

## Pełny przykład: sekcja hero produktu

Brief: ekspres Aroma 3000 dla osób pracujących z domu; obietnica: kawa jak z kawiarni bez wychodzenia; dowody: 30 s do espresso, 39 dB, 15 barów, młynek. Fraza SEO: „ekspres do kawy”.

```
copy-naglowki --plik hero.txt --typ hero --fraza "ekspres do kawy"
```

| Miejsce | Ocena | Nagłówek |
|---|---|---|
| 1 | 64 | Cichy ekspres do kawy – 39 dB, czyli ciszej niż rozmowa |
| 2 | 52 | Oszczędź 1200 zł rocznie na kawie na mieście |
| 3 | 48 | Espresso jak z kawiarni w 30 sekund |
| 4 | 42 | Koniec z kolejką po kawę. Ekspres Aroma 3000 |
| 5 | 37 | Ekspres do kawy, który mieli ziarna tuż przed parzeniem |
| 6 | 35 | Twoja poranna kawa bez wychodzenia z domu |
| 7 | 25 | Kawa, która budzi zmysły (ładne, ale bez konkretu: materiał na slogan) |
| 8 | 16 | Innowacyjny ekspres najwyższej jakości (dwa frazesy) |

Decyzja i budowa sekcji:

- **H1**: zwycięzca, bo łączy frazę z konkretem.
- **Podtytuł**: kąt oszczędności z dowodem, na przykład „Espresso w 30 sekund, młynek i 15 barów. Policz: 1200 zł rocznie zostaje w Twojej kieszeni” (kwotę policz z danych).
- **Wezwanie do działania**: czasownik z kolokacji, na przykład „Sprawdź cenę” albo „Zamów z dostawą jutro”.
- **Dowód pod wezwaniem**: ocena i liczba opinii z informacją o weryfikacji opinii.
- **Test A/B**: H1 „cisza” kontra H1 „oszczędność” (różne kąty).

Proces od briefu do zwycięzcy opisuje `SKILL.md`, w rozdziale 10.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-naglowki` · danaco-id-0382 · plik `references/rankingi-przyklady-i-proces.md`
