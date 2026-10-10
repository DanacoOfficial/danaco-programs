---
skill: argos-translate
danaco-id: danaco-id-0374
program: argos-translate
plik: references/tlumaczenie-dokumentow.md
temat: "Tłumaczenie dokumentów poleceniem argos-translate: przygotowanie tekstu, ochrona nazw i liczb, glosariusz, kontrole po tłumaczeniu, przegląd człowieka"
---

# Tłumaczenie dokumentów tak, żeby wynik nadawał się do użycia

## Kiedy czytać ten plik

Czytaj go przy zleceniu, w którym wynik tłumaczenia trafi do człowieka lub klienta: oferta, umowa, reklamacja,
opisy produktów, korespondencja. Opisuje cały przebieg od przygotowania tekstu, przez tłumaczenie i kontrole
automatyczne, po przegląd. Przy jednym zdaniu do zrozumienia treści wystarczy `SKILL.md`.

## Spis treści

1. Przebieg pracy w sześciu krokach
2. Przygotowanie tekstu
3. Co chronić przed zmianą
4. Liczby, kwoty i daty
5. Glosariusz klienta
6. Kontrole po tłumaczeniu
7. Kiedy potrzebny jest przegląd człowieka
8. Najczęstsze błędy w tłumaczeniu dokumentów

## 1. Przebieg pracy w sześciu krokach

1. Wyodrębnij czysty tekst z dokumentu źródłowego (DOCX, Markdown, HTML) i zapisz go w pliku UTF-8, jedno zdanie
   lub jeden akapit w wierszu.
2. Wypisz elementy, których nie wolno zmienić: nazwy własne, numery dokumentów, kody, rachunki.
3. Przetłumacz cały plik jednym wywołaniem `sh $SKILL_DIR/scripts/tlumacz-plik.sh pl en zrodlo.txt wynik.txt`.
4. Uruchom kontrole: liczby (`scripts/kontrola-liczb.py`) i glosariusz (`scripts/glosariusz.py`).
5. Popraw zgłoszone miejsca i zapisz poprawki w pliku wynikowym.
6. Złóż dokument z powrotem w formacie źródłowym i przekaż do przeglądu, jeśli typ tekstu tego wymaga.

Kroki 1 i 6 wykonuje `pandoc` (DOCX lub Markdown do tekstu i z powrotem). Kroki 3–4 są w tej paczce.

## 2. Przygotowanie tekstu

- Dziel tekst na zdania lub krótkie akapity. Długie bloki zwiększają ryzyko pominięć i powtórzeń, a silnik i tak
  tłumaczy zdania niezależnie.
- Jeden wiersz to jedna jednostka tłumaczenia. Dzięki temu liczba wierszy źródła i wyniku jest łatwa do porównania, a
  rozbieżność od razu widać.
- Usuń znaczniki formatowania z treści zdań. Silnik traktuje Markdown i HTML jak zwykły tekst, więc nagłówki,
  listy i odnośniki potrafią się rozjechać. Formatowanie składaj po fakcie z pliku struktury.
- Nie zaczynaj pliku od pustych wierszy: znikają z wyniku i liczba wierszy przestaje się zgadzać.
- Skróty, które odsyłają do poprzedniego zdania („ten”, „wyżej wymieniony”), zastąp pełnym określeniem,
  bo zdania są tłumaczone osobno.

## 3. Co chronić przed zmianą

W pomiarze z 1 października 2026 wszystkie silniki zachowały numer `FV/12/10/2026`, numer rachunku i nazwę
`Danaco Nexus`. Mimo to `argos-translate` zmienił sens zdania wokół nazwy zespołu, a `madlad` zmienił `Poznań` na `Poznan`.
Wniosek: nazwy chroni się nie przez zaufanie do silnika, tylko przez kontrolę po tłumaczeniu.

Sporządź plik `nazwy.txt` z nazwami, które muszą wystąpić w wyniku bez zmian, po jednej w wierszu, i sprawdź:

```bash
while IFS= read -r nazwa; do
    grep -qF -- "$nazwa" wynik.txt || echo "BRAK NAZWY: $nazwa"
done < nazwy.txt
```

Fragment jest ilustracją, nie przepisem paczki. W nazwach wielowyrazowych sprawdź także pisownię znaków
diakrytycznych.

## 4. Liczby, kwoty i daty

Silnik nie lokalizuje zapisu liczb sam. Zasady do ręcznej korekty:

| Rzecz | Zapis polski | Zapis angielski |
|---|---|---|
| kwota | `1 234,56 zł` | `PLN 1,234.56` |
| data | `15.10.2026` | `15 October 2026` |
| numer dokumentu | `FV/12/10/2026` | bez zmiany |

