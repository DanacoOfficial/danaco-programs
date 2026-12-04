---
name: maszyna-linux
description: "Maszyna Linux strefy środowisk Danaco: Debian 13 (QEMU/KVM, bez grafiki) na jednorazowej warstwie nad czystym wzorcem, dwa gniazda i kolejka z priorytetami. Konto danaco z sudo bez hasła i internetem: apt, usługi systemowe, moduły, kontenery podman — wszystko, czego nie wolno robić na jądrze serwera. Budowa i pakowanie aplikacji Linux (.deb, Flatpak, AppImage, GTK/Qt, Flutter-Linux), przeróbki programów z /danaco-nexus/danaco-programs (przeslij-program), kod klienta wymagający roota. Obowiązkowy przed wejściem na maszynę linux: start, przesyłanie, polecenia bash, pobieranie wyników przed stop, sudo w maszynie, pułapki. Konta serwera: danaco-vm linux; Nexus: narzędzie srodowisko (strefa linux)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1199
  plik: SKILL.md
  przepisy: bez-uruchomienia
  pool: "linux"
  system: "Debian 13"
  vm_description: "Debian 13 bez grafiki, z sudo i internetem: budowa i pakowanie aplikacji Linux (.deb, Flatpak, AppImage, GTK/Qt), kontenery podman, przeróbki programów serwera i kod wymagający roota."
---

# maszyna-linux — Debian 13 strefy środowisk

## 1. Po co osobna maszyna, skoro serwer to Linux

Zasada właściciela: program z `/danaco-nexus/danaco-programs` przerabia się (łatka, przebudowa, inna wersja)
wyłącznie w jednorazowej maszynie, a kod z uprawnieniami roota (apt, usługi systemowe, moduły jądra,
`podman` z siecią) nie działa na jądrze serwera. Maszyna ma własne jądro, własny dysk i znika po
sesji — serwer zostaje czysty.

| Zadanie | Gdzie |
|---|---|
| Kompilacja, testy, lint zwykłego projektu bez roota | na serwerze, programami z `/danaco-nexus/danaco-programs` |
| `apt install`, usługa systemd, moduł, `podman run`, instalator `.deb` | **maszyna linux** |
| Przeróbka programu z `/danaco-nexus/danaco-programs` | **maszyna linux** (`przeslij-program`) |
| Pakiet `.deb`, Flatpak, AppImage, aplikacja GTK/Qt, Flutter-Linux | **maszyna linux** |
| Program Windows albo aplikacja Android | `maszyna-windows`, `android-emulator` |

Zasady wspólne wszystkich maszyn (kolejka, jednorazowość, role i limity): skill `maszyny-wirtualne`.
Co jest we wzorcu, czego brakuje i limity tej maszyny: wykaz maszyny (narzędzie `maszyna`, strefa
`linux`; w Nexusie `srodowisko` operacja `wykaz`).

## 2. Polecenia

Konto `danaco-official` używa `danaco-vm linux <operacja>`; Nexus — narzędzia
`srodowisko` ze `strefa: linux`.

| Konta serwera | Nexus (`srodowisko`) | Działanie |
|---|---|---|
| `danaco-vm linux stan` | `operacja: stan` | gniazda, sesje, kolejka, wzorzec, wolne miejsce |
| `danaco-vm linux start [--czekaj S]` | `operacja: start` | sesja z czystego wzorca (ok. 10 s); czeka w kolejce |
| `danaco-vm linux przeslij <katalog> [--zastap]` | `operacja: przeslij` | katalog (bez dowiązań) do `/home/danaco/praca`; `--zastap` = kopia lustrzana |
| `danaco-vm linux przeslij-program <kod/program>` | `operacja: przeslij_program` | program z `/danaco-nexus/danaco-programs` do `/home/danaco/programy/<nazwa>` |
| `danaco-vm linux shell '<bash>' [--czas S]` | `operacja: polecenie` | bash w `/home/danaco/praca`, wyjście na żywo, kod wyjścia polecenia |
| `danaco-vm linux pobierz <ścieżka>... --do <katalog>` | `operacja: pobierz` | wyniki z `/home/danaco/praca` (albo `programy/…`), gwiazdka dozwolona |
| `danaco-vm linux stop` | `operacja: koniec` | koniec sesji: maszyna i wszystkie jej dane znikają |

Administrator: `danaco-vm linux wzorzec-zbuduj` (nowy wzorzec od zera przy pustej strefie),
`sumy-wzorca` (SHA-256 wzorca), `migawka lista`, `stop --wymus --gniazdo N`.

