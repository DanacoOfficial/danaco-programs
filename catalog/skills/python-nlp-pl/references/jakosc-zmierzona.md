---
skill: python-nlp-pl
danaco-id: danaco-id-0440
program: python-nlp-pl
plik: references/jakosc-zmierzona.md
temat: "Jakość zmierzona na zbiorze wzorcowym: lematyzacja spaCy i Stanza, encje, podobieństwo semantyczne MMLW z prefiksem zapytania, czytelność"
---

# Jakość zmierzona na zbiorze wzorcowym

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybierasz między spaCy a Stanzą do lematów, oceniasz wiarygodność encji, ustalasz progi
podobieństwa semantycznego albo tłumaczysz niskie lub ujemne wartości wskaźnika Flescha dla polskiego tekstu.

## Spis treści

1. Metoda pomiaru
2. Lematyzacja
3. Encje
4. Czas ładowania
5. Podobieństwo semantyczne MMLW
6. Progi i rankingi
7. Czytelność
8. Ograniczenia modeli
9. Typowe błędy

## 1. Metoda pomiaru

Pomiary wykonano 02.10.2026 na zbiorze wzorcowym opisanym ręcznie: 6 zdań z 26 lematami oraz 3 zdania z 7 encjami.
Powtórzysz je skryptem `scripts/ocena-lematow-i-encji.py` (lematy i encje) oraz `scripts/podobienstwo-mmlw.py`
(prefiks zapytania MMLW).

## 2. Lematyzacja

| Silnik | Trafność | Błędy |
|---|---|---|
| spaCy `pl_core_news_lg` | 73 % (19/26) | słowo z wielkiej litery na początku zdania zostaje bez zmian („Najlepsi”, „Przyjaciele”, „Wzięliśmy”, „Szliśmy”); „Rzeki” daje „Rzeka”; „poszły” daje „pojść”; „znaliśmy” daje „znać być” |
| spaCy, pierwsza litera zdania zamieniona na małą | 81 % (21/26) | zostają „najlepsi” (stopień najwyższy), „pojść” i formy z doczepionym „być” |
| Stanza `pl` (`tokenize,mwt,pos,lemma`) | 100 % (26/26) | brak; formy z „-śmy” są dzielone na dwa słowa, lemat bierz z `token.words[0].lemma` |

Wniosek: do lematów (słowa kluczowe, wyszukiwanie, statystyki słownictwa) używaj Stanzy. SpaCy wybierz, gdy
liczy się szybkość i encje. Przy spaCy nie licz lematów słów z wielkiej litery na początku zdania i usuwaj doczepione
„być” z form na -śmy i -ście.

## 3. Encje

Oba silniki osiągnęły precyzję 0,88 i czułość 1,00 (7 z 7 encji: osoby, organizacje i miejsca w odmianie, na przykład
„Płocku”, „Uniwersytetu Jagiellońskiego”). Jedyna nadmiarowa encja to `2019 roku` jako `date`, poprawna, ale spoza
wzorca. Encje są w formie z tekstu (odmienionej); do zestawień sprowadzaj je do mianownika lematyzacją Stanzy albo
słownikiem.

## 4. Czas ładowania

| Element | Czas |
|---|---|
| spaCy `pl_core_news_lg` | 0,7 s |
| Stanza | 2,2 s |
| MMLW | 0,4 s |
| kodowanie 100 zdań MMLW | 4,5 s (8 wątków) |

W osobnych pomiarach spaCy ładowało się w 0,4 s, Stanza w 2–4 s, textstat poniżej 1 s (brak modelu).

## 5. Podobieństwo semantyczne MMLW

Pomiar na 3 zapytaniach i 5 dokumentach:

| Wariant | Trafień top-1 | Podobieństwo do właściwego | Przewaga nad drugim | Średnio do niezwiązanego |
|---|---|---|---|---|
| bez prefiksu | 3/3 | 0,77–0,87 | 0,07–0,13 | 0,70 |
| prefiks `zapytanie: ` | 3/3 | 0,76–0,85 | 0,12–0,19 | 0,63 |

Prefiks zapytania, zgodnie z kartą modelu, wyraźnie zwiększa odstęp między trafieniem a resztą. Dokumenty koduj
bez prefiksu. Dla porównań symetrycznych (dokument z dokumentem) prefiks można pominąć. W prostym teście zapytanie o
automatyzację marketingu dało 0,775 dla zdania o tym samym temacie i 0,492 dla zdania o kocie.

## 6. Progi i rankingi

Nie używaj progów bezwzględnych w rodzaju „powyżej 0,5 znaczy podobne”: zdania zupełnie niezwiązane mają tu
0,6–0,7. Decyduj rankingiem (top-k), przewagą nad kolejnym wynikiem albo progiem skalibrowanym na kilkunastu ręcznie
ocenionych parach z danej domeny. Wektory normalizuj (`normalize_embeddings=True`), wtedy podobieństwo to iloczyn
skalarny.

## 7. Czytelność

Wzór Flescha z `textstat` dla polskiego dał w próbach wartości od −9 do −74. Skala angielska 0–100 nie przenosi się
na polskie długie wyrazy, więc ujemne wartości są normalne. Do raportu dla klienta używaj `fog-pl`, a Flescha tylko do
porównań wersji tego samego tekstu. Skrypt `scripts/czytelnosc-zdan.py` wskazuje zdanie o najniższym wyniku, czyli
najtrudniejsze do redakcji punktowej.

## 8. Ograniczenia modeli

Model spaCy `pl_core_news_lg` i Stanza `pdb` są modelami ogólnego języka pisanego. Na tekstach potocznych lub z
błędami (transkrypcje mowy, komentarze) jakość lematyzacji i składni spada. `textstat` nie ma dedykowanej polskiej
listy łatwych słów, więc wskaźnik Dale-Chall dla polskiego jest mniej wiarygodny niż Flesch.

## 9. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| lemat zdania zaczynającego się od wielkiej litery jest niezmieniony | wada lematyzera spaCy | Stanza albo mała litera na początku zdania |
| „znać być” zamiast „znać” | doczepione „być” w formie na -śmy | usuń „być” lub użyj Stanzy |
| wszystko „podobne” przy progu 0,5 | próg bezwzględny | ranking top-k |
| ujemny Flesch | skala angielska | porównuj tylko wersje tego samego tekstu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-nlp-pl` · danaco-id-0440 · plik `references/jakosc-zmierzona.md`
