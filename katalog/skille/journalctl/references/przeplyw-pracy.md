---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do raportu: kolejność kroków diagnozy z dziennika i decyzje na każdym etapie"
---

# Przepływ pracy: od objawu do przyczyny

## Kiedy czytać ten plik

Na początku każdej diagnozy opartej na dzienniku, także gdy zlecenie jest jednozdaniowe („usługa X nie działa").

## Zasada

Diagnoza to zawężanie od szeroka do wąska, a potem poszerzenie w czasie wstecz: najpierw policz, potem znajdź
pierwszego sprawcę, dopiero potem czytaj wiersze. Czytanie kilkuset wierszy bez wcześniejszego rankingu
kończy się opisem szumu.

## Kroki

| # | Krok | Polecenie lub skrypt | Decyzja po kroku |
|---|---|---|---|
| 1 | Zapisz objaw własnymi słowami zlecającego i czas | (notatka) | brak czasu: zapytaj o czas albo użyj `--list-boots` i ostatniej godziny |
| 2 | Sprawdź uprawnienia i rozruch | `journalctl -q --no-pager --list-boots \| tail -n 3` oraz `sudo journalctl -k -b -n 1` | puste jądro bez `sudo`: wynik niepełny, zmień na `sudo` |
| 3 | Okno szerokie, tylko liczby | `... -o json \| statystyka-bledow.sh - 8` | wskaż 2 do 3 źródeł i godziny skoków |
| 4 | Odfiltruj szum | źródło z dziesiątkami tysięcy wpisów jednej treści to zwykle pętla jednego procesu | szum opisz osobno, nie jako przyczynę |
| 5 | Okno ciasne wokół objawu | `pierwszy-blad.sh 4 10` w oknie od 10 minut przed objawem | pierwszy wiersz to hipoteza przyczyny |
| 6 | Wiersze dowodowe bez filtra usługi | `okno-wokol.sh "czas" 20` | sprawdź jądro, zależności, inne jednostki w tej sekundzie |
| 7 | Zweryfikuj hipotezę drugim źródłem | `systemctl show -p Result,NRestarts,ExecMainStatus X`, `dmesg`, `sar`, pliki logów aplikacji | jedno źródło to hipoteza, dwa to dowód |
| 8 | Naprawa (lub propozycja, jeśli wymaga zmiany usługi) | zmiany usług tylko na polecenie właściciela | opisz, co zmieni, zanim to zrobisz |
| 9 | Potwierdzenie | te same zapytania z oknem po naprawie | brak nowych wpisów sprawcy w oknie ciągłym co najmniej kilku cykli usługi |
| 10 | Raport | `assets/szablon-raportu-diagnozy.md` | objaw, dowód, przyczyna, naprawa, potwierdzenie |

## Decyzje, które model zwykle podejmuje źle

### Szerokie czy wąskie okno

Zacznij od szerokiego (cały rozruch albo 24 godziny) tylko do liczenia. Czytanie zaczynasz od okna ciasnego:
od 10 minut przed pierwszym objawem do 2 minut po nim. Jeśli w ciasnym oknie nie ma przyczyny, cofaj się
co 30 minut, nie rozszerzaj w przód: przyczyna poprzedza skutek.

### Filtr usługi od razu czy dopiero potem

Na początku bez filtra usługi, tylko z priorytetem `-p warning` i oknem. Filtr `-u` ukrywa jądro (OOM,
błędy dysku), `systemd` zgłaszający zależność (`UNIT` zamiast `_SYSTEMD_UNIT`) i inne usługi, które
upadły sekundę wcześniej. Po znalezieniu pierwszego błędu zawężaj do jednostki.

### `-p err` czy `-p warning`

`-p err` pomija ostrzeżenia, a w jądrze ostrzeżeniem (priorytet 4) są m.in. ślady OOM, reset dysku, opóźnienia
I/O. Do szukania przyczyny użyj `-p warning` (czyli warning i wyżej); do liczenia „czy usługa zgłosiła błąd"
`-p err`.

### Co jest szumem

Jeden proces piszący tysiące identycznych wierszy na minutę (pętla błędu profilera, skanera, klienta
z ponawianiem) nie jest awarią serwera, nawet gdy dominuje ranking. Rozpoznanie: te same cyfry po zamianie
liczb na `N`, jedna jednostka, jedna godzina, brak skutków w innych jednostkach
(`references/json-i-analiza.md`, sekcja „Grupowanie komunikatów").

### Kiedy sprawcą jest jądro

Gdy usługa kończy się `code=killed, status=9/KILL` albo `Result=oom-kill`, a w jej pliku logu nie ma błędu:
sprawdź `scripts/oom-jadro.sh` w oknie. Gdy kilka niezwiązanych usług pada w tej samej sekundzie, szukaj
przyczyny wspólnej: pamięć, dysk, sieć, zegar, restart `systemd` (`references/jadro-oom-dysk-siec.md`).

### Kiedy przyczyną jest restart serwera

Objawem jest luka w dzienniku i nowy `_BOOT_ID`. Przejdź do `references/przyczyna-restartu.md` i odróżnij
zamknięcie czyste (ktoś zlecił) od przerwania (zasilanie, panika, watchdog).

## Stop: kiedy kończyć

Diagnoza jest skończona, gdy możesz w jednym zdaniu powiedzieć „X zrobiło Y o godzinie Z, bo W", wskazać dwa
dowody (wiersze dziennika i drugie źródło) i wiesz, co naprawić. Bez tego raport nazywa się „hipoteza" i
mówi, czego brakuje do dowodu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/przeplyw-pracy.md`
