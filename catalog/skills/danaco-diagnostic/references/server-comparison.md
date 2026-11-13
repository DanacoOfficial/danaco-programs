---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/server-comparison.md
temat: "Porównanie danaco-nexus z danaco-kvm-gra2: źródła danych, wzorzec zdrowego stanu i rozpoznanie, czy problem jest lokalny"
---

# Porównanie serwerów

## Kiedy czytać ten plik

Gdy pytanie dotyczy więcej niż jednego serwera („który jest wolniejszy”, „czy to tylko nexus”), albo gdy chcesz
ocenić, czy liczba jest dla tego serwera normalna.

## Źródła danych

API `http://127.0.0.1:9180/api/stan` zawiera wyłącznie serwer danaco-nexus (`serwery["danaco-nexus"]`, sprawdzone
13.11.2026). Danaco-kvm-gra2 nie jest zbierany przez usługę; jego stan czytasz przez SSH:

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'uptime; free -m | sed -n 2,3p; df -h / | tail -1; head -1 /proc/pressure/cpu; nproc'
```

Skrypt `porownaj-serwery.py` zestawia serwery z jednego pliku stanu, więc wymaga pliku z co najmniej dwoma wpisami w
`serwery` (np. przykładu `assets/stan-przyklad.json`); na bieżącym API wypisze jeden serwer.

## Zestawienie bieżące

Odczyt z 13.11.2026:

| Wskaźnik | danaco-nexus | danaco-kvm-gra2 |
|---|---|---|
| wątki sprzętowe | 32 | 24 |
| użycie procesora | 15,3% | obciążenie 0,20 na 24 wątki (około 0,01 na wątek) |
| PSI procesora 10 s | z API (`procesor`) | 0,08 |
| pamięć dostępna | 90% (121 z 134 GB) | 55% (35 z 64 GB) |
| swap zajęty | 41% (7,1 z 17,2 GB) | 13% (1,9 z 15,4 GB) |
| zapis wymiany | 0 | niemierzony (`sar -W`) |
| system plików `/` | wg pola `dyski` | 17% (`/dev/md3`) |
| zamknięte z braku RAM od rozruchu | 15 (`oom_od_rozruchu`, licznik) | niemierzone (`journalctl -k -g oom`) |

Wniosek ma sens dopiero po porównaniu z poprzednimi dniami (`sar -q`, `sar -r`): sama różnica serwerów nie jest
alarmem, bo mają inną rolę.

## Wzorzec zdrowego stanu

Rodzaj pracy serwera wyznacza, co jest normą:

| Serwer | Rola | Normalny stan |
|---|---|---|
| danaco-nexus | obliczenia, programy, sesje agentów, maszyny wirtualne | CPU 90-100% przy pracy zadań, obciążenie na wątek 1-3, PSI procesora 20-70% w czasie pracy; wysoki swap i dyski w okolicach 90% są znaczące, gdy brakuje zapasu |
| danaco-kvm-gra2 | host Incus z 21 kontenerami projektów | CPU poniżej 10%, obciążenie na wątek poniżej 0,1, PSI bliskie zeru |

Nie uznawaj alarmu nexusa o procesorze za odchylenie samo przez się: sprawdź, czy PSI i obciążenie na wątek
przekraczają zwykły poziom pracy z ostatnich dni (`sar -q` z poprzednich dni). Przykładowy odczyt obu serwerów
(13.11.2026) daje plik `assets/stan-przyklad.json`; `porownaj-serwery.py` zestawia w nim danaco-nexus i danaco-kvm-gra2.

## Sąsiedzi i tunel

`siec.sasiedzi[]` mówi, czy serwer widzi sąsiada przez WireGuard (`osiagalny`, `opoznienie_ms`, `ostatni_kontakt`),
`siec.wireguard.peery[].ostatnie_uzgodnienie` to czas ostatniego uzgodnienia tunelu (progi 180 i 600 s). Na
13.11.2026 lista `sasiedzi` na danaco-nexus jest pusta, więc łączność z danaco-kvm-gra2 sprawdzasz bezpośrednio:
`ping -c 3 10.77.0.1` (tunel `danaco-vrack`) albo `ping -c 3 10.10.0.1` (sieć prywatna). Brak odpowiedzi w jednym
odczycie, a odpowiedź w drugim, to problem trasy lub tunelu, nie samego serwera.

## Pytania typu „który serwer”

- Ten sam wskaźnik, dwa serwery: `porownaj-serwery.py` na pliku z dwoma serwerami albo polecenia z sekcji „Źródła danych”.
- Jedna sekcja: `jq -c '.serwery | map_values(.pamiec.dostepne_b)' stan.json`.
- Różnica wersji programu: `jq -r '.serwery | map_values(.wersja_programu)' stan.json` (rozjazd wersji tłumaczy
  brakujące pola).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/server-comparison.md`
