---
name: maszyny-wirtualne
description: "Jak pracować w maszynach wirtualnych Danaco (strefy środowisk: windows — Windows 11, android — Android 15, linux — Debian 13, a także studio projektowe: piaskownice z ekranem do pracy wizualnej): wybór maszyny, obowiązek wykazu i skilla maszyny przed wejściem, jednorazowe sesje z czystego wzorca, gniazda i kolejka z priorytetami, role i limity, przesyłanie projektu i programów, pobieranie wyników przed stop, dostęp do usługi (grupa danaco-vm-users-access, ACL gniazda) i typowe błędy. Polecenie danaco-vm (konta `danaco-official` i agent) i narzędzie srodowisko Nexusa. Sięgaj, gdy zadanie wymaga innego systemu niż serwer, roota albo przeróbki programu z /danaco-nexus/danaco-programs, i gdy pada „brak dostępu do gniazda”, „strefa zajęta”, „brak Twojej sesji”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1306
  plik: SKILL.md
  przepisy: bez-uruchomienia
---

# maszyny-wirtualne — zasady pracy w strefach środowisk

## 1. Co to jest i skąd wiedza o maszynach

Strefa środowisk to system używany jak osobny, jednorazowy komputer. Każda strefa ma jeden **wzorzec**
(obraz tylko do odczytu) i **gniazda** — maszyny na własnych warstwach różnicowych nad wzorcem. Sesja
startuje z czystego wzorca i po `stop` znika cała: warstwa dysku i katalog wymiany.

Wiedza o maszynach przychodzi warstwami, tak jak o programach:

| Warstwa | Konta serwera (serwer MCP `danaco-programy`) | Nexus |
|---|---|---|
| wykaz maszyn z jednym zdaniem | instrukcje serwera (sekcja „Maszyny”), narzędzie `maszyny` | instrukcje serwera narzędzi |
| wykaz maszyny: programy we wzorcu i braki, dostęp, limity | `maszyna` (strefa, `pelny=false`) | `srodowisko` operacja `wykaz` |
| skill maszyny — obowiązkowy przed wejściem | `maszyna` (strefa) albo `opis <skill>` | `srodowisko` operacja `instrukcja` |

Wejście na maszynę bez przeczytanego w tej sesji (w Nexusie: w tym zadaniu) skilla maszyny jest
blokowane: hook wtyczki odrzuca `danaco-vm <strefa> <operacja>` i nakładki (`maszyna-windows`,
`android-emulator`) dla każdej operacji poza `stan`, a narzędzie Nexusa odrzuca każdą operację poza
`stan`, `wykaz` i `instrukcja`.

Jedno źródło prawdy: strefy, gniazda i limity — `/etc/danaco/srodowiska.json`; programy we wzorcach —
`/danaco-nexus/danaco-services/vm-broker/WZORZEC-NARZEDZIA.md`; opis, system i nakładka maszyny — frontmatter skilla
maszyny (pola `strefa`, `system`, `opis_maszyny`, `nakladka`); pole `strefa` może wskazywać wspólną nazwę kilku stref (np.
`design-studio` dla stref o nazwach zaczynających się od niej i myślnika), a jeden skill obsługuje wtedy całą grupę i
zalicza ją narzędziem `maszyna` albo `opis` z dowolną strefą grupy. `build_index.py` składa z nich
`/danaco-nexus/danaco-programs/catalog/vms.json`, który czytają serwer MCP, hook i Nexus.

## 2. Którą maszynę wybrać

| Potrzeba | Maszyna | Skill |
|---|---|---|
| Budowa albo test aplikacji Windows (.NET, WPF, WinUI, MAUI, Flutter-Windows, Tauri, C/C++ MSVC, Electron, instalatory MSI/NSIS/MSIX) | `windows` | `maszyna-windows` |
| Instalacja i test APK/AAB, zrzuty, dotyk, logcat | `android` | `android-emulator` |
| Root, apt, usługi systemowe, kontenery, pakiety `.deb`/Flatpak/AppImage, przeróbka programu serwera | `linux` | `maszyna-linux` |
| Praca wizualna: znak, ilustracja, makieta, scena 3D, animacja, montaż (hook odrzuca ją poza studiem) | `design-studio` (strefy `design-studio-graphics`, `-3d`, `-film`) | `vm-design-studio` (metoda pracy w `references/` tej paczki) |
| Zwykła kompilacja i testy bez roota | żadna — programy serwera | — |

Nie stawiasz maszyn obok stref (własny Docker z Windows, QEMU, AVD, obrazy `.qcow2`): kontrola
`danaco-vm-check` zgłasza to alarmem.

## 3. Wspólny przebieg

1. Wykaz i skill maszyny (sekcja „Co to jest i skąd wiedza o maszynach”).
2. `danaco-vm <strefa> stan` — wolne gniazdo albo świadome czekanie.
3. `start [--czekaj S]` — sesja z czystego wzorca; czeka w kolejce, gdy gniazda zajęte.
4. `przeslij <katalog>` — projekt do katalogu pracy maszyny; programy serwera — `przeslij-program`.
5. Polecenia (`ssh` w Windows, `shell` w Linuksie i Androidzie, operacje Androida).
6. `pobierz <ścieżki> --do <katalog projektu>` — **przed** `stop`; potem sprawdź pobrane pliki.
7. `stop` — maszyna i jej dane znikają; inni czekają w kolejce.

Nexus: te same kroki operacjami narzędzia `srodowisko` (`start`, `przeslij`, `przeslij_program`,
`polecenie`, `pobierz`, `koniec`); wyniki trafiają do `wyniki-<strefa>/` w projekcie.

