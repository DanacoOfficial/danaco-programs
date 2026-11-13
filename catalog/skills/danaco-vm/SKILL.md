---
name: danaco-vm
description: "Steruje jednorazowymi maszynami wirtualnymi stref środowisk Danaco z konta `danaco-official`: windows (Windows 11), android (Android 15) i linux (Debian 13), każda sesja z czystego wzorca. Pokazuje strefy, stan, gniazda i kolejkę, uruchamia sesję, przesyła projekt i programy serwera, wykonuje polecenia (ssh, shell, operacje Androida), pobiera wyniki i kończy sesję. Używaj zawsze, gdy zadanie wymaga innego systemu niż serwer, roota, apt, usług systemowych albo przeróbki programu z /danaco-nexus/danaco-programs, i do pracy wizualnej w studiu projektowym (strefa design-studio), i gdy pada: zbuduj na Windows, przetestuj APK, czysty Debian, strefa zajęta, brak Twojej sesji, brak dostępu do gniazda."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: konto `danaco-official` (grupa danaco-vm-users-access albo ACL gniazda /run/danaco-vm-broker/api.sock); Nexus: narzędzie srodowisko; uruchamianie maszyn tylko przez to polecenie"
metadata:
  danaco-id: danaco-id-0097
  program: danaco-vm
  dziedzina: danaco
  plik: SKILL.md
---

# danaco-vm — klient stref środowisk

`danaco-vm` łączy się z usługą `danaco-vm-broker` przez gniazdo `/run/danaco-vm-broker/api.sock`
i obsługuje sesje w strefach. Strefa maszyn (`windows`, `android`, `linux`) ma jeden wzorzec (obraz tylko do odczytu)
i dwa gniazda — maszyny na warstwach różnicowych nad wzorcem. Sesja startuje z czystego wzorca i po `stop` znika cała.
Trzy strefy studia projektowego (`design-studio-graphics`, `-3d`, `-film`, wspólna nazwa `design-studio`) to
piaskownice z ekranem do pracy wizualnej, bez wzorca maszyny; opisuje je skill `vm-design-studio`.

Zasady stref, wybór maszyny i dostęp do usługi opisuje wspólna paczka `maszyny-wirtualne`, a pracę w konkretnej
maszynie skille `maszyna-windows`, `android-emulator` i `maszyna-linux`; w studiu projektowym `vm-design-studio`
(metoda pracy wizualnej w plikach `references/` tego skilla). **Przed każdą operacją poza `stan`,
`kolejka` i `strefy` przeczytaj skill maszyny** (narzędzie `maszyna` serwera `danaco-programy` albo `opis`);
bez tego hook odrzuca polecenie.

## Kiedy ta maszyna, a kiedy serwer

| Potrzeba | Strefa |
|---|---|
| aplikacja Windows (.NET, WPF, WinUI, MAUI, Tauri, MSVC, instalatory MSI, NSIS, MSIX) | `windows` |
| instalacja i test APK albo AAB, zrzuty, dotyk, logcat | `android` |
| root, apt, usługi systemowe, kontenery, pakiety `.deb`, przeróbka programu serwera | `linux` |
| praca wizualna: znak, ilustracja, makieta, scena 3D, animacja, montaż (hook odrzuca ją poza studiem) | `design-studio` |
| zwykła kompilacja i testy bez roota | żadna — programy serwera |

Nie stawiaj maszyn obok stref (Docker z Windows, QEMU, AVD, obrazy `.qcow2`): kontrola
`danaco-vm-check` zgłasza to alarmem.

## Polecenia

