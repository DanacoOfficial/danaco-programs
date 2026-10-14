---
name: maszyna-linux
description: "Maszyna Linux strefy środowisk Danaco: Debian 13 (QEMU/KVM, bez grafiki) na jednorazowej warstwie nad czystym wzorcem, dwa gniazda i kolejka z priorytetami. Konto danaco z sudo bez hasła i internetem: apt, usługi systemowe, moduły, kontenery podman — wszystko, czego nie wolno robić na jądrze serwera. Budowa i pakowanie aplikacji Linux (.deb, Flatpak, AppImage, GTK/Qt, Flutter-Linux), przeróbki programów z /danaco-nexus/danaco-programs (przeslij-program), kod klienta wymagający roota. Obowiązkowy przed wejściem na maszynę linux: start, przesyłanie, polecenia bash, pobieranie wyników przed stop, sudo w maszynie, pułapki. Konta serwera: danaco-srodowisko linux; Nexus: narzędzie srodowisko (strefa linux)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1199
  plik: SKILL.md
  przepisy: bez-uruchomienia
  strefa: "linux"
  system: "Debian 13"
  opis_maszyny: "Debian 13 bez grafiki, z sudo i internetem: budowa i pakowanie aplikacji Linux (.deb, Flatpak, AppImage, GTK/Qt), kontenery podman, przeróbki programów serwera i kod wymagający roota."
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

Konta serwera (admin, agent) używają `danaco-srodowisko linux <operacja>`; Nexus — narzędzia
`srodowisko` ze `strefa: linux`.

| Konta serwera | Nexus (`srodowisko`) | Działanie |
|---|---|---|
| `danaco-srodowisko linux stan` | `operacja: stan` | gniazda, sesje, kolejka, wzorzec, wolne miejsce |
| `danaco-srodowisko linux start [--czekaj S]` | `operacja: start` | sesja z czystego wzorca (ok. 10 s); czeka w kolejce |
| `danaco-srodowisko linux przeslij <katalog> [--zastap]` | `operacja: przeslij` | katalog (bez dowiązań) do `/home/danaco/praca`; `--zastap` = kopia lustrzana |
| `danaco-srodowisko linux przeslij-program <kod/program>` | `operacja: przeslij_program` | program z `/danaco-nexus/danaco-programs` do `/home/danaco/programy/<nazwa>` |
| `danaco-srodowisko linux shell '<bash>' [--czas S]` | `operacja: polecenie` | bash w `/home/danaco/praca`, wyjście na żywo, kod wyjścia polecenia |
| `danaco-srodowisko linux pobierz <ścieżka>... --do <katalog>` | `operacja: pobierz` | wyniki z `/home/danaco/praca` (albo `programy/…`), gwiazdka dozwolona |
| `danaco-srodowisko linux stop` | `operacja: koniec` | koniec sesji: maszyna i wszystkie jej dane znikają |

Administrator: `danaco-srodowisko linux wzorzec-zbuduj` (nowy wzorzec od zera przy pustej strefie),
`sumy-wzorca` (SHA-256 wzorca), `migawka lista`, `stop --wymus --gniazdo N`.

## 3. Przebieg pracy

Wszystkie poniższe przepisy wymagają sesji maszyny Linux, a test paczki nie uruchamia maszyn.

### Przepis 1. Budowa pakietu `.deb`

```bash przepis-bez-uruchomienia
# powód: wymaga sesji maszyny Linux (start zajmuje gniazdo strefy; test paczki nie uruchamia maszyn)
danaco-srodowisko linux stan                                   # wolne gniazdo albo świadome czekanie
danaco-srodowisko linux start
danaco-srodowisko linux przeslij ./projekt
danaco-srodowisko linux shell 'sudo apt-get update -qq && sudo apt-get install -y -qq libpq-dev' --czas 900
danaco-srodowisko linux shell 'dpkg-buildpackage -us -uc -b && ls -la ..' --czas 1800
danaco-srodowisko linux shell 'mkdir -p wyniki && mv ../*.deb wyniki/'
danaco-srodowisko linux pobierz wyniki --do ./wyniki-linux     # PRZED stop
danaco-srodowisko linux stop
```

