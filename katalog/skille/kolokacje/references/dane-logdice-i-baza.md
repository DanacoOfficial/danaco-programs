---
skill: kolokacje
danaco-id: danaco-id-0408
program: kolokacje
plik: references/dane-logdice-i-baza.md
temat: "Dane kolokacji: korpus FineWeb-2, miara logDice, wzorce, tabele bazy SQLite, Wikisłownik, próbka akapitów do konkordancji, licencje"
---

# Dane kolokacji, logDice i baza SQLite

## Kiedy czytać ten plik

Czytaj go, gdy trzeba zrozumieć, skąd pochodzą kolokacje i jak czytać liczby przy wyrazach (logDice i liczność), napisać
własne zapytanie SQL do bazy kolokacji, ustalić, co wolno opublikować z danych, albo zdiagnozować brak danych. Opis
dotyczy programu `kolokacje` w wersji 1.0 (warsztat-copy z 1 października 2026).

## Spis treści

1. Źródła danych
2. Jak czytać wynik i logDice
3. Wzorce kolokacji
4. Baza SQLite
5. Próbka akapitów do konkordancji
6. Licencje i atrybucja
7. Błędy związane z danymi

## 1. Źródła danych

Dane leżą w `/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane` (tylko do odczytu):

| Plik | Rozmiar | Zawartość |
|---|---|---|
| `kolokacje.sqlite` | 353 MB | 3,22 mln kolokacji z 1,06 mld słów korpusu FineWeb-2 (polski internet, plik `pol_Latn/train/000_00000.parquet`), miara logDice, tabele `lemat` i `forma` z frekwencjami |
| `korpus-probka.txt.gz` | 88 MB | około 350 tys. akapitów do konkordancji (zdania z danym słowem) |
| `wikislownik.sqlite` | 76 MB | 122 396 haseł polskiego Wikisłownika: kolokacje, związki frazeologiczne, synonimy, antonimy, wymowa IPA, kwalifikatory |

Morfologię zapewnia Morfeusz 2 (słownik SGJP), a częstości słów wordfreq (lista polska „large”). Dane można odtworzyć
skryptami budowy w `program/budowa/` (`korpus_kolokacje.py`, `slowniki.py`).

## 2. Jak czytać wynik i logDice

Każdy wiersz wyniku ma postać `wyraz (logDice; n)`:

- **logDice** (skala 0–14) mierzy siłę związku niezależnie od częstości słów. Powyżej 7 to silna kolokacja (typowe
  połączenie), 5–7 typowe, poniżej 4 luźne.
- **n** to liczba wystąpień połączenia w korpusie (około 1 mld słów).
- Pod listą stoi „np.:” z najczęstszą formą połączenia w korpusie.

Przykład: dla słowa „kawa” przymiotnik „poranny” ma logDice 8,5 przy 1772 wystąpieniach. Wysoki logDice przy niskim n
znaczy połączenie rzadkie, ale wyłączne; wysoki n przy niskim logDice znaczy połączenie częste tylko dlatego, że oba słowa
są częste. W tekście reklamowym szukaj wysokiego logDice i dostatecznego n.

## 3. Wzorce kolokacji

Opcja `-w` wybiera wzorzec:

| `-w` | Grupy wyniku | Do czego w tekście |
|---|---|---|
| `przym` | przymiotniki przed i po rzeczowniku | cechy produktu, opisy sensoryczne |
| `czas` | czasowniki, w których słowo jest dopełnieniem | CTA, korzyści („oszczędzić czas”) |
| `dop` | rzeczownik z dopełniaczem, w obie strony | nazwy i frazy („filiżanka kawy”) |
| `przysł` | przysłówki z przymiotnikiem lub czasownikiem | intensyfikacja („świeżo palona”) |
| `rzecz` (dla przymiotnika lub czasownika) | rzeczowniki, z którymi łączy się dany przymiotnik lub czasownik | „bezpłatny”: parking, konsultacja, wycena |

Wikisłownik dodaje kolokacje z haseł i związki frazeologiczne, które są materiałem na grę słów w haśle.

## 4. Baza SQLite

Tabele bazy `kolokacje.sqlite`: `kolokacja(w1, w2, wzorzec, n, logdice, forma)`, `lemat(lemat, n)`, `forma(forma, n)`, `info`.
Wartości kolumny `wzorzec`: `przym+rzecz`, `rzecz+przym`, `rzecz+rzecz(dop.)`, `czas+rzecz`, `czas+przysł`,
`przysł+przym`, `przysł+czas`. Frekwencja lematu z tabeli `lemat` pozwala porównać popularność słów w polskim internecie
(na przykład „wygodny” wobec „komfortowy”).

Przykład: paleta przymiotników smaku od najsilniej związanych:

```bash
sqlite3 -readonly /danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/kolokacje.sqlite \
  "SELECT w1, n, logdice FROM kolokacja WHERE w2='smak' AND wzorzec='przym+rzecz' AND n>=200 ORDER BY logdice DESC LIMIT 15"
```

Wynik: słodki (2192; 8,24), niepowtarzalny (7,83), gorzki, wyrazisty (7,63), wyjątkowy, intensywny, delikatny, kwaśny.
Otwieraj bazę w trybie tylko do odczytu (`-readonly`): katalog danych jest tylko do odczytu.

## 5. Próbka akapitów do konkordancji

Konkordancje (`--konkordancja N`) pochodzą z próbki około 350 tys. akapitów polskiego internetu (opinie, blogi, sklepy).
Rzadkie frazy mogą nie dać trafień. Wzorzec może być wyrażeniem regularnym, na przykład `"\bwygodn\w+ but"`. Zdań z
konkordancji nie kopiuje się do tekstów: to materiał badawczy, a prawa należą do autorów.

## 6. Licencje i atrybucja

| Zasób | Licencja |
|---|---|
| FineWeb-2 (HuggingFaceFW) | ODC-BY 1.0; baza zawiera statystyki (liczby, pary słów) i próbkę akapitów do analizy |
| Wikisłownik | CC BY-SA 3.0 (także GFDL) |
| Morfeusz 2 i SGJP | BSD-2-Clause |
| wordfreq | Apache-2.0 (dane CC BY-SA 4.0) |

Nie przenoś akapitów z korpusu do tekstów. Przy publikowaniu fragmentów Wikisłownika (definicji, przykładów) podaj źródło.

## 7. Błędy związane z danymi

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `brak danych: …sqlite` | brak dostępu do katalogu danych | uprawnienia i ścieżka; zmienna `WARSZTAT_COPY` |
| miesza znaczenia („rabaty kwiatowe”) | ta sama forma dwóch słów (rabat i rabata) | podaj formę podstawową (`kolokacje rabat`) |
| dziwne czasowniki w kolokacjach | homonimia form w korpusie | ignoruj wyrazy z małym n; filtr usuwa „widma” |
| brak trafień w konkordancji | rzadka fraza w próbce | zmień wzorzec na krótszy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kolokacje` · danaco-id-0408 · plik `references/dane-logdice-i-baza.md`
