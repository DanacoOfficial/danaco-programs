---
skill: python-tlumacz
danaco-id: danaco-id-0443
program: python-tlumacz
plik: references/tlumaczenie-wsadowe-i-dokumenty.md
temat: "Tłumaczenie wsadowe w Pythonie: opisy produktów, dokumenty, ochrona nazw i liczb, glosariusz, kontrole po tłumaczeniu, przegląd człowieka"
---

# Tłumaczenie wsadowe i dokumentów w skryptach Pythona

## Kiedy czytać ten plik

Czytaj go, gdy piszesz skrypt tłumaczący wiele tekstów (opisy produktów, treści strony, dokumenty) i chcesz,
żeby wynik nadawał się do użycia, a nie tylko wyglądał płynnie. Opisuje budowę wejścia, przetwarzanie w jednym procesie,
ochronę nazw i liczb, glosariusz, kontrole automatyczne i zasady przeglądu człowieka.

## Spis treści

1. Przebieg pracy
2. Budowa wejścia
3. Tłumaczenie w jednym procesie
4. Co chronić przed zmianą
5. Liczby, kwoty i daty
6. Glosariusz klienta
7. Kontrole po tłumaczeniu
8. Przegląd człowieka
9. Najczęstsze błędy

## 1. Przebieg pracy

1. Wyodrębnij czysty tekst do pliku UTF-8: jedna jednostka tłumaczenia (zdanie lub krótki akapit) w wierszu.
2. Wypisz nazwy, numery i terminy, które mają przetrwać tłumaczenie.
3. Przetłumacz plik w jednym procesie: `python-tlumacz $SKILL_DIR/scripts/tlumacz-wsadowo.py zrodlo.txt --od pl --do en -o wynik.txt`.
4. Uruchom kontrole: `scripts/kontrola-liczb.py` i `scripts/glosariusz.py`.
5. Popraw zgłoszone miejsca.
6. Złóż wynik w formacie docelowym i przekaż do przeglądu, jeśli typ tekstu tego wymaga.

## 2. Budowa wejścia

- Jeden wiersz to jedna jednostka. Dzięki temu liczba wierszy źródła i wyniku jest równa, a rozbieżność widać od razu.
- Zdania są tłumaczone niezależnie, więc zdanie zależne od poprzedniego („ten”, „wyżej wymieniony”) zastąp pełnym określeniem.
- Znaczniki Markdown i HTML potrafią się rozjechać, bo silnik traktuje je jak zwykły tekst. Tłumacz treść zdań, a strukturę
  przechowuj osobno i łącz po tłumaczeniu.
- Nie zaczynaj pliku od pustych wierszy: moduł obcina początkowe znaki nowej linii w wyniku.
- Puste wiersze w środku `scripts/tlumacz-wsadowo.py` przenosi bez tłumaczenia, dzięki czemu układ pliku jest zachowany.

Przykład budowy listy jednostek z pliku CSV z opisami produktów (ilustracja):

```python
import csv

with open("produkty.csv", encoding="utf-8", newline="") as plik:
    opisy = [wiersz["opis"] for wiersz in csv.DictReader(plik)]
with open("opisy-pl.txt", "w", encoding="utf-8") as plik:
    plik.write("\n".join(opis.replace("\n", " ") for opis in opisy) + "\n")
```

Kody produktów i numery pozycji zostają w pliku CSV i nie trafiają do tłumaczenia.

## 3. Tłumaczenie w jednym procesie

Pierwsze tłumaczenie w procesie ładuje model (około 2 s), kolejne są szybkie. Mierzone: 10 zdań w 0,9 s przy jednym obiekcie
tłumaczenia, a tych samych 10 zdań poleceniem `argos-translate` w pętli w 18–24 s. Dlatego:

- jeden obiekt tłumaczenia na cały skrypt (`get_translation_from_codes`), a nie `translate()` w każdej iteracji z nowym wyszukiwaniem;
- powtarzające się zdania (nagłówki, etykiety, stopki) tłumaczone raz: `scripts/tlumacz-wsadowo.py` zapamiętuje wynik dla każdego unikalnego wiersza;
- jedno uruchomienie interpretera na cały wsad, a nie jedno na plik.

Przy tysiącach wierszy zapisuj wynik porcjami, żeby przerwanie pracy nie traciło całości. Opis API i obiektów tłumaczenia:
`references/api-argostranslate.md`.

## 4. Co chronić przed zmianą

W pomiarze z 1 października 2026 silniki zachowały numer `FV/12/10/2026`, numer rachunku i nazwę `Danaco Nexus`, a mimo to
Argos zmienił sens zdania wokół nazwy zespołu, a `madlad` zmienił `Poznań` na `Poznan`. Nazwy chroni się kontrolą po
tłumaczeniu, nie zaufaniem do silnika:

