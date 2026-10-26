---
skill: evidence-nowy
danaco-id: danaco-id-0131
program: evidence-nowy
plik: references/struktura-raportu.md
temat: "Jak zbudować raport dla klienta lub zarządu: wniosek najpierw, potem dowód, jedno pytanie na sekcję"
---

# Struktura raportu: wniosek najpierw, dowód potem

## Kiedy czytać ten plik

Przed napisaniem pierwszego zapytania. Model zwykle zaczyna od tabeli danych i dopisuje opis na końcu; odbiorca z
zarządu czyta pierwszy ekran i na tym kończy. Układ odwraca kolejność: najpierw odpowiedź, potem dowód, na końcu szczegóły.

## Układ strony (wzór: `assets/wzorzec-raportu/pages/index.md`)

| Warstwa | Co zawiera | Po czym poznać, że jest dobra |
|---|---|---|
| 1. Wniosek | jedno zdanie z liczbą wyliczoną z danych: „Przychód rośnie: 2 480 158 zł, +17,8% wobec 2025” | czytelnik zna odpowiedź, nie przewijając; liczba w zdaniu pochodzi z `{...}`, nie z głowy |
| 2. Kontekst | zdanie lub dwa: co dominuje, co się wyróżnia, jakie okno czasu | nie powtarza wniosku, dodaje „dlaczego” albo „gdzie” |
| 3. Wskaźniki | 3-4 kafelki: wartość, jednostka, okres | najwyżej 4; każdy odpowiada na pytanie, które padło w zleceniu |
| 4. Dowód | wykres z tytułem-wnioskiem, pod nim tabela z dokładnymi wartościami | tytuł mówi, co widać („Warszawa przewodzi”), a nie czym jest wykres („Przychód wg miast”) |
| 5. Szczegóły i źródło | tabele pomocnicze, okres danych, źródło, data wygenerowania | stopka z datą danych; bez niej raportu nie da się zweryfikować po miesiącu |

## Zasady

1. **Jedno pytanie na sekcję, jeden wykres na pytanie.** Wykres bez pytania usuń.
2. **Tytuł strony (front matter) jest krótką nazwą**, wniosek idzie do osobnego akapitu na górze. Evidence wypisuje `title` jako
   nagłówek pierwszego poziomu; długi wniosek w `title` łamie się w menu i w karcie przeglądarki.
3. **Liczby w zdaniach z danych.** Zapytanie zwraca jeden wiersz wskaźników (`wskazniki`), a tekst pisze
   `{zl(wskazniki[0].przychod)}`. Wniosek, który nie zmieni się po zmianie danych, jest wpisany z głowy.
4. **Porównuj to samo z tym samym.** Okres 2026 (I-IX) z okresem 2025 (I-IX), nie z całym rokiem; niepełny miesiąc oznacz albo pomiń.
5. **Wskaźnik z jednostką i okresem w etykiecie** („Przychód I-IX 2026”), nie samo „Przychód”.
6. **Filtr tylko tam, gdzie odbiorca go użyje**, z wartością domyślną „Wszystkie”. Wniosek na górze nie zależy od filtra:
   odbiorca bez kliknięcia widzi jedną, stałą odpowiedź.
7. **Bez nawigacji, której raport nie potrzebuje:** `sidebar: never`, `hide_breadcrumbs: true`, `hide_toc: true` w front matter
   (zmierzone: znikają menu boczne „Home”, ścieżka okruszków i angielskie „On this page”; stopka „Built with Evidence” też).
8. **Dane jawne.** Wszystko w `build/` pobierze każdy odbiorca: agregaty zamiast rekordów, brak danych osobowych.

## Wygląd: decyzje zamiast domyślnych

Galeria wzorców (`wzorce-przegladaj`, strony nagradzane) łączy trzy cechy: jedna duża skala typografii na pierwszym ekranie,
ściśle ograniczona paleta i dużo pustej przestrzeni. Raport Evidence domyślnie ma wszystko w jednej skali pisma i dziesięć
kolorów. Przenieś trzy decyzje:

| Decyzja | Wartość we wzorcu | Powód |
|---|---|---|
| skala | wniosek 1,9 rem, waga 650; kafelek 1,7 rem; reszta 1 rem | oko znajduje odpowiedź w 2 s |
| kolor | jeden akcent `#0072B2` (pasek kafelka, wykres), reszta grafit i szarość | akcent oznacza „to jest dane”, nie ozdobę |
| rytm | odstęp 2 rem między sekcjami, kafelki w siatce `auto-fit` | układ składa się w jedną kolumnę przy 375 px bez poziomego przewijania |

Banały do uniknięcia: trzy karty z ikonami emoji, gradient w tle, wykres kołowy, dziesięć serii w jednym wykresie,
tytuł „Wykres 1”. Własny CSS wstaw blokiem `<style>` na końcu strony (działa; selektory na własne klasy).

Wygląd oceń zrzutem: `scripts/zbuduj-i-sprawdz.sh` zapisuje PNG w 375 i 1280 px, obejrzyj je narzędziem Read i sprawdź:
czy wniosek mieści się w 4 liniach przy 375 px, czy oś nie jest obcięta, czy kafelki nie mają różnej wysokości.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `evidence-nowy` · danaco-id-0131 · plik `references/struktura-raportu.md`
