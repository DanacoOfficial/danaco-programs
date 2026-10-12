---
name: danaco-srodowisko
description: "Steruje jednorazowymi maszynami wirtualnymi stref środowisk Danaco z kont admin i agent: windows (Windows 11), android (Android 15) i linux (Debian 13), każda sesja z czystego wzorca. Pokazuje strefy, stan, gniazda i kolejkę, uruchamia sesję, przesyła projekt i programy serwera, wykonuje polecenia (ssh, shell, operacje Androida), pobiera wyniki i kończy sesję. Używaj zawsze, gdy zadanie wymaga innego systemu niż serwer, roota, apt, usług systemowych albo przeróbki programu z /danaco-nexus/danaco-programs, i do pracy wizualnej w studiu projektowym (strefa studio-projektowe), i gdy pada: zbuduj na Windows, przetestuj APK, czysty Debian, strefa zajęta, brak Twojej sesji, brak dostępu do gniazda."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: konta admin i agent (grupa srodowiska-klienci albo ACL gniazda /run/danaco-srodowiska/api.sock); Nexus: narzędzie srodowisko; uruchamianie maszyn tylko przez to polecenie"
metadata:
  danaco-id: danaco-id-0097
  program: danaco-srodowisko
  dziedzina: danaco
  plik: SKILL.md
---

# danaco-srodowisko — klient stref środowisk

`danaco-srodowisko` łączy się z usługą `danaco-srodowiska` przez gniazdo `/run/danaco-srodowiska/api.sock`
i obsługuje sesje w strefach. Strefa maszyn (`windows`, `android`, `linux`) ma jeden wzorzec (obraz tylko do odczytu)
i dwa gniazda — maszyny na warstwach różnicowych nad wzorcem. Sesja startuje z czystego wzorca i po `stop` znika cała.
Trzy strefy studia projektowego (`studio-projektowe-grafika`, `-3d`, `-film`, wspólna nazwa `studio-projektowe`) to
piaskownice z ekranem do pracy wizualnej, bez wzorca maszyny; opisuje je skill `maszyna-studio-projektowe`.

Zasady stref, wybór maszyny i dostęp do usługi opisuje wspólna paczka `maszyny-wirtualne`, a pracę w konkretnej
maszynie skille `maszyna-windows`, `android-emulator` i `maszyna-linux`; w studiu projektowym `maszyna-studio-projektowe`
(metoda pracy wizualnej w plikach `references/` tego skilla). **Przed każdą operacją poza `stan`,
`kolejka` i `strefy` przeczytaj skill maszyny** (narzędzie `maszyna` serwera `danaco-programy` albo `opis`);
bez tego hook odrzuca polecenie.

## Kiedy ta maszyna, a kiedy serwer

| Potrzeba | Strefa |
|---|---|
| aplikacja Windows (.NET, WPF, WinUI, MAUI, Tauri, MSVC, instalatory MSI, NSIS, MSIX) | `windows` |
| instalacja i test APK albo AAB, zrzuty, dotyk, logcat | `android` |
| root, apt, usługi systemowe, kontenery, pakiety `.deb`, przeróbka programu serwera | `linux` |
| praca wizualna: znak, ilustracja, makieta, scena 3D, animacja, montaż (hook odrzuca ją poza studiem) | `studio-projektowe` |
| zwykła kompilacja i testy bez roota | żadna — programy serwera |

Nie stawiaj maszyn obok stref (Docker z Windows, QEMU, AVD, obrazy `.qcow2`): kontrola
`danaco-srodowiska-kontrola` zgłasza to alarmem.

## Polecenia

```
danaco-srodowisko strefy
danaco-srodowisko [--zadanie ID] <strefa> stan | kolejka
danaco-srodowisko [--zadanie ID] <strefa> start [--czekaj S] [--profil telefon|tablet]
danaco-srodowisko [--zadanie ID] <strefa> przeslij <katalog> [--zastap]
danaco-srodowisko [--zadanie ID] <strefa> przeslij-program <kod/program | polecenie>
danaco-srodowisko [--zadanie ID] <strefa> pobierz <ścieżka>... --do <katalog>
danaco-srodowisko [--zadanie ID] <strefa> ekran <plik.png>
danaco-srodowisko [--zadanie ID] <strefa> stop
danaco-srodowisko windows ssh 'polecenie PowerShell' [--czas S] [--pulpit]
danaco-srodowisko linux shell 'polecenie bash' [--czas S]
danaco-srodowisko android shell | instaluj | uruchom | logcat | ui | dotknij | przesun | pisz | klawisz
danaco-srodowisko [--zadanie ID] studio-projektowe start --profil grafika|strony|3d|animacja|wideo --projekt <katalog>
danaco-srodowisko [--zadanie ID] studio-projektowe shell '<bash>' | przeslij | ekran | vnc | arkusz | zmien-profil | podglad | pobierz | stop [--profil P]
```

