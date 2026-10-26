---
skill: mitosis
danaco-id: danaco-id-1092
program: mitosis
plik: references/koncepcja-biblioteki.md
temat: "Decyzja przed biblioteką wielostackową: które komponenty przenosić, trzy kierunki, test przenośności i banały dziedziny"
---

# Koncepcja biblioteki

Kiedy czytać ten plik: ktoś prosi o „ten sam komponent w React i Vue” albo o bibliotekę marki niezależną od frameworka, a Ty musisz ustalić, co w ogóle przenosić.

## Pytanie otwierające

Kto utrzymuje źródło i kto korzysta z wyniku? Mitosis przenosi koszt: zamiast dwóch implementacji utrzymujesz jedną w ograniczonym dialekcie, a wynik jest generowany. To się opłaca, gdy konsumentów w różnych frameworkach jest co najmniej dwóch i oba będą żyły dłużej niż kilka miesięcy. Przy jednym konsumencie piszesz komponent wprost.

## Trzy kierunki, które różnią się ideą

| Kierunek | Idea | Dla kogo | Jak wygląda praca |
|---|---|---|---|
| kontrakt marki | źródło `.lite.tsx` jest umową zachowania komponentu, a frameworki to tylko jej wykonania | zespół z aplikacjami w dwóch stosach | niewielka biblioteka prostych komponentów (przycisk, cena, panel), konfiguracja z trzema celami, kontrola wyniku w CI |
| pilot jednego komponentu | zanim zainwestujesz, sprawdź na jednym komponencie, czy dialekt wystarcza | klient przed decyzją o migracji | jeden średnio złożony komponent, build, `sprawdz-cele`, obejrzenie w katalogach, lista ograniczeń na jednej stronie |
| wspólny rdzeń z dwóch implementacji | z dwóch istniejących komponentów wydziel to, co jest wspólne, resztę zostaw natywną | zespół z istniejącym długiem w dwóch stosach | komponent w `.lite.tsx` ma tylko stan i strukturę, a specyfika frameworka (animacje, formularze) zostaje poza nim |

Wybierz jeden kierunek i zapisz go w pierwszym zdaniu opisu biblioteki.

## Co przenosić, a czego nie

Dobrze przechodzą komponenty prezentacyjne o prostym stanie: przyciski, karty, ceny, panele rozwijane, listy z `For`, warunki z `Show`. Źle przechodzą komponenty zależne od biblioteki frameworka: formularze z walidacją danego stosu, routing, zarządzanie stanem globalnym, animacje powiązane z cyklem życia frameworka. Takie części zostaw poza biblioteką i wstrzykuj przez właściwości albo `Slot`.

## Test przenośności

1. Czy komponent wygenerowany dla każdego celu przechodzi `sprawdz-cele` bez błędów i bez nieistniejących nazw?
2. Czy zachowanie jest takie samo w każdym celu? Sprawdź je w katalogach (`ladle` dla React, `histoire` dla Vue) zrzutem tej samej sytuacji, nie samą kompilacją.
3. Czy ktoś, kto zna tylko jeden framework, umie zmienić komponent w `.lite.tsx` bez znajomości pozostałych?
4. Czy lista ograniczeń dialektu mieści się na jednej stronie? Jeśli rośnie, kierunek jest zły dla tego komponentu.

## Banały do ominięcia

- „Kompilujemy wszystko do wszystkiego”: celów jest tyle, ile frameworków u konsumentów. Dodatkowe cele są kosztem utrzymania bez odbiorcy.
- Komponent z logiką biznesową w środku: przenosi się wszystko, także błędy. Logikę trzymaj w osobnym module i wstrzykuj.
- Sprawdzanie tylko jednego celu: wynik innych bywa wadliwy mimo zielonego buildu.
- Ręczne poprawianie plików w `output/`: następny build je nadpisze.
- Użycie dowolnych hooków Reacta w `.lite.tsx`: przechodzi tylko podzbiór.

## Rozpracowany przykład: panel rozwijany marki

Domyślny wybór to „przycisk, bo najprostszy”. Z pytania „który komponent marki dziś jest utrzymywany w dwóch kopiach i się rozjeżdża” wynika inny: panel rozwijany z odpowiedziami (FAQ), bo ma stan, `Slot`, `Show`, odwołanie do elementu i `onMount`, więc to prawdziwy sprawdzian dialektu. Pilot pokazuje (`assets/Panel.lite.tsx`), że wszystkie te elementy przechodzą do React, Vue i Svelte, a lista ograniczeń to cztery punkty (nazwa `state`, brak własnych hooków, `css` z `stylesType: "style-tag"`, Svelte w składni 3 i 4). Decyzja „migrujemy panel, formularze zostają natywne” wynika z idei pilota, a nie z liczby komponentów.

## Po koncepcji

Zapisz kierunek i listę komponentów do przeniesienia, napisz je w `src/*.lite.tsx`, zbuduj, uruchom `sprawdz-cele`, obejrzyj wynik w docelowych katalogach i dopiero potem przekaż bibliotekę zespołom.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitosis` · danaco-id-1092 · plik `references/koncepcja-biblioteki.md`
