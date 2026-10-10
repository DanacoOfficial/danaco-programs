---
skill: argos-translate
danaco-id: danaco-id-0374
program: argos-translate
plik: references/jakosc-i-wybor-silnika.md
temat: "Pomiar jakości chrF trzech silników tłumaczenia offline (argos-translate, translateLocally, madlad), wnioski i własny pomiar na zestawie klienta"
---

# Jakość tłumaczenia i wybór silnika

## Kiedy czytać ten plik

Czytaj go, gdy trzeba zdecydować, którym silnikiem przetłumaczyć dany tekst, gdy klient pyta o jakość tłumaczenia
maszynowego albo gdy chcesz zmierzyć jakość na własnym zestawie zdań. Zawiera wyniki pomiaru z 1 października 2026,
objaśnienie miary chrF i procedurę powtórzenia pomiaru skryptami paczki.

## Spis treści

1. Jak zmierzono
2. Wyniki pomiaru
3. Obserwacje przy każdym silniku
4. Wnioski i wybór silnika
5. Jak czytać wynik chrF
6. Własny pomiar krok po kroku
7. Ograniczenia pomiaru

## 1. Jak zmierzono

Trzy silniki działające offline na serwerze przetłumaczyły ten sam zestaw dziesięciu zdań biznesowo-prawnych:
oferta, umowa, reklamacja, harmonogram. Zestaw ma wzorcowe tłumaczenie w obu kierunkach. Zdania polskie i angielskie
wypisuje `scripts/zestaw-testowy.py pl` oraz `scripts/zestaw-testowy.py en`.

Miarą jest **chrF2**: podobieństwo n-gramów znakowych (rzędy od 1 do 6, bez spacji) do wzorca, przeliczone na skalę
0–100 dla całego zbioru, z większą wagą pełności niż precyzji (parametr beta równy 2). Liczy ją `scripts/chrf.py`.
Miara nie wymaga słownika ani analizy języka, dlatego nadaje się do szybkiego porównania silników, ale mierzy
podobieństwo zapisu, a nie poprawność sensu.

## 2. Wyniki pomiaru

| Silnik | PL→EN chrF | EN→PL chrF | Czas 10 zdań |
|---|---|---|---|
| `argos-translate` | 77,0 | 76,2 | wywołanie polecenia: 18–24 s przy jednym zdaniu na wywołanie (model ładowany za każdym razem); API Pythona: 0,9 s |
| `translateLocally` (Bergamot, model tiny) | 80,1 | 83,2 | 0,18 s |
| `madlad` (MADLAD-400 3B) | 81,2 | 72,2 | 8 s na 8 wątkach |

Czas polecenia `argos-translate` dotyczy pętli po zdaniach. Pierwsze tłumaczenie w procesie trwa około 3 s, bo
ładuje model, dlatego cały plik wysyłaj w jednym wywołaniu (`scripts/tlumacz-plik.sh`), a nie zdanie po zdaniu.

## 3. Obserwacje przy każdym silniku

### argos-translate

- „Zamawiający” przetłumaczony jako „Contracting Authority”, czyli żargon zamówień publicznych.
- „Odstąpić” oddane jako „wycofać się”, czyli innym wyrażeniem niż w tłumaczeniu wzorcowym.
- Pomylony podmiot zdania: nazwa zespołu została potraktowana jak przedmiot („will implement the ZX1 team”).
- Kwota `PLN 1 234,56` bez zmiany zapisu na angielski.
- Numer dokumentu `FV/12/10/2026`, numer rachunku i nazwa `Danaco Nexus` zachowane.

### translateLocally

- Najlepszy wynik EN→PL i bardzo krótki czas.
- Zapis kwoty mieszany: `1 234.56`.
- Model tiny gubi niuanse: w próbie „confirm receipt” dało „potwierdzić pokwitowanie”.

### madlad

