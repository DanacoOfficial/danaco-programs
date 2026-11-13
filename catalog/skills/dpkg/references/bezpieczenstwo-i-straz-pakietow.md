---
skill: dpkg
danaco-id: danaco-id-1216
program: dpkg
plik: references/bezpieczenstwo-i-straz-pakietow.md
temat: "Granica diagnostyki dpkg: polecenia zmieniające system, straż pakietów danaco-nexus, rekomendacje napraw dla właściciela"
---

# Bezpieczeństwo pracy z dpkg i straż pakietów

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zlecenie dotyczy instalacji, usunięcia, przeinstalowania albo naprawy
pakietu, gdy `dpkg --audit` lub `dpkg -l` pokazują pakiet w złym stanie i trzeba zaproponować
naprawę, albo gdy instalacja została odrzucona przez straż pakietów.

## 1. Granica diagnostyki

Asystent diagnostyczny czyta bazę pakietów i weryfikuje pliki. Nie zmienia stanu pakietów. Każde
polecenie z tabeli poniżej to zmiana systemu, którą wykonuje albo zleca właściciel:

| Polecenie | Skutek |
|---|---|
| `dpkg -i`, `--unpack` | instalacja lub rozpakowanie pakietu `.deb` |
| `dpkg -r` | usunięcie pakietu, pliki konfiguracyjne zostają (stan `rc`) |
| `dpkg -P` | usunięcie pakietu z plikami konfiguracyjnymi |
| `dpkg --configure`, `--configure -a` | uruchomienie skryptów konfiguracji |
| `dpkg --triggers-only` | uruchomienie wyzwalaczy |
| `dpkg --set-selections`, `--clear-selections` | zmiana wyboru pakietów (np. hold) |
| `dpkg --add-architecture`, `--remove-architecture` | zmiana obsługiwanych architektur |
| `dpkg --update-avail`, `--merge-avail`, `--clear-avail` | zmiana informacji o dostępnych pakietach |

Bez roota każde z nich kończy się `dpkg: error: requested operation requires superuser privilege`
i kodem 2 (sprawdzone dla `dpkg -i`).

## 2. Straż pakietów na danaco-nexus

| Element | Miejsce |
|---|---|
| lista dozwolonych nowych pakietów | `/danaco-nexus/danaco-services/danaco-diagnostic/config/allowed-packages` (wzorce glob, zmienia tylko właściciel) |
| hook apt | `/etc/apt/apt.conf.d/05danaco-package-allowlist` |
| hook dpkg | `/etc/dpkg/dpkg.cfg.d/danaco-package-allowlist` |
| odmowy | `journalctl -t danaco-package-allowlist` |
| zatwierdzenie pakietu | właściciel w swoim terminalu: `sudo danaco-package-approve <pakiet>` |

Zasady (z nagłówka listy): straż odrzuca każdą NOWĄ instalację spoza listy; aktualizacje,
przeinstalowanie i usuwanie pakietów już zainstalowanych nie wymagają wpisu i przechodzą. Wniosek:
straż nie chroni przed przypadkowym `dpkg -r` albo `dpkg -P` — ochroną jest wyłącznie to, że
diagnostyka takich poleceń nie wykonuje.

Straży nie obchodzisz, nie zmieniasz listy i nie zdejmujesz atrybutów z plików konfiguracji. Gdy
diagnoza wykaże potrzebę nowego pakietu (np. `smartmontools` albo `nvme-cli`; na danaco-kvm-gra2 straży pakietów nie ma, a obu pakietów nie ma w systemie),
przekazujesz właścicielowi nazwę pakietu i uzasadnienie.

## 3. Rekomendacje napraw dla właściciela

| Stan wykryty w diagnozie | Rekomendacja (do decyzji właściciela) |
|---|---|
| `rc` po starych jądrach (`linux-image-7.0.0-31-generic` i pokrewne) | `sudo dpkg -P <pakiety>` albo `sudo apt purge` — porządek, bez wpływu na działanie |
| `ic` (niedokończona instalacja pakietu, np. modułu jądra; 13.11.2026 żaden serwer takich pakietów nie ma) | sprawdzić `/var/log/dpkg.log`, potem `apt purge` albo dokończenie instalacji |
| `iU`, `iF`, `iH` | `sudo dpkg --configure -a`, przy błędzie — dziennik i skrypt pakietu |
| trzecia litera `R` | `sudo apt install --reinstall <pakiet>` |
| zmieniony plik programu (bez `c`) w `dpkg -V` | ustalić przyczynę; przeinstalowanie przywróci plik z pakietu |
| brak pliku wykonywalnego w `dpkg -V` | przeinstalowanie pakietu |
| `hi` (hold) bez znanego powodu | wyjaśnić, kto i po co wstrzymał (`dpkg --get-selections | grep hold`) |

Przed każdą rekomendacją podajesz, co dokładnie zostanie zmienione albo usunięte. Rekomendacji nie
wykonujesz w ramach diagnozy.

## 4. Bezpieczny odczyt

| Polecenie | Bezpieczne | Uwagi |
|---|---|---|
| `dpkg -l`, `-s`, `-L`, `-S`, `-p` | tak | bez roota |
| `dpkg-query -W -f` | tak | bez roota |
| `dpkg -V` | tak | z roota pełny wynik; trwa kilkadziesiąt sekund i czyta wszystkie pliki pakietów |
| `dpkg --audit` | tak | tylko odczyt bazy |
| `dpkg --get-selections` | tak | odczyt |
| `dpkg --print-architecture` | tak | odczyt |
| `dpkg --compare-versions` | tak | nie dotyka bazy |
| `dpkg-deb -c`, `-I` na pliku `.deb` | tak | odczyt archiwum, bez instalacji |

`dpkg -V` całego systemu czyta wszystkie pliki 2774 pakietów (na danaco-nexus ok. 23 s) — na
obciążonym serwerze uruchamiaj go poza szczytem albo dla wybranych pakietów.

## 5. Typowe błędy

| Objaw | Przyczyna | Postępowanie |
|---|---|---|
| `requested operation requires superuser privilege` | polecenie zmieniające bez roota | to granica diagnostyki, nie problem do obejścia |
| `dpkg was interrupted, you must manually run 'dpkg --configure -a'` | przerwana operacja pakietowa | rekomendacja dla właściciela |
| blokada `/var/lib/dpkg/lock-frontend` zajęta | trwa `apt` albo `unattended-upgrades` | odczekaj, nie usuwaj blokady |
| odmowa w `journalctl -t danaco-package-allowlist` | nowy pakiet spoza listy | nazwa i uzasadnienie dla właściciela |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dpkg` · danaco-id-1216 · plik `references/bezpieczenstwo-i-straz-pakietow.md`
