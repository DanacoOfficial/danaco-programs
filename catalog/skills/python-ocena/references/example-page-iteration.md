---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/example-page-iteration.md
temat: "Rozpracowana pętla zrzut, pomiar, poprawa na stronie usługowej w trzech iteracjach: co pokazały miary, co oko, jakie zmiany CSS naprawiły które uwagi"
---
# Przykład: pętla na stronie usługowej

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy chcesz zobaczyć całą pętlę pomiaru na jednym zadaniu: od strony, która „jakoś wygląda”, przez poprawki prowadzone uwagami skryptu, do wersji z ideą.
Strony przykładu są w `assets/strony/` (`petla-0-slaby.html`, `petla-1-kontrast.html`, `petla-2-hierarchia.html`), plansza z zrzutami w `assets/przyklady/petla-strona.jpg`.

## Zlecenie

Strona startowa usługi księgowej dla jednoosobowych firm: obietnica „odpowiedź księgowej w dwa dni robocze”, jedna cena, przycisk „Załóż konto”. Kryteria ukończenia, ustalone **przed**
pierwszą wersją: brak uwag `ocena-ekranu.py` w szerokościach 1280 i 390 px, obejrzany zrzut w obu szerokościach, idea widoczna w pierwszym ekranie.

Pętla:

```bash
for s in 0 1 2; do for w in 1280 390; do
  node $SKILL_DIR/scripts/zrzut-ramki.mjs file://$PWD/petla-$s.html zrzuty/p$s-$w.png --szer $w --wys $([ $w = 390 ] && echo 844 || echo 800)
done; done
python-ocena $SKILL_DIR/scripts/ocena-ekranu.py zrzuty/p?-1280.png zrzuty/p?-390.png | column -t -s$'\t'
```

## Iteracja 0: wersja „z głowy”

Blady fiolet na jasnofioletowym tle, nagłówek 30 px w wadze 300, akapit 11 px, przycisk 11 px. Wynik pomiaru (1280 px): `kontrast_p10` 1,31, 100% tekstu poniżej 4,5, `oddech` 0,96,
`skala_pisma` 2,73. Uwagi: `kontrast`, `hierarchia`, `pustka`. Na 390 px: `kontrast`, `pustka`. Oko potwierdza: strona jest prawie pusta, a tekst ledwo widać.

Typowy błąd agenta: oddać taką stronę, bo „wszystko jest na swoim miejscu”. Struktura i treść są poprawne; wady są wizualne i mierzalne.

## Iteracja 1: naprawa tego, co wskazały uwagi

Zmiany wynikające wprost z uwag: kontrast (ciemny atrament `#1d1a26` na tle `#f4f1fa`, przycisk `#3b2a78` z białym napisem), rozmiary (nagłówek 44 px, akapit 18 px, przycisk 17 px
z odstępem 14 × 26 px). Pomiar: `kontrast_p10` 11,84 (1280) i 11,92 (390), `tekst_ponizej_4_5` 0, `skupienie_uwagi` wzrosło z 0,19 do 0,44. Ale zostały uwagi:

| Szerokość | Uwagi | Co znaczą |
|---|---|---|
| 1280 | `hierarchia`, `pustka` | `skala_pisma` 2,44 poniżej 3,0 dla landingu; `oddech` 0,91: strona nadal prawie pusta |
| 390 | `przepelnienie` | 55 px: długie słowo „jednoosobowych” przy nagłówku 44 px wychodzi poza ekran |

Przepełnienie na telefonie widać w zrzucie: nagłówek jest ucięty przy prawej krawędzi. **To wada, którą agent przeoczy bez pomiaru po drugiej szerokości**: na 1280 px strona jest w porządku.
Poprawka mimo to nie polega na zmniejszeniu pisma, tylko na zmianie układu na wąskim ekranie.

## Iteracja 2: koncepcja zamiast kosmetyki

Dwie uwagi, `hierarchia` i `pustka`, mówią to samo: strona nie ma środka ciężkości. Zamiast powiększać nagłówek, wracamy do koncepcji (`references/evaluation-workflow.md`, krok 0):

- rdzeń usługi: czas odpowiedzi człowieka, nie „księgowość online”;
- idea: obietnica w jednym znaku. **Cyfra „2”** w skali 236 px jako bohater ekranu, podpis „dni robocze na odpowiedź księgowej”, nagłówek mówi to samo ludzkim językiem
  („Zapytasz rano, we wtorek masz odpowiedź”);
- test koncepcji: po zasłonięciu nazwy firmy nadal wiadomo, co jest obiecane? Tak.

Wykonanie: papier `#f6f1e7`, atrament `#1d1a16`, jeden akcent (zieleń `#1f4d3a`) na cyfrę i przycisk, krój Bricolage Grotesque na cyfrę i nagłówki, Inter na tekst, układ dwóch kolumn na 1280 px
i jednej na telefonie. Pomiar: brak uwag w obu szerokościach; `skala_pisma` 13,1 (1280) i 8,3 (390), `kontrast_p10` 6,41, `oddech` 0,84 i 0,59, `przepelnienie_px` 0.

Co pomiar i oko dały tu razem:

| Obserwacja | Źródło |
|---|---|
| nagłówek wyszedł poza ekran na 390 px w wersji 1 | pomiar `przepelnienie_px` 55 i zrzut |
| nazwa „Rachunek” i podpis stykały się bez odstępu na 390 px w pierwszym zrzucie wersji 2 | tylko oko; poprawka: `flex-wrap` i odstęp 8 × 24 px w nagłówku |
| `skupienie_uwagi` spadło z 0,44 do 0,33 po wprowadzeniu cyfry | pomiar: miara liczy `h1` i przycisk, a bohaterem jest cyfra. Po wskazaniu celu `--cel .liczba` wynosi 0,43 (1280) i 0,44 (390) |

Ostatnia obserwacja jest ważna: miara mierzy to, co jej wskażesz. Gdy bohaterem ekranu nie jest `h1` (cyfra, zdjęcie, wykres), wskaż go przez `--cel SELEKTOR` w `zrzut-ramki.mjs`,
inaczej wynik „spadł” mówi o miarze, nie o stronie.

## Wynik pętli

| Wersja | 1280 px: uwagi | 390 px: uwagi | `kontrast_p10` | `skala_pisma` (1280) |
|---|---|---|---:|---:|
| 0 | kontrast, hierarchia, pustka | kontrast, pustka | 1,31 | 2,73 |
| 1 | hierarchia, pustka | przepelnienie | 11,84 | 2,44 |
| 2 | brak | brak | 6,41 | 13,11 |

Wersja 2 ma kontrast niższy niż wersja 1 (6,41 wobec 11,84) i to jest właściwe: próg to 4,5, a nie „im więcej, tym lepiej”; atrament z ciepłej szarości i przygaszony tekst pomocniczy
tworzą hierarchię, której maksymalny kontrast nie tworzy. Dane: `assets/kalibracja/petla-strona.tsv`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/example-page-iteration.md`
