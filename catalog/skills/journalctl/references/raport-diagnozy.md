---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/raport-diagnozy.md
temat: "Raport z diagnozy: objaw, dowód (wiersze dziennika), przyczyna, naprawa, potwierdzenie; zasady cytowania i przykład"
---

# Raport z diagnozy

## Kiedy czytać ten plik

Przy pisaniu wyniku diagnozy dla właściciela. Gotowy szablon: `assets/szablon-raportu-diagnozy.md`.

## Układ (pięć części i granice)

| Część | Zawartość | Długość |
|---|---|---|
| Objaw | co zauważono, kiedy (UTC), gdzie (serwer, usługa), skąd wiadomo | 1 do 3 zdań |
| Dowód | 2 do 5 wierszy dziennika z czasem, jednostką i treścią (po masce), liczby z zapytań, drugie źródło | tabela lub blok kodu |
| Przyczyna | jedno zdanie „X zrobiło Y o godzinie Z, bo W" albo „hipoteza: ..., brakuje: ..." | 1 do 3 zdań |
| Naprawa | co zmienić, gdzie, kto; na produkcji jako propozycja, jeśli wymaga zmiany usługi; skutki uboczne | lista do 5 punktów |
| Potwierdzenie | zapytanie przed i po, okno, liczba wpisów sprawcy po naprawie | 2 do 4 wierszy |

Dalej: okno i polecenia (do powtórzenia), granice dowodu (czego dziennik nie pokazuje), obserwacje poza zakresem
(nie wdrażane), następny krok.

## Zasady cytowania

1. Cytat ma czas (`-o short-iso`, UTC), jednostkę lub źródło i treść; ucięty do 220 znaków po masce sekretów.
2. Cytat, nie parafraza, jest dowodem; opis własnymi słowami dopisujesz pod nim.
3. Liczby z polecenia, które podajesz: „3068 wpisów `err`", z oknem i filtrem w tabeli poleceń.
4. Wiersze wybierasz tak, aby pokazywały przejście przyczyna do skutek (pierwszy błąd, wynik jednostki, wynik
   dla innych), nie powtórzenia.
5. Pierwszy błąd i ostatni skutek oznaczasz słowami „przyczyna" i „skutek", nie samym kolorem czy pogrubieniem.
6. Kolejność czasu zachowana; gdy kilka wpisów ma tę samą sekundę, podaj `-o short-iso-precise`.

## Przykład (skrócony)

**Objaw.** 10.10.2026 od 21:47 UTC `danaco-nexus-valkey-przedsionek.service` na danaco-nexus startował i padał w pętli
(licznik restartów 999 do 23:16:05); przestał po zatrzymaniu jednostki o 23:16:09.

**Dowód.**

| Czas (UTC) | Źródło | Wiersz |
|---|---|---|
| 21:47:19 | valkey-przedsionek | `Failed at step NAMESPACE spawning .../valkey-server: No such file or directory` |
| 23:16:05 | valkey-przedsionek | `Failed to set up mount namespacing: .../staging/nexus/data/run: No such file or directory` |
| 23:16:05 | systemd | `Triggering OnFailure= dependencies.` |

Liczba: 3068 wpisów `err` (21:47 do 23:16), 2074 w godzinie 22:00 (`statystyka-bledow.sh`).

**Przyczyna.** Jednostka wymaga ścieżki `.../data/run`, której nie było; start kończył się na etapie przygotowania
przestrzeni nazw; reszta to powtórzenia (hipoteza: ścieżka zniknęła przy czyszczeniu środowiska staging;
brakuje: dowodu, kto ją usunął, poza dziennikiem usługi).

**Naprawa (propozycja dla właściciela usługi).** Utworzyć brakującą ścieżkę albo poprawić jednostkę; dodać
`StartLimitBurst` i `RestartSec`, aby pętla nie liczyła do 999 bez wpisu alarmu.

**Potwierdzenie.** Po zmianie: `sudo journalctl -u ... --since "-30min" -g 'Failed at step'` zwraca 0 wierszy przez
co najmniej 3 cykle `RestartSec`, a `systemctl show -p Result,NRestarts` pokazuje `Result=success`.

## Błędy w raportach

| Błąd | Poprawka |
|---|---|
| tylko wnioski, bez wierszy | dodaj 2 do 5 cytatów z czasem |
| 100 wierszy wklejonych „dla pewności" | wybierz wiersze przejścia przyczyna do skutek, resztę policz |
| okno bez strefy | „UTC", zawsze |
| przyczyna jako pewnik przy jednym źródle | „hipoteza" i czego brakuje |
| sekrety w cytatach | maska i ręczna kontrola (`references/sekrety-w-dzienniku.md`) |
| „naprawione" bez potwierdzenia | zapytanie po zmianie i jego wynik |
| naprawa wykonana na produkcji bez zlecenia | opisz propozycję; zmiany usług wykonuje właściciel |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/raport-diagnozy.md`
