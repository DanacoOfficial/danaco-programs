---
skill: bpftrace
danaco-id: danaco-id-0252
program: bpftrace
plik: references/uprawnienia-i-obejscia.md
temat: "bpftrace wymaga roota: stan konta `danaco-official`, piaskownica run_program, przekazanie skryptu Operatorowi, narzędzia bez roota"
---

# Uprawnienia bpftrace i obejścia

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `bpftrace` zgłasza `Permission denied`, gdy nie wiesz, czy możesz go
uruchomić w danej sesji, gdy musisz przekazać skrypt `.bt` Operatorowi albo gdy pytanie diagnostyczne da się
rozwiązać narzędziem, które roota nie potrzebuje.

## Spis treści

1. Reguła: bez roota nie działa nic
2. Stan środowisk
3. Objawy braku uprawnień
4. Przekazanie skryptu Operatorowi
5. Narzędzia bez roota
6. Zakaz uruchamiania w przepisach
7. Typowe błędy

## 1. Reguła: bez roota nie działa nic

Wczytanie programu BPF i odczyt listy zdarzeń jądra wymagają roota (albo `CAP_BPF` z pokrewnymi
uprawnieniami). Bez roota nie działa żaden tryb `bpftrace`: ani `-l`, ani `--dry-run`, ani `--info`, ani
zwykłe `-e`. Dotyczy to także błędu składni: zamiast komunikatu o składni widać błąd uprawnień, bo
`bpftrace` najpierw czyta listę zdarzeń jądra.

## 2. Stan środowisk

Sprawdzone na danaco-nexus 01.10.2026:

| Środowisko | `bpftrace` | Postępowanie |
|---|---|---|
| sesja na koncie `danaco-official` (terminal, Danaco Code CLI) | działa przez `sudo` (konta mają `NOPASSWD`) | `sudo timeout -s INT N bpftrace ...` |
| to samo konto bez `sudo` | każde wywołanie kończy się błędem uprawnień | dopisz `sudo` |
| piaskownica `run_program` agenta Nexusa | nie działa w żadnym trybie (brak roota i `CAP_BPF`, `sudo` niedostępne) | skrypt `.bt` dla Operatora albo `strace` |

Wersja programu: `bpftrace v0.25.0` (`bpftrace --version` działa bez roota i kończy się kodem 0).
Jądro: 7.0.0-34, LLVM 21, informacje o typach jądra (BTF) są dostępne.

## 3. Objawy braku uprawnień

| Polecenie bez roota | Wynik |
|---|---|
| `bpftrace -l` | `ERROR: Failed to open kernel function info: Error reading events from /sys/kernel/tracing/available_events (Permission denied)`; kod wyjścia 0 mimo błędu |
| `bpftrace -e 'BEGIN { printf("test\n"); exit(); }'` | ten sam błąd, kod 1 |
| `bpftrace --dry-run -e '...'` | ten sam błąd, kod 1 |
| `bpftrace --info` | `ERROR: Missing CAP_DAC_READ_SEARCH capability, please run bpftrace as the root user.` |
| `ls /sys/kernel/tracing/` | `Permission denied` |

Uwaga na kod wyjścia: `bpftrace -l` zwraca 0 także wtedy, gdy nic nie wypisze. Sprawdzaj wyjście, nie
tylko kod.

## 4. Przekazanie skryptu Operatorowi

Gdy pracujesz bez `sudo`, przygotuj skrypt `.bt` dla Operatora:

1. Weź gotowy skrypt z `scripts/` albo jego bezpośrednią przeróbkę (skrypty z paczki sprawdzono na
   jądrze 7.0).
2. Sprawdź skrypt statycznie: `python3 $SKILL_DIR/scripts/sprawdz-skrypt-bt.py plik.bt`.
3. Upewnij się, że nagłówek zawiera `// Cel:`, `// Uruchom:`, `// Wynik:` i `// Narzut:`. Wiersz
   `Uruchom:` ma pełne polecenie `sudo timeout -s INT N bpftrace plik.bt [PID]`.
4. Dołącz do przekazania krótką informację, jaki wynik jest normalny, a jaki oznacza problem.
5. Nie przekazuj skryptów z `--unsafe` ani z `system()`.

Szkielet nowego skryptu: `bash $SKILL_DIR/scripts/szkielet-bt.sh plik.bt SONDA FILTR "cel"`.

## 5. Narzędzia bez roota

| Pytanie | Narzędzie | Przykład |
|---|---|---|
| jakie pliki otwiera mój proces | `strace` | `strace -f -e trace=openat -o wynik.txt -- ls /tmp` |
| ile i jak długo trwają syscalle | `strace -c` | `strace -c -f -- polecenie` |
| stan procesu, deskryptory | `/proc` | `cat /proc/<PID>/status`, `ls -l /proc/<PID>/fd` |
| połączenia sieciowe | `ss` | `ss -tnp` |
| otwarte pliki | `lsof` | `lsof -p <PID>` |
| wywołania bibliotek | `ltrace` | `ltrace -c -- polecenie` |

`strace` działa bez roota dla własnych procesów. Spowalnia śledzony proces wielokrotnie przy gęstych
syscallach, więc do pomiarów czasu na produkcji się nie nadaje, a do ustalenia, co proces robi, tak.

## 6. Zakaz uruchamiania w przepisach

Przepisy uruchamiane automatycznie nie mogą używać `sudo`. Dlatego żaden przepis uruchamiany w tej paczce
nie uruchamia `bpftrace` z sondami. Uruchamiane są: odczyt wersji, kontrola statyczna skryptów `.bt`,
generator szkieletu oraz narzędzia bez roota. Uruchamianie sond to zadanie sesji z `sudo`.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Permission denied` przy `available_events` | brak roota | `sudo` |
| `Missing CAP_DAC_READ_SEARCH capability` | brak roota | `sudo` |
| kod 0 przy pustym wyniku `-l` | `-l` zwraca 0 mimo błędu | sprawdź wyjście |
| błąd uprawnień zamiast błędu składni | brak roota | `sudo`, potem `--dry-run` |
| `sudo` niedostępne w piaskownicy | `run_program` | skrypt dla Operatora albo `strace` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bpftrace` · danaco-id-0252 · plik `references/uprawnienia-i-obejscia.md`