W pomiarze tylko `madlad` zmienił zapis kwoty poprawnie; `argos-translate` zostawił `PLN 1 234,56`, a
`translateLocally` dał zapis mieszany `1 234.56`. Po tłumaczeniu uruchom `scripts/kontrola-liczb.py`: porównuje
ciągi cyfr niezależnie od separatorów, więc zgłosi zgubioną kwotę, zmieniony termin („14 dni” przetłumaczone jako
„7 days”) albo zmieniony numer. Zapis daty słownie (`15 October 2026`) skrypt też zgłosi, ponieważ miesiąc słowny zmienia ciąg
cyfr. Takie zgłoszenie sprawdź ręcznie i zignoruj, gdy zmiana jest zamierzona.

## 5. Glosariusz klienta

Silnik ogólny nie zna terminologii klienta. Przykłady z pomiaru: „Zamawiający” przetłumaczone jako „Contracting
Authority” (argos) lub „Klient” (madlad), „odstąpić od umowy” jako „wycofać się”.

1. Uzgodnij z klientem pary terminów, na przykład „Zamawiający/Wykonawca” na „the Ordering Party/the Contractor”.
2. Zapisz je w pliku tabulatorowym według wzoru `assets/glosariusz-umowa.tsv`: rdzeń polskiego słowa bez końcówki
   (pasuje do form odmienionych), tabulator, termin docelowy.
3. Uruchom `python3 $SKILL_DIR/scripts/glosariusz.py glosariusz.tsv zrodlo.txt wynik.txt`. Skrypt wypisuje każdy wiersz,
   w którym termin źródłowy występuje, a docelowego brakuje.
4. Popraw zgłoszone wiersze ręcznie i sprawdź spójność w całym dokumencie, nie tylko w zgłoszonych miejscach.

Wzór `assets/glosariusz-umowa.tsv` zawiera terminy ze zdań zestawu testowego. Do własnego zlecenia zastąp je terminami
klienta.

## 6. Kontrole po tłumaczeniu

| Kontrola | Narzędzie | Co wykrywa |
|---|---|---|
| liczba wierszy | `scripts/tlumacz-plik.sh` | pominięte lub dodane wiersze |
| liczby i daty | `scripts/kontrola-liczb.py` | zgubione kwoty, terminy, numery |
| terminologia | `scripts/glosariusz.py` | niezgodność z uzgodnionymi terminami |
| nazwy własne | fragment z punktu 3 | zmienione marki, miasta, kody |
| miara podobieństwa | `scripts/chrf.py` | ogólne odchylenie od wzorca, tylko gdy istnieje wzorzec |
| pisownia po tłumaczeniu na polski | `hunspell`, `languagetool` | literówki i błędy językowe |

Wszystkie kontrole oprócz chrF działają bez wzorca. Zielony wynik wszystkich nie dowodzi poprawności sensu: potwierdza
tylko, że nie zginęły liczby, nazwy i terminy.

## 7. Kiedy potrzebny jest przegląd człowieka

| Typ tekstu | Co wystarczy |
|---|---|
| wiadomość do zrozumienia treści, notatka wewnętrzna | wynik maszynowy po kontroli liczb |
| opisy produktów, korespondencja robocza | kontrola liczb i glosariusza, szybki przegląd |
| umowa, regulamin, reklamacja | przegląd człowieka obowiązkowy, wynik to wersja robocza |
| materiał publikowany, tekst marketingowy | przegląd człowieka i redakcja tonu, najlepiej `madlad` dla PL→EN |

Maszynowe tłumaczenie tekstu prawnego i publikowanego to wersja robocza dla tłumacza lub redaktora. Tak opisuje to też
wpis programu w rejestrze: teksty prawne i marketingowe do publikacji wymagają korekty.

## 8. Najczęstsze błędy w tłumaczeniu dokumentów

- Tłumaczenie pliku zdaniami w pętli powłoki: każde wywołanie ładuje model od nowa, więc 10 zdań to 18–24 s zamiast
  jednego wywołania całego pliku.
- Pominięcie `--to-lang`: wynik jest identyczny ze źródłem, a błędu nie ma.
- Zaufanie do pierwszego wrażenia: tłumaczenie brzmi płynnie, a role stron są zamienione. Czytaj zdania z
  rolami stron („Zamawiający”, „Wykonawca”) osobno.
- Brak kontroli po stronie polskiej przy EN→PL: odmiana i szyk bywają niepoprawne, uruchom `languagetool`.
- Poprawianie wyniku w wielu miejscach naraz bez glosariusza: ten sam termin kończy w trzech wersjach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `argos-translate` · danaco-id-0374 · plik `references/tlumaczenie-dokumentow.md`
