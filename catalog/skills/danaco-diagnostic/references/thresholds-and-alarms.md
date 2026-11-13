---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/thresholds-and-alarms.md
temat: "Progi z dokumentu stanu, trzy źródła alarmów i jak ocenić wagę alarmu zamiast ufać samemu poziomowi"
---

# Progi i alarmy

## Kiedy czytać ten plik

Gdy musisz ocenić, czy przekroczony próg jest groźny, albo gdy dwa alarmy o tym samym (dysk) podają różne liczby.

## Progi (z `.progi`, odczyt 11.10.2026)

| Klucz | Ostrzeżenie | Krytyczny | Co mierzy |
|---|---|---|---|
| `obciazenie_na_watek` | 1,0 | 2,0 | obciążenie z 1 min podzielone przez liczbę wątków |
| `psi_cpu_some10` | 25 | 50 | % z 10 s, gdy zadania czekały na procesor |
| `psi_pamiec_full10` | 1 | 10 | % z 10 s, gdy wszystko stało na pamięć |
| `psi_io_full10` | 5 | 20 | % z 10 s, gdy wszystko stało na dysk |
| `pamiec_dostepna_proc` | 10 | 5 | pamięć dostępna: alarm poniżej progu |
| `swap_proc` | 60 | 85 | zajęty swap |
| `wymiana_strony_na_s` | 500 | 5000 | zapis stron do swapu na sekundę |
| `dysk_proc`, `inody_proc` | 85 | 95 | zajętość miejsca i inodów punktu |
| `sasiad_brak_s` | 60 | 300 | sekundy bez kontaktu z sąsiednim serwerem |
| `wg_uzgodnienie_s` | 180 | 600 | sekundy od ostatniego uzgodnienia tunelu |

Progi czytaj z dokumentu, nie z pamięci: usługa może je zmienić. `scripts/porownaj-serwery.py` oznacza
`!` i `!!` według bieżących progów.

## Trzy źródła alarmów

| Prefiks `id` | Źródło | Cecha |
|---|---|---|
| `procesor:`, `pamiec:`, `dysk:`, `zadanie:`, `kopie:`, `strony:`, `powiadomienie:` | wbudowane w zbieranie, liczone przy każdym odczycie | świeże na chwilę `zebrano` |
| `kontrola:<zrodlo>:...` | kontrole zewnętrzne (`zajetosc-dysku`, `danaco-config`) zapisane osobno | wiek w `kontrole.zrodla[].zmierzono`, ważne `waznosc_s` (5400 s i 64800 s) |
| `config:` | zgodność konfiguracji Danaco Code CLI | nie dotyczy zasobów serwera |

Alarm z `kontrola:` może być sprzed 40 minut, gdy dysk zmienia się szybciej. 11.10 o 01:40 alarm krytyczny
`kontrola:zajetosc-dysku:dysk-dane` podawał „wolne 128,9 GB” z pomiaru 00:59:47, a pole `dyski[]` mówiło wtedy
100 GB. Wniosek o dysku opieraj na `dyski[]` (świeże) i `df`, a `kontrola:` traktuj jako dowód źródła zajętości
(kto zajmuje), nie jako bieżącą liczbę.

## Waga alarmu

Poziom to ocena reguły, nie ocena szkody. Do oceny szkody użyj czterech pytań:

1. **Czy skutek już jest?** Kopia, która się nie wykonała (`kopie.sesje[0].stan: failed`), to skutek. Dysk
   94% bez nieudanych zapisów to ryzyko.
2. **Jak długo?** `od` względem `wygenerowano`. Trwanie ponad godzinę przy stałym trendzie to stan, nie incydent.
3. **Czy to samo mówi drugi wskaźnik?** Obciążenie 211 i PSI procesora 72% to ten sam fakt w dwóch miarach;
   obciążenie wysokie przy PSI 3% to zadania czekające na dysk (zajrzyj w `io_full10` i `sar -q`, kolumna `blocked`).
4. **Czy można to naprawić bez zmiany stanu?** Jeśli odpowiedź wymaga zabicia procesu albo usługi, to decyzja
   właściciela, nie część diagnozy.

## Rada w alarmie

Pole `rada` to tekst napisany z góry dla obszaru. Przykład: „Sprawdź Procesor › Najbardziej zajęte procesy.
Jeśli to chwilowe zadanie, wystarczy poczekać.” Czytaj jako wskazówkę, gdzie szukać; oceny, czy czekać, nie
dziedzicz bez dowodu z trendu. Rady z `sudo danaco-zajetosc czysc --proba` i podobne zmieniają stan lub wymagają
roota; opisz je w zaleceniach, nie wykonuj w diagnozie.

## Alarmy, które nie mają osobnego alarmu

Stan może przekraczać próg bez alarmu o tym progu. 11.10 swap był zajęty w 75% (próg ostrzeżenia 60), a alarmu
`swap_proc` nie było; był alarm `pamiec:wymiana` (2973 strony/s) i `pamiec:psi-pamiec_full10`. Usługa zgłasza
swap przez jego skutek. Przy raporcie podaj liczbę z pola, nie tylko listę alarmów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/thresholds-and-alarms.md`
