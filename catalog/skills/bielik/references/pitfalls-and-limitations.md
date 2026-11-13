---
skill: bielik
danaco-id: danaco-id-0031
program: bielik
plik: references/pitfalls-and-limitations.md
temat: "Pułapki bielik potwierdzone próbami: ucięcie odpowiedzi, wątki, powtórzenia, brak historii, format promptu, limity"
---

# Pułapki i ograniczenia `bielik`

## Kiedy czytać ten plik

Czytaj ten plik, gdy odpowiedź `bielik` wygląda na niepełną, gdy kolejne wywołania dają identyczne
wyniki, gdy model „nie pamięta” poprzedniej wymiany, gdy rozważasz wywołanie `llama-completion` wprost albo
zmianę liczby wątków, oraz gdy zadanie może przekraczać możliwości modelu lokalnego. Każda pułapka ma
objaw, przyczynę i sposób postępowania; wszystkie zostały potwierdzone próbami na serwerze.

## Spis treści

1. Tablica objawów
2. Odpowiedź ucięta limitem tokenów
3. Liczba wątków
4. Identyczne wyniki powtórzonych zapytań
5. Brak pamięci między wywołaniami
6. Format promptu ukryty we wrapperze
7. Okno kontekstu
8. Zmyślanie faktów
9. Limity i granice zastosowania

## 1. Tablica objawów

| Objaw | Przyczyna | Postępowanie |
|---|---|---|
| tekst urywa się w połowie zdania | `BIELIK_TOKENY` za małe, brak `[end of text]` | zwiększ `BIELIK_TOKENY`, powtórz zapytanie |
| parser JSON zgłasza `Extra data` | znacznik ` [end of text]` na końcu | usuń znacznik przed parsowaniem |
| trzy wywołania dają to samo | niska losowość przy tym samym prompcie | `--temp 1.1` albo przeformułowanie |
| model „nie pamięta” poprzedniej odpowiedzi | każde wywołanie to nowy proces | wklej historię do treści zapytania |
| pierwsze wywołanie trwa ponad 2 minuty | zimny cache pliku modelu 7 GB | to koszt jednorazowy, kolejne szybsze |
| zwiększenie `BIELIK_WATKI` nie przyspiesza | generacja ograniczona pamięcią | nie zmieniaj wątków |
| wymyślone adresy, daty, ceny | model nie zna faktów | podaj kontekst, odmowa przez prompt systemowy |
| odpowiedź gorsza niż zwykle przy ręcznym wywołaniu silnika | brak formatu ChatML | używaj wrappera `bielik` |

## 2. Odpowiedź ucięta limitem tokenów

Limit `BIELIK_TOKENY` ucina tekst bez ostrzeżenia. W próbie z promptem systemowym „Odpowiadasz wyłącznie w
punktach, każdy w nowej linii z myślnikiem.” i `BIELIK_TOKENY=200` model rozpoczął trzy punkty, a trzeci
urwał się w połowie zdania („…co może przyczynić się do zwiększenia produktywności i”). Wywołanie trwało
35,2 s. Model nie sygnalizuje obcięcia błędem. Jedynym sygnałem jest brak znacznika `[end of text]` na końcu
wyniku: we wszystkich pełnych odpowiedziach z prób znacznik się pojawiał.

Sprawdzaj kompletność skryptem `$SKILL_DIR/scripts/sprawdz-odpowiedz.sh`: wypisuje `odpowiedz-pelna`, gdy
znacznik jest na końcu, albo `odpowiedz-uciete` z kodem wyjścia 1.

```bash przepis
printf 'Pierwszy punkt.\nDrugi punkt. [end of text]\n' > pelna.txt
printf '%s' '- co może przyczynić się do zwiększenia produktywności i' > uciete.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh pelna.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh uciete.txt || echo wykryto-uciecie
# oczekiwane: odpowiedz-pelna
# oczekiwane: odpowiedz-uciete
# oczekiwane: wykryto-uciecie
```

Gdy odpowiedź jest ucięta, zwiększ `BIELIK_TOKENY` (reguła: polskie słowo to około 1,5–2 tokenu) i powtórz
zapytanie. Wydłużenie odpowiedzi wydłuża czas liniowo, około 0,15–0,16 s na token.

## 3. Liczba wątków

