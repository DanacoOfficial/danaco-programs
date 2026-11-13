---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/diagnosis-report.md
temat: "Szablon raportu diagnozy: stan, alarm, dowód, przyczyna, zalecenie, z wypełnionym przykładem i listą kontrolną"
---

# Raport diagnozy

## Kiedy czytać ten plik

Przed napisaniem wyniku diagnozy dla właściciela. Raport ma pięć części w stałej kolejności, żeby czytelnik
mógł sprawdzić każdy wniosek z dowodem.

## Struktura

| Część | Zawartość | Reguła |
|---|---|---|
| Stan | serwery (osiągalne, wyłączone), chwila odczytu (`wygenerowano`, UTC), kluczowe liczby | liczby z pól, z jednostkami; progi obok |
| Alarm | tylko alarmy wymagające dowodu: poziom, `id`, od kiedy | pozostałe zbiorczo jednym zdaniem |
| Dowód | wiersz dziennika, pole stanu, wynik programu z czasem | cytat albo polecenie z wynikiem, nie opis |
| Przyczyna | łańcuch od pierwszego zdarzenia do skutku | oddziel fakt od hipotezy słowem „hipoteza” |
| Zalecenie | działanie, kto je wykonuje, skutek, ryzyko | bez wykonania zmian stanu w diagnozie |

## Wypełniony przykład (skrót przykładu 1 i 2)

**Stan.** Odczyt 2026-10-11 01:40 UTC. danaco-nexus: CPU 99,3%, obciążenie 211 na 32 wątki (6,6 na wątek; próg 2,0),
PSI procesora 71,6% (próg 50), pamięć dostępna 37%, swap 75%, dysk `/danaco` 94,3% (próg 85). danaco-server: bez
odchyleń. danaco-system, danaco-web, danaco-data: wyłączone zamierzenie.

**Alarm.** `procesor:obciazenie:krytyczny` od 00:21; `procesor:psi-cpu_some10:krytyczny` od 01:13;
`dysk:/danaco` (ostrzeżenie) i `kopie:nieudana` (ostrzeżenie). Pozostałe 36 alarmów: 12 dotyczy zgodności
konfiguracji Claude, 1 to fałszywa awaria zadania (`exec-condition`), reszta to limity katalogów pamięci podręcznej.

**Dowód.** `sar -q 1 1` o 01:41: `runq-sz` 240, `blocked` 1. `procesor.najwiecej`: dwa `sd-cpp` po 266% i 264%
(`danaco-vm-broker.service`). `kopie.sesje[0]`: `failed`, „Snapshot overflow”, start 2026-10-10 22:00.
`df`: 109,5 GB wolne, 94%.

**Przyczyna.** Praca zleconych zadań (obrazy, modele, render) wypełnia 32 wątki od ponad godziny (trend: plateau).
Hipoteza dla kopii: nocna migawka nie zmieściła się przy 94% zajętości dysku.

**Zalecenie.** (1) Właściciel decyduje o ograniczeniu równoległych zadań; nie zatrzymywać procesów usługi chronionej.
(2) Przed 22:00 UTC zapewnić wolne miejsce na migawkę; sprzątanie katalogu tymczasowego konta admin (76 do 120 GB) to
operacja właściciela. (3) Ponowić odczyt za 5 minut, jeśli ma być potwierdzony skutek.

## Lista kontrolna przed oddaniem

1. Czas odczytu i jego wiek podane; wniosek o dysku z pola `dyski[]` albo `df`, nie z alarmu `kontrola:` bez daty.
2. Każdy alarm krytyczny i ostrzeżenie ma etykietę: przyczyna z dowodem, fałszywy z uzasadnieniem, niezwiązany.
3. Dowód pochodzi z drugiego programu, nie tylko z tego samego JSON.
4. Obciążenie podane na wątek i z PSI; liczba wątków podana.
5. Serwery wyłączone wymienione jako wyłączone, nie jako awaria.
6. Zalecenia nie zawierają wykonanych zmian stanu; każde ma wykonawcę.
7. Hipotezy oznaczone; brak dowodu opisany jako brak, nie jako negatywny wynik.
8. Sekrety nie trafiły do raportu: pola `polecenie` procesów bywają zamaskowane znakami `•••`, nie odsłaniaj ich.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/diagnosis-report.md`
