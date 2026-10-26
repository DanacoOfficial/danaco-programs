---
skill: copy-konkurencja
danaco-id: danaco-id-1068
program: copy-konkurencja
plik: references/czytanie-wynikow.md
temat: "Jak z wyniku rozbioru wyciągnąć stół kategorii, wyróżniki konkurentów i wolne miejsce na obietnicę"
---

# Czytanie wyników

Kiedy czytać ten plik: masz wynik `copy-konkurencja` dla co najmniej dwóch stron i trzeba z niego zbudować wniosek do briefu.

## Trzy warstwy komunikacji

1. Stół kategorii: frazy wspólne dla co najmniej dwóch konkurentów (`wspolne_slownictwo`). To minimum, które musi być na stronie klienta, lecz nie jest hasłem, bo nie wyróżnia. Mów to krótko.
2. Wyróżniki konkurentów: `unikalne`, `claimy`, `dowody_spoleczne`, `obietnice_z_liczbami`. Pokazują, o co konkurują i na jakim dowodzie opierają obietnicę.
3. Wolne miejsce: to, czego nikt nie mówi, a klient naprawdę ma. Źródłem są podpowiedzi klientów (`copy-podpowiedzi`) i fakty od klienta: czas odpowiedzi, specjalizacja branżowa, gwarancja terminów, lokalność.

## Co czytać w których polach

| Pole | Co z niego wynika |
|---|---|
| `h1`, `hero_podtytul` | obietnica główna konkurenta; porównaj, czy wszyscy obiecują to samo |
| `h2` | kolejność argumentów; sekcja „Cennik” wysoko oznacza konkurencję opartą na cenie |
| `cta` | etap lejka: „Załóż darmowe konto” to niskie ryzyko, „Zapytaj o ofertę” wyższe |
| `perspektywa` | `ty` większe od `my` to język korzyści klienta; przewaga `my` to język firmy |
| `fog_pl` | poziom czytelności; własny tekst poniżej poziomu konkurencji jest łatwiejszy |
| `claimy` | superlatywy i gwarancje: sprawdź, czy mają pokrycie, zanim zaczniesz je naśladować (`copy-claimy`) |
| `ceny` | strategia ujawniania cen: jawne, od-do, brak |
| `dowody_spoleczne` | rodzaj dowodu: liczba klientów, liczba opinii, ocena, rekomendacja |
| `json_ld` | dane strukturalne: `Product`, `FAQPage`, `Organization`; brak FAQ u konkurencji to szansa na rozszerzony wynik |

## Rozpracowany przykład na stronach próbnych

Strony `assets/strona-a.html` i `assets/strona-b.html`:

- Stół: osobisty księgowy, jedna aplikacja, faktury i dokumenty z KSeF. Obie strony obiecują to samo, więc powtórzenie tego w H1 nie wyróżni.
- Pierwsza strona wyróżnia się darmowym kontem, cennikiem jawnym (99 zł i 249 zł), stażem (12 lat) i skalą (3 000 firm, 1 200 opinii) oraz gwarancją terminowości.
- Druga wyróżnia się kadrami i płacami, obsługą spółek, czasem realizacji (2 dni robocze) i rekomendacją (97% klientów poleca).
- Wolne miejsce: obie mówią o aplikacji i księgowym, żadna o tym, co klient dostaje w terminie rozliczeń ani o branżowej specjalizacji. Jeśli klient obsługuje wyłącznie sklepy internetowe i rozlicza VAT OSS, to jest kandydat na H1 z dowodem w postaci liczby takich klientów.
- Język: obie strony mają FOG-PL około 8. Tekst na poziomie 6–7 będzie łatwiejszy od obu.
- Perspektywa: pierwsza strona prawie nie mówi o sobie (ty 10, my 1), druga częściej (my 4). Przy pisaniu pod klienta niezdecydowanego przewaga `ty` jest standardem kategorii, nie wyróżnikiem.

## Wnioski do briefu

Dla każdego wniosku zapisz dowód (pole wyniku), aby brief nie opierał się na wrażeniu. Wniosek bez dowodu w danych klienta nie nadaje się na obietnicę główną: dowód klienta jest warunkiem, bo obietnica bez pokrycia kończy się odmową zgody klienta albo ryzykiem prawnym. Obietnicę główną pozycjonuj więc w trzech krokach: wolne miejsce, to, co klient ma, dowód.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-konkurencja` · danaco-id-1068 · plik `references/czytanie-wynikow.md`
