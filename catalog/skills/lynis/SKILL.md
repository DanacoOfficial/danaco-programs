---
name: lynis
description: "Audytuje utwardzenie systemu Linux (Lynis 3.1.6): sprawdza jądro, uwierzytelnianie, SSH, pliki i prawa, zapory, usługi, pakiety, dzienniki i kontenery, wystawia indeks utwardzenia 0–100 oraz listy ostrzeżeń i sugestii z identyfikatorami testów. Używaj zawsze, gdy pada: audyt bezpieczeństwa serwera, utwardzanie systemu, sprawdź konfigurację SSH i jądra, raport zgodności hosta, czy serwer spełnia dobre praktyki, także gdy użytkownik nie wymienia Lynis. Kod aplikacji skanują semgrep i bandit, sieć i strony nuclei, a podatności pakietów trivy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/lynis → /usr/sbin/lynis), zapis logu i raportu poza ~; pełny audyt wymaga roota; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1256
  program: lynis
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "3.1.6"
---

# lynis — audyt utwardzenia systemu

Lynis to skrypt powłoki wykonujący setki testów konfiguracji systemu operacyjnego: jądro (`sysctl`), uwierzytelnianie
i konta, `sshd`, systemy plików i prawa, zapora, usługi, pakiety, dzienniki, kontenery, kryptografia. Wynik to
**indeks utwardzenia** (0–100), lista **ostrzeżeń** (rzeczy do poprawy w pierwszej kolejności) i **sugestii**
z identyfikatorami testów (`SSH-7440`, `KRNL-6000`) oraz plik raportu `lynis-report.dat` z wszystkimi ustaleniami.

| Element | Wartość (sprawdzone 12.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/lynis` → pakiet systemowy `/usr/sbin/lynis` |
| wersja | `Lynis 3.1.6`, profil w `/etc/lynis/default.prf`, wtyczki w `/etc/lynis/plugins` |
| tryb bez roota | „Pentest [▆] (running non-privileged)”: część testów jest pomijana |
| tryb z rootem | `sudo lynis audit system` — pełny zakres, wiarygodny indeks |
| czas | grupa testów bez roota ok. 35 s (z czego ok. 22 s test `DEB-0001` pakietów); pełny audyt kilka minut |

## Zasady uruchamiania na tym serwerze

- **Log i raport poza `~`.** Domyślnie Lynis zapisuje `lynis.log`, `lynis-report.dat` i `lynis.pid` w katalogu domowym konta,
  który jest tu zamknięty do zapisu (komunikaty `Permission denied`). Podawaj `--log-file` i `--report-file` ze
  ścieżką w `$TMPDIR` albo w katalogu projektu, a dla poleceń pomocniczych ustaw `HOME` na katalog roboczy.
- **Bez pytań.** Bez `--quick` (`-Q`) Lynis czeka na klawisz Enter po każdej sekcji i wiesza zadanie
  w skrypcie; dodaj też `--no-colors`, by wynik dało się przetwarzać.
- **Pełny audyt tylko za zgodą.** Audyt wszystkich testów z `sudo` obciąża dysk i procesor przez kilka minut
  i czyta pliki konfiguracyjne systemu; uzgodnij go z właścicielem, nie uruchamiaj w oknie kopii 21:50–04:00 UTC.
  Na co dzień wybieraj grupy testów (`--tests-from-group`).
- **Tylko odczyt.** Lynis niczego nie zmienia w systemie; poprawki robi się ręcznie według sugestii, za zgodą właściciela.

## Kiedy lynis, a kiedy inny program

| Pytanie | Wybór |
|---|---|
| czy konfiguracja hosta (SSH, jądro, konta, usługi) jest utwardzona | `lynis` |
| błędy w kodzie aplikacji | `semgrep`, `bandit`, `opengrep` |
| podatności w pakietach i obrazach kontenerów | `trivy`, `osv-scanner` |
| otwarte porty i luki usług sieciowych, strony WWW | `nuclei`, `zap` |
| konfiguracja TLS | `testssl` |
| obecność sekretów w kodzie | `gitleaks` |

## Najczęstsze polecenia

```bash
sudo lynis audit system --quick --no-colors --log-file "$TMPDIR/lynis.log" --report-file "$TMPDIR/lynis-report.dat"
lynis audit system --quick --no-colors --tests-from-group ssh --log-file "$TMPDIR/ssh.log" --report-file "$TMPDIR/ssh.dat"
lynis show groups
```

Pierwsze polecenie to pełny audyt (z rootem), drugie jedna grupa bez roota, trzecie wypisuje nazwy grup testów.
Opis grup, pól raportu i sposobu czytania ustaleń: `references/groups-and-report.md`.

## Przepisy

### Wersja programu

```bash przepis
HOME="$PWD" lynis show version
# oczekiwane: 3.1.6
```

`HOME="$PWD"` kieruje pliki pomocnicze (`lynis.log`, `lynis-report.dat`) do katalogu roboczego zamiast do zamkniętego `~`.

### Lista grup testów

```bash przepis
HOME="$PWD" lynis show groups
# oczekiwane: ssh
# oczekiwane: kernel_hardening
# oczekiwane: authentication
```

### Audyt jednej grupy bez roota i odczyt raportu

```bash przepis
# limit: 240
HOME="$PWD" lynis audit system --quick --no-colors --tests-from-group ssh --log-file "$PWD/ssh.log" --report-file "$PWD/ssh.dat" > /dev/null 2>&1
grep -E '^(test_group|finish|lynis_version)=' ssh.dat
# oczekiwane: lynis_version=3.1.6
# oczekiwane: test_group=ssh
# oczekiwane: finish=true
# opcja-spoza-pomocy: --tests-from-group — opis w lynis show help
```

Plik `ssh.dat` ma pola `klucz=wartość`; ustalenia stoją w pozycjach `suggestion[]=ID|opis|...` i
`warning[]=ID|opis|...`, indeks w `hardening_index=`. Bez roota indeks jest niski (grupa wykonuje kilkanaście testów),
więc nie traktuj go jako oceny hosta.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `cannot create ... lynis-report.dat: Permission denied` | zapis w zamkniętym `~` | `--log-file` i `--report-file` w `$TMPDIR`, `HOME` na katalog roboczy |
| zadanie wisi po pierwszej sekcji | brak `--quick` | `--quick --no-colors` |
| „Security check failed: change ownership of /usr/share/lynis/...” | pliki Lynis należą do innego użytkownika niż root w sesji z przemapowanymi identyfikatorami | uruchom przez `ssh danaco-nexus` albo `sudo`, nie w piaskownicy |
| indeks 6 po audycie grupy | tryb bez roota i jedna grupa | pełny audyt z `sudo` dla indeksu hosta |
| `--tests TEST-ID` wykonuje 0 testów | pojedyncze testy bez roota są pomijane | `--tests-from-group` albo `sudo` |
| ostrzeżenie o starej wersji i brak wpisu systemu w bazie EOL | wersja 3.1.6 jest starsza niż pół roku | do zignorowania; nie wpływa na testy |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/groups-and-report.md](references/groups-and-report.md) | gdy wybierasz grupę testów, czytasz `lynis-report.dat` albo zamieniasz sugestie na plan poprawek |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lynis` · danaco-id-1256 · plik `SKILL.md`