- Wynik `strefy` i `stan` to JSON (gniazda, sesje, kolejka, wzorzec, wolne miejsce wolumenu).
- Kod 1 i komunikat na stderr: nieznana strefa, brak sesji, strefa zajęta, brak dostępu do gniazda.
- Programy serwera trafiają do maszyny: linux `/home/danaco/programy/<nazwa>`, windows
  `C:\praca\programy\<nazwa>`, android `/data/local/tmp/programy/<nazwa>`. Przeróbki programów rób tylko tam.
- Operacje administratora (`migawka`, `wzorzec-*`, `android wzorzec-zbuduj`) zmieniają wzorzec i migawki —
  tylko na polecenie właściciela.

## Przebieg pracy

1. Skill maszyny przeczytany; `stan` — wolne gniazdo albo świadome czekanie.
2. `start [--czekaj S]` — sesja z czystego wzorca, w kolejce, gdy gniazda zajęte.
3. `przeslij <katalog>` albo `przeslij-program`.
4. Polecenia: `windows ssh`, `linux shell`, operacje Androida.
5. `pobierz … --do <katalog projektu>` **przed** `stop`; sprawdź pobrane pliki.
6. `stop` — maszyna i jej dane znikają.

## Kolejka, role i sesje

Rolę daje konto procesu (jądro), nie treść żądania. Kolejność: produkcja Nexusa > `admin` > `agent` >
danaco-server > przedsionek. Limity z `/etc/danaco/srodowiska.json` (10.10.2026):

| Rola | Gniazda naraz | Sesja najdłużej | Bezczynność |
|---|---|---|---|
| `nexus` | 2 | 7200 s | 900 s |
| `admin` | 2 | 14400 s | 1800 s |
| `agent` | 1 | 7200 s | 1200 s |

Rezerwa strefy: agent, danaco-server i przedsionek razem nie zajmą gniazd zostawionych dla Nexusa i admina.

**Jedna sesja na konto i strefę.** Bez `--zadanie` wszystkie sesje konta trafiają do sesji `<konto>-cli`:
równoległe prace tego samego konta (inni agenci, inne okna) dzielą jedną maszynę, a `stop` jednej kończy
pracę pozostałych. Własną pracę zawsze prowadź z `--zadanie <id>` podanym w każdym poleceniu.

## Przepisy

Przepisy nie uruchamiają maszyn: czytają stan usługi i sprawdzają komunikaty błędów. Własny identyfikator
`--zadanie przepis-$$` gwarantuje, że przepis nie dotknie cudzej sesji.

### Strefy usługi

```bash przepis
danaco-srodowisko strefy | jq -r 'keys | join(" ")'
# oczekiwane: android linux studio-projektowe-3d studio-projektowe-film studio-projektowe-grafika windows
```

### Stan strefy linux i jej wzorzec

```bash przepis
danaco-srodowisko --zadanie "przepis-$$" linux stan | jq -r '"gniazda=\(.gniazda) wzorzec=\(.wzorzec.system) sesja=\(.sesja)"'
# oczekiwane: gniazda=2 wzorzec=Debian 13 (trixie) sesja=null
```

### Profile i wzorzec Androida

```bash przepis
danaco-srodowisko android stan | jq -r '"profile=\(.profile | join(",")) android=\(.wzorzec.android)"'
# oczekiwane: profile=telefon,tablet android=15
```

### Pobranie bez sesji

```bash przepis
danaco-srodowisko --zadanie "przepis-$$" linux pobierz wynik.txt --do . 2>&1 || echo "kod=$?"
# oczekiwane: brak Twojej sesji w strefie linux
# oczekiwane: kod=1
```

### Nieznana strefa