### Przepis 2. Przeróbka programu z półki programów

```bash przepis-bez-uruchomienia
# powód: wymaga sesji maszyny Linux; program z półki jest kopiowany do maszyny, serwer zostaje nietknięty
danaco-srodowisko linux start
danaco-srodowisko linux przeslij-program kod/go
danaco-srodowisko linux shell 'cd ../programy/go && ls'
danaco-srodowisko linux pobierz 'programy/go/*' --do ./wyniki-linux
danaco-srodowisko linux stop
```

### Przepis 3. Kontener podman w maszynie

```bash przepis-bez-uruchomienia
# powód: wymaga sesji maszyny Linux z internetem (obrazy pobierane w sesji znikają razem z nią)
danaco-srodowisko linux start
danaco-srodowisko linux shell 'sudo apt-get install -y -qq podman && podman run --rm docker.io/library/alpine:3 echo ok' --czas 900
danaco-srodowisko linux stop
```

- Każde `shell` startuje w `/home/danaco/praca` jako konto `danaco`; stan powłoki (zmienne, `cd`)
  nie przechodzi między wywołaniami — łącz kroki `&&` albo zapisz skrypt w przesłanym katalogu.
- Kod wyjścia `danaco-srodowisko … shell` to kod polecenia w maszynie; 124 = przekroczony `--czas`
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
albo instalujesz w sesji (rustup, nvm). Gradle bierzesz z `./gradlew` projektu.

Sieć (sprawdzone 14.10.2026): NAT QEMU, DNS przez systemd-resolved, HTTPS do `too.danaco-group.pl`,
npm, PyPI, crates.io i Maven Central — 200; adres IPv6 nazw jest pomijany (maszyna ma tylko IPv4).

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `brak Twojej sesji w strefie linux` | nie było `start`, sesja wygasła (bezczynność) albo inna sesja konta zrobiła `stop` | `start` od nowa — czysty system, poprzednie pliki przepadły |
| `strefa linux jest zajęta` | oba gniazda zajęte, a rola konta ma limit gniazd | `start --czekaj 3600` albo później |
| sesja dzielona z inną pracą tego samego konta | domyślnie jedna sesja na konto i strefę (`<konto>-cli`) | osobna sesja: `danaco-srodowisko --zadanie <id> linux start` (i to samo `--zadanie` w każdym kolejnym poleceniu) |
| `ekran` zwraca błąd | maszyna nie ma grafiki | testy GUI: `xvfb-run` w maszynie po `sudo apt-get install -y xvfb`, zrzut przez `import` z ImageMagick, potem `pobierz` |
| aplikacja nie łączy się z usługą serwera na 127.0.0.1 | `10.0.2.2` w maszynie to pętla zwrotna kontenera, nie serwera | usługę uruchom w maszynie |
| `brak dostępu do gniazda usługi` | proces sesji bez grupy `srodowiska-klienci` i bez wpisu ACL konta | `getfacl /run/danaco-srodowiska/api.sock`; skill `maszyny-wirtualne`, sekcja dostępu |
| przesłany katalog bez części plików | `przeslij` pomija dowiązania; limit przesłania w wykazie maszyny | skopiuj cel dowiązania, podziel przesyłkę |

## 7. Checklista

- [ ] Skill przeczytany, `stan` sprawdzony (wolne gniazdo albo świadome czekanie w kolejce).
- [ ] Projekt przez `przeslij`, programy serwera przez `przeslij-program` — nic nie zmieniam na serwerze.
- [ ] Kod wyjścia każdego kroku sprawdzony; logi budowy i testów zapisane w `/home/danaco/praca`.
- [ ] Wyniki pobrane (`pobierz … --do <katalog projektu>`) i obejrzane **przed** `stop`.
- [ ] Na końcu `stop` — inni czekają w kolejce, a sesja i tak wygaśnie po bezczynności.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-linux` · danaco-id-1199 · plik `SKILL.md`
