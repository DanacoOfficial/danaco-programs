# Ściągawka składni .journal, znaczniki (tags) i status transakcji

Uzupełnienie SKILL.md — pełna ściągawka składni pliku `.journal` do szybkiego pisania/czytania
dzienników klienta, znaczniki transakcji (przetestowane) oraz nota o `close`/`--pivot` w kontekście tej
samej pułapki typów kont co w SKILL.md.

## Znaczniki (tags) na transakcji — przetestowane

Transakcja może nieść dowolne pary `klucz:wartość` w komentarzu po średniku:
```
2026-01-15 Faktura od klienta  ; klient:Acme, projekt:Strona
    Aktywa:Naleznosci       6000 PLN
    Przychody:Uslugi
```
```
hledger -f oznaczony.journal tags
```
Wynik: `klient` / `projekt` — lista WSZYSTKICH nazw znaczników użytych w dzienniku, przydatna do
sprawdzenia spójności nazewnictwa (np. czy ktoś nie wpisał `Klient` z wielkiej litery przypadkiem,
tworząc DRUGI, osobny znacznik zamiast użyć istniejącego).

Znaczniki służą do dowolnej kategoryzacji WYKRACZAJĄCEJ POZA strukturę kont — np. przypisanie
transakcji do klienta/projektu/centrum kosztów bez rozbudowywania hierarchii kont o dodatkowy poziom.
Można potem filtrować po nich w zapytaniach: `hledger register tag:klient=Acme`.

## `close` (transakcje zamykające/otwierające) — działa, ale dziedziczy tę samą pułapkę typów kont

`hledger close` generuje gotową transakcję zamykającą salda (np. na koniec roku obrotowego, do
przeniesienia na nowy plik) — domyślnie operuje na kontach typu **Asset/Liability** (`--clopen`) albo
**Revenue/eXpense** (`--retain`, przenosi wynik na kapitał). **Dokładnie z tego powodu** — patrz
KRYTYCZNA pułapka w SKILL.md, przepisy 16-19 — bez zadeklarowanych `type:` na polskich nazwach kont
`close` też zwróci puste/nieużyteczne wyniki:
```
hledger -f firma.journal close
```
Wynik (bez deklaracji typów): tylko `equity:opening/closing balances` bez żadnych realnych kont
źródłowych — dowód, że deklaracja `type:` z SKILL.md (przepis 19) jest fundamentem DLA WSZYSTKICH
raportów zorientowanych na typ konta w hledger, nie tylko dla `incomestatement`/`balancesheet`. Po
dodaniu deklaracji typów `close --clopen` poprawnie wygenerowałby transakcję przenoszącą salda kont
`A`/`L` na nowy okres — zastosuj DOKŁADNIE ten sam wzorzec deklaracji co w przepisie 19 przed użyciem
`close` na dzienniku klienta.

## Ściągawka składni pliku `.journal`

```ledger
; Komentarz calowierszowy zaczyna sie od srednika (albo #)

; Deklaracja typu konta - ZAWSZE na poczatku pliku dla dziennikow nie-angielskich (patrz SKILL.md).
; Co najmniej DWIE spacje przed srednikiem; typ z konta nadrzednego dziedzicza konta podrzedne.
account Aktywa  ; type: A

; Transakcja: data [status] opis
;   konto1   kwota
;   konto2               <- kwota pominieta = dopelnienie do zera (wygodne przy >2 nogach)
2026-01-05 * Wplata kapitalu poczatkowego     ; * = "cleared/rozliczone"
    Aktywa:Bank                 10000 PLN
    Kapital:Wlasciciel

; Status transakcji: brak znaku = niepotwierdzone, ! = "pending/oczekujace", * = "cleared"
2026-01-10 ! Platnosc w trakcie realizacji
    Koszty:Inne                   100 PLN
    Aktywa:Bank

; Wiele nog (rozbicie jednej platnosci na kilka kategorii)
2026-01-12 Zakupy mieszane
    Koszty:Biuro                  50 PLN
    Koszty:Jedzenie                30 PLN
    Aktywa:Bank                   -80 PLN     ; suma nog musi wynosic 0

; Cena/przewalutowanie: @ = cena JEDNOSTKOWA, @@ = cena CALKOWITA
2026-02-01 Zakup w obcej walucie
    Koszty:Oprogramowanie          50 USD @@ 205 PLN   ; 50 USD kosztowalo LACZNIE 205 PLN
    Aktywa:Bank                  -205 PLN

; Transakcja okresowa/budzetowa - zaczyna sie od ~ zamiast daty
~ monthly from 2026-01-01
    Koszty:Czynsz                1200 PLN
    Aktywa:Bank

; Asercja salda - hledger sprawdzi, czy saldo konta faktycznie wynosi podana wartosc w tym miejscu
2026-01-31 Kontrola salda
    Aktywa:Bank                      0 PLN = 10095 PLN   ; "= kwota" to asercja, nie realna kwota
```

**Status transakcji (`!`/`*`) w praktyce:** przydatny przy uzgadnianiu z wyciągiem bankowym — oznacz
`!` transakcje wprowadzone ręcznie/planowane, `*` te potwierdzone realnym wyciągiem; filtruj
`hledger register --cleared` żeby zobaczyć tylko uzgodnione, `--pending` dla oczekujących.

**Asercje salda (`= kwota`)** — bardzo przydatne przy imporcie wyciągu bankowego: po każdej
transakcji z wyciągu dopisz asercję z saldem podanym NA WYCIĄGU — jeśli `hledger check` przejdzie, masz
PEWNOŚĆ, że żadna transakcja nie została pominięta/zdublowana przy ręcznym przepisywaniu.