```
danaco-vm strefy
danaco-vm [--zadanie ID] <strefa> stan | kolejka
danaco-vm [--zadanie ID] <strefa> start [--czekaj S] [--profil telefon|tablet]
danaco-vm [--zadanie ID] <strefa> przeslij <katalog> [--zastap]
danaco-vm [--zadanie ID] <strefa> przeslij-program <kod/program | polecenie>
danaco-vm [--zadanie ID] <strefa> pobierz <ścieżka>... --do <katalog>
danaco-vm [--zadanie ID] <strefa> ekran <plik.png>
danaco-vm [--zadanie ID] <strefa> stop
danaco-vm windows ssh 'polecenie PowerShell' [--czas S] [--pulpit]
danaco-vm linux shell 'polecenie bash' [--czas S]
danaco-vm android shell | instaluj | uruchom | logcat | ui | dotknij | przesun | pisz | klawisz
danaco-vm [--zadanie ID] design-studio start --profil grafika|strony|3d|animacja|wideo --projekt <katalog>
danaco-vm [--zadanie ID] design-studio shell '<bash>' | przeslij | ekran | vnc | arkusz | zmien-profil | podglad | pobierz | stop [--profil P]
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

Rolę daje konto procesu (jądro), nie treść żądania. Kolejność: produkcja Nexusa > `danaco-official` >
danaco-kvm-gra2 (`zdalne`, rola bez klienta) > `staging`. Limity z `/danaco-nexus/danaco-services/vm-broker/config/vm-pools.json`:

| Rola | Gniazda naraz | Sesja najdłużej | Bezczynność |
|---|---|---|---|
| `nexus` | 2 | 7200 s | 900 s |
| `danaco-official` | 2 | 14400 s | 1800 s |
| `zdalne` | 1 | 3600 s | 900 s |
| `staging` | 1 | 3600 s | 900 s |

Rezerwa strefy: `zdalne` i `staging` razem nie zajmą gniazd zostawionych dla Nexusa i `danaco-official`. Na danaco-kvm-gra2 nie ma polecenia `danaco-vm` ani konta `danaco-zdalne` (sprawdzone 13.11.2026), więc rola `zdalne` nie ma obecnie żadnego klienta.

**Jedna sesja na konto i strefę.** Bez `--zadanie` wszystkie sesje konta trafiają do sesji `<konto>-cli`:
równoległe prace tego samego konta (inni agenci, inne okna) dzielą jedną maszynę, a `stop` jednej kończy
pracę pozostałych. Własną pracę zawsze prowadź z `--zadanie <id>` podanym w każdym poleceniu.

## Przepisy

Przepisy nie uruchamiają maszyn: czytają stan usługi i sprawdzają komunikaty błędów. Własny identyfikator
`--zadanie przepis-$$` gwarantuje, że przepis nie dotknie cudzej sesji.

### Strefy usługi

```bash przepis
danaco-vm strefy | jq -r 'keys | join(" ")'
# oczekiwane: android linux design-studio-3d design-studio-video design-studio-graphics windows
```

### Stan strefy linux i jej wzorzec

```bash przepis
danaco-vm --zadanie "przepis-$$" linux stan | jq -r '"gniazda=\(.gniazda) wzorzec=\(.wzorzec.system) sesja=\(.sesja)"'
# oczekiwane: gniazda=2 wzorzec=Debian 13 (trixie) sesja=null
```

### Profile i wzorzec Androida

```bash przepis
danaco-vm android stan | jq -r '"profile=\(.profile | join(",")) android=\(.wzorzec.android)"'
# oczekiwane: profile=telefon,tablet android=15
```

### Pobranie bez sesji

```bash przepis
danaco-vm --zadanie "przepis-$$" linux pobierz wynik.txt --do . 2>&1 || echo "kod=$?"
# oczekiwane: brak Twojej sesji w strefie linux
# oczekiwane: kod=1
```

### Nieznana strefa

```bash przepis
danaco-vm macos stan 2>&1 || echo "kod=$?"
# oczekiwane: dostępne: android, linux, design-studio-3d, design-studio-video, design-studio-graphics, windows
# oczekiwane: kod=1
```

### Studio projektowe: rodzaje piaskownic i profile

```bash przepis
danaco-vm --zadanie "przepis-$$" design-studio stan | jq -r '.["design-studio-3d"] | "gniazda=\(.gniazda) profile=\(.profile | join(","))"'
# oczekiwane: gniazda=2 profile=3d,animacja
```

### Studio projektowe: pobranie bez piaskownicy

```bash przepis
danaco-vm --zadanie "przepis-$$" design-studio pobierz wynik.png --do . 2>&1 || echo "kod=$?"
# oczekiwane: nie masz otwartej piaskownicy studia
# oczekiwane: kod=1
```

### Pomoc z miejscami programów w maszynach

```bash przepis
danaco-vm --help | grep -A2 'przeslij-program'
# oczekiwane: /home/danaco/programy/<nazwa>
```

### Sesja w maszynie linux

```bash przepis-bez-uruchomienia
# powód: uruchamia maszynę wirtualną (zakazane w przepisach uruchamianych) i wymaga skilla maszyny-linux
danaco-vm --zadanie budowa-1 linux start --czekaj 600
danaco-vm --zadanie budowa-1 linux przeslij ./projekt
danaco-vm --zadanie budowa-1 linux shell 'cd projekt && make test' --czas 900
danaco-vm --zadanie budowa-1 linux pobierz projekt/wyniki --do ./wyniki-linux
danaco-vm --zadanie budowa-1 linux stop
```

### Sesja w studiu projektowym

```bash przepis-bez-uruchomienia
# powód: uruchamia piaskownicę studia (zakazane w przepisach uruchamianych) i wymaga skilla vm-design-studio
danaco-vm --zadanie znak-1 design-studio start --profil grafika --projekt /danaco-nexus/danaco-projects/marka
danaco-vm --zadanie znak-1 design-studio shell 'ls /projekt'
danaco-vm --zadanie znak-1 design-studio arkusz --do "$TMPDIR/arkusze"
danaco-vm --zadanie znak-1 design-studio pobierz znak.svg --do /danaco-nexus/danaco-projects/marka/wyniki
danaco-vm --zadanie znak-1 design-studio stop
```

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| odmowa hooka „Przed wejściem na maszynę …” | skill maszyny nieprzeczytany w tej sesji | `maszyna` (strefa) albo `opis <skill>`, potem ponów |
| `brak dostępu do gniazda usługi` | proces bez grupy `danaco-vm-users-access` i bez ACL | `getfacl /run/danaco-vm-broker/api.sock`, `id -nG`; restart usługi tylko przez administratora przy pustych strefach |
| `usługa danaco-vm-broker nie działa` | usługa zatrzymana albo startuje | `systemctl status danaco-vm-broker --no-pager` |
| `brak Twojej sesji w strefie …` | brak `start`, sesja wygasła albo inna praca konta zrobiła `stop` | `start` od nowa (czysty system); na przyszłość `--zadanie` |
| `nie masz otwartej piaskownicy studia` albo `masz kilka piaskownic studia` | brak `start` w studiu albo kilka piaskownic z tym samym `--zadanie` | `start --profil … --projekt …`; przy kilku `--profil` w każdym poleceniu |
| odmowa hooka „Praca wizualna … odbywa się w studiu projektowym” albo „Przed `pobierz` obejrzyj bieżący arkusz” | zapis pliku wizualnego poza piaskownicą; arkusz nieobejrzany | skill `vm-design-studio` (rozdział „Pułapki” i `references/preview-and-contact-sheet.md` tego skilla) |
| `strefa … jest zajęta` | gniazda zajęte albo limit roli | `start --czekaj S` albo później |
| wyniki zniknęły | `stop` albo wygaśnięcie przed `pobierz` | pobieraj po każdym ważnym kroku |

## Raport z użycia

Podaj: strefę, identyfikator zadania, czas sesji, wykonane polecenia z kodami wyjścia, gdzie leżą pobrane
wyniki i potwierdzenie `stop`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-vm` · danaco-id-0097 · plik `SKILL.md`
