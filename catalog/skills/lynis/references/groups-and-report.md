---
skill: lynis
danaco-id: danaco-id-1256
program: lynis
plik: references/groups-and-report.md
temat: "Lynis: grupy testów, pola raportu lynis-report.dat, czytanie ostrzeżeń i sugestii, plan poprawek, porównanie audytów"
---

# Grupy testów i raport Lynis

## Kiedy czytać ten plik

Czytaj, gdy wybierasz zakres audytu (grupa testów zamiast pełnego przebiegu), gdy masz plik `lynis-report.dat` i trzeba
z niego zrobić raport, albo gdy porównujesz dwa audyty tego samego hosta przed i po poprawkach.

## Grupy testów

`lynis show groups` wypisuje grupy dostępne w tej wersji (3.1.6). Opcja `--tests-from-group NAZWA` uruchamia jedną grupę.

| Grupa | Zakres |
|---|---|
| `authentication`, `homedirs`, `shells` | konta, hasła, polityka PAM, katalogi domowe, powłoki |
| `ssh` | konfiguracja `sshd` (algorytmy, logowanie roota, limity prób) |
| `kernel`, `kernel_hardening` | parametry `sysctl`, moduły jądra, ochrona pamięci |
| `file_permissions`, `filesystems`, `storage`, `file_integrity` | prawa plików, montowania, urządzenia, narzędzia kontroli integralności |
| `firewalls`, `networking`, `ports_packages`, `nameservices` | zapora, interfejsy, otwarte porty, resolver |
| `logging`, `accounting`, `time` | dzienniki, rozliczanie procesów, synchronizacja czasu |
| `boot_services`, `insecure_services`, `scheduling` | usługi startowe, usługi starego typu, cron |
| `mac_frameworks`, `malware`, `system_integrity`, `tooling` | AppArmor, skanery, integralność, narzędzia pomocnicze |
| `hardening`, `containers`, `virtualization`, `databases`, `webservers`, `php`, `mail_messaging`, `printers_spoolers`, `squid`, `snmp`, `ldap`, `kerberos`, `usb`, `memory_processes`, `banners`, `crypto`, `dns`, `storage_nfs` | pozostałe podsystemy |

Wybór zakresu zależy od pytania: dla SSH grupa `ssh`, dla jądra `kernel_hardening`, dla zapory `firewalls`,
dla hosta jako całości pełny audyt z `sudo`.

## Plik raportu `lynis-report.dat`

Plik ma wiersze `klucz=wartość`; powtarzalne ustalenia mają postać `nazwa[]=wartość` z polami oddzielonymi `|`.

| Pole | Znaczenie |
|---|---|
| `lynis_version`, `report_datetime_start`, `report_datetime_end` | wersja, czas audytu |
| `os_fullname`, `os_kernel_version_full`, `hostname` | system, jądro, host |
| `test_group` | `all` albo nazwa grupy |
| `lynis_tests_done`, `tests_executed`, `tests_skipped` | liczba i identyfikatory wykonanych i pominiętych testów |
| `hardening_index` | indeks utwardzenia 0–100 |
| `warning[]=ID\|opis\|szczegół\|rozwiązanie\|` | ostrzeżenia, najpilniejsze |
| `suggestion[]=ID\|opis\|szczegół\|rozwiązanie\|` | sugestie poprawek |
| `slow_test[]=ID,sekundy` | testy, które trwały najdłużej |
| `ssh_daemon_running`, `firewall_active`, `firewall_installed` | skrótowe fakty o hoście |
| `binaries_suid_count`, `binaries_sgid_count` | pliki SUID i SGID znalezione w ścieżkach binarnych |
| `finish=true` | audyt zakończył się; brak tego pola oznacza przerwany przebieg |

Szczegóły jednego ustalenia leżą w pliku logu z `--log-file` (wiersze z identyfikatorem testu, np. `SSH-7408`);
`lynis show details ID` bez wcześniejszego audytu w tym samym katalogu niczego nie wypisuje.

## Z raportu do planu poprawek

1. Sprawdź `finish=true` i `lynis_tests_done`: audyt z kilkunastoma testami to nie ocena hosta.
2. Wypisz `warning[]` — każdy to osobny punkt, z identyfikatorem i opisem.
3. Z `suggestion[]` wybierz te, które zmieniają bezpieczeństwo (konfiguracja SSH, parametry jądra, prawa, usługi);
   sugestie „zainstaluj pakiet X” (np. `fail2ban`, `libpam-tmpdir`, `apt-listchanges`) są decyzją właściciela, bo
   nowe pakiety zatwierdza on sam.
4. Dla każdego punktu zapisz: ID, opis, ryzyko, proponowaną zmianę, wpływ na usługi, sposób cofnięcia.
5. Zmian nie wprowadzaj bez zgody właściciela; po poprawkach powtórz tę samą grupę i porównaj.

Wyciąganie ustaleń z raportu:

```bash
grep -E '^(warning|suggestion)\[\]=' lynis-report.dat | cut -d'|' -f1,2
grep -E '^(hardening_index|lynis_tests_done|test_group)=' lynis-report.dat
```

## Porównanie dwóch audytów

Zapisuj raporty z datą w nazwie. Porównanie sprowadza się do różnic w ustaleniach i indeksie:

```bash
diff <(grep -E '^(warning|suggestion)\[\]=' przed.dat | cut -d'|' -f1 | sort) <(grep -E '^(warning|suggestion)\[\]=' po.dat | cut -d'|' -f1 | sort)
grep -h '^hardening_index=' przed.dat po.dat
```

Porównuj tylko audyty o tym samym `test_group` i trybie (oba z rootem albo oba bez). Zmiana indeksu o kilka punktów
przy zmianie liczby wykonanych testów nie jest poprawą ani pogorszeniem.

## Ograniczenia trybu bez roota

Bez roota Lynis nie czyta części plików (`/etc/shadow`, `/etc/sudoers`, konfiguracja zapory, część katalogów
`/var`), więc pomija lub raportuje jako nieznane testy, które ich wymagają. W raporcie zaznacz tryb audytu
(`Pentest [▆] (running non-privileged)` w podsumowaniu) i nie podawaj indeksu z takiego przebiegu jako oceny hosta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lynis` · danaco-id-1256 · plik `references/groups-and-report.md`
