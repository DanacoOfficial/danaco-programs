---
skill: designlang
danaco-id: danaco-id-1075
program: designlang
plik: references/system-evaluation.md
temat: "Kryteria dobrego systemu projektowego z progami i rozjazdy ocen designlang z rzeczywistością"
---

# Ocena systemu projektowego

## Kiedy czytać ten plik

Przy audycie spójności wizualnej, raporcie dla klienta i porównaniu marek. Plik mówi, które liczby z designlang są wiarygodne, jak je czytać i czego program nie widzi.

## Dobry system to mało decyzji powtarzanych konsekwentnie

| Obszar | Dobrze | Źle (sygnał w wynikach) |
|---|---|---|
| tokeny | dwie warstwy: prymitywy (`blue-600`) i semantyka (`kolor-glowny`, `tekst-pomocniczy`); zmienne CSS | wartości wpisane wprost w style, `style=""` w HTML |
| paleta | 1 kolor główny z rampą, neutralne, 3–4 kolory stanów; łącznie 6–12 tokenów bazowych | wiele bliskich odcieni (`#aaa`, `#b0b0b0`, `#c4c4c4`), kolor główny z pewnością poniżej 70% |
| typografia | skala o stałym stosunku (1,2–1,333), 4–6 rozmiarów, 1–2 rodziny | rozmiary „na oko” (13, 14, 15, 19, 20, 22, 37 px) |
| odstępy | jednostka bazowa 4 lub 8 px, skala 4, 8, 16, 24, 32, 48 | 3, 5, 7, 9, 13, 17, 21, 27 px |
| kształt | 1–3 promienie, 2–3 poziomy cienia | promień inny w każdym komponencie |
| kontrast | tekst co najmniej 4,5:1, tekst duży i elementy interfejsu co najmniej 3:1 | jasnoszary tekst na białym, biały na pomarańczowym |
| stany | `:hover`, `:focus-visible`, `:disabled` zdefiniowane tokenami | brak widocznego fokusu |

## Które liczby czytać, a które nie

Zmierzone na stronach próbnych z `assets/` (10.10.2026):

| Wskaźnik | uporządkowana | chaotyczna |
|---|---|---|
| ocena | A 94/100 | C 73/100 |
| kolor główny | `#0b5fff`, pewność 100% | `#ff7a00`, pewność 50% |
| kolory | 6 | 11 |
| rozmiary pisma | 4 | 8 |
| wartości odstępów | 1 | 4 |
| promienie | 1 | 3 |
| pary kontrastu błędne | 0 z 1 | 2 z 2 |

- **Wiarygodne**: liczby (rozmiary, kolory, promienie), pewność koloru głównego, wartości w parach kontrastu.
- **Łagodne**: kategorie `score`. Strona chaotyczna dostaje 100 za dyscyplinę kolorów i typografii mimo 11 kolorów i 8 rozmiarów pisma, a uporządkowana tylko 55–70 za odstępy, choć ma czystą skalę 8 px (ekstrakcja wykryła jedną wartość). Ocenę literową traktuj jako sygnał do sprawdzenia liczb.
- **Niepełne**: stany `:hover`, `:focus` i odstępy 4, 16, 24, 32, 48 px nie wchodzą do tokenów; neutralny `#000000` pojawia się mimo że strona go nie używa. Porównuj z `scripts/zmienne-css.sh`.
- **Pary kontrastu** w `accessibility` pochodzą z elementów widocznych na pierwszym ekranie. Kontrast kolejnych sekcji sprawdź `scripts/kontrast.py` na parach z CSS.

## Raport spójności wizualnej

1. Tabela liczb (`scripts/tabela-liczb.py`) dla strony klienta i 2–3 konkurentów.
2. Lista par kontrastu użytych w interfejsie z wynikiem i proponowaną zmianą koloru.
3. Proponowana skala: kolor główny z rampą, neutralne, stany; typografia (stosunek, rozmiary); odstępy (baza 4 lub 8 px); promienie; cienie — jako tokeny dwuwarstwowe.
4. Lista rozbieżności ekstrakcji ze źródłem, żeby nikt nie przyjął niepełnych tokenów za prawdę.
5. Zrzuty przed i po (`shot-scraper`) przy proponowanych zmianach.

## Pułapki oceny

- Strona z jednym kolorem akcentowym użytym raz ma niską pewność koloru głównego, a to nie wada, tylko mała próbka: sprawdź kolor największego przycisku.
- Strony zewnętrzne zależą od banera cookies i leniwego ładowania: zrób `--wait 2000` i `--ignore-widgets`, a wynik porównaj ze zrzutem.
- Stan ciemny: osobne wywołanie `--dark`; paleta ciemna nie jest odwróceniem jasnej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `designlang` · danaco-id-1075 · plik `references/system-evaluation.md`
