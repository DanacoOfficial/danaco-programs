---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/worked-examples.md
temat: "Trzy diagnozy z prawdziwego odczytu 11.10.2026: przeciążony procesor, dysk i nieudana kopia, fałszywy alarm zadania"
---

# Przykłady rozpracowane

## Kiedy czytać ten plik

Gdy chcesz zobaczyć całą drogę od odczytu stanu do raportu na prawdziwych danych. Liczby pochodzą z odczytu API
11.10.2026 między 01:40 a 01:46 UTC, na koncie `danaco-official`, tylko w trybie odczytu. Ten odczyt nie jest już zapisany w paczce:
skrypty z przykładów można uruchomić na `assets/stan-przyklad.json` (odczyt z 13.11.2026), ale liczby będą inne.

## Przykład 1. „Dlaczego nexus zwalnia?”

**Odczyt.** `podsumuj-stan.py stan.json --serwer danaco-nexus --bez-informacji`:
CPU 99,3%, obciążenie 211 na 32 wątki (6,6 na wątek, próg krytyczny 2,0), PSI procesora 71,6% (próg krytyczny 50),
pamięć dostępna 37%, swap 75%, zapis wymiany 2878 stron/s. Dwa alarmy krytyczne o procesorze: pierwszy od 00:21,
drugi (PSI) od 01:13.

**Hipoteza.** Dwie miary (obciążenie i PSI) mówią to samo, więc to rzeczywista kolejka do procesora, nie dysk:
`io_full10` 0,0, `sar -q` pokazał `runq-sz` 240 i `blocked` 0-1.

**Kto.** `procesor.najwiecej`: dwa `sd-cpp` po 266% i 264% (generowanie obrazów, 11,3 GB pamięci każdy, po 16
wątków), `blender` 101%, trzy procesy Pythona z modelami po 60-93%. Grupy: `danaco-vm-broker.service` (usługa
chroniona, `akcje: []`) i `session-412.scope`. Trend: plateau CPU 99,8 do 99,5 przez godzinę.

**Przyczyna.** Praca zleconych zadań (obrazy, modele, render) przekracza 32 wątki o rząd wielkości. Nie ma
awarii ani wycieku; serwer jest oddany pracy. Skutek: wolniejsze odpowiedzi usług.

**Zalecenie.** Ograniczyć równoległość (`-t 16` dla `sd-cpp` przy dwóch kopiach to 32 wątki tylko dla obrazów),
nie zatrzymywać procesów usługi chronionej. Decyzja o kolejce zadań należy do właściciela. Do dalszej analizy
`perf` albo `runqlat-bpfcc` tylko wtedy, gdy trzeba rozstrzygnąć, czy konkretna usługa traci na kolejce.

**Błąd, którego unikamy.** „Zabić najbardziej zajęty proces.” Ten proces jest częścią usługi chronionej, a jego
zakończenie mogłoby odciąć dostęp do serwera (`blokada` w polu procesu).

## Przykład 2. „Dysk prawie pełny i kopia się nie udała”

**Odczyt.** Cztery alarmy w jednej chwili: `dysk:/danaco` (94%, zostało 93 GiB), `kontrola:zajetosc-dysku:dysk-dane`
(krytyczny), `kontrola:zajetosc-dysku:pamiec-konta-tmp` (katalog tymczasowy konta `danaco-official` 120,3 GB przy limicie 50 GB),
`kopie:nieudana` („zabrakło miejsca na migawkę dysku w trakcie kopiowania”).

**Dowód.** `kopie.sesje[]`: kopia z 09.10 22:00 `success`, z 10.10 22:00 `failed`, `blad: "Snapshot overflow"`.
`df -B1 --output=avail,pcent /danaco-nexus`: 109,5 GB, 94%. Źródło zajętości z raportu kontroli:
`.../danaco-cache/accounts/danaco-official/tmp` (`du --apparent-size` po 40 minutach pokazał 76 GB, więc ktoś sprząta; liczba nie jest porównywalna 1:1 z kontrolą).

