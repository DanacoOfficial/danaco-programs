---
skill: scribus
danaco-id: danaco-id-0607
program: scribus
plik: references/koncepcja-i-siatka.md
temat: "Koncepcja układu, siatka, marginesy, spady i formaty: jak z pustej strony dojść do druku z ideą"
---

# Koncepcja, siatka i spady

## Kiedy czytać ten plik

Zanim ustawisz pierwszą ramkę. Układ bez koncepcji jest poprawny i płaski; układ bez siatki jest przypadkowy.

## Koncepcja w jednym zdaniu

Zapisz: **co odbiorca ma zrobić albo poczuć, i jaka jedna forma to niesie.** Przykłady z wzorów paczki:

| Materiał | Idea | Jedna forma |
|---|---|---|
| wizytówka pracowni ceramiki | znak to kształt gliny: litera większa niż kartka | litera „K” 230 pt ucięta krawędzią cięcia, kolor ciepły |
| plakat festiwalu literatury | słowa dojrzewają jak zboże | tytuł „Żniwa słów” wypełnia szerokość, żółty tylko w linii i podtytule |
| ulotka warsztatów | glina zapamiętuje ręce | hasło tak duże, że zajmuje 40% awersu, obraz do spadu |

Wzorce galerii (grupa druk) mają to samo: **jedna silna decyzja** (skala typu, kolor tła, wycięcie, rytm powtórzeń),
a resztę układu jej służy. Banały do wycięcia: tytuł wyśrodkowany bez powodu, zdjęcie stockowe z podpisem, trzy równe
karty, gradient jako ozdoba, 5 krojów, tekst w kolorze prawie niewidocznym, brak powietrza.

## Hierarchia: trzy poziomy, nie siedem

| Poziom | Rola | Skala względem treści |
|---|---|---|
| 1 | tytuł lub znak: jedno spojrzenie z 3 metrów (plakat) albo 1 sekunda (wizytówka) | 4–10× tekst |
| 2 | informacja: kiedy, gdzie, ile | 1,8–3× tekst |
| 3 | szczegóły: treść, stopka, adres | tekst (9–11 pt ulotka, 7,5 pt wizytówka) |

Skala między poziomami ma być wyraźna (min. 1,6×); trzy zbliżone rozmiary czytają się jako brak hierarchii.

## Siatka

- **Marginesy**: wizytówka 6 mm, ulotka A5 12 mm, katalog A5 14 mm, plakat A3 6% szerokości, papier firmowy 25 mm z lewej
  (wpięcie i dziurkowanie), 20 mm z prawej. Wewnętrzne odstępy ramek tekstu 0, żeby krawędź tekstu leżała na siatce
  (`skladlib.ramka_tekstu`).
- **Kolumny**: plakat 12 kolumn (tekst w 5, podtytuł w 5,6 kolumny), ulotka i katalog 2 kolumny z 8 mm rynsztoku.
  Stała lewa krawędź dla całego tekstu; wyrównanie do lewej, justowanie tylko przy kolumnach od 60 mm i z dzieleniem.
- **Linia bazowa**: interlinia stała w punktach (rozmiar × 1,35–1,5 dla tekstu, × 0,9–1,0 dla dużych tytułów). Odstępy
  akapitów wielokrotnością interlinii.
- **Pustka to element**: dolne 25–35% plakatu i górna część rewersu ulotki bywają puste celowo; wypełnienie wszystkiego
  jest typowym błędem.

## Spad i strefa bezpieczna

| Format | Spad | Strefa bezpieczna od cięcia |
|---|---|---|
| wizytówka, ulotka, katalog, plakat do A3 | 3 mm | 3–5 mm (tekst, znak) |
| plakat A2 i większy | 5 mm | 8–10 mm |
| zszywka, grzbiet klejony | 3 mm | 8–10 mm od grzbietu |

Każde tło, obraz i kolor sięgający krawędzi musi **wystawać o spad** (`skladlib.tlo_na_spad`, obraz od −3 mm).
Test: `danaco-preflight --spad-min 3`. Ramki ze spadem ustawia `scribus.setBleeds` (`nowy_dokument`), eksport używa
`useDocBleeds`. Znak ucięty cięciem (wizytówka z literą) jest świadomą decyzją i musi wychodzić poza spad.

## Formaty (po przycięciu, mm)

| Wyrób | Wymiar | Uwagi |
|---|---|---|
| wizytówka | 90 × 50 (też 85 × 55) | 2 strony, papier 350 g |
| ulotka | A6 105 × 148, A5 148 × 210, DL 99 × 210 | A5 dwustronna |
| plakat | A3 297 × 420, A2 420 × 594, B1 700 × 1000 | od A2 spad 5 mm |
| katalog / broszura | A5, A4 | strony wielokrotność 4 |
| papier firmowy | A4 210 × 297 | DIN 5008: okno DL, znaczniki 105 i 210 mm |

Do `nowy_dokument` zawsze krotka w milimetrach, nigdy `PAPER_A4` z `UNIT_MILLIMETERS` (strona wychodzi 2,83× za duża).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scribus` · danaco-id-0607 · plik `references/koncepcja-i-siatka.md`
