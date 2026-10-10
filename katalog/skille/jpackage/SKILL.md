---
name: jpackage
description: "Pakuje aplikację Java razem z własnym runtime w natywny pakiet: na Linuksie deb, rpm albo app-image (katalog z launcherem w bin), z wersją, opisem, ikoną, domyślnymi opcjami JVM i argumentami (jpackage z JDK 21.0.12.1 Temurin). Używaj zawsze, gdy pada „zrób instalator aplikacji Java”, „paczka deb z programem w Javie”, „dostarcz program Java klientowi bez instalowania Javy”, „launcher dla JAR”, „rpm aplikacji Java”, także gdy użytkownik nie wymienia jpackage."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jpackage, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21; deb wymaga dpkg-deb i fakeroot, rpm — rpmbuild); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0753
  program: jpackage
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jpackage — instalator aplikacji Java z runtime

`jpackage` bierze katalog z JAR-ami aplikacji (`-i`), dołącza runtime Javy (pełny JDK albo
gotowy z `jlink` przez `--runtime-image`) i tworzy pakiet dla **platformy, na której działa**.
Na tym serwerze: `app-image` (katalog z launcherem), `deb`, `rpm`. Instalatora Windows (`msi`,
`exe`) ani macOS (`dmg`, `pkg`) stąd nie zbudujesz.

## Wywołanie

```bash
jpackage --type deb -n faktury --app-version 1.2.3 --vendor Danaco --description 'Faktury VAT' \
  --linux-package-name danaco-faktury -i wejscie --main-jar faktury.jar --main-class pl.danaco.Main \
  --runtime-image rt --java-options -Xmx256m -d dist
```

| Opcja | Do czego |
|---|---|
| `-i katalog` | katalog z JAR-ami aplikacji — kopiowany w całości |
| `--main-jar`, `--main-class` | JAR i klasa startowa (klasa wymagana, jeśli manifest jej nie ma) |
| `--runtime-image rt` | gotowy runtime z `jlink`; bez tego dołącza wszystkie moduły JDK |
| `--java-options` | opcje JVM w pliku `lib/app/<nazwa>.cfg` (zawsze `-Xmx`) |
| `--arguments` | domyślne argumenty, gdy użytkownik nie poda własnych |
| `--app-version`, `--vendor`, `--description`, `--icon` | metadane pakietu |
| `--linux-package-name`, `--linux-shortcut`, `--linux-menu-group` | nazwa pakietu deb/rpm, skrót w menu |
| `-d dist` | katalog wynikowy |

## Przepisy

Przepisy budują `wejscie/faktury.jar` i runtime `rt` (sam `java.base`) skryptem
`scripts/aplikacja-przykladowa.sh`.

Katalog aplikacji z launcherem, wbudowanym `-Xmx` i domyślnym argumentem — do rozpakowania
u klienta albo w obrazie kontenera:

```bash przepis
sh "$SKILL_DIR/scripts/aplikacja-przykladowa.sh"
jpackage --type app-image -n faktury --app-version 1.2.3 -i wejscie --main-jar faktury.jar \
  --main-class pl.danaco.Main --runtime-image rt --java-options -Xmx64m --arguments domyslny -d dist
dist/faktury/bin/faktury
dist/faktury/bin/faktury styczen luty
grep -E 'Xmx|arguments' dist/faktury/lib/app/faktury.cfg
# limit: 300
# oczekiwane: faktury domyslny, sterta 64 MB
# oczekiwane: faktury styczen,luty, sterta 64 MB
# oczekiwane: java-options=-Xmx64m
```

Pakiet deb z nazwą, wersją i producentem; aplikacja instaluje się do `/opt/<nazwa-pakietu>`.
Budowa trwa kilkadziesiąt sekund:

```bash przepis
sh "$SKILL_DIR/scripts/aplikacja-przykladowa.sh"
jpackage --type deb -n faktury --app-version 1.2.3 --vendor Danaco --description 'Faktury VAT' \
  --linux-package-name danaco-faktury -i wejscie --main-jar faktury.jar --main-class pl.danaco.Main \
  --runtime-image rt --java-options -Xmx64m -d dist
dpkg-deb -I dist/danaco-faktury_1.2.3_amd64.deb | grep -E 'Package|Version'
dpkg-deb -c dist/danaco-faktury_1.2.3_amd64.deb | grep -c 'opt/danaco-faktury/bin/faktury'
# limit: 600
# oczekiwane: Package: danaco-faktury
# oczekiwane: Version: 1.2.3
# oczekiwane: 1
```

JAR bez `Main-Class` w manifeście i bez `--main-class` — jpackage pomija pakiet i kończy się
kodem 1 z poradą:

```bash przepis
sh "$SKILL_DIR/scripts/aplikacja-przykladowa.sh"
jpackage --type app-image -n faktury -i wejscie --main-jar faktury.jar --runtime-image rt -d dist 2>&1 || echo "kod=$?"
# limit: 300
# oczekiwane: A main class was not specified nor was one found in the jar faktury.jar
# oczekiwane: kod=1
```

## Pułapki

- **Bez `--runtime-image` pakiet zawiera cały JDK** (katalog aplikacji 164 MB zamiast ~55 MB).
  Zbuduj runtime `jlink` z listą z `jdeps --print-module-deps` i przetestuj na nim aplikację.
- **`-i` kopiuje cały katalog** — podawaj katalog z samymi JAR-ami, nie katalog projektu (trafią
  źródła, `.git`, sekrety).
- **Istniejący wynik w `-d`** przerywa budowę — usuń stary katalog albo pakiet przed budową.
- **Bez `--java-options -Xmx…`** zainstalowana aplikacja przyjmie stertę 25% RAM maszyny klienta.
- **Tylko platforma budowy**: deb i rpm na Linuksie; instalator Windows wymaga budowy na Windows
  (strefa `windows` przez `danaco-srodowisko`).
- Instalacja zbudowanego pakietu (`dpkg -i`, `apt install ./…`) na serwerze jest zablokowana
  strażą pakietów i niepotrzebna — sprawdzaj zawartość `dpkg-deb -I` i `dpkg-deb -c`.
- Budowa zajmuje kilkanaście wątków CPU przez kilkadziesiąt sekund — uruchamiaj z `nice`.

## Kiedy nie jpackage

- Sam okrojony runtime bez launchera i pakietu — `jlink`.
- AppImage — `linuxdeploy`, `appimagetool`; Flatpak — `flatpak-builder`; dowolny deb bez Javy —
  `nfpm`, `cargo-deb`.
- Uruchamialny JAR — `jar --main-class`; JAR z zależnościami — `gradle`, `mvn`.
- Instalator Windows z Linuksa dla aplikacji natywnych — `makensis`, `wixl`.

## Pliki paczki

- `scripts/aplikacja-przykladowa.sh` — tworzy `wejscie/faktury.jar` i runtime `rt` (jlink,
  `java.base`); użyj w przepisach i do prób opcji pakowania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jpackage` · danaco-id-0753 · plik `SKILL.md`