## 3. Przebieg pracy

Wszystkie poniższe przepisy wymagają sesji maszyny Linux, a test paczki nie uruchamia maszyn.

### Przepis 1. Budowa pakietu `.deb`

```bash przepis-bez-uruchomienia
# powód: wymaga sesji maszyny Linux (start zajmuje gniazdo strefy; test paczki nie uruchamia maszyn)
danaco-vm linux stan                                   # wolne gniazdo albo świadome czekanie
danaco-vm linux start
danaco-vm linux przeslij ./projekt
danaco-vm linux shell 'sudo apt-get update -qq && sudo apt-get install -y -qq libpq-dev' --czas 900
danaco-vm linux shell 'dpkg-buildpackage -us -uc -b && ls -la ..' --czas 1800
danaco-vm linux shell 'mkdir -p wyniki && mv ../*.deb wyniki/'
danaco-vm linux pobierz wyniki --do ./wyniki-linux     # PRZED stop
danaco-vm linux stop
```

### Przepis 2. Przeróbka programu z półki programów

```bash przepis-bez-uruchomienia
# powód: wymaga sesji maszyny Linux; program z półki jest kopiowany do maszyny, serwer zostaje nietknięty
danaco-vm linux start
danaco-vm linux przeslij-program kod/go
danaco-vm linux shell 'cd ../programy/go && ls'
danaco-vm linux pobierz 'programy/go/*' --do ./wyniki-linux
danaco-vm linux stop
```

### Przepis 3. Kontener podman w maszynie

```bash przepis-bez-uruchomienia
# powód: wymaga sesji maszyny Linux z internetem (obrazy pobierane w sesji znikają razem z nią)
danaco-vm linux start
danaco-vm linux shell 'sudo apt-get install -y -qq podman && podman run --rm docker.io/library/alpine:3 echo ok' --czas 900
danaco-vm linux stop
```

### Przepis 4. Systemy plików do testów na urządzeniach pętlowych

Wzorzec ma `mkfs.xfs` (xfsprogs), `mkfs.btrfs` (btrfs-progs), `setquota` (quota) i `setfacl` (acl), a jądro
maszyny ładuje moduły `btrfs`, `xfs` i `overlay`. Woluminy testowe powstają w sesji na plikach obrazów,
działają na prawdziwym jądrze maszyny i znikają razem z sesją. Maszyna nie dostaje przy `start` osobnych
dysków wirtualnych; rozmiary obrazów liczy się do 40 GB dysku gniazda.

```bash przepis-bez-uruchomienia
# powód: wymaga sesji maszyny Linux z rootem (mkfs i mount na urządzeniach pętlowych)
danaco-vm --zadanie testfs-1 linux start
danaco-vm --zadanie testfs-1 linux shell 'set -e; V=/home/danaco/vol
sudo mkdir -p $V/img $V/mnt/{ext4,xfs,btrfs,tmpfs,overlay} $V/ov/{dolna,gorna,robocza}
for fs in ext4 xfs btrfs; do sudo truncate -s 2G $V/img/$fs.img; sudo mkfs.$fs -q $V/img/$fs.img; sudo mount -o loop $V/img/$fs.img $V/mnt/$fs; done
sudo mount -t tmpfs -o size=512m tmpfs $V/mnt/tmpfs
sudo mount -t overlay overlay -o lowerdir=$V/ov/dolna,upperdir=$V/ov/gorna,workdir=$V/ov/robocza $V/mnt/overlay
sudo chown danaco: $V/mnt/*
df -hT $V/mnt/*'
danaco-vm --zadanie testfs-1 linux stop
```

- Każde `shell` startuje w `/home/danaco/praca` jako konto `danaco`; stan powłoki (zmienne, `cd`)
  nie przechodzi między wywołaniami — łącz kroki `&&` albo zapisz skrypt w przesłanym katalogu.
- Kod wyjścia `danaco-vm … shell` to kod polecenia w maszynie; 124 = przekroczony `--czas`
  (domyślnie 1800 s, najwyżej limit polecenia strefy).
- Wyniki pobierasz ścieżkami względnymi wobec `/home/danaco/praca` (albo `programy/<nazwa>/…`);
  pobieranie rozpakowuje do `--do` i nadpisuje pliki o tych samych nazwach.

## 4. sudo w maszynie

- Konto `danaco` ma `sudo` bez hasła **w maszynie**. To root maszyny, nie serwera: `sudo apt-get`,
  `sudo systemctl`, `sudo modprobe` działają tylko w tej sesji i znikają z nią.
