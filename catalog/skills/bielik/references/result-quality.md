---
skill: bielik
danaco-id: danaco-id-0031
program: bielik
plik: references/result-quality.md
temat: "Jak uzyskać dobry wynik z bielik: fakty i kontekst, schemat JSON, korekta, temperatura, format listy, redakcja szkicu"
---

# Jakość wyniku `bielik`

## Kiedy czytać ten plik

Czytaj ten plik, zanim zlecisz `bielik` zadanie inne niż proste hasło: ekstrakcję danych, korektę tekstu,
odpowiedź na podstawie dokumentu, listę o ściśle określonej liczbie pozycji albo kilka różnych wariantów
tego samego tekstu. Plik opisuje, co model robi dobrze, gdzie zawodzi i jak ustawić prompt oraz
temperaturę. Wyniki pochodzą z prób z 01–02.10.2026 na modelach 11B i Bielik-Minitron 7B
(model 7B usunięto z dysku; jego wyniki zostają jako porównanie).

## Spis treści

1. Rola modelu i poziom wyniku
2. Zasada 1: model nie zna faktów, więc podawaj kontekst
3. Zasada 2: dane strukturalne przez schemat JSON
4. Zasada 3: korekta i redakcja
5. Zasada 4: temperatura i długość odpowiedzi
6. Prompt systemowy a styl
7. Liczba pozycji i format listy
8. Kilka różnych wariantów tego samego tekstu
9. Rozmowa wieloturowa
10. Redakcja po generacji

## 1. Rola modelu i poziom wyniku

`bielik` to polski model konwersacyjny ogólnego przeznaczenia, skwantyzowany do 4 bitów (GGUF Q4_K_M)
i uruchamiany lokalnie. Wszystkie próby dały poprawną gramatycznie, sensowną treść na temat, z
poprawnymi polskimi znakami. Wynik należy jednak traktować jako szkic pierwszej wersji, nie tekst
finalny: brakuje mu dogłębnej redakcji stylistycznej, jakiej wymaga materiał marki najwyższej jakości.
Model nadaje się do pracy na tekście — redakcji, streszczenia, ekstrakcji, klasyfikacji i wariantów
treści. Nie nadaje się do ustalania faktów ani do zadań niejęzykowych, takich jak kod, liczby czy dane
strukturalne bez narzuconego schematu.

Przykłady wyników z prób: hasło dla kawiarni z Krakowa — „Kawa jak u krakowskiego mistrza — smak, który
zachwyca!”; nagłówek dla firmy doradczej z promptem systemowym kreatywnego copywritera — „Twój sukces,
nasza strategia. Danaco — doradztwo, które napędza rozwój.”

## 2. Zasada 1: model nie zna faktów, więc podawaj kontekst

Model nie zna faktów o firmach i ludziach i zmyśla je pewnym tonem. Na pytanie „Podaj adres siedziby i
rok założenia firmy Danaco Group z Polski.” (`--temp 0.3`) model 11B odpowiedział siedzibą w Kłodawie, ulicą
i rokiem 1996, a model 7B siedzibą w Gdańsku i rokiem 2008. Oba adresy były wymyślone.

Z kontekstem i instrukcją oba modele odmówiły poprawnie:

```bash przepis-bez-uruchomienia
# powód: ładuje model 7 GB (do 136 s na zimno), a pełną odpowiedź zależną od modelu zna tylko próba z serwera
printf 'Przegląd techniczny obejmuje kontrolę serwera i raport. Zespół pracuje w dni robocze.\n' > opis_uslugi.txt
BIELIK_SYSTEM="Odpowiadasz wyłącznie na podstawie podanego kontekstu. Jeśli w kontekście nie ma odpowiedzi, napisz: Brak danych w kontekście." \
BIELIK_TOKENY=80 bielik "Kontekst: $(cat opis_uslugi.txt) Pytanie: Ile kosztuje przegląd techniczny?" --temp 0.1
```

