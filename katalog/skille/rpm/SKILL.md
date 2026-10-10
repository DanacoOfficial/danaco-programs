---
name: rpm
description: "RPM 6.0.1 z rpmbuild, rpmsign, rpmkeys i rpmspec na serwerze Ubuntu: podgląd paczek .rpm bez instalacji (rpm -qip, -qlp, --scripts, --requires, --configfiles), budowa paczki z pliku .spec (rpmbuild -bb), podpis GPG (rpmsign --addsign) i weryfikacja podpisu (rpmkeys -K) w izolowanej bazie kluczy. Używaj zawsze, gdy pada „co jest w tej paczce rpm”, „jakie skrypty uruchamia instalacja rpm”, „zbuduj rpm ze spec”, „podpisz paczki RPM kluczem wydania”, „digests SIGNATURES NOT OK”, także przy paczkach z nfpm i electron-buildera. Instalowanie pakietów na tym serwerze nie wchodzi w grę; paczki z YAML buduje nfpm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładki rpm, rpmbuild, rpmsign, rpmkeys, rpmspec na wersję przenośną z /danaco-nexus/danaco-programs/kod/pakowanie-linux/program); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0851
  program: rpm
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.0.1"
---

# rpm

Na tym serwerze (Ubuntu) RPM służy do budowy, oglądania i podpisywania paczek dla Fedory, RHEL,
Rocky i openSUSE — nie do instalowania czegokolwiek w systemie. Polecenia pakietu (`rpmbuild`,
`rpmsign`, `rpmkeys`, `rpmspec`, `rpmquery`, `rpmverify`, `rpmdb`, `rpmsort`, `rpmlua`,
`rpmgraph`, `gendiff`) są aliasami tej pozycji i opisuje je ta paczka.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | `RPM version 6.0.1` (przenośna, `kod/pakowanie-linux/program`) |
| baza RPM | nakładka ustawia `_dbpath` na `/danaco-nexus/danaco-cache/konta/<konto>/rpm/db` — wspólna dla wszystkich zadań konta |
| drzewo budowy | `rpmbuild` buduje w `$RPM_TOPDIR` (domyślnie drzewo konta) — ustawiaj na katalog projektu |
| klucze GPG | `gpg` bez `GNUPGHOME` używa pęku konta — dla wydania klienta osobny `GNUPGHOME` |

Izoluj każde wydanie: `--dbpath "$PWD/baza"` we **wszystkich** wywołaniach dotykających bazy
(`--import`, `--addsign`, `-K`) i własny `GNUPGHOME`. Inaczej klucz zaimportowany dla jednego
klienta zostaje w bazie konta dla następnych zadań.

Kiedy co innego: paczka `.rpm` (i `.deb`, `.apk`) z deklaracji YAML bez pliku spec — `nfpm`;
wydanie Go z paczkami — `goreleaser`; paczki Debiana — `dpkg-deb` i `nfpm`; podpis plików
Windows — `osslsigncode`.

## Przepisy

### Budowa ze spec i podgląd paczki bez instalacji

```bash przepis
cp "$SKILL_DIR/assets/demo.spec" .
rpmspec -q demo.spec
RPM_TOPDIR="$PWD/rpmbuild" rpmbuild -bb demo.spec > budowa.log 2>&1
grep -o 'Wrote: .*\.rpm' budowa.log | sed 's|.*/||'
R=rpmbuild/RPMS/noarch/demo-1.0.0-1.noarch.rpm
rpm -qip "$R" | grep -E '^(Name|Version|License)'
rpm -qlp "$R"
rpm -qp --scripts "$R"
# oczekiwane: demo-1.0.0-1.noarch
# oczekiwane: demo-1.0.0-1.noarch.rpm
# oczekiwane: License     : MIT
# oczekiwane: /usr/bin/demo
# oczekiwane: postinstall scriptlet (using /bin/sh):
```

Litera `p` (`-qp…`) oznacza „z pliku”; bez niej `rpm -q` pyta bazę zainstalowanych pakietów,
która tu jest pusta. `rpmspec -q` pokazuje, jaką paczkę zbuduje spec, zanim zaczniesz budowę.

### Podpis kluczem wydania i weryfikacja