Wszystkie poniższe przepisy wymagają usługi stref środowisk i wolnego gniazda, a test paczki nie uruchamia maszyn.

### Przepis 1. Pełny przebieg w jednej strefie

```bash przepis-bez-uruchomienia
# powód: wymaga usługi danaco-vm-broker i wolnego gniazda strefy (test paczki nie uruchamia maszyn)
danaco-vm linux stan
danaco-vm linux start --czekaj 600
danaco-vm linux przeslij ./projekt
danaco-vm linux shell 'make test' --czas 900
danaco-vm linux pobierz wyniki --do ./wyniki-linux
danaco-vm linux stop
```

### Przepis 2. Osobna sesja dla równoległej pracy

```bash przepis-bez-uruchomienia
# powód: wymaga usługi danaco-vm-broker; to samo --zadanie podajesz w każdym poleceniu tej pracy
danaco-vm --zadanie raport-17 linux start
danaco-vm --zadanie raport-17 linux shell 'uname -a'
danaco-vm --zadanie raport-17 linux stop
```

### Przepis 3. Diagnoza dostępu do gniazda usługi

```bash przepis-bez-uruchomienia
# powód: sprawdza gniazdo usługi, które istnieje tylko na serwerze z działającym danaco-vm-broker
getfacl /run/danaco-vm-broker/api.sock
id -nG
systemctl status danaco-vm-broker --no-pager
```

## 4. Kolejka, role, limity i uprawnienia

Rolę daje konto procesu (jądro, `SO_PEERCRED`), nie treść żądania. Kolejność w kolejce: produkcja
Nexusa > `danaco-official` > `zdalne` (rola bez klienta: na danaco-kvm-gra2 nie ma polecenia `danaco-vm`) > `staging`. Każda rola ma limit gniazd
naraz, limit długości sesji i bezczynności; strażnik usługi sam kończy sesję po przekroczeniu. Rezerwa
strefy: `zdalne` i `staging` nie zajmą ostatniego gniazda — zostaje dla Nexusa i `danaco-official`.
Liczby dla danej maszyny podaje jej wykaz.

Domyślnie konto ma **jedną sesję na strefę** (`<konto>-cli`): wszystkie sesje tego konta trafiają
do tej samej maszyny, a `stop` jednej kończy pracę pozostałych. Osobna sesja:
`danaco-vm --zadanie <id> <strefa> …` (to samo `--zadanie` w każdym poleceniu tej pracy).

### Uprawnienia administratora w maszynie

Decyzja właściciela z 03.10.2026: każdy użytkownik maszyny (Nexus, `danaco-official`) ma w niej pełne
uprawnienia administratora — linux: `sudo` bez hasła; windows: konto `danaco` w Administratorach, UAC
wyłączony (pełny token w `ssh`); android: `adb root` przy każdym starcie sesji (`shell` jako `uid=0`).
Uprawnienia kończą się na granicy maszyny (kontenery stref bez capabilities, konto usługi zamiast roota)
i znikają z sesją. Mechanizm danej maszyny podaje jej wykaz (pole „Uprawnienia”), źródło:
`WZORZEC-NARZEDZIA.md`, sekcja o uprawnieniach.

## 5. Dostęp do usługi

Klienci łączą się gniazdem `/run/danaco-vm-broker/api.sock` (0660, grupa `danaco-vm-users-access`).
Konto `danaco-official` ma do niego także wpis ACL użytkownika (`getfacl
/run/danaco-vm-broker/api.sock`), który usługa nadaje przy każdym starcie gniazda — dostęp nie zależy
od tego, czy proces sesji został uruchomiony po dopisaniu konta do grupy. Piaskownica Nexusa gniazda
nie widzi; Nexus łączy się z serwera narzędzi poza piaskownicą.

Grupy procesu ustala logowanie: proces uruchomiony przed dopisaniem konta do grupy (np. długo
działający serwer zdalny aplikacji desktop) i wszystkie sesje, które z niego startują, nie mają nowej
grupy, dopóki ten proces nie zostanie uruchomiony od nowa. Sprawdzenie: `id -nG` w sesji vs
`id -nG <konto>`.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| odmowa hooka „Przed wejściem na maszynę …” | skill maszyny nieprzeczytany w tej sesji | `maszyna` (strefa) albo `opis <skill>`, potem ponów |
| `brak dostępu do gniazda usługi` | proces bez grupy i bez ACL (np. usługa zrestartowana przed wdrożeniem ACL) | `getfacl` gniazda; administrator: `sudo systemctl restart danaco-vm-broker` przy pustych strefach |
| `usługa danaco-vm-broker nie działa` | usługa zatrzymana albo startuje | `systemctl status danaco-vm-broker --no-pager` |
| `brak Twojej sesji w strefie …` | brak `start`, wygasła albo zakończona przez inną pracę konta | `start` od nowa (czysty system) |
| `strefa … jest zajęta` | gniazda zajęte, limit roli | `start --czekaj S` albo później |
| wyniki zniknęły | `stop` albo wygaśnięcie przed `pobierz` | pobieraj po każdym ważnym kroku |

## 7. Checklista

- [ ] Wykaz maszyny i jej skill przeczytane; wybrana właściwa maszyna (albo żadna).
- [ ] `stan` przed `start`; przy pracy równoległej osobne `--zadanie`.
- [ ] Na serwerze niczego nie przerabiam — programy do maszyny przez `przeslij-program`.
- [ ] Wyniki pobrane i sprawdzone przed `stop`; `stop` na końcu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyny-wirtualne` · danaco-id-1306 · plik `SKILL.md`