W próbie model 11B odpowiedział „Brak danych w kontekście.” (8 s), a model 7B napisał, że w podanym
kontekście nie ma informacji o kosztach, i dodał to samo zdanie.

Reguła: fakty — dane firm, ceny, daty, przepisy prawa, nazwiska — podawaj w kontekście albo nie używaj
modelu do ich ustalania. Kontekst razem z pytaniem i odpowiedzią mieści się w oknie 4096 tokenów, czyli w
około 2500 słowach polskiego tekstu. Bardzo długi prompt zajmuje większość okna i zostawia mało miejsca
na odpowiedź niezależnie od `BIELIK_TOKENY`.

## 3. Zasada 2: dane strukturalne przez schemat JSON

Strukturę trzeba wymusić, a nie o nią prosić. Opcja `--json-schema` (gramatyka `llama.cpp`) gwarantuje
kształt odpowiedzi; bez niej model 7B zwrócił obiekt zamiast tablicy. Opcję podaje się po treści zapytania,
bo argumenty po niej trafiają wprost do silnika.

```bash przepis-bez-uruchomienia
# powód: ładuje model 7 GB, a wynik ekstrakcji zależy od modelu i obciążenia serwera
BIELIK_TOKENY=200 BIELIK_WATKI=8 bielik "Wyciągnij z tekstu dane do JSON: osoba, firma, czas dojazdu technika w godzinach, kanały kontaktu. Tekst: $(cat tekst.txt)" \
  --temp 0.1 --json-schema '{"type":"object","properties":{"osoba":{"type":"string"},"firma":{"type":"string"},
  "dojazd_h":{"type":"integer"},"kontakt":{"type":"array","items":{"type":"string"}}},"required":["osoba","firma","dojazd_h","kontakt"]}' \
  | sed 's/ \[end of text\]//' > dane.json
python3 -m json.tool dane.json
```

W próbie (19 s) model zwrócił `{"osoba": "Anna Kowalczyk", "firma": "Danaco", "dojazd_h": 24, "kontakt":
["czat", "formularz na stronie"]}` — poprawnie, także zamianę „dwudziestu czterech godzin” na 24.

Pułapka: `bielik` wypisuje na końcu odpowiedzi znacznik ` [end of text]`. Przed parsowaniem JSON usuń go,
inaczej `json.load` kończy się błędem `Extra data`. Usunięcie znacznika i kontrolę kompletności
wykonuje skrypt `$SKILL_DIR/scripts/sprawdz-odpowiedz.sh` z opcją `--czysty`:

```bash przepis
printf '{"osoba": "Anna", "dojazd_h": 24} [end of text]\n' > odpowiedz.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh odpowiedz.txt --czysty > dane.json
python3 -m json.tool dane.json
# oczekiwane: "dojazd_h": 24
```

## 4. Zasada 3: korekta i redakcja

Korektę zlecaj z rolą i poleceniem „zwróć tylko tekst”:

```bash
BIELIK_SYSTEM="Jesteś korektorem języka polskiego. Popraw błędy ortograficzne, interpunkcyjne i stylistyczne. Zwróć tylko poprawiony tekst, bez komentarzy." \
BIELIK_TOKENY=120 bielik "$(cat szkic.txt)" --temp 0.1
```

Przykład ilustracyjny, bo szkic wejściowy jest plikiem użytkownika. W próbie tekst z pięcioma błędami
(„Wogóle”, „narazie”, „conajmniej”, „Pomimo, że”, brak przecinka przed „czemu”) został poprawiony w całości
przez oba modele; 11B zamienił „co najmniej” na „przynajmniej”, a 7B dodatkowo poprawił „Pomimo że … to” na
„Mimo że …”, zgrabniej. Czas: 18–21 s. Wynik porównaj z wejściem poleceniem `diff`: model nie może zmieniać
sensu ani nazw własnych. Dłuższe teksty koryguj akapitami.

