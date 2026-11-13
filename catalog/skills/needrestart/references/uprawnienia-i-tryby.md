---
skill: needrestart
danaco-id: danaco-id-1206
program: needrestart
plik: references/uprawnienia-i-tryby.md
temat: "needrestart z sudo i bez: co widzi konto bez roota, fałszywy stan jądra, tryby restartu (l, i, a), tryby opisu (e, a, u) i bezpieczne wywołanie"
---

# Uprawnienia i tryby pracy needrestart

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wynik `needrestart` bez `sudo` wygląda na „wszystko w porządku” albo na „trzeba
zrestartować serwer”, gdy wybierasz tryb restartu albo opisu, albo gdy musisz mieć pewność, że wywołanie
niczego nie zrestartuje. Zachowanie sprawdzono 09.10.2026 na danaco-nexus (konto `danaco-official`) i
danaco-kvm-gra2 (konto `danaco-official` przez SSH).

## 1. Co widzi konto bez roota

`needrestart` uruchomiony bez roota przechodzi w „tryb użytkownika” (`[main] running in user mode` w
`-v`): sprawdza tylko procesy własnego konta i nie czyta obrazów jądra.

| Sprawdzenie | Bez roota | Z `sudo` |
|---|---|---|
| procesy i usługi | tylko własne procesy, wiersze `NEEDRESTART-PID` | wszystkie, wiersze `SVC`, `SESS`, `CONT` |
| jądro (`-k`) | `KSTA: 2` mimo aktualnego jądra — błędnie | `KSTA: 1` — poprawnie |
| mikrokod (`-w`) | poprawnie (`UCSTA: 1`) | poprawnie |
| Nagios (`-p`) | `UNKN - This plugin needs to be run as root!`, kod 3 | pełny wiersz |
| sam `-b` | `NEEDRESTART-VER: 3.11` i ewentualnie `PID`, kod 0 | pełny wynik |

Przyczyna błędu jądra (z `needrestart -b -k -v`):

```text
[Kernel/Linux] Could not open linux image (/boot/vmlinuz-7.0.0-38-generic): Permission denied
[Kernel/Linux] version from filename: 7.0.0-38-generic
```

Obrazy `/boot/vmlinuz-*` mają prawa `-rw------- root root`, więc program zgaduje wersję z nazwy pliku i
nie potrafi porównać kompilacji — zgłasza „aktualizację zgodną z ABI”. Wniosek: stanu jądra bez roota
nie raportuj. Zamiennik bez roota: porównanie `uname -r` z najnowszym plikiem
`ls -v /boot/vmlinuz-* | tail -n 1` (porównanie wersji, bez kompilacji).

Na danaco-kvm-gra2 `needrestart -b` bez roota wypisał dodatkowo `NEEDRESTART-PID: server=2450907` i
podobne — to procesy konta `danaco-official` (np. programy uruchomione w sesji), nie usługi systemu.

## 2. Tryby restartu (`-r`)

| Tryb | Działanie | Kiedy |
|---|---|---|
| `l` | tylko wypisuje | diagnoza (asystent zawsze) |
| `i` | pyta o każdą usługę | człowiek w terminalu |
| `a` | restartuje automatycznie | hak apt w Ubuntu; ręcznie tylko na polecenie właściciela |

Ustalenie trybu (z kodu `/usr/sbin/needrestart`): opcja `-r`, potem zmienna `NEEDRESTART_MODE`, potem
`$nrconf{restart}` z konfiguracji. Bez terminala tryb `i` zamienia się w `l`, a tryb opisu `e` zawsze
wymusza `l`. W trybie wsadowym (`-b`, a także `-p` i `-o`) usługi są tylko wypisywane, niezależnie od
`-r` — kod przechodzi do następnej usługi przed jakimkolwiek restartem. Mimo to asystent podaje
`-b -r l` jawnie: gdyby ktoś usunął `-b`, zostaje bezpieczny tryb listy.

## 3. Tryby opisu (`-m`)

| Tryb | Opis |
|---|---|
| `e` | prosty: komunikaty dla zwykłego użytkownika, wymusza listę |
| `a` | zaawansowany: pełne nazwy usług i procesów (domyślny) |
| `u` | tryb Ubuntu dla haka apt (`apt-pinvoke -m u`): bez pytań debconf, restart automatyczny |

## 4. Zmienne i pliki wpływające na zachowanie

| Rzecz | Wpływ |
|---|---|
| `NEEDRESTART_MODE` | tryb restartu, gdy brak `-r` |
| `NEEDRESTART_SUSPEND` | gdy ustawiona, hak apt pomija `needrestart` (używane przy dużych aktualizacjach) |
| `DEBIAN_FRONTEND` | nakładka debconf; `noninteractive` wyłącza pytania |
| `/etc/needrestart/needrestart.conf` | konfiguracja główna (Perl) |
| `/etc/needrestart/conf.d/*.conf` | nadpisania; na danaco-nexus tylko `README.needrestart` |
| `/etc/needrestart/hook.d/` | skrypty rozpoznające pakiety (Debian, RPM) |
| `/etc/needrestart/restart.d/` | własne polecenia restartu wybranych usług |

## 5. Bezpieczne wywołania

| Cel | Wywołanie | Restartuje? |
|---|---|---|
| pełny przegląd | `sudo needrestart -b -r l` | nie |
| tylko jądro | `sudo needrestart -b -k` | nie |
| monitoring | `sudo needrestart -p` | nie |
| metryki | `sudo needrestart -o` | nie |
| lista z gotowymi poleceniami | `sudo needrestart -r l < /dev/null` | nie |
| interaktywnie | `sudo needrestart` | może (pyta) |
| automatycznie | `sudo needrestart -r a` | tak |

Dwóch ostatnich asystent nie uruchamia. W przepisach paczki nie ma `sudo` (zakaz standardu), więc
pełne wywołania są oznaczone jako `przepis-bez-uruchomienia`.

## 6. danaco-kvm-gra2 przez SSH

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n needrestart -b -r l'
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n needrestart -p'; echo "kod=$?"
```

`sudo -n` nie pyta o hasło: gdyby reguła `sudo` wymagała hasła, polecenie zakończy się błędem zamiast
zawiesić sesję. Kod wyjścia `-p` przechodzi przez `ssh` bez zmian.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `needrestart` · danaco-id-1206 · plik `references/uprawnienia-i-tryby.md`