```bash przepis
danaco-srodowisko macos stan 2>&1 || echo "kod=$?"
# oczekiwane: dostępne: android, linux, studio-projektowe-3d, studio-projektowe-film, studio-projektowe-grafika, windows
# oczekiwane: kod=1
```

### Studio projektowe: rodzaje piaskownic i profile

```bash przepis
danaco-srodowisko --zadanie "przepis-$$" studio-projektowe stan | jq -r '.["studio-projektowe-3d"] | "gniazda=\(.gniazda) profile=\(.profile | join(","))"'
# oczekiwane: gniazda=2 profile=3d,animacja
```

### Studio projektowe: pobranie bez piaskownicy

```bash przepis
danaco-srodowisko --zadanie "przepis-$$" studio-projektowe pobierz wynik.png --do . 2>&1 || echo "kod=$?"
# oczekiwane: nie masz otwartej piaskownicy studia
# oczekiwane: kod=1
```

### Pomoc z miejscami programów w maszynach

```bash przepis
danaco-srodowisko --help | grep -A2 'przeslij-program'
# oczekiwane: /home/danaco/programy/<nazwa>
```

### Sesja w maszynie linux

```bash przepis-bez-uruchomienia
# powód: uruchamia maszynę wirtualną (zakazane w przepisach uruchamianych) i wymaga skilla maszyny-linux
danaco-srodowisko --zadanie budowa-1 linux start --czekaj 600
danaco-srodowisko --zadanie budowa-1 linux przeslij ./projekt
danaco-srodowisko --zadanie budowa-1 linux shell 'cd projekt && make test' --czas 900
danaco-srodowisko --zadanie budowa-1 linux pobierz projekt/wyniki --do ./wyniki-linux
danaco-srodowisko --zadanie budowa-1 linux stop
```

### Sesja w studiu projektowym

```bash przepis-bez-uruchomienia
# powód: uruchamia piaskownicę studia (zakazane w przepisach uruchamianych) i wymaga skilla maszyny-studio-projektowe
danaco-srodowisko --zadanie znak-1 studio-projektowe start --profil grafika --projekt /danaco-nexus/danaco-projects/marka
danaco-srodowisko --zadanie znak-1 studio-projektowe shell 'ls /projekt'
danaco-srodowisko --zadanie znak-1 studio-projektowe arkusz --do "$TMPDIR/arkusze"
danaco-srodowisko --zadanie znak-1 studio-projektowe pobierz znak.svg --do /danaco-nexus/danaco-projects/marka/wyniki
danaco-srodowisko --zadanie znak-1 studio-projektowe stop
```

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| odmowa hooka „Przed wejściem na maszynę …” | skill maszyny nieprzeczytany w tej sesji | `maszyna` (strefa) albo `opis <skill>`, potem ponów |
| `brak dostępu do gniazda usługi` | proces bez grupy `srodowiska-klienci` i bez ACL | `getfacl /run/danaco-srodowiska/api.sock`, `id -nG`; restart usługi tylko przez administratora przy pustych strefach |
| `usługa danaco-srodowiska nie działa` | usługa zatrzymana albo startuje | `systemctl status danaco-srodowiska --no-pager` |
| `brak Twojej sesji w strefie …` | brak `start`, sesja wygasła albo inna praca konta zrobiła `stop` | `start` od nowa (czysty system); na przyszłość `--zadanie` |
| `nie masz otwartej piaskownicy studia` albo `masz kilka piaskownic studia` | brak `start` w studiu albo kilka piaskownic z tym samym `--zadanie` | `start --profil … --projekt …`; przy kilku `--profil` w każdym poleceniu |
| odmowa hooka „Praca wizualna … odbywa się w studiu projektowym” albo „Przed `pobierz` obejrzyj bieżący arkusz” | zapis pliku wizualnego poza piaskownicą; arkusz nieobejrzany | skill `maszyna-studio-projektowe` (rozdz. 8 i `references/podglad-i-arkusz.md`) |
| `strefa … jest zajęta` | gniazda zajęte albo limit roli | `start --czekaj S` albo później |
| wyniki zniknęły | `stop` albo wygaśnięcie przed `pobierz` | pobieraj po każdym ważnym kroku |

## Raport z użycia

Podaj: strefę, identyfikator zadania, czas sesji, wykonane polecenia z kodami wyjścia, gdzie leżą pobrane
wyniki i potwierdzenie `stop`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-srodowisko` · danaco-id-0097 · plik `SKILL.md`
