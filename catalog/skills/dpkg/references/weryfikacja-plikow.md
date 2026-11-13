---
skill: dpkg
danaco-id: danaco-id-1216
program: dpkg
plik: references/weryfikacja-plikow.md
temat: "Weryfikacja plików pakietów dpkg -V: format rpm, znaki kontroli, różnice wyniku z rootem i bez, wynik obu serwerów i jego interpretacja"
---

# Weryfikacja plików pakietów (`dpkg -V`)

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy oceniasz wynik `dpkg -V`: czy zmienione pliki to zamierzona konfiguracja,
skutek instalatora, czy podejrzana zmiana; gdy porównujesz wynik bez roota i z roota albo między
danaco-nexus i danaco-kvm-gra2; gdy zastępujesz `debsums`, którego na serwerach nie ma.

## 1. Co sprawdza `dpkg -V`

Dla każdego pliku z listy pakietu `dpkg` porównuje bieżący stan z bazą: istnienie pliku i sumę MD5 z
`/var/lib/dpkg/info/<pakiet>.md5sums` (pliki konfiguracyjne — z sekcji `Conffiles`). Wypisuje tylko
pliki z różnicą. `dpkg -V` bez argumentów sprawdza wszystkie pakiety, `dpkg -V pakiet ...` wybrane.

## 2. Format wiersza (`--verify-format=rpm`, jedyny obsługiwany)

```text
missing   [c] ścieżka [(komunikat błędu)]
??5?????? [c] ścieżka
```

| Pozycja | Kontrola | Znaki |
|---|---|---|
| 1–9 | wyniki kontroli w stylu rpm | `?` — kontrola niewykonana, `.` — zgodna, litera lub cyfra — różnica |
| 3 | suma MD5 | `5` — suma inna niż w bazie |
| 11 | plik konfiguracyjny | `c` albo spacja |
| reszta | ścieżka | ewentualny komunikat w nawiasie |

Według `man dpkg` (1.23.7) obsługiwane są tylko dwie pozycje: 2 (`M`, kontrola trybu pliku od
dpkg 1.21.0, heurystyczna — nigdy nie daje `.`) i 3 (`5`, suma). Pozycje 1 i 4–9 są zawsze `?`.
Podręcznik zastrzega, że kontrola sumy sprawdza spójność, a nie bezpieczeństwo. `?????????`
oznacza, że nawet sumy nie dało się policzyć (brak prawa odczytu).

## 3. Bez roota a z roota (danaco-nexus, 09.10.2026)

| Przebieg | Czas | Wierszy | Uwagi |
|---|---|---|---|
| `dpkg -V` (konto `danaco-official`) | ok. 23 s | 24 | 13 wierszy to skutek braku uprawnień |
| `sudo dpkg -V` | podobny | 11 | wynik wiarygodny |

Wiersze tylko bez roota: `missing /var/cache/lighttpd/compress (Brak dostępu)`,
`????????? c /etc/sudoers`, `????????? /boot/vmlinuz-7.0.0-38-generic`,
`missing c /etc/sudoers.d/zfs (Brak dostępu)` i podobne. Skrypt `ocen-weryfikacje.py` liczy je
jako „nie sprawdzono”.

## 4. Wynik z roota na danaco-nexus

| Wiersz | Pakiet | Ocena |
|---|---|---|
| `??5?????? c /etc/logrotate.conf` | `logrotate` | konfiguracja zmieniona przez administratora |
| `??5?????? c /etc/security/pam_env.conf` | `libpam-modules` | zmiana właściciela serwera (zmienne pamięci podręcznych) |
| `??5?????? c /etc/veeam/veeam.ini` | `veeam` | konfiguracja agenta kopii |
| `??5?????? c /etc/cloud/cloud.cfg` | `cloud-init-base` | konfiguracja dostawcy serwera |
| `??5?????? c /etc/php/8.5/mods-available/pcov.ini` | `php8.5-pcov` | konfiguracja |
| `??5?????? c /etc/default/useradd` | `passwd` | konfiguracja kont |
| `??5?????? c /etc/apparmor.d/usr.bin.pasta` | `passt` | konfiguracja |
| `missing /var/lib/veeamma/utils/backup_api_adapters.tar.gz` | `veeamma` | archiwum usunięte po rozpakowaniu (do potwierdzenia) |
| `missing /etc/apparmor.d/disable` | `apparmor` | ścieżka z listy pakietu nie istnieje |
| `missing /usr/lib/modules/7.0.0-38-generic/initrd` | `linux-modules-7.0.0-38-generic` | ścieżka z listy pakietu nie istnieje |
| `??5?????? /opt/veeam/veeamagentforlinux/openssl_fips_redistributable/3.1.2/ssl/openssl.cnf` | `veeam-libs` | plik programu zmieniony — ten sam wiersz na danaco-kvm-gra2 |

Pakiety w kolumnie drugiej ustala `ocen-weryfikacje.py --pakiety` (przez `dpkg -S`).

## 5. Wynik z roota na danaco-kvm-gra2 (12 wierszy)

Te same wiersze `pam_env.conf`, `veeam.ini`, `cloud.cfg`, `useradd`, `openssl.cnf`, `apparmor.d/disable`,
`initrd`, `backup_api_adapters.tar.gz`, a do tego:

| Wiersz | Pakiet | Ocena |
|---|---|---|
| `??5?????? c /etc/logrotate.d/rsyslog` | `rsyslog` | konfiguracja |
| `??5?????? c /etc/systemd/journald.conf` | `systemd` | konfiguracja dziennika |
| `??5??????   /usr/lib/tmpfiles.d/home.conf` | `systemd` | plik programu zmieniony — do wyjaśnienia |
| `missing     /home` | `base-files` | katalog `/home` nie istnieje |

## 6. Jak oceniać

1. Wiersze z `c`: zwykle zamierzone zmiany. Sprawdź, czy zmianę zna właściciel (zasady serwera,
   konfiguracja usług). Zawartość porównasz z oryginałem z pakietu dopiero po jego pobraniu, czego
   diagnostyka nie robi.
2. Wiersze bez `c` z `5`: plik programu ma inną treść niż z pakietu. Ustal pakiet, datę modyfikacji
   (`ls -l --time-style=full-iso`) i czy ten sam wiersz jest na drugim serwerze. Jednakowa zmiana na
   obu serwerach po instalacji tego samego produktu wskazuje na instalator albo konfigurator producenta.
3. Wiersze `missing` bez komunikatu: brak pliku lub katalogu. Katalogi robocze i archiwa
   instalacyjne bywają usuwane celowo; brak pliku wykonywalnego to problem.
4. Wiersze z `Brak dostępu` / `Permission denied` i `?????????`: nie oceniaj, powtórz z roota.

## 7. Ograniczenia

- MD5 z bazy pakietów nie chroni przed świadomą podmianą razem z bazą (`/var/lib/dpkg` może zmienić
  root). To kontrola spójności, nie dowód nienaruszalności.
- Pliki spoza pakietów (np. `/usr/local/bin`, `/danaco-nexus`) nie są sprawdzane.
- Pliki tworzone przez skrypty pakietów po instalacji nie mają sum w bazie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dpkg` · danaco-id-1216 · plik `references/weryfikacja-plikow.md`
