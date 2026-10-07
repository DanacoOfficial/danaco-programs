---
skill: python-tlumacz
danaco-id: danaco-id-0443
program: python-tlumacz
plik: references/jakosc-i-wybor-silnika.md
temat: "Wybór silnika tłumaczenia dla skryptu Pythona na podstawie pomiaru chrF z 1 października 2026 i procedura własnego pomiaru przez API"
---

# Wybór silnika tłumaczenia dla skryptu

## Kiedy czytać ten plik

Czytaj go, gdy projekt ma tłumaczyć teksty w Pythonie i trzeba zdecydować, czy użyć Argos Translate przez API
(`python-tlumacz`), czy innego silnika offline; gdy klient pyta o jakość; albo gdy chcesz zmierzyć jakość na zdaniach
z jego dziedziny. Zawiera wyniki pomiaru z 1 października 2026 i procedurę powtórzenia go skryptami paczki.

## Spis treści

1. Pomiar
2. Co z tego wynika dla skryptu
3. Obserwacje jakościowe
4. Własny pomiar przez API
5. Interpretacja wyniku chrF
6. Ograniczenia pomiaru

## 1. Pomiar

Trzy silniki offline przetłumaczyły ten sam zestaw dziesięciu zdań biznesowo-prawnych (oferta, umowa, reklamacja,
harmonogram) z tłumaczeniem wzorcowym. Zestaw wypisuje `scripts/zestaw-testowy.py pl` i `scripts/zestaw-testowy.py en`.
Miarą jest chrF2 liczona przez `scripts/chrf.py`: podobieństwo n-gramów znakowych do wzorca w skali 0–100.

| Silnik | PL→EN chrF | EN→PL chrF | Czas 10 zdań |
|---|---|---|---|
| Argos Translate przez API (`python-tlumacz`) | 77,0 | 76,2 | 0,9 s po załadowaniu modelu |
| `translateLocally` (Bergamot, model tiny) | 80,1 | 83,2 | 0,18 s |
| `madlad` (MADLAD-400 3B) | 81,2 | 72,2 | 8 s na 8 wątkach |

Polecenie `argos-translate` w pętli po zdaniach zużywa na te same dziesięć zdań 18–24 s, bo ładuje model przy każdym
wywołaniu. API w jednym procesie ładuje go raz.

## 2. Co z tego wynika dla skryptu

| Sytuacja | Wybór |
|---|---|
| skrypt w Pythonie tłumaczy wiele tekstów w jednym procesie | `python-tlumacz`, jeden obiekt tłumaczenia |
| potrzebne alternatywne hipotezy zdania | `python-tlumacz`, metoda `hypotheses` |
| tłumaczenie EN→PL, liczy się wynik i czas | `translateLocally` |
| tłumaczenie PL→EN tekstu ważnego | `madlad` |
| język inny niż pl i en | `madlad` |
| tekst poufny, szybki przekład w ramach jednego skryptu | `python-tlumacz` |

Argos ma sens głównie jako integracja: model ładuje się w procesie skryptu i nie wymaga osobnego wywołania polecenia.
Pod względem miary chrF nie wygrywa w żadnym kierunku. Zestaw jest mały, więc wynik pokazuje kierunek, a nie ostateczny ranking.

## 3. Obserwacje jakościowe

Argos Translate w pomiarze:

- „Zamawiający” oddany jako „Contracting Authority” (żargon zamówień publicznych);
- „odstąpić” oddane jako „wycofać się”, inaczej niż we wzorcu;
- pomylony podmiot zdania z nazwą zespołu („will implement the ZX1 team”);
- kwota `PLN 1 234,56` bez zmiany zapisu na angielski;
- numer `FV/12/10/2026`, numer rachunku i `Danaco Nexus` zachowane.

Inne silniki mylą role stron tak samo, tylko w innych miejscach: `madlad` zamienił „Zamawiający” na „Klient”, powtórzył
fragment zdania w kierunku EN→PL i zapisał `Poznań` jako `Poznan`; `translateLocally` zapisał kwotę mieszanie (`1 234.56`)
i w próbie oddał „confirm receipt” jako „potwierdzić pokwitowanie”. Wniosek jest wspólny: wynik maszynowy to wersja robocza,
a umowy i teksty publikowane przegląda człowiek.

## 4. Własny pomiar przez API

1. Zbierz od klienta 20–50 zdań z jego dziedziny z wzorcowym tłumaczeniem, w dwóch plikach UTF-8, jedno zdanie w wierszu.
2. Przetłumacz plik źródłowy:
   `python-tlumacz $SKILL_DIR/scripts/tlumacz-wsadowo.py zrodlo.txt --od pl --do en -o tlumaczenie.txt`.
   Skrypt wypisuje na standardowym wyjściu błędów liczbę wierszy, liczbę unikalnych zdań i czas.
3. Policz chrF: `python-tlumacz $SKILL_DIR/scripts/chrf.py tlumaczenie.txt wzorzec.txt`.
4. Powtórz pomiar dla pozostałych silników na tym samym zestawie, uruchamiając je ich własnymi poleceniami.
5. Uzupełnij pomiar kontrolą liczb (`scripts/kontrola-liczb.py`) i terminów (`scripts/glosariusz.py`).
6. Zdania z najniższym wynikiem przeczytaj ręcznie. W raporcie podaj liczbę zdań, kierunek, wyniki silników
   i uwagę, że zestaw jest próbką.

Pomiar na zestawie wbudowanym w paczkę służy też jako test regresji: po aktualizacji modeli wynik 77,0 (PL→EN) i 76,2 (EN→PL)
powinien się powtórzyć. Inna liczba oznacza zmianę modeli, a nie błąd skryptów.

## 5. Interpretacja wyniku chrF

| Zakres | Zwykle oznacza |
|---|---|
| powyżej 80 | tekst zrozumiały i bliski wzorcowi |
| 70–80 | sens zachowany, słownictwo odbiega od wzorca |
| poniżej 70 | wynik wymaga istotnej redakcji |

Liczba nie zastępuje przeglądu. Zamiana „czternastu dni” na „14 dni” obniża chrF, choć jest poprawna, a zmiana podmiotu
zdania obniża go niewiele, choć zmienia sens.

## 6. Ograniczenia pomiaru

- Dziesięć zdań to próbka. Przy ważnym zleceniu zmierz kilkukrotnie więcej zdań z dziedziny klienta.
- Jeden wzorzec to jedna z wielu poprawnych wersji, więc poprawne synonimy obniżają wynik.
- Wyniki dotyczą modeli zainstalowanych w dniu pomiaru.
- Czasy zależą od obciążenia serwera i liczby wątków.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-tlumacz` · danaco-id-0443 · plik `references/jakosc-i-wybor-silnika.md`