- Najlepszy wynik PL→EN i poprawny zapis kwoty `PLN 1,234.56`.
- W kierunku EN→PL powtórzony fragment zdania, „czternastu dni” zmienione na „14 dni”, „Zamawiający” zmienione na
  „Klient”, a `Poznań` zapisane jako `Poznan`.
- Jedyny z trzech silników, który obsługuje wiele języków (400), więc do par innych niż pl–en nie ma zamiennika.

## 4. Wnioski i wybór silnika

Zestaw jest mały, więc wynik pokazuje kierunek, a nie ostateczny ranking.

| Zadanie | Silnik | Dlaczego |
|---|---|---|
| EN→PL | `translateLocally` | najwyższy chrF i najkrótszy czas |
| PL→EN, tekst ważny | `madlad` | najwyższy chrF, poprawny zapis kwot |
| PL→EN, szybki przegląd | `translateLocally` | 80,1 przy czasie ułamka sekundy |
| tłumaczenie w skrypcie Pythona, jeden proces | `python-tlumacz` (Argos przez API) | model ładowany raz, bez wywoływania polecenia w pętli |
| poufny plik, szybki przekład „do zrozumienia” | `argos-translate` | działa offline, bez pobierania czegokolwiek |
| inny język niż pl i en | `madlad` | jedyny z szerokim zestawem języków |

Każdy z trzech silników myli terminy prawne i role stron. Wynik maszynowy jest wersją roboczą, a tekst umowy,
regulaminu lub materiału publikowanego przegląda człowiek.

## 5. Jak czytać wynik chrF

| Zakres | Zwykle oznacza |
|---|---|
| powyżej 80 | tekst zrozumiały i bliski wzorcowi |
| 70–80 | sens zachowany, słownictwo odbiega od wzorca |
| poniżej 70 | wynik wymaga istotnej redakcji |

Liczba nie zastępuje przeglądu. Zamiana „czternastu dni” na „14 dni” obniża chrF, choć jest poprawna, a zmiana
podmiotu zdania obniża go niewiele, choć zmienia sens. Dlatego obok chrF zawsze uruchamiaj kontrolę liczb
(`scripts/kontrola-liczb.py`) i glosariusza (`scripts/glosariusz.py`).

## 6. Własny pomiar krok po kroku

1. Zbierz od klienta 20–50 zdań z jego dziedziny razem z wzorcowym tłumaczeniem (na przykład z wcześniejszych
   dokumentów). Zapisz je w dwóch plikach UTF-8, jedno zdanie w wierszu, w tej samej kolejności.
2. Przetłumacz plik źródłowy: `sh $SKILL_DIR/scripts/tlumacz-plik.sh pl en zrodlo.txt tlumaczenie.txt`. Skrypt
   zgłasza rozbieżność liczby wierszy.
3. Policz chrF: `python3 $SKILL_DIR/scripts/chrf.py tlumaczenie.txt wzorzec.txt`.
4. Powtórz dla pozostałych silników na tym samym zestawie i porównaj wyniki.
5. Do wyniku dodaj kontrolę liczb i glosariusza, a zdania o najniższym wyniku przeczytaj ręcznie.
6. W raporcie podaj liczbę zdań, kierunek, wynik każdego silnika i uwagę, że zestaw jest próbką.

## 7. Ograniczenia pomiaru

- Zestaw dziesięciu zdań pokazuje trend. Przy zleceniu o dużej stawce zmierz pięć razy więcej zdań z dziedziny klienta.
- Jeden wzorzec to jedna z wielu poprawnych wersji. Poprawne synonimy obniżają chrF.
- Wyniki dotyczą modeli zainstalowanych 1 października 2026. Po aktualizacji modeli pomiar trzeba powtórzyć.
- Czasy zależą od obciążenia serwera i liczby wątków.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `argos-translate` · danaco-id-0374 · plik `references/jakosc-i-wybor-silnika.md`