- `apt` ma internet (NAT kontenera). Pakiety doinstalowane w sesji nie trafiają do wzorca: przy
  każdej nowej sesji instalujesz je od nowa (albo administrator dodaje je do `PAKIETY_WZORCA`
  i buduje wzorzec — zob. `WZORZEC-NARZEDZIA.md` usługi).
- `podman`/`buildah` działają bez roota (rootless) i z `sudo`; obrazy pobrane w sesji też znikają.

## 5. Programy z `/danaco-nexus/danaco-programs` w maszynie

Półka programów **nie jest montowana**: `/home/danaco/programy` jest pusty na starcie sesji.
`przeslij-program kod/go` (albo nazwa polecenia) kopiuje program do maszyny (bez plików z danymi
logowania, limit rozmiaru programu w wykazie maszyny) i tam go przerabiasz. Od 14.10.2026 wzorzec ma
języki z pakietów Debiana: Node 20.19 + npm 9.2, Rust 1.85.1 + cargo, OpenJDK 21 + Maven 3.9.9, Go 1.24
(obok gcc 14, clang 19, Python 3.13, podman); nowsze wersje wnosisz `przeslij-program kod/{go,rust,java}`
albo instalujesz w sesji (rustup, nvm). Gradle bierzesz z `./gradlew` projektu. Narzędzia systemów plików
do testów (XFS, Btrfs, przydziały dyskowe, listy ACL) opisuje przepis 4.

Sieć (sprawdzone 14.10.2026): NAT QEMU, DNS przez systemd-resolved, HTTPS do `too.danaco-group.pl`,
npm, PyPI, crates.io i Maven Central — 200; adres IPv6 nazw jest pomijany (maszyna ma tylko IPv4).

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `brak Twojej sesji w strefie linux` | nie było `start`, sesja wygasła (bezczynność) albo inna sesja konta zrobiła `stop` | `start` od nowa — czysty system, poprzednie pliki przepadły |
| `strefa linux jest zajęta` | oba gniazda zajęte, a rola konta ma limit gniazd | `start --czekaj 3600` albo później |
| sesja dzielona z inną pracą tego samego konta | domyślnie jedna sesja na konto i strefę (`<konto>-cli`) | osobna sesja: `danaco-vm --zadanie <id> linux start` (i to samo `--zadanie` w każdym kolejnym poleceniu) |
| `ekran` zwraca błąd | maszyna nie ma grafiki | testy GUI: `xvfb-run` w maszynie po `sudo apt-get install -y xvfb`, zrzut przez `import` z ImageMagick, potem `pobierz` |
| aplikacja nie łączy się z usługą serwera na 127.0.0.1 | `10.0.2.2` w maszynie to pętla zwrotna kontenera, nie serwera | usługę uruchom w maszynie |
| `brak dostępu do gniazda usługi` | proces sesji bez grupy `danaco-vm-users-access` i bez wpisu ACL konta | `getfacl /run/danaco-vm-broker/api.sock`; skill `maszyny-wirtualne`, sekcja dostępu |
| przesłany katalog bez części plików | `przeslij` pomija dowiązania; limit przesłania w wykazie maszyny | skopiuj cel dowiązania, podziel przesyłkę |
| maszyna przestaje odpowiadać: `shell` kończy się kodem 255, `pobierz` zgłasza „Connection timed out during banner exchange”, `przeslij` zgłasza „No space left on device” | zapełniony wolumen strefy: QEMU przy braku miejsca wstrzymuje maszyny strefy, więc procesor maszyny jest bezczynny, a jej pamięć zostaje zajęta | `danaco-vm linux stan` (pole `wolne_gb`); duże archiwa dziel na części i usuwaj po rozpakowaniu; wolumen strefy mieści wzorzec i dwa pełne dyski gniazd po 40 GB |

## 7. Checklista

- [ ] Skill przeczytany, `stan` sprawdzony (wolne gniazdo albo świadome czekanie w kolejce).
- [ ] Projekt przez `przeslij`, programy serwera przez `przeslij-program` — nic nie zmieniam na serwerze.
- [ ] Kod wyjścia każdego kroku sprawdzony; logi budowy i testów zapisane w `/home/danaco/praca`.
- [ ] Wyniki pobrane (`pobierz … --do <katalog projektu>`) i obejrzane **przed** `stop`.
- [ ] Na końcu `stop` — inni czekają w kolejce, a sesja i tak wygaśnie po bezczynności.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-linux` · danaco-id-1199 · plik `SKILL.md`