Podniesienie `BIELIK_WATKI` ponad wartość domyślną 16 nie przyspiesza generacji. Pomiar z logiem
`BIELIK_LOG=1`: 4 wątki dały 6,82 tokenu na sekundę, 32 wątki 6,39. Generacja autoregresywna, token po
tokenie, jest ograniczona przepustowością pamięci, nie liczbą rdzeni. Dodatkowe wątki zabierają jedynie
moc innym procesom na współdzielonym serwerze. Nie zmieniaj `BIELIK_WATKI` w nadziei na szybszą odpowiedź.

## 4. Identyczne wyniki powtórzonych zapytań

Trzykrotne wywołanie tego samego zapytania o nazwę kawiarni w Poznaniu dało trzy razy „Kawa na Ławę”, mimo
domyślnej temperatury 0,7. Aby dostać kilka realnie różnych wariantów, podnieś temperaturę
(`bielik "…" --temp 1.1`) albo za każdym razem przeformułuj zapytanie, podając poprzednie propozycje
wprost w treści. Bez tego model zbiega do tej samej, najbardziej oczywistej dla siebie kontynuacji.

## 5. Brak pamięci między wywołaniami

Każde wywołanie `bielik` to nowy, niezależny proces `llama-completion`. Po poleceniu „Zapamiętaj liczbę 42.
Nie odpowiadaj nic więcej, tylko potwierdź jednym słowem.” model potwierdził („Zapamiętano.”, 98,1 s), ale
następne, osobne wywołanie „Jaką liczbę podałem przed chwilą?” (9,3 s) zakończyło się odpowiedzią, że
żadna liczba nie padła. Do rozmowy wieloturowej wywołujący musi sam sklejać historię i przekazywać ją w
treści zapytania. Wrapper tego nie robi.

## 6. Format promptu ukryty we wrapperze

Wrapper `bielik` buduje prompt w formacie ChatML (`<|im_start|>system`, `user`, `assistant`). Nie wywołuj
samodzielnie `llama-completion` z modelem Bielik bez tego formatu, bo wynik będzie gorszy niż przez wrapper.
Dodatkowe argumenty silnika (`--temp`, `--top-p`, `--repeat-penalty`, `-n`, `--json-schema`) dopisuj po treści
zapytania: wrapper przekazuje je wprost do `llama-completion`. Argumentem pozycyjnym jest wyłącznie treść
zapytania, którą podaje się w cudzysłowie, żeby powłoka nie rozbiła wielowyrazowego tekstu.

Pomoc wypisuje `bielik --help` (albo `-h`, albo wywołanie bez argumentu) natychmiast i bez ładowania
modelu, z kodem wyjścia 0:

```bash przepis
bielik --help 2>&1 | grep -q BIELIK_TOKENY && echo pomoc-opisuje-zmienne
# oczekiwane: pomoc-opisuje-zmienne
```

## 7. Okno kontekstu

Log pokazuje okno `n_ctx = 4096` tokenów. `BIELIK_TOKENY` ogranicza długość odpowiedzi, nie pytania.
Bardzo długi prompt zajmuje większość okna i zostawia mało miejsca na odpowiedź. Przy streszczaniu
długich dokumentów tnij tekst na części i przetwarzaj po kolei.

## 8. Zmyślanie faktów

Model nie ma dostępu do narzędzi ani wyszukiwania i odpowiada wyłącznie z wiedzy z okresu treningu. Bez
kontekstu zmyśla dane firm, adresy, daty i liczby pewnym tonem. Sprawdzaj nazwy własne i liczby w
wynikach. Procedurę z kontekstem i odmową opisuje `references/result-quality.md`.

## 9. Limity i granice zastosowania

- Długie, wieloakapitowe teksty: przy około 6,8 tokenu na sekundę artykuł na 1000 słów to kilkanaście minut
  samej generacji. Do takich zadań lepszy jest model w chmurze, jeśli treść może tam trafić.
- Rejestr zaznacza wprost, że program jest ciężki (7 GB pamięci, od kilkunastu sekund do minut) i ma
  być używany pojedynczo, gdy model w chmurze jest niedostępny. Nie jest pierwszym wyborem do
  copywritingu na tym serwerze.
- Zadania niejęzykowe: kod, liczby i dane strukturalne bez narzuconego schematu to nie jest dziedzina
  modelu.
- Równoległe zapytania: jeden proces zajmuje znaczną część wątków i kilka GB pamięci. Na współdzielonym
  serwerze uruchamiaj `bielik` zawsze pojedynczo, nigdy razem z innym ciężkim procesem.
- Szkic nie zastępuje finalnej redakcji człowieka.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik` · danaco-id-0031 · plik `references/pitfalls-and-limitations.md`