**Łańcuch.** Katalog tymczasowy wypełniony próbami agentów, dysk `/danaco` na 94%, nocna migawka kopii
nie mieści się, kopia `failed`. Cztery alarmy to jedno zdarzenie.

**Pułapka odczytu.** Wolne miejsce w trzech pomiarach: 128,9 GB (kontrola, 00:59), 100,0 GB (stan 01:40),
109,9 GB (stan 01:45). Na dwóch pierwszych punktach wyglądało na ubytek 29 GB w 40 minut i pilny alarm;
trzeci pomiar pokazał powrót. Wniosek: nie prognozuj z dwóch punktów, potwierdź trzecim.

**Zalecenie.** Przed 22:00 UTC wolne miejsce powinno przekraczać wielkość migawki (nie jest podana: do ustalenia
u operatora kopii). Sprzątanie katalogów prób to polecenia właściciela; proponuj `sudo danaco-zajetosc czysc --proba`
(opisuje, co zwolni, nie usuwa) i przypomnij, że `rm` przenosi do kosza, więc miejsce wraca dopiero po opróżnieniu kosza
o 21:45 UTC.

## Przykład 3. „Czy zadania działają?” i fałszywy alarm

**Odczyt.** Dwa alarmy zadań: `danaco-nexus-2-releases-intake.timer` („zakończyło się błędem 10 min temu”) i
`danaco-programs-write-check.timer` („błąd 20 godz. temu, kod 1”).

**Pierwsze zadanie.** `zadania.lista[]`: `wynik: "blad"`, ale `wynik_systemd: "exec-condition"`, `kod_wyjscia: null`.
`systemctl show danaco-nexus-2-releases-intake.service -p Result` zwraca `Result=exec-condition`; dziennik:
„Condition check resulted in ... being skipped” i „Skipped due to 'exec-condition'”. Skrzynka przyjęć była pusta, więc
warunek startu się nie spełnił. Usługa nie padła. **Fałszywy alarm.**

**Drugie zadanie.** `wynik_systemd: "exit-code"`, `kod_wyjscia: 1`, dziennik: „Raport: ... naruszenia: 2422”,
po czym „status=1/FAILURE”. Program kontroli kończy się kodem 1, gdy znajdzie naruszenia. Alarm jest prawdziwy
w sensie wyniku (są naruszenia zapisu), ale nie jest awarią programu. **Prawdziwy, inny charakter niż „błąd”.**
Zalecenie: przejrzeć raport kontroli zapisu, nie restartować zadania.

**Skrypt.** `rozpoznaj-falszywe.py` oznaczył pierwsze jako `pominiete-nie-awaria`, drugie jako `do-dowodu` z
uwagą o kodzie 1. Dowód z dziennika potwierdza.

## Przykład 4. „Czy serwer się dusi od pamięci?” (OOM)

**Odczyt.** `pamiec:oom:informacja`: 62 zamknięcia od rozruchu (08.10). `oom_od_rozruchu: 62` to licznik, więc
bieżący stan trzeba sprawdzić w dzienniku: `sudo journalctl -k -g 'oom-kill|Out of memory' -o short-iso | tail`.
Ostatnie zdarzenie: 11.10 00:30:06, `python3 invoked oom-killer`, `oom-kill:constraint=CONSTRAINT_MEMCG`, grupa
`/user.slice/user-1001.slice/user@1001.service/app.slice/...`.

**Interpretacja.** `CONSTRAINT_MEMCG` to przekroczenie limitu grupy kontrolnej, a nie wyczerpanie całej pamięci
serwera: pamięć dostępna wynosiła wtedy około 60% (trend o 00:35: użyte 39,8%). Zamknięto proces w grupie sesji konta, wiersz „invoked” mówi tylko,
kto prosił o stronę. Zalecenie: sprawdzić limit grupy (`systemctl show user@1001.service -p MemoryMax`) i zużycie
sesji, a nie dokładać RAM.

**Co mówi trend.** `pamiec_uzyta_proc` 39,8 do 59,7 w godzinie przy swapie spadającym z 16,4 do 12,8 GB: serwer
oddaje swap i wciąga dane do RAM; nie jest to wyciek, tylko przesunięcie obciążenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/worked-examples.md`
