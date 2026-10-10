---
skill: pllum
danaco-id: danaco-id-0044
program: pllum
plik: references/redakcja-i-kontrola.md
temat: "Polecenie redakcyjne, typowe błędy wyniku modelu, kontrola faktów i forma pisma"
---

# PLLuM — redakcja pism i kontrola wyniku

Kiedy czytać ten plik: przed przeredagowaniem pisma, oferty lub e-maila modelem `pllum` i przed oddaniem
takiego tekstu klientowi. Model językowy nie jest korektorem: zmienia sens, dopisuje fakty i zostawia
znaczniki. Wyniki sprawdzone 02.10 i 10.10.2026 na danaco-nexus.

## 1. Polecenie, które daje użyteczny wynik

1. **Rola i rejestr** w `PLLUM_SYSTEM`: „Jesteś redaktorem pism urzędowych.”
2. **Zakaz dopisywania**: „Nie dodawaj faktów, kwot, dat ani podstaw prawnych, których nie ma w tekście.”
3. **Format wyjścia**: „Zwróć tylko gotowy tekst, bez komentarzy.” — bez tego model dopisuje uwagi
   i przy małym limicie urywa w pół zdania.
4. **Tekst źródłowy wyraźnie oddzielony** w poleceniu: „Tekst: …”.

`PLLUM_TOKENY` ustaw na około dwukrotność oczekiwanej długości — limit tnie bez ostrzeżenia. Zwięzłość
wymuszaj w `PLLUM_SYSTEM` („jednym zdaniem”), nie małym limitem. Do powtarzalnych wyników dodaj `--temp 0`.

## 2. Co model robi źle — sprawdzone

E-mail źródłowy: „hej, wysyłamy fakturę nr 12/09/2026 na 1230 zł, zapłać do 15 października. Pozdro,
Marek z Danaco”. Wynik z poleceniem z punktu 1 (`--temp 0`): poprawny rejestr, numer, kwota i termin
zachowane, ale model dopisał rok do terminu („15 października 2026 r.”), temat „Faktura nr …”, szablon
`[Nazwisko]` w podpisie i znacznik `[end of text]`. Bez zakazu dopisywania (wcześniejsza próba) dodał
„odsetki ustawowe za opóźnienie” — konsekwencję prawną, której nadawca nie zapowiadał.

| Błąd | Wykrycie |
|---|---|
| dopisane fakty (kwoty, artykuły, lata, terminy, nazwy) | `scripts/kontrola-faktow.py` — „DODANO” |
| zgubione liczby, daty, nazwy | „ZGUBIONO” |
| znaczniki `[end of text]`, szablony `[Nazwisko]` | „ŚLADY MODELU”; usuń lub uzupełnij przed użyciem |
| tekst urwany w pół zdania | „UCIĘTE?”; zwiększ `PLLUM_TOKENY` |
| zmieniony sens (czas, kto co robi, prośba w groźbę) | tylko lektura zdanie po zdaniu ze źródłem |
| kalki z angielskiego, nadmiar strony biernej | lektura; LanguageTool wychwyci część |

Kody `kontrola-faktow.py`: 0 zgodne, 1 tylko elementy dodane do przejrzenia, 2 zgubione fakty, ślady
modelu albo ucięcie. Skrypt porównuje liczby, daty, nazwy miesięcy (bez względu na ogonki) i nazwy własne,
pomija zwroty grzecznościowe; zmiany sensu nie widzi.

## 3. Przepis na pismo z notatki klienta

1. Zbierz fakty w punktach (kto, co, kwoty, daty, numery) — to źródło do kontroli.
2. `pllum` z poleceniem z punktu 1, `PLLUM_WATKI` najwyżej 8, `nice` i `timeout`.
3. `kontrola-faktow.py źródło wynik` — kod 0 albo każde „DODANO” świadomie zaakceptowane.
4. Usuń ślady modelu, uzupełnij szablony prawdziwymi danymi.
5. Pisownia i gramatyka: `aspell`, `hunspell`, LanguageTool.
6. Lektura ze źródłem: sens, czas, ton.
7. Forma pisma: „Szanowni Państwo,” (dalej małą literą), „Państwa”, „Pan/Pani” wielką literą w zwrotach do
   adresata, „Z poważaniem” bez przecinka, daty „15 października 2026 r.”, kwoty „1230,00 zł” albo
   „1 230 zł” (twarda spacja tysięcy).

## 4. PLLuM a Bielik

Oba to lokalne polskie modele czatu na CPU o podobnym koszcie (minuty na akapit pod obciążeniem). Przy
ważnym tekście poufnym wygeneruj oba warianty tym samym poleceniem, przepuść oba przez
`kontrola-faktow.py` i wybierz lepsze zdania. Gdy dane mogą opuścić serwer, lepszy i szybszy jest Claude.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pllum` · danaco-id-0044 · plik `references/redakcja-i-kontrola.md`