## 5. Zasada 4: temperatura i długość odpowiedzi

| Zadanie | Temperatura |
|---|---|
| ekstrakcja, korekta, odpowiedź z kontekstu (wynik powtarzalny) | `--temp 0.1` |
| warianty haseł i tekstów | 0,7 (domyślna) |
| burza pomysłów | 0,9 i więcej (więcej błędów) |

Limit `BIELIK_TOKENY` ustaw z zapasem: polskie słowo to około 1,5–2 tokenu. Brak znacznika `[end of text]` na
końcu odpowiedzi oznacza, że odpowiedź została ucięta limitem (zob. `references/pitfalls-and-limitations.md`).
Niska temperatura (0,1) daje rzeczowe, mniej „kreatywne” wyliczenie: na prośbę „Wymień trzy polskie
miasta.” lista zaczęła się od Warszawy.

## 6. Prompt systemowy a styl

Zmienna `BIELIK_SYSTEM` realnie zmienia styl, a nie tylko deklarowaną rolę. Z promptem „Jesteś
kreatywnym copywriterem. Piszesz krótko, z polotem, bez wykrzykników.” odpowiedź była zwięźlejsza i bez
wykrzykników, w odróżnieniu od domyślnego neutralnego asystenta. Prompt systemowy opisuj konkretnie:
rola, ton, zakazy formalne.

## 7. Liczba pozycji i format listy

Model poprawnie trzyma się żądanej liczby pozycji i zakazu dodatkowych wyjaśnień. Na polecenie „Wypisz
dokładnie 5 pomysłów na nazwę sklepu z roślinami, w formie listy numerowanej 1-5, bez dodatkowych
wyjaśnień.” odpowiedział dokładnie pięcioma ponumerowanymi pozycjami, bez wstępu i podsumowania (11,5 s):

```text
1. Zielony Raj
2. Ogród w Domu
3. Roślinny Świat
4. Flora & Ja
5. Eko-Zieleń
```

Wzorzec przydaje się, gdy kolejny krok potoku, na przykład szablon strony, oczekuje ściśle N elementów w
prostym, przewidywalnym formacie. Liczbę pozycji sprawdź po stronie wywołującego.

## 8. Kilka różnych wariantów tego samego tekstu

Powtórzenie identycznego zapytania nie daje różnych wariantów. Trzykrotne „Zaproponuj krótką nazwę nowej
kawiarni w Poznaniu.” dało za każdym razem „Kawa na Ławę”, mimo domyślnej temperatury 0,7. Aby uzyskać
różne propozycje, jawnie podnieś temperaturę (`--temp 1.1`) albo przeformułuj zapytanie, podając
poprzednie propozycje w treści: „Zaproponuj inną niż Kawa na Ławę nazwę…”.

## 9. Rozmowa wieloturowa

Wrapper nie pamięta poprzednich wywołań. Każde wywołanie `bielik` to osobny proces `llama-completion` z
pustym oknem kontekstu poza promptem systemowym i bieżącym zapytaniem. W próbie po poleceniu „Zapamiętaj
liczbę 42.” kolejne, osobne wywołanie „Jaką liczbę podałem przed chwilą?” odpowiedziało, że żadna liczba
nie padła. Do poprawek i kontynuacji sklejaj historię w treści: „Wcześniej napisałeś: '…'. Teraz skróć
to do jednego zdania.”

## 10. Redakcja po generacji

Po wygenerowaniu wariantu dodaj krok redakcji: programy kontroli języka (`languagetool`, `vale`) albo
redakcja człowieka. Łańcuchy i kontrole wyniku opisuje `references/chains-and-verification.md`.
Odpowiedzialność za faktyczną poprawność i oryginalność
treści przed publikacją pozostaje po stronie osoby publikującej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik` · danaco-id-0031 · plik `references/result-quality.md`
