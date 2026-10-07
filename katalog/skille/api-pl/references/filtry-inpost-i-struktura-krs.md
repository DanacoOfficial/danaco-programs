# Dokładne działanie filtrów InPost i struktura pełnego odpisu KRS

Uzupełnienie do `api-pl/SKILL.md`. Testy w `api-pl/proby/`.

## `--miasto`: dopasowanie dosłowne, polskie znaki diakrytyczne są wymagane

```
$ api-pl inpost punkty --miasto Krakow
Znaleziono: 0
$ api-pl inpost punkty --miasto Kraków
Znaleziono: 773
KRA01A     Władysława Broniewskiego 1, 31-801 Kraków | Przy DH Wanda
```
**Potwierdzona testem, łatwa do przeoczenia pułapka:** filtr `--miasto` wykonuje dopasowanie
**dosłowne** względem nazwy miasta zapisanej w bazie InPost — `Krakow` (bez znaku `ó`) zwraca
**zero** wyników, mimo że to oczywista, powszechna transliteracja ASCII tej samej nazwy; poprawny
zapis z polskim znakiem diakrytycznym (`Kraków`) zwraca 773 punkty. **Zero wyników nie jest błędem
składni** (polecenie kończy się kodem `0`, jak przy prawdziwym braku punktów) — automatyzacja
generująca listy miast programowo musi używać **pełnej, poprawnej polskiej pisowni** (z `ą ć ę ł ń
ó ś ź ż`), inaczej cicho dostanie pustą listę zamiast błędu ułatwiającego debugowanie. `Warszawa`
(bez znaków diakrytycznych w tej akurat nazwie) działa poprawnie od razu — myląco sugerując, że
transliteracja ASCII jest ogólnie bezpieczna, co dla miast typu `Kraków`, `Łódź`, `Wrocław` (gdyby
testować) nie jest prawdą.

## `--kod`: wymagany format z myślnikiem (`NN-NNN`)

```
$ api-pl inpost punkty --kod 00001
Znaleziono: 0
$ api-pl inpost punkty --kod 01-494
Znaleziono: 14
PNET0900   Rosy Bailly 1B, 01-494 Warszawa | Przy salonie Perfect Lashes
POP-WAR11  Sołtana 1A, 01-494 Warszawa | AGENCJA BANKOWA
...
```
**Potwierdzona testem pułapka:** kod pocztowy **bez** myślnika (`00001`) nie dopasowuje niczego,
poprawny format polski **z** myślnikiem (`01-494`) działa i zwraca realne 14 punktów. Standardowy
polski zapis kodu pocztowego (`NN-NNN`) jest tu **wymagany dosłownie**, nie tylko konwencją —
kolejny przykład dopasowania dosłownego, nie „inteligentnego" normalizowania wejścia po stronie
`api-pl`/API InPost.

## `--ile`: ogranicza liczbę WYŚWIETLONYCH punktów, nie licznik „Znaleziono"

```
$ api-pl inpost punkty --miasto Kraków --ile 3
Znaleziono: 773
KRA01A     Władysława Broniewskiego 1, 31-801 Kraków | Przy DH Wanda
KRA01AP    Al. Pokoju 91, 31-564 Kraków | Stacja paliw MOL
KRA01APP   Szybisko 1, 30-698 Kraków | Przy prywatnej posesji
```
**Wynik potwierdzony testem:** dokładnie 3 linie punktów wypisane (`wc -l` na pliku wynikowym: 4
linie łącznie, w tym nagłówek), ale linia `Znaleziono: 773` **nadal pokazuje pełną liczbę
dopasowań** w całej bazie, nie liczbę faktycznie wyświetloną — `--ile` jest limitem **wyświetlania**,
nie limitem samego zapytania/filtra; skrypt parsujący wynik automatycznie powinien liczyć
faktyczne linie danych, nie ufać ślepo liczbie z „Znaleziono" jako liczbie zwróconych rekordów.

## Zapytanie bez żadnego filtra: pełna baza krajowa

```
$ api-pl inpost punkty --ile 3
Znaleziono: 32560
ADA01M     Kościuszki 27, 21-412 Adamów | Przy sklepie Lewiatan
ADA01N     Kleeberga 5B, 21-412 Adamów | Przy sklepie Groszek
ADAM01N    Adamów 45, 62-590 Adamów | Sklep ABC
```
**Wynik potwierdzony testem:** brak `--miasto`/`--kod` zwraca **całą** krajową bazę punktów InPost
(32560 punktów w chwili testu) — użyteczne jako szybki sposób sprawdzenia rzędu wielkości sieci, ale
bez `--ile` (albo z dużym `--ile`) wygenerowałoby bardzo długie wyjście; zawsze łącz z jakimś
filtrem albo rozsądnym `--ile` w praktycznym użyciu.

## Struktura surowej odpowiedzi InPost `punkty` (`--json`)

```json
{"href": "...", "count": 1654, "page": 1, "per_page": ..., "total_pages": ..., "items": [...], "meta": {...}}
```
**Potwierdzone kluczami najwyższego poziomu:** odpowiedź to **stronicowana** kolekcja (`page`,
`per_page`, `total_pages`) — `count` odpowiada liczbie z `Znaleziono:` w trybie tekstowym; przy
przetwarzaniu programowym dużej liczby wyników trzeba obsłużyć stronicowanie (`total_pages`), nie
zakładać, że `items` zawiera wszystkie dopasowania za jednym razem.

## Struktura odpisu pełnego KRS: sześć działów, dane osobowe częściowo zamaskowane

```
$ api-pl --json krs 0000006865 --pelny
```
Klucze `odpis.dane`: **`dzial1`** (dane podmiotu, forma prawna, identyfikatory), **`dzial2`**
(reprezentacja/zarząd, organ nadzoru, prokurenci), **`dzial3`** (przedmiot działalności),
**`dzial4`** (zaległości), **`dzial5`** (kuratorzy), **`dzial6`** (likwidacja/upadłość).

Fragment `dzial2.reprezentacja.sklad` (skład zarządu) na realnym odpisie:
```json
{
  "nazwisko": { "nazwiskoICzlon": "N**********" },
  "imiona": { "imie": "P****", "imieDrugie": "M*****" },
  "identyfikator": { "pesel": "7**********" },
  "funkcjaWOrganie": "CZŁONEK ZARZĄDU"
}
```
**Ważne, potwierdzone testem ograniczenie prywatności:** nazwiska, imiona i PESEL członków zarządu
w odpisie zwracanym przez to publiczne API są **częściowo zamaskowane gwiazdkami** (widoczna tylko
pierwsza litera nazwiska/imienia, pierwsza cyfra PESEL) — **nie** da się z tego darmowego,
publicznego API wyciągnąć pełnych danych osobowych reprezentantów spółki do celów KYC/weryfikacji
tożsamości. Pole `sposobReprezentacji` (zasady reprezentacji — kto może podpisywać w imieniu spółki
samodzielnie/łącznie) pozostaje w pełni czytelne i **jest** przydatne do sprawdzenia, czy dana osoba
może jednoosobowo reprezentować firmę przy podpisywaniu umowy — tylko personalia są ograniczone.
