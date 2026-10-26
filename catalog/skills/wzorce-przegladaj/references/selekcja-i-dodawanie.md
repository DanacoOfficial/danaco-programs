---
skill: wzorce-przegladaj
danaco-id: danaco-id-1263
program: wzorce-przegladaj
plik: references/selekcja-i-dodawanie.md
temat: "Kryteria selekcji wzorców, zbieranie ze źródeł, skrypty zbierania i promocji do galerii"
---

# Selekcja i dodawanie wzorców

**Kiedy czytać ten plik.** Gdy dodajesz wzorce do galerii, czyścisz ją albo oceniasz, czy dane wykonanie
zasługuje na miejsce.

## Kryterium wejścia

Wzorzec wchodzi, gdy jest wykonaniem na współczesnym poziomie światowym (realnie ostatnie lata) i uczy czegoś
konkretnego. Odpada: przestarzały język wizualny (ciężkie cienie, gradient bez powodu, ikony-emoji w kartach,
stockowe postacie, gęste karuzele, układy z początku lat 2010), kolor bez systemu, nieczytelna typografia,
puste „szablonowe” układy, duplikaty tej samej kompozycji w innym motywie. Poziom odniesienia dla wykończenia:
plansze marki Nexus i strona Nexus.

## Obieg

1. Zbieranie do poczekalni: ustaw `DANACO_PATTERNS` na katalog poczekalni i uruchom skrypt źródła z
   `/danaco-nexus/danaco-programs/graphics/wzorce-przegladaj/zbieranie/` (`z_awwwards.py`, `z_logotypow.py`,
   `z_zasobow.py`). Skrypty zapisują miniaturę 800 px, podgląd, kolory dominujące i metadane JSON.
2. Selekcja: `wzorce-przegladaj arkusz` na poczekalni (`DANACO_PATTERNS` wskazuje poczekalnię), obejrzyj
   arkusze Read, numery odrzuconych zapisz `zbieranie/decyzje.py reszta-nie ARKUSZ.json NR…`.
3. Promocja: `DANACO_POCZEKALNIA=<poczekalnia> DANACO_PATTERNS=<galeria> zbieranie/promuj.py [--kategoria K]`
   kopiuje wzorce z decyzją „tak” i odbudowuje indeks galerii.
4. `wzorce-przegladaj przebuduj-indeks` po ręcznych zmianach metadanych.

## Metadane wzorca

Pola: `id`, `kategoria`, `tytul`, `tagi`, `styl`, `nastroj`, `branza`, `kolory`, `zrodlo` (zbiór, adres, autor,
element, data), `wzory_poprawne` (konkret: koncepcja, typografia, kolor, rytm, detal), `miniatura`, `podglad`.
Opis `wzory_poprawne` pisz o tym, co widać, nie o ocenie („jeden akcent #ff4d00 na 90% neutralnym tle”).

## Źródła i skrypty

Skrypty zbierania leżą w `grafika/wzorce-przegladaj/zbieranie/`: strony marek (`zrzuty_stron.py` i `z_stron_marek.py`),
ekrany stron i aplikacji (`zrzuty_widokow.py`, `z_widokow.py`), komponenty (`zrzuty_elementow.py`), App Store
(`z_appstore.py`), serwisy projektowe (`z_wp.py`, `z_itsnicethat.py`, `z_emaili.py`, `z_speakerdeck.py`) i zbiory muzeów
(`z_muzeow.py`). Selekcję prowadzi `selekcja.py`: `arkusz` składa arkusz kandydatów, `zastosuj` zapisuje wiersze
`NR|OCENA|KATEGORIA|TAGI|STYL|BRANZA|CO_DOBRE` (numery bez wiersza są odrzucone), `promuj` przenosi przyjętych do galerii.
Ogólne opisy zastępuje `poprawa_opisow.py`. Do poczekalni zbieraj z umiarem i obejrzyj każdy wzorzec na arkuszu.

## Zasady zbierania

Zgodnie z robots.txt źródła, jedno zapytanie na sekundę lub rzadziej, jeden wątek na stronę listy. Zbieranie
jest materiałem do nauki i wewnętrznym wzornikiem — wyniki dla klienta nie kopiują zebranych prac.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wzorce-przegladaj` · danaco-id-1263 · plik `references/selekcja-i-dodawanie.md`