```bash przepis
cp "$SKILL_DIR/assets/demo.spec" . && RPM_TOPDIR="$PWD/rpmbuild" rpmbuild -bb demo.spec >/dev/null 2>&1
R=rpmbuild/RPMS/noarch/demo-1.0.0-1.noarch.rpm
bash "$SKILL_DIR/scripts/klucz-wydania.sh" "$PWD/gpg" klucz.asc >/dev/null
export GNUPGHOME="$PWD/gpg"
rpmsign --dbpath "$PWD/baza" --define "_gpg_path $GNUPGHOME" --define "_openpgp_sign_id Danaco Wydania" --addsign "$R" 2>/dev/null
rpmkeys --dbpath "$PWD/baza" -K "$R" || echo "bez klucza w bazie kod=$?"
rpmkeys --dbpath "$PWD/baza" --import klucz.asc
rpmkeys --dbpath "$PWD/baza" -K "$R"
gpgconf --kill gpg-agent
# oczekiwane: digests SIGNATURES NOT OK
# oczekiwane: bez klucza w bazie kod=1
# oczekiwane: digests signatures OK
```

`SIGNATURES NOT OK` przed importem znaczy „nie znam klucza”, nie „plik uszkodzony”. W RPM 6
tożsamość klucza podaje makro `_openpgp_sign_id` — poradniki dla RPM 4 każą ustawiać `_gpg_name`
i nadpisywać `__gpg_sign_cmd`, co tutaj psuje podpis. Makra podawaj przez `--define`, bo
`~/.rpmmacros` nie powstanie (katalog domowy zamknięty). Ostrzeżenie `Could not set GPG_TTY` przy
braku terminala jest nieszkodliwe.

### Zależności, konfiguracja i historia zmian paczki

```bash przepis
cp "$SKILL_DIR/assets/demo.spec" . && RPM_TOPDIR="$PWD/rpmbuild" rpmbuild -bb demo.spec >/dev/null 2>&1
R=rpmbuild/RPMS/noarch/demo-1.0.0-1.noarch.rpm
rpm -qp --requires "$R" | grep -m1 '^/bin/sh'
rpm -qp --changelog "$R" | head -1
rpm -qp --qf '%{NAME}|%{VERSION}|%{RELEASE}|%{ARCH}\n' "$R"
# oczekiwane: /bin/sh
# oczekiwane: Zespol Danaco <wydania@example.com> - 1.0.0-1
# oczekiwane: demo|1.0.0|1|noarch
```

`--qf` (format zapytania) daje stabilne pola do skryptów zamiast parsowania `-qip`. Inne
przydatne: `--configfiles`, `--provides`, `--dump` (sumy i prawa każdego pliku).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `package … is not installed` przy `rpm -qi plik.rpm` | brak `p` — pytanie o bazę | `rpm -qip plik.rpm` |
| `digests SIGNATURES NOT OK`, kod 1 | klucz wydawcy nie jest w tej bazie | `rpmkeys --dbpath … --import klucz.asc`, ta sama baza |
| podpis się nie zgadza mimo importu | różne `--dbpath` w kolejnych krokach | jedno `--dbpath` dla import, addsign, -K |
| błąd gpg „--batch nie jest uznane za opcję” | nadpisane `__gpg_sign_cmd` z poradnika RPM 4 | usuń nadpisanie, użyj `_openpgp_sign_id` |
| paczka zbudowana w drzewie konta, nie w projekcie | brak `RPM_TOPDIR` | `RPM_TOPDIR="$PWD/rpmbuild" rpmbuild …` |
| klucz klienta widoczny w innych zadaniach | domyślna baza i pęk konta | `--dbpath` i `GNUPGHOME` w katalogu zadania |

Klucz produkcyjny wydania ma hasło, jest przechowywany poza serwerem i nie trafia do repozytorium;
skrypt paczki tworzy tylko klucz próbny.

## Pliki paczki

- `assets/demo.spec` — skopiuj jako punkt wyjścia pliku spec (sekcje `%install`, `%post`,
  `%files`, `%changelog`).
- `scripts/klucz-wydania.sh` — uruchom, gdy do próby podpisu potrzebujesz klucza GPG bez hasła
  w osobnym pęku kluczy i jego części publicznej w pliku `.asc`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rpm` · danaco-id-0851 · plik `SKILL.md`