```python
nazwy = [wiersz.strip() for wiersz in open("nazwy.txt", encoding="utf-8") if wiersz.strip()]
wynik = open("wynik.txt", encoding="utf-8").read()
brakujace = [nazwa for nazwa in nazwy if nazwa not in wynik]
if brakujace:
    print("BRAK NAZW:", brakujace)
else:
    print("nazwy zachowane")
```

Fragment jest ilustracją. Sprawdzaj także pisownię znaków diakrytycznych w nazwach.

## 5. Liczby, kwoty i daty

Silnik nie lokalizuje zapisu liczb sam.

| Rzecz | Zapis polski | Zapis angielski |
|---|---|---|
| kwota | `1 234,56 zł` | `PLN 1,234.56` |
| data | `15.10.2026` | `15 October 2026` |
| numer dokumentu | `FV/12/10/2026` | bez zmiany |

Po tłumaczeniu uruchom `python-tlumacz $SKILL_DIR/scripts/kontrola-liczb.py zrodlo.txt wynik.txt`. Skrypt porównuje ciągi
cyfr niezależnie od separatorów, więc zgłosi zgubioną kwotę, zmieniony termin („14 dni” jako „7 days”) i zmieniony numer.
Zapis daty słownie (`15 October 2026`) zmienia ciąg cyfr i też zostanie zgłoszony; sprawdź takie miejsce ręcznie.
W pomiarze tylko `madlad` zmienił zapis kwoty poprawnie, a Argos zostawił `PLN 1 234,56`.

## 6. Glosariusz klienta

Silnik ogólny nie zna terminologii klienta. W pomiarze „Zamawiający” stał się „Contracting Authority” (Argos) albo „Klient” (`madlad`).

1. Uzgodnij z klientem pary terminów, na przykład „Zamawiający/Wykonawca” na „the Ordering Party/the Contractor”.
2. Zapisz je według wzoru `assets/glosariusz-umowa.tsv`: rdzeń polskiego słowa bez końcówki (dzięki temu pasuje do form
   odmienionych), tabulator, termin docelowy.
3. Uruchom `python-tlumacz $SKILL_DIR/scripts/glosariusz.py glosariusz.tsv zrodlo.txt wynik.txt`. Skrypt wypisuje wiersze,
   w których termin źródłowy występuje, a docelowego brakuje.
4. Popraw te wiersze i sprawdź spójność w całym dokumencie.

Wzór zawiera terminy ze zdań zestawu testowego. Do własnego zlecenia zastąp je terminami klienta.

## 7. Kontrole po tłumaczeniu

| Kontrola | Narzędzie | Co wykrywa |
|---|---|---|
| liczba wierszy | porównanie liczby wierszy źródła i wyniku | pominięte lub dodane wiersze |
| liczby i daty | `scripts/kontrola-liczb.py` | zgubione kwoty, terminy, numery |
| terminologia | `scripts/glosariusz.py` | niezgodność z uzgodnionymi terminami |
| nazwy własne | fragment z punktu 4 | zmienione marki, miasta, kody |
| podobieństwo do wzorca | `scripts/chrf.py` | ogólne odchylenie, tylko gdy istnieje wzorzec |
| pisownia po tłumaczeniu na polski | `hunspell`, `languagetool` | literówki i błędy językowe |

Zielony wynik wszystkich kontroli nie dowodzi poprawności sensu, tylko tego, że nie zginęły liczby, nazwy i terminy.

## 8. Przegląd człowieka

| Typ tekstu | Co wystarczy |
|---|---|
| treść do zrozumienia, notatka wewnętrzna | wynik maszynowy po kontroli liczb |
| opisy produktów, korespondencja robocza | kontrola liczb i glosariusza, szybki przegląd |
| umowa, regulamin, reklamacja | przegląd człowieka obowiązkowy, wynik to wersja robocza |
| materiał publikowany, tekst marketingowy | przegląd człowieka i redakcja tonu, dla PL→EN rozważ `madlad` |

## 9. Najczęstsze błędy

- Wywołanie polecenia `argos-translate` w pętli skryptu zamiast jednego obiektu tłumaczenia: dziesięciokrotnie wolniej.
- Tłumaczenie tekstu z pustym wierszem na początku: puste wiersze znikają, a wiersze przesuwają się względem źródła.
- Zaufanie do płynności: zdanie brzmi dobrze, a role stron są zamienione. Zdania z rolami stron czytaj osobno.
- Brak kontroli po stronie polskiej przy EN→PL: odmiana i szyk bywają niepoprawne, uruchom `languagetool`.
- Poprawianie wyniku bez glosariusza: ten sam termin kończy w kilku wersjach.
- Tłumaczenie kodów, adresów i identyfikatorów razem z opisem: trzymaj je w osobnych kolumnach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-tlumacz` · danaco-id-0443 · plik `references/tlumaczenie-wsadowe-i-dokumenty.md`
